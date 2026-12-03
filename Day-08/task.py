"""Day 08: parse and validate structured inventory issue data."""
import json

PRIORITIES = {"low", "medium", "high"}


def validate_issue(raw_json):
    try:
        issue = json.loads(raw_json)
    except json.JSONDecodeError:
        return {"error": "Issue data is not valid JSON."}
    if not isinstance(issue, dict):
        return {"error": "Issue data must be a JSON object."}
    required = {"product_name", "issue", "reported_quantity", "location", "priority"}
    if required - issue.keys():
        return {"error": "Missing fields: " + ", ".join(sorted(required - issue.keys()))}
    if not isinstance(issue["issue"], str) or not issue["issue"].strip():
        return {"error": "Issue description is required."}
    if not isinstance(issue["priority"], str) or issue["priority"] not in PRIORITIES:
        return {"error": "Priority must be low, medium, or high."}
    quantity = issue["reported_quantity"]
    if quantity is not None and (not isinstance(quantity, (int, float)) or quantity < 0):
        return {"error": "Reported quantity must be a non-negative number or null."}
    return issue


if __name__ == "__main__":
    sample = '{"product_name":"rice","issue":"bag count mismatch","reported_quantity":16,"location":"store room","priority":"medium"}'
    print(validate_issue(sample))
    print(validate_issue('{"issue":"broken data"}'))
