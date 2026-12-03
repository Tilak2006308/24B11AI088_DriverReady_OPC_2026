# Day 11 — Connect the assistant to Telegram

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Apply the same inventory assistant behind a private Telegram conversation.

## Learn

- BotFather tokens and environment variables
- Telegram user-ID allowlists
- Keeping API tokens out of source code
- Handling `/start`, `/help`, and inventory questions

## Exercise

Review `../StockMind-AI/telegram_bot.py`. Configure a BotFather token locally, start the bot, allowlist your own Telegram user ID, and test `/help` plus a read-only stock question.

Never commit `.env` or share a bot token. The complete polling bot and setup notes are in `StockMind-AI/`.
