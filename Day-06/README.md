# Day 06 — Classify inventory requests

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Route common inventory questions to predictable handlers before asking an LLM to phrase a response.

## Learn

- Intent labels
- Keyword and pattern matching
- Confidence and general-request fallbacks
- Why classification must not perform the requested action by itself

## Exercise

Run `python task.py`, then add examples for inventory value, low stock, stock movement, and unrelated messages.

**Deliverable:** a deterministic intent router with a safe fallback.
