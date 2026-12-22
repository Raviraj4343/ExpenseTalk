from backend.services.expenses import add_expense

new_id = add_expense(250, "food", "2026-12-18", note="lunch")
print("Saved expense with id:", new_id)
