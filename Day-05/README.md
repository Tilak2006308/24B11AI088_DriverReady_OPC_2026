# Day 05 — Store inventory with SQLite

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Move product records from process memory into a relational database.

## Learn

- Tables, primary keys, and parameterized SQL
- Transactions and rollback
- Updating stock without string-built SQL

## Exercise

Run `python task.py`. Inspect the schema and query the sample products. Try an invalid stock movement and verify that the database transaction rolls back.

The exercise uses a temporary SQLite database and removes it when it exits.

**Deliverable:** a small, repeatable persistence layer.
