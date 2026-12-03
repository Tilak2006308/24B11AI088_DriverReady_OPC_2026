"""Telegram interface for the StockMind inventory assistant.

Run with ``python telegram_bot.py`` after adding a BotFather token and an
authorized Telegram user ID to the project's .env file.
"""
import json
import logging
import os
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv

import chatbot
from database import db, init_db

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

API_ROOT = "https://api.telegram.org/bot{token}/{method}"
LONG_POLL_SECONDS = 25
REQUEST_TIMEOUT_SECONDS = 35
MAX_TELEGRAM_MESSAGE = 3900
LOG = logging.getLogger("stockmind.telegram")


class TelegramAPIError(Exception):
    """A safe-to-log Telegram API error without exposing the bot token."""


def telegram_api(token, method, payload=None, timeout=REQUEST_TIMEOUT_SECONDS):
    body = json.dumps(payload or {}).encode("utf-8")
    request = Request(
        API_ROOT.format(token=token, method=method),
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code == 409:
            raise TelegramAPIError("Telegram rejected long polling. Remove the bot's active webhook before using this polling bot.") from None
        raise TelegramAPIError(f"Telegram returned HTTP {exc.code}.") from None
    except (URLError, TimeoutError, OSError) as exc:
        raise TelegramAPIError(f"Could not reach Telegram: {exc.reason if isinstance(exc, URLError) else 'connection timed out'}.") from None
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TelegramAPIError("Telegram returned an invalid response.") from None

    if not result.get("ok"):
        description = result.get("description", "request failed")
        raise TelegramAPIError(f"Telegram API error: {description}")
    return result.get("result")


def authorized_user_ids():
    raw_ids = os.getenv("TELEGRAM_ALLOWED_USER_IDS", "")
    if not raw_ids.strip():
        return set()
    try:
        return {int(part.strip()) for part in raw_ids.split(",") if part.strip()}
    except ValueError as exc:
        raise SystemExit("TELEGRAM_ALLOWED_USER_IDS must be a comma-separated list of numeric Telegram user IDs.") from exc


def split_message(message, limit=MAX_TELEGRAM_MESSAGE):
    """Split long replies without cutting words or dropping inventory lines."""
    chunks = []
    current = ""
    for line in message.splitlines() or [message]:
        while len(line) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(line[:limit])
            line = line[limit:]
        addition = ("\n" if current else "") + line
        if len(current) + len(addition) > limit:
            chunks.append(current)
            current = line
        else:
            current += addition
    if current or not chunks:
        chunks.append(current)
    return chunks


def send_text(token, chat_id, message):
    for chunk in split_message(message):
        telegram_api(token, "sendMessage", {
            "chat_id": chat_id,
            "text": chunk,
            "disable_web_page_preview": True,
        })


def command_name(text):
    first = text.strip().split(maxsplit=1)[0] if text.strip() else ""
    if not first.startswith("/"):
        return ""
    return first.split("@", 1)[0].lower()


def inventory_reply(message):
    with db() as conn:
        return chatbot.reply(conn, message[:300])


def process_update(token, update, allowed_ids):
    message = update.get("message") or update.get("edited_message")
    if not message:
        return

    sender = message.get("from") or {}
    chat = message.get("chat") or {}
    sender_id = sender.get("id")
    chat_id = chat.get("id")
    if sender_id is None or chat_id is None:
        return

    if chat.get("type") != "private":
        send_text(token, chat_id, "For inventory privacy, please message StockMind in a private chat.")
        return

    text = (message.get("text") or "").strip()
    command = command_name(text)

    if command == "/id":
        if sender_id in allowed_ids:
            send_text(token, chat_id, f"Your Telegram user ID is {sender_id}.")
        else:
            send_text(token, chat_id,
                      f"Your Telegram user ID is {sender_id}.\n\nAsk the inventory admin to add this ID to TELEGRAM_ALLOWED_USER_IDS in .env, then restart the bot. Inventory data stays private until you are authorized.")
        return

    if command == "/start":
        if sender_id in allowed_ids:
            send_text(token, chat_id,
                      "Welcome to StockMind AI. Ask me about stock, low items, sales, demand forecasts, or reorders.\n\nUse /help to see examples.")
        else:
            send_text(token, chat_id,
                      f"Your Telegram user ID is {sender_id}.\n\nAsk the inventory admin to add this ID to TELEGRAM_ALLOWED_USER_IDS in .env, then restart the bot. Inventory data stays private until you are authorized.")
        return

    if sender_id not in allowed_ids:
        send_text(token, chat_id,
                  f"This Telegram account is not authorized to view inventory. Your user ID is {sender_id}. Ask the inventory admin to allow it in .env.")
        return

    if command == "/help":
        send_text(token, chat_id,
                  "Try asking:\n- Which products are running low?\n- How many laptops are available?\n- What should I reorder?\n- Show top-selling products\n- Predict next month's demand\n- What is my total inventory value?\n\nUse /id to see your Telegram user ID.")
        return
    if command:
        send_text(token, chat_id, "I can answer inventory questions. Use /help for examples.")
        return
    if not text:
        send_text(token, chat_id, "Please send a text question about your inventory. Use /help for examples.")
        return

    try:
        answer = inventory_reply(text)
    except chatbot.AIServiceError as exc:
        answer = str(exc)
    except Exception:
        LOG.exception("Could not answer Telegram inventory question.")
        answer = "I could not read inventory data right now. Please try again in a moment."
    send_text(token, chat_id, answer)


def run():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in the project .env file before starting the bot.")

    allowed_ids = authorized_user_ids()
    init_db()
    try:
        bot = telegram_api(token, "getMe")
    except TelegramAPIError as exc:
        raise SystemExit(f"Could not start the Telegram bot: {exc}") from exc
    LOG.info("Connected to @%s. Authorized Telegram users: %d.", bot.get("username", "bot"), len(allowed_ids))
    if not allowed_ids:
        LOG.warning("No users are authorized yet. Send /start to the bot to get your Telegram user ID.")

    offset = None
    while True:
        try:
            payload = {"timeout": LONG_POLL_SECONDS, "allowed_updates": ["message", "edited_message"]}
            if offset is not None:
                payload["offset"] = offset
            updates = telegram_api(token, "getUpdates", payload, timeout=REQUEST_TIMEOUT_SECONDS)
            for update in updates:
                offset = update.get("update_id", 0) + 1
                try:
                    process_update(token, update, allowed_ids)
                except TelegramAPIError as exc:
                    LOG.warning("Could not send a Telegram reply: %s", exc)
        except TelegramAPIError as exc:
            LOG.error("Telegram polling failed: %s Retrying in 5 seconds.", exc)
            time.sleep(5)


if __name__ == "__main__":
    run()
