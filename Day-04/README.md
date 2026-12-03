# Day 04 — Safe inventory operations

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Keep inventory changes behind explicit, validated functions.

## Learn

- Input validation
- Stock-in and stock-out rules
- Preventing negative stock
- Returning clear action results

## Exercise

Run `python task.py`. Try a valid stock-in, a valid stock-out, a zero quantity, and a stock-out larger than the available quantity. Confirm rejected actions do not change stock.

**Deliverable:** a safe stock-movement helper. A chat model should request an explicit action rather than silently changing quantities.
