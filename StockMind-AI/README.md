# StockMind AI

StockMind AI is the full web application from the local project. It includes a product dashboard, stock transactions, demand forecasts, reports, CSV export, and an inventory assistant. The project is kept alongside the Day 1 and Day 2 workshop materials in the parent repository.

## Run locally

Requirements: Python 3.9 or newer.

```powershell
cd StockMind-AI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and choose a private admin username, password, and a long random `FLASK_SECRET_KEY`. Set `GROQ_API_KEY` if you want the assistant to use Groq; without it, the local rule-based assistant is available.

Start the website:

```powershell
python app.py
```

Open `http://127.0.0.1:5000` and sign in at `/login`. The SQLite database is created with demo products when the app first starts. Demo stock transactions are stored in `inventory.db`.

## Telegram assistant (optional)

1. Create a Telegram bot with `@BotFather` and put its token in `TELEGRAM_BOT_TOKEN` in `.env`.
2. Start `python telegram_bot.py`, then send `/start` to the bot in a private chat to see your Telegram user ID.
3. Add the ID to `TELEGRAM_ALLOWED_USER_IDS` and restart the bot. Only allowlisted users can ask it about inventory.

Keep `.env`, bot tokens, passwords, and database files out of Git. `.env.example` contains placeholders only.
