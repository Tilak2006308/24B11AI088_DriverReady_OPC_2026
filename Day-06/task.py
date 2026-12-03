"""Day 06: deterministic request classification before assistant routing."""
import re


PATTERNS = {
    "low_stock": r"low stock|running low|shortage|below reorder",
    "stock_in": r"received|stock in|restock arrived",
    "stock_out": r"sold|used|stock out|shipped",
    "restock": r"reorder|restock|order more|buy",
    "inventory_value": r"inventory value|worth|valuation",
    "inventory_issue": r"incorrect|damaged|missing|report an issue",
    "stock_query": r"how many|quantity|available|in stock",
}


def classify(message):
    text = message.lower()
    for intent, pattern in PATTERNS.items():
        if re.search(pattern, text):
            return intent
    return "general"


if __name__ == "__main__":
    examples = ["How much rice is available?", "Which products are running low?",
                "We received 10 kg of rice.", "What is the inventory value?", "Tell me a joke."]
    for example in examples:
        print(f"{classify(example):18} {example}")
