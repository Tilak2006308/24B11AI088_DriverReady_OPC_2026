# Day 09 — Add bounded conversation memory

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Keep enough recent conversation context to resolve follow-up questions without sending unbounded history.

## Learn

- Role-based chat messages
- Turn limits and context size
- Resetting a conversation
- Keeping system rules separate from user messages

## Exercise

Run `python task.py`. Add several turns and confirm that the oldest turns are discarded while the system instruction remains first.

**Deliverable:** a small memory object with an explicit maximum history.
