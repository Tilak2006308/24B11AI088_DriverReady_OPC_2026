# -*- coding: utf-8 -*-
"""AI Inventory Management Assistant - Agentic AI Day 2 adaptation.

Adapted from the uploaded Day 2 agent example for an inventory-management use case.
Designed as a Google Colab learning prototype using Groq and ipywidgets.

Before running:
1. Add your Groq API key in Google Colab Secrets as GROQ_API_KEY.
2. Run the cells/sections from top to bottom.
"""

# 1. Install libraries (run in Google Colab)
# !pip install -q openai ipywidgets

# 2. Connect to Groq API
from openai import OpenAI
from google.colab import userdata
import json
import functools
import time
import csv
import os
from pathlib import Path

api_key = userdata.get("GROQ_API_KEY")
if not api_key:
    raise ValueError("Add GROQ_API_KEY to Google Colab Secrets before running.")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL_NAME = "openai/gpt-oss-120b"
print("AI Inventory Management Assistant connected!")


# 3. Sample inventory information
# Replace these demo records with your own product data.
INVENTORY = {
    "rice": {
        "category": "Grocery",
        "quantity": 18,
        "unit": "kg",
        "unit_price": 55,
        "reorder_level": 20,
        "supplier": "FreshFarm Traders"
    },
    "wheat flour": {
        "category": "Grocery",
        "quantity": 42,
        "unit": "kg",
        "unit_price": 38,
        "reorder_level": 15,
        "supplier": "GreenBasket Wholesale"
    },
    "cooking oil": {
        "category": "Grocery",
        "quantity": 7,
        "unit": "litres",
        "unit_price": 125,
        "reorder_level": 10,
        "supplier": "DailyNeeds Suppliers"
    },
    "sugar": {
        "category": "Grocery",
        "quantity": 25,
        "unit": "kg",
        "unit_price": 44,
        "reorder_level": 10,
        "supplier": "GreenBasket Wholesale"
    },
    "paper cups": {
        "category": "Packaging",
        "quantity": 120,
        "unit": "pieces",
        "unit_price": 1.5,
        "reorder_level": 50,
        "supplier": "PackRight Supplies"
    }
}

print("Loaded", len(INVENTORY), "sample inventory items.")


# 4. Inventory helper functions
def get_inventory_summary() -> dict:
    total_items = len(INVENTORY)
    total_units = sum(item["quantity"] for item in INVENTORY.values())
    total_value = sum(
        item["quantity"] * item["unit_price"]
        for item in INVENTORY.values()
    )
    low_stock = [
        name for name, item in INVENTORY.items()
        if item["quantity"] <= item["reorder_level"]
    ]
    return {
        "product_count": total_items,
        "total_units": total_units,
        "inventory_value": round(total_value, 2),
        "low_stock_products": low_stock
    }


def find_product(product_name: str) -> dict:
    key = product_name.strip().lower()
    if key in INVENTORY:
        return {"product": key, **INVENTORY[key]}
    matches = [name for name in INVENTORY if key in name or name in key]
    if len(matches) == 1:
        name = matches[0]
        return {"product": name, **INVENTORY[name]}
    if matches:
        return {"message": "More than one product matched.", "matches": matches}
    return {"error": f"Product '{product_name}' was not found in the inventory."}


def get_low_stock_items() -> list:
    return [
        {"product": name, **item}
        for name, item in INVENTORY.items()
        if item["quantity"] <= item["reorder_level"]
    ]


def suggest_restock(product_name: str) -> dict:
    result = find_product(product_name)
    if "error" in result or "matches" in result:
        return result
    required = max(0, result["reorder_level"] * 2 - result["quantity"])
    return {
        "product": result["product"],
        "current_quantity": result["quantity"],
        "reorder_level": result["reorder_level"],
        "suggested_order_quantity": required,
        "estimated_cost": round(required * result["unit_price"], 2),
        "supplier": result["supplier"]
    }


def record_stock_movement(product_name: str, quantity: float, movement: str) -> dict:
    """Update demo inventory after validating the requested stock movement."""
    result = find_product(product_name)
    if "error" in result or "matches" in result:
        return result
    if quantity <= 0:
        return {"error": "Quantity must be greater than zero."}

    key = result["product"]
    if movement == "stock_out":
        if quantity > INVENTORY[key]["quantity"]:
            return {"error": "Insufficient stock. Stock was not changed."}
        INVENTORY[key]["quantity"] -= quantity
    elif movement == "stock_in":
        INVENTORY[key]["quantity"] += quantity
    else:
        return {"error": "Unknown stock movement."}

    return {
        "product": key,
        "movement": movement,
        "quantity_moved": quantity,
        "new_quantity": INVENTORY[key]["quantity"],
        "unit": INVENTORY[key]["unit"]
    }


print("Inventory tools are ready.")


# 5. Create the system prompt
SYSTEM_PROMPT = f"""
ROLE:
You are InventoryMate AI, a friendly AI Inventory Management Assistant.

AVAILABLE INVENTORY:
{json.dumps(INVENTORY, indent=2)}

RULES:
1. Answer inventory questions using only the inventory data and tool results provided.
2. Never invent product quantities, prices, suppliers, or reorder levels.
3. If a product is not listed, say that it is not present in the current sample inventory.
4. Identify low stock when quantity is less than or equal to the reorder level.
5. Restock costs are estimates based on the listed unit price, not supplier quotations.
6. Do not claim that an order was placed or a supplier was contacted.
7. Keep answers short, clear, and business-friendly.
8. Use Telugu if the user requests it.
9. Ask for missing product names or quantities instead of guessing.
"""


# 6. Classify the user's intent
def classify_intent(message: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "Classify the inventory request into exactly one category: "
                "stock_query, low_stock, stock_in, stock_out, restock, "
                "inventory_value, inventory_issue, general. Return only the category."
            )
        },
        {"role": "user", "content": "How many kilograms of rice are available?"},
        {"role": "assistant", "content": "stock_query"},
        {"role": "user", "content": "Which products are running low?"},
        {"role": "assistant", "content": "low_stock"},
        {"role": "user", "content": "We received 10 kg of rice."},
        {"role": "assistant", "content": "stock_in"},
        {"role": "user", "content": "We used 3 litres of cooking oil."},
        {"role": "assistant", "content": "stock_out"},
        {"role": "user", "content": "How much rice should I reorder?"},
        {"role": "assistant", "content": "restock"},
        {"role": "user", "content": "What is the total inventory value?"},
        {"role": "assistant", "content": "inventory_value"},
        {"role": "user", "content": "The stock quantity is incorrect."},
        {"role": "assistant", "content": "inventory_issue"},
        {"role": "user", "content": message}
    ]
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        messages=messages
    )
    category = (response.choices[0].message.content or "general").strip().lower()
    allowed = {
        "stock_query", "low_stock", "stock_in", "stock_out", "restock",
        "inventory_value", "inventory_issue", "general"
    }
    return category if category in allowed else "general"


# 7. Extract inventory issue details as JSON
def extract_inventory_issue(message: str) -> dict:
    prompt = """
Extract inventory-related issue details.
Return only valid JSON with these keys:
{
  "product_name": "string or null",
  "issue": "string",
  "reported_quantity": "number or null",
  "location": "string or null",
  "priority": "low, medium or high"
}
Do not invent missing information. Use null when unknown.
"""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": message}
        ]
    )
    try:
        result = json.loads(response.choices[0].message.content or "")
        return result
    except (json.JSONDecodeError, TypeError):
        return {"error": "The model did not return valid JSON."}


# 8. Create a logging decorator
def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        print("Running:", func.__name__)
        result = func(*args, **kwargs)
        print("Execution time:", round(time.time() - start, 4), "seconds")
        return result
    return wrapper


@log_call
def check_reorder_status(product_name: str) -> dict:
    result = find_product(product_name)
    if "error" in result or "matches" in result:
        return result
    return {
        "product": result["product"],
        "quantity": result["quantity"],
        "reorder_level": result["reorder_level"],
        "needs_restock": result["quantity"] <= result["reorder_level"]
    }


# 9. Build the agent with conversation memory
class InventoryAgent:
    def __init__(self, system_prompt, max_turns=5):
        self.system_prompt = system_prompt
        self.max_turns = max_turns
        self.reset()

    def reset(self):
        self.history = [{"role": "system", "content": self.system_prompt}]

    def chat(self, message: str) -> str:
        if not message.strip():
            return "Please enter a message."

        intent = classify_intent(message)
        tool_result = None

        # Read-only requests can be answered using the sample inventory.
        if intent == "stock_query":
            # Let the model answer from the supplied inventory context.
            tool_result = {"inventory": INVENTORY}
        elif intent == "low_stock":
            tool_result = get_low_stock_items()
        elif intent == "inventory_value":
            tool_result = get_inventory_summary()
        elif intent == "restock":
            # The model can identify the product from the message; do not guess
            # a product if no clear match is present.
            matching = [name for name in INVENTORY if name in message.lower()]
            if len(matching) == 1:
                tool_result = suggest_restock(matching[0])
            else:
                tool_result = {
                    "message": "Please mention one product name.",
                    "available_products": list(INVENTORY.keys())
                }
        elif intent in ("stock_in", "stock_out"):
            # Stock changes are not executed from free-form text.
            tool_result = {
                "message": (
                    "For safety, use record_stock_movement(product, quantity, "
                    "movement) with a clear product and quantity. No stock was changed."
                )
            }
        elif intent == "inventory_issue":
            tool_result = extract_inventory_issue(message)

        context_message = (
            f"Detected intent: {intent}\n"
            f"Relevant inventory result: {json.dumps(tool_result, default=str)}\n"
            "Use this result when answering. Do not claim any stock movement "
            "was made unless the result confirms it."
        )

        self.history.append({"role": "user", "content": message})
        messages = (
            [self.history[0]]
            + self.history[1:][-(self.max_turns * 2):]
            + [{"role": "system", "content": context_message}]
        )

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.3
            )
            reply = response.choices[0].message.content or ""
        except Exception as e:
            print("API error:", e)
            reply = "Sorry, InventoryMate AI is temporarily unavailable."

        self.history.append({"role": "assistant", "content": reply})
        return reply


agent = InventoryAgent(SYSTEM_PROMPT)
print("InventoryMate AI agent is ready!")


# 10. Test the agent and its memory
# print(agent.chat("How much rice is available?"))
# print(agent.chat("Which products need restocking?"))
# print(agent.chat("What is the estimated value of the inventory?"))


# 11. Create an interactive chat interface in Google Colab
import ipywidgets as widgets
from IPython.display import display, clear_output

chat_output = widgets.Output()
message_input = widgets.Text(
    placeholder="Ask about stock, low inventory or restocking...",
    layout=widgets.Layout(width="75%")
)
send_button = widgets.Button(description="Send", button_style="primary")
reset_button = widgets.Button(description="Reset Chat", button_style="warning")


def send_message(button):
    message = message_input.value.strip()
    if not message:
        return
    message_input.value = ""
    with chat_output:
        print("You:", message)
        print("InventoryMate AI:", agent.chat(message))
        print("-" * 55)


def reset_chat(button):
    agent.reset()
    with chat_output:
        clear_output()
        print("Chat history reset.")


send_button.on_click(send_message)
reset_button.on_click(reset_chat)
message_input.on_submit(send_message)

display(widgets.HTML("<h2>📦 AI Inventory Management Assistant</h2>"))
display(chat_output)
display(widgets.HBox([message_input, send_button, reset_button]))


# 12. Try these sample questions
# 1. How much rice is available?
# 2. Which products are below their reorder level?
# 3. What is the current inventory value?
# 4. How much cooking oil should I reorder?
# 5. The rice stock quantity is incorrect. Can you record this issue?
# 6. We received 10 kg of rice. (The assistant will explain how to record it safely.)


# 13. Concepts demonstrated
# - Groq API: connects to the language model.
# - System prompt: defines the assistant's role and boundaries.
# - Intent classification: identifies the inventory request type.
# - JSON extraction: converts inventory issues into structured data.
# - Decorator: logs function execution time.
# - Agent class: maintains conversation history.
# - Inventory helper functions: query stock, calculate value and suggest restocking.
# - ipywidgets: provides an interactive chat interface.

# Note:
# This is a learning prototype using fictional sample inventory data.
# Stock-in/stock-out requests from chat are not executed automatically.
# The record_stock_movement() function can be called explicitly after checking
# the product and quantity. It does not place supplier orders or make payments.
