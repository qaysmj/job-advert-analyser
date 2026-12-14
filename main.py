import csv
import json
import os
import sys
import time
from datetime import datetime

import anthropic
from dotenv import load_dotenv

from prompts import SYSTEM_PROMPT, RETRY_PROMPT

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
MAX_ATTEMPTS = 3  # 1 try + 2 retries
CSV_FILE = "job_adverts.csv"

REQUIRED_FIELDS = {
    "job_title": str,
    "company": str,
    "location": str,
    "salary": (str, type(None)),
    "key_skills": list,
    "essential_requirements": list,
    "nice_to_haves": list,
    "red_flags": list,
}


def read_advert(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def call_llm(messages):
    start = time.perf_counter()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    )
    elapsed = time.perf_counter() - start
    usage = response.usage
    print(f"  tokens in/out: {usage.input_tokens}/{usage.output_tokens}, time: {elapsed:.2f}s")
    # The response is a list of typed blocks (e.g. thinking, text) - keep only the text
    return "".join(block.text for block in response.content if block.type == "text")


def validate(raw):
    """Return (data, None) if valid, otherwise (None, reason)."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        return None, f"not valid JSON ({e})"
    if not isinstance(data, dict):
        return None, "JSON is not an object"
    for field, expected_type in REQUIRED_FIELDS.items():
        if field not in data:
            return None, f"missing field '{field}'"
        if not isinstance(data[field], expected_type):
            return None, f"field '{field}' has the wrong type"
    return data, None


def analyse(advert_text):
    messages = [{"role": "user", "content": advert_text}]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"Attempt {attempt}/{MAX_ATTEMPTS}...")
        raw = call_llm(messages)
        data, error = validate(raw)
        if data is not None:
            print("  success")
            return data
        print(f"  failed: {error}")
        # Show the model its bad reply plus what was wrong, then ask again
        messages += [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": RETRY_PROMPT.format(error=error)},
        ]
    return None


def save_to_csv(data, source_file):
    row = {
        "analysed_at": datetime.now().isoformat(timespec="seconds"),
        "source_file": source_file,
    }
    for field in REQUIRED_FIELDS:
        value = data[field]
        row[field] = "; ".join(value) if isinstance(value, list) else value
    file_exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python main.py <path-to-advert.txt>")
        sys.exit(1)

    try:
        advert = read_advert(sys.argv[1])
        data = analyse(advert)
    except FileNotFoundError:
        print(f"Error: file not found: {sys.argv[1]}")
        sys.exit(1)
    except anthropic.APIError as e:
        print(f"Error: API request failed: {e}")
        sys.exit(1)

    if data is None:
        print(f"Error: no valid response after {MAX_ATTEMPTS} attempts. Check the advert and try again.")
        sys.exit(1)

    print(json.dumps(data, indent=2, ensure_ascii=False))
    save_to_csv(data, sys.argv[1])
    print(f"Saved to {CSV_FILE}")