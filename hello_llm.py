import time
from dotenv import load_dotenv
import anthropic

load_dotenv() # copies .env values into environment variables

client = anthropic.Anthropic()  # finds ANTHROPIC_API_KEY on its own

start = time.perf_counter()
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=100,
    messages=[{"role": "user", "content": "In one sentence, what does a DevOps engineer do?"}],
)
elapsed = time.perf_counter() - start

print(response.content[0].text)
print(f"Tokens in/out: {response.usage.input_tokens}/{response.usage.output_tokens}, time: {elapsed:.2f}s")