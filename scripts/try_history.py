from backend.llm.client import chat

SYSTEM = {"role": "system", "content": "You are a friendly assistant. Answer in one short sentence."}
QUESTION = {"role": "user", "content": "What is my name?"}

# 1) First turn: the user says their name
history = [SYSTEM, {"role": "user", "content": "Hi, my name is Asha."}]
reply = chat(history).message.content
print("Turn 1:         ", reply)

# 2) Only the new question: the model has never seen the name
print("Without history:", chat([SYSTEM, QUESTION]).message.content)

# 3) The whole conversation: save the model's reply too, then add the question
history.append({"role": "assistant", "content": reply})  # like history.push() in JS
history.append(QUESTION)
print("With history:   ", chat(history).message.content)

print("Roles sent:     ", [m["role"] for m in history])
