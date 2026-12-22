from backend.services.expenses import add_expense, delete_expense, get_total

print("Total before:", get_total())

new_id = add_expense(99, "other", "2026-12-22", note="to be deleted")
print("Saved expense with id:", new_id)
print("Total with it:", get_total())

print("Delete it:", delete_expense(new_id))  # True: the row existed
print("Delete it again:", delete_expense(new_id))  # False: already gone, but no error

print("Total after:", get_total())  # back to the "before" number
