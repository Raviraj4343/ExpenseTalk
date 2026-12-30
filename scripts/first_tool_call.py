import json

from backend.llm.client import chat
from backend.llm.prompts import build_system_prompt
from backend.services.expenses import add_expense, list_expenses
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

def handle_message(text):
    messages = [
        {"role": "system", "content": build_system_prompt()},  # has today's date, for "yesterday"
        {"role": "user", "content": text},
    ]
    choice = chat(messages, tools=[ADD_EXPENSE_TOOL])  # a list: the model can get many tools
    print("User:         ", text)
    print("Finish reason:", choice.finish_reason)  # "stop" = text reply, "tool_calls" = run a tool

    if choice.finish_reason != "tool_calls":  # normal text answer: nothing to run
        print("Reply:        ", choice.message.content)
        return

    print("Content:      ", choice.message.content)  # usually None: a request, not an answer
    messages.append(choice.message)  # the model must see its own request in the history
    for call in choice.message.tool_calls or []:
        print("Function:     ", call.function.name)
        args = json.loads(call.function.arguments)  # JSON string -> dict, like JSON.parse() in JS
        print("Arguments:    ", args, type(args))

        if call.function.name != "add_expense":  # only run a function we know
            raise ValueError(f"Unknown tool: {call.function.name}")
        new_id = add_expense(**args)  # ** spreads the dict into amount=..., category=..., date=...
        print("Saved with id:", new_id)  # add_expense validated the values before saving
        print("Newest 3:     ", list_expenses(limit=3))

        messages.append({
            "role": "tool",  # a 4th role: the result of a function
            "tool_call_id": call.id,  # says which request this result answers
            "content": json.dumps({"saved": True, "id": new_id}),  # content must be text
        })

    final = chat(messages, tools=[ADD_EXPENSE_TOOL])  # second call: now the model can see the result
    print("Final reply:  ", final.message.content)


if __name__ == "__main__":  # only runs with: python -m scripts.first_tool_call
    handle_message("hello")
    print("---")
    handle_message("spent 100 on tea")
