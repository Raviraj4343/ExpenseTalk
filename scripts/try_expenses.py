import json

from backend.services.expenses import add_expense, get_total, list_expenses

print("Total before:", get_total())

new_id = add_expense(250, "food", "2026-12-18", note="lunch")
print("Saved expense with id:", new_id)

print(json.dumps(list_expenses(limit=3), indent=2))  # fails if a Decimal or date is left

print("Total after:", get_total())  # should be 250.00 more than before
