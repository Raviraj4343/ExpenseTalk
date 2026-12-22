from backend.services.expenses import add_expense, list_expenses

new_id = add_expense(250, "food", "2026-12-18", note="lunch")
print("Saved expense with id:", new_id)

for expense in list_expenses(limit=5):  # each expense is a dict
    print(expense)
