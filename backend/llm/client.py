from groq import Groq

from backend.core.config import GROQ_API_KEY, GROQ_MODEL


def chat(messages):
    """Send the conversation to the model and return its first choice (message + finish_reason)."""
    if not GROQ_API_KEY:  # checked here, because only the LLM needs the key
        raise RuntimeError("GROQ_API_KEY is missing. Add it to .env.")
    client = Groq(api_key=GROQ_API_KEY)  # sends nothing yet
    response = client.chat.completions.create(model=GROQ_MODEL, messages=messages)  # the HTTP POST
    return response.choices[0]  # "choices" is a list, but we only ask for one answer


if __name__ == "__main__":  # only runs with: python -m backend.llm.client
    choice = chat([{"role": "user", "content": "Hello"}])  # a list of dicts, like JSON in JS
    print("Reply:", choice.message.content)
    print("Finish reason:", choice.finish_reason)  # "stop" = the model finished its answer
