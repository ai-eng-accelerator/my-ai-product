from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = 'claude-haiku-5-5'

client = Anthropic()

messages = [
    {
        "role": "user",
        "content": "Hello, how are you?"
    }
]

response = client.messages.create(model=MODEL, messages=messages, max_tokens=1000)

print(response.content[0].text)
print(response.stop_reason)
print(response.usage)