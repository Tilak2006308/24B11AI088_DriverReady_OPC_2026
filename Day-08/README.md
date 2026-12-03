# Day 08 — Validate structured issue reports

**Suggested project continuation** · Original exercises for the InventoryMate sample project.

## Goal

Turn an issue report into validated JSON before using it in a workflow.

## Learn

- JSON parsing and schema checks
- Required fields and nullable fields
- Enum validation for priority
- Handling malformed model output

## Exercise

Run `python task.py` with both the valid and invalid examples. Add a check for a quantity that is negative or not numeric.

**Deliverable:** an issue parser that rejects malformed data instead of trusting it.
