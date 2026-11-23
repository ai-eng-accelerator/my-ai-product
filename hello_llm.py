from anthropic import Anthropic
from dotenv import load_dotenv

# copy the key from .env into this program's environment
load_dotenv()

# cheapest current Claude model (platform.claude.com models page, checked Nov 20, 2026)
MODEL = "claude-haiku-5-5"

# Anthropic() finds ANTHROPIC_API_KEY in the environment by itself
client = Anthropic()

question = "In one sentence, what does the Preamble of the US Constitution say?"

response = client.messages.create(
    model=MODEL,
    max_tokens=200,
    messages=[{"role": "user", "content": question}],
)

print("Answer:", response.content[0].text)
print("Stop reason:", response.stop_reason)
print("Usage:", response.usage)
