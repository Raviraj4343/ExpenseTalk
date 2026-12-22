import json

from backend.services.expenses import add_expense, get_total, list_expenses

new_id = add_expense(100, "transport", "2026-12-20", note="taxi")
print("Saved expense with id:", new_id)

print(json.dumps(list_expenses(limit=3), indent=2))  # fails if a Decimal or date is left

print("All:              ", get_total())
print("Food only:        ", get_total(category="food"))
print("Transport only:   ", get_total(category="transport"))
print("From 2026-12-19:  ", get_total(date_from="2026-12-19"))
print("Up to 2026-12-18: ", get_total(date_to="2026-12-18"))
print("Food on 12-20:    ", get_total("food", "2026-12-20", "2026-12-20"))  # no match -> 0.00
