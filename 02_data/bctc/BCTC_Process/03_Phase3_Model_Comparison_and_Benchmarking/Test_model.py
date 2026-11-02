
import ollama

client = ollama.Client(host="http://100.80.184.21:11434")

response = client.chat(
    model="qwen3:14b",
    messages=[
        {"role": "user", "content": "Viết 1 đoạn thơ ngắn về mùa thu."}
    ]
)

print(response["message"]["content"])

