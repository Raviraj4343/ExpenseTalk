import json

from backend.agent.tools import TOOL_SCHEMAS, run_tool
from backend.llm.client import chat
from backend.llm.prompts import build_system_prompt


def run_agent(message):
    """Answer one user message, with at most one round of tool calls. Return the reply text."""
    messages = [
        {"role": "system", "content": build_system_prompt()},
        {"role": "user", "content": message},
    ]
    choice = chat(messages, tools=TOOL_SCHEMAS)  # THINK: the model picks text or tools
    if choice.finish_reason != "tool_calls":
        return choice.message.content  # plain text: nothing to run

    messages.append(choice.message)  # keep the model's request in the history
    for call in choice.message.tool_calls:
        args = json.loads(call.function.arguments)
        result = run_tool(call.function.name, args)  # ACT: our code runs the function
        messages.append({  # OBSERVE: the model will read this result
            "role": "tool",
            "tool_call_id": call.id,
            "content": json.dumps(result),  # works for every tool: int, str, bool or list
        })

    final = chat(messages, tools=TOOL_SCHEMAS)  # the model answers, now knowing the result
    return final.message.content  # None if it asks for a 2nd tool; Step 35 (the loop) fixes that


if __name__ == "__main__":  # only runs with: python -m backend.agent.loop
    print(run_agent("spent 80 on coffee"))  # saves a real row each time
