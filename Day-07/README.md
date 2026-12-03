# Day 07 — Connect intents to inventory tools

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Connect a classified request to a small, explicit set of inventory functions.

## Learn

- Tool registries and function boundaries
- Supplying only the data a tool needs
- Separating read-only queries from stock-changing actions
- Asking for missing product names or quantities

## Exercise

Run `python task.py`. Route a low-stock question and a reorder question. Then try a stock movement request without a quantity; it should ask for clarification and make no change.

**Deliverable:** a transparent tool-routing layer.
