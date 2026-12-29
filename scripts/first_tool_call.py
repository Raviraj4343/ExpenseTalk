import json

from backend.services.validation import CATEGORIES

# This describes add_expense to the model. It's only data: nothing here can run the function.
ADD_EXPENSE_TOOL = {
    "type": "function",
    "function": {
        "name": "add_expense",
        # the model reads the descriptions to decide WHEN to use the tool and HOW to fill it in
        "description": "Save one new expense. Use it when the user says they spent money.",
        "parameters": {  # JSON Schema: the shape of the arguments
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount in rupees, more than 0."},
                "category": {
                    "type": "string",
                    "enum": list(CATEGORIES),  # only these values; same list the validator uses
                    "description": "The best match for what was bought.",
                },
                "date": {"type": "string", "description": "Day of the expense, as YYYY-MM-DD."},
                "note": {"type": "string", "description": "What was bought, e.g. 'pizza'."},
            },
            "required": ["amount", "category", "date"],  # note is optional, as in add_expense()
        },
    },
}

if __name__ == "__main__":  # only runs with: python -m scripts.first_tool_call
    print(json.dumps(ADD_EXPENSE_TOOL, indent=2))  # like JSON.stringify(tool, null, 2) in JS
