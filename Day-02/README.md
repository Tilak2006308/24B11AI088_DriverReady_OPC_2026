# AI Inventory Management Assistant – Day 2

**Project:** AI Inventory Management Assistant  
**Module:** Agentic AI – Day 2  
**Model provider:** Groq  
**Interface:** Google Colab + ipywidgets  
**Data:** Sample inventory stored in Python dictionary

## 1. Project Overview

The AI Inventory Management Assistant is a learning prototype that helps a user ask questions about product stock, identify low-stock products, estimate restocking quantities, and review inventory value.

This Day 2 implementation adapts a conversational-agent exercise to an inventory-management use case. It uses a Groq-hosted language model, an inventory-specific system prompt, intent classification, structured issue extraction, helper functions, conversation history, and an interactive chat interface.

## 2. Objectives

- Build a conversational AI assistant for inventory-related questions.
- Classify user requests into inventory intents.
- Retrieve information from sample inventory records.
- Identify products at or below their reorder levels.
- Estimate suggested restock quantities and costs.
- Extract inventory issue reports into structured JSON.
- Maintain a short conversation history during a chat session.

## 3. Features Implemented

| Feature | Description |
|---|---|
| Product stock query | Answers questions using the available sample inventory. |
| Low-stock detection | Lists products whose quantity is less than or equal to the reorder level. |
| Inventory valuation | Calculates an estimated total inventory value from quantity × unit price. |
| Restock suggestion | Suggests a quantity to reach twice the configured reorder level and estimates its cost. |
| Intent classification | Classifies requests such as stock query, low stock, stock-in, stock-out, restock, inventory value, issue, or general. |
| Issue extraction | Extracts product, issue, reported quantity, location, and priority into JSON. |
| Conversation memory | Keeps a limited chat history during the running session. |
| Interactive chat | Provides a Colab chat interface with Send and Reset Chat controls. |

## 4. Sample Inventory

The Python file contains fictional sample records for:

- Rice
- Wheat flour
- Cooking oil
- Sugar
- Paper cups

Each record includes a category, available quantity, unit, unit price, reorder level, and supplier name. Edit the `INVENTORY` dictionary in the Python file to use your own test data.

**Important:** These are demonstration records, not verified business inventory or supplier quotations.

## 5. Agent Workflow

1. The user enters an inventory-related question.
2. The intent classifier identifies the request category.
3. The assistant selects relevant inventory information or a helper-function result.
4. The Groq language model generates a natural-language response using the supplied context and system rules.
5. The conversation history is updated and the response is displayed in the chat interface.

### Main components

| Component | Responsibility |
|---|---|
| Groq API client | Sends requests to the configured language model. |
| System prompt | Defines the assistant's role and response boundaries. |
| `classify_intent()` | Identifies the user's inventory request type. |
| `find_product()` | Finds a product in the sample inventory. |
| `get_low_stock_items()` | Returns products at or below their reorder levels. |
| `get_inventory_summary()` | Calculates product count, total units, inventory value, and low-stock products. |
| `suggest_restock()` | Estimates a suggested order quantity and cost for a product. |
| `extract_inventory_issue()` | Converts a reported issue into structured JSON. |
| `InventoryAgent` | Maintains conversation history and coordinates responses. |
| ipywidgets interface | Displays the interactive chat in Google Colab. |

## 6. Technology Stack

- **Programming language:** Python
- **LLM access:** Groq API through the OpenAI Python client
- **Model configured in code:** `openai/gpt-oss-120b`
- **Notebook environment:** Google Colab
- **Chat interface:** ipywidgets
- **Data representation:** Python dictionary and JSON

## 7. Setup and Execution

### Step 1: Open the Python file in Google Colab

Upload `AI_Inventory_Management_Assistant_Day2.py` to Google Colab, or copy its sections into a notebook.

### Step 2: Install dependencies

Run this in a Colab code cell:

```python
!pip install -q openai ipywidgets
```

### Step 3: Add the Groq API key

1. Open the **Secrets** panel in Google Colab.
2. Add a secret named `GROQ_API_KEY`.
3. Paste your own Groq API key as its value.
4. Enable notebook access for that secret.

Do not paste API keys directly into the notebook or upload them to GitHub.

### Step 4: Run the code

Run the sections from top to bottom. The notebook connects to Groq, loads the sample inventory, defines the helper functions and agent, and displays the chat interface.

## 8. Example Questions to Try

- How much rice is available?
- Which products are running low on stock?
- What is the current inventory value?
- How much cooking oil should I reorder?
- The rice stock quantity is incorrect. Can you record this issue?
- Tell me the available products and their reorder levels.

## 9. Stock Movement Safety

The code includes `record_stock_movement(product_name, quantity, movement)` as an explicit helper for stock-in and stock-out updates. However, the chat agent does **not** automatically execute stock changes from free-form messages. It explains that a clear product and quantity must be supplied through the helper function.

The inventory is held in memory. Changes made during a running session are not automatically saved to a permanent database or CSV file and may be lost when the runtime is restarted.

## 10. Limitations

- Uses fictional sample inventory records.
- Does not connect to a permanent database.
- Does not automatically save inventory changes between sessions.
- Stock-in and stock-out requests typed into chat are not automatically executed.
- Restock costs are estimates based on the sample unit prices.
- Does not contact suppliers, place purchase orders, or make payments.
- AI responses depend on the provided context and should be checked before business decisions.

## 11. Future Enhancements

- Store products and stock movements in SQLite, MySQL, or PostgreSQL.
- Add user authentication and manager/staff roles.
- Add CSV or Excel import and export.
- Add a dashboard with inventory charts and reports.
- Add approval before stock adjustments or purchase requests.
- Connect verified supplier data and purchase-order workflows.
- Add automated low-stock notifications.

## 12. Project File

```text
AI_Inventory_Management_Assistant_Day2.py
README_AI_Inventory_Management_Assistant_Day2.md
```

## 13. Project Identification

- **Project Name:** AI Inventory Management Assistant
- **Implementation:** Day 2 Agentic AI learning prototype
- **Roll Number:** 24B11AI088
- **Name:** DHULI TILAK

---

*This README describes the Day 2 implementation. Features planned for future versions are listed separately and are not claimed as already implemented.*
