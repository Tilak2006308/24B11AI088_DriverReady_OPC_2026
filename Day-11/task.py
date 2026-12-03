"""Day 11: practice private-bot access control without a Telegram token."""


def parse_allowlist(raw_ids):
    return {int(value.strip()) for value in raw_ids.split(",") if value.strip()}


def handle_message(user_id, text, allowed_ids):
    if text.strip().lower() in {"/start", "/id"}:
        return f"Your Telegram user ID is {user_id}."
    if user_id not in allowed_ids:
        return "This account is not authorized to view inventory."
    if text.strip().lower() == "/help":
        return "Ask about stock levels, low stock, or reorder suggestions."
    return "Pass this inventory question to the assistant after authorization."


if __name__ == "__main__":
    approved = parse_allowlist("7321921304, 123456789")
    print(handle_message(7321921304, "/help", approved))
    print(handle_message(99, "How much rice?", approved))
