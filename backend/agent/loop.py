import json
import logging

from backend.agent.tools import TOOL_SCHEMAS, run_tool
from backend.core.logger import setup_logging
from backend.llm.client import chat
from backend.llm.prompts import build_system_prompt

logger = logging.getLogger(__name__)  # named after this file: backend.agent.loop

MAX_ROUNDS = 5  # safety limit: the model can't keep us calling the API forever


def run_agent(message, history):
    """Answer one user message. Return (reply, new history); the caller keeps the history."""
    system = {"role": "system", "content": build_system_prompt()}  # fresh each time, not in history
    messages = [*history, {"role": "user", "content": message}]  # a new list: history isn't changed
    for round_no in range(1, MAX_ROUNDS + 1):  # 1 to 5, for the log
        choice = chat([system, *messages], tools=TOOL_SCHEMAS)  # THINK: the model picks text or tools
        if choice.finish_reason != "tool_calls":
            reply = choice.message.content  # STOP: a text reply ends the loop
            logger.info("Round %d: text reply", round_no)
            break

        # keep the model's request; model_dump = SDK object -> plain dict, so history can be JSON
        messages.append(choice.message.model_dump(exclude_none=True))
        for call in choice.message.tool_calls:
            args = json.loads(call.function.arguments)
            # logged before running, so we can see which call crashed
            logger.info("Round %d: call %s %s", round_no, call.function.name, args)
            result = run_tool(call.function.name, args)  # ACT: our code runs the function
            logger.info("Round %d: result %s", round_no, result)
            messages.append({  # OBSERVE: the model reads this result in the next round
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),  # works for every tool: int, str, bool or list
            })
    else:  # a for loop's else runs only if there was no break: limit reached
        logger.warning("Stopped after %d rounds without a text reply", MAX_ROUNDS)
        reply = "Sorry, I couldn't finish that. Please try a simpler request."

    messages.append({"role": "assistant", "content": reply})  # the next question may refer to it
    return reply, messages  # two values, like returning [reply, messages] in JS


if __name__ == "__main__":  # only runs with: python -m backend.agent.loop
    setup_logging()  # the program that starts sets up logging, not run_agent()
    history = []  # we are the caller, so we hold the conversation (only reads the database)
    for question in ["How much did I spend on food in total?", "and on transport?"]:
        reply, history = run_agent(question, history)  # pass it in, get the longer one back
        print("You:  ", question)
        print("Agent:", reply)
