import json

from backend.services.expenses import add_expense, list_expenses

new_id = add_expense(250, "food", "2026-12-18", note="lunch")
print("Saved expense with id:", new_id)

print(json.dumps(list_expenses(limit=3), indent=2))  # fails if a Decimal or date is left
