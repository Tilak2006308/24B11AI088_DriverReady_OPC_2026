# 24B11AI088 · DriverReady OPC 2026

This repository collects the day-wise AI workshop work and the Inventory Management Assistant project.

## Projects

| Folder | Contents |
|---|---|
| [Day-01](Day-01/README.md) | LLM fundamentals and the first Groq API exercise, with the accompanying notebook. |
| [Day-02](Day-02/README.md) | InventoryMate AI learning prototype: inventory questions, low-stock and restock helpers, issue extraction, conversation memory, and a Colab chat widget. |
| [StockMind-AI](StockMind-AI/README.md) | Full local Flask inventory application with product management, stock transactions, forecasts, reports, chatbot, and optional Telegram bot. |

## Run the full inventory application

```powershell
cd StockMind-AI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Set private admin credentials and a random Flask session key in `StockMind-AI/.env` before signing in. `GROQ_API_KEY` and Telegram settings are optional. Never commit `.env`, bot tokens, passwords, or the generated inventory database.

The Day 1 and Day 2 learning materials remain available in their own folders; the StockMind web application is an additional project built from the local `D:\stockmind-ai\stockmind-ai` project.
