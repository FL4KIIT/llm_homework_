import ollama

client = ollama.Client(
    host="http://127.0.0.1:11434",
    trust_env=False
)

response = client.chat(
    model="qwen2.5:3b",
    messages=[
        {"role": "user", "content": "Привет! Ответь кратко."}
    ],
    stream=False
)

print(response.message.content)