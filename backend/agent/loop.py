import json

from backend.agent.tools import TOOL_SCHEMAS, run_tool
from backend.llm.client import chat
from backend.llm.prompts import build_system_prompt

MAX_ROUNDS = 5  # safety limit: the model can't keep us calling the API forever


def run_agent(message):
    """Answer one user message, running tools until the model replies with text."""
    messages = [
        {"role": "system", "content": build_system_prompt()},
        {"role": "user", "content": message},
    ]
    for _ in range(MAX_ROUNDS):  # _ = we don't need the counter
        choice = chat(messages, tools=TOOL_SCHEMAS)  # THINK: the model picks text or tools
        if choice.finish_reason != "tool_calls":
            return choice.message.content  # STOP: a text reply ends the loop

        messages.append(choice.message)  # keep the model's request in the history
        for call in choice.message.tool_calls:
            args = json.loads(call.function.arguments)
            result = run_tool(call.function.name, args)  # ACT: our code runs the function
            messages.append({  # OBSERVE: the model reads this result in the next round
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),  # works for every tool: int, str, bool or list
            })

    return "Sorry, I couldn't finish that. Please try a simpler request."  # limit reached


if __name__ == "__main__":  # only runs with: python -m backend.agent.loop
    # needs 2 tools in a row: the category comes from the first result (only reads the database)
    print(run_agent("Look up my newest expense, then tell me my total for its category."))
