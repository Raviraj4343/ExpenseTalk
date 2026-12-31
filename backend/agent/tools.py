from backend.services.expenses import add_expense, delete_expense, get_total, list_expenses
from backend.services.validation import CATEGORIES

# Pieces used by more than one tool. The model reads every description.
CATEGORY = {"type": "string", "enum": list(CATEGORIES)}  # enum: only these values are allowed
DATE = {"type": "string", "description": "A day as YYYY-MM-DD."}


def make_schema(name, description, properties, required=()):
    """Wrap one tool in the format the API expects."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object", "properties": properties, "required": list(required),
            },
        },
    }


# Names and arguments match the functions in services/expenses.py exactly.
TOOL_SCHEMAS = [
    make_schema("add_expense", "Save one new expense, when the user says they spent money.", {
        "amount": {"type": "number", "description": "Amount in rupees, more than 0."},
        "category": CATEGORY,
        "date": DATE,
        "note": {"type": "string", "description": "What was bought, e.g. 'pizza'."},
    }, required=["amount", "category", "date"]),
    make_schema("list_expenses", "Show the newest expenses, with their ids.", {
        "limit": {"type": "integer", "description": "How many to return. Default 10."},
    }),
    make_schema("get_total", "Get the total spent. Leave out a filter to include everything.", {
        "category": CATEGORY, "date_from": DATE, "date_to": DATE,  # both days are included
    }),
    make_schema("delete_expense", "Delete one expense by its id.", {
        "expense_id": {"type": "integer", "description": "The id, as given by list_expenses."},
    }, required=["expense_id"]),
]

# Tool name -> the real function. No () here: we store the functions, we don't call them.
TOOLS = {
    "add_expense": add_expense,
    "list_expenses": list_expenses,
    "get_total": get_total,
    "delete_expense": delete_expense,
}


def run_tool(name, args):
    """Run the tool with this name. args is a dict, e.g. {"limit": 5}."""
    function = TOOLS[name]  # only names in TOOLS can run; any other name raises KeyError
    return function(**args)


if __name__ == "__main__":  # only runs with: python -m backend.agent.tools
    for schema in TOOL_SCHEMAS:
        function = schema["function"]
        print(function["name"], "->", list(function["parameters"]["properties"]))
    print("Total:", run_tool("get_total", {}))  # {} = no filters; only reads the database
