from datetime import date

from backend.llm.client import chat


def build_system_prompt():
    """Return the system prompt with today's date. Call it for every request, so it's never old."""
    today = date.today()
    return (  # strings side by side are joined into one
        "You are SpendTalk, a friendly assistant that helps the user track expenses. "
        f"Today is {today:%A}, {today.isoformat()}. "  # e.g. "Monday, 2026-12-28"
        "Write dates as YYYY-MM-DD. Keep answers short."
    )


if __name__ == "__main__":  # only runs with: python -m backend.llm.prompts
    question = {"role": "user", "content": "What was the date yesterday?"}
    system = {"role": "system", "content": build_system_prompt()}
    print("Prompt:", system["content"])
    print("Reply: ", chat([system, question]).message.content)
