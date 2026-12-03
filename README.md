# Job Advert Analyser

A command-line Python tool that uses an LLM API (Anthropic Claude) to turn an unstructured job advert into structured data, validates the response, and saves it to a CSV so multiple adverts can be compared side by side.

## What it does

1. Reads a job advert from a `.txt` file
2. Sends it to Claude with a system prompt asking for JSON with these fields:
   `job_title`, `company`, `location`, `salary` (or null), `key_skills`, `essential_requirements`, `nice_to_haves`, `red_flags`
3. Validates the reply: it must be valid JSON, contain every required field, and use the correct types
4. If validation fails, sends the model its previous reply plus the specific error and asks again (up to 3 attempts), then exits with a clear error message
5. Appends the result as a row to `job_adverts.csv`
6. Logs the attempt number, token usage and response time for each call

## Project structure

```
main.py           # reads the advert, calls the API, validates, retries, saves to CSV
prompts.py        # system prompt and retry prompt, kept separate from the logic
requirements.txt  # dependencies
.gitignore        # excludes .env, the virtual environment, adverts and output
```

## Setup

Requires Python 3.10+ and an Anthropic API key.

```bash
git clone https://github.com/qaysmj/job-advert-analyser.git
cd job-advert-analyser
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
ANTHROPIC_API_KEY=your-key-here
```

The key is loaded from the environment at runtime and is never hard-coded. `.env` is listed in `.gitignore`.

## Usage

```bash
python main.py path/to/advert.txt
```

## Example output

```
Attempt 1/3...
  tokens in/out: 1456/894, time: 3.84s
  success
{
  "job_title": "Data Engineering Graduate",
  "company": "Compare the Market",
  "location": "London / Peterborough",
  "salary": null,
  ...
  "red_flags": [
    "No salary stated",
    ...
  ]
}
Saved to job_adverts.csv
```

## Design decisions

- **Instructions and data kept separate:** the extraction rules live in the system prompt, and the advert is sent as the user message.
- **Validate, don't trust:** model output is checked before it's used, because LLMs don't always follow formatting instructions.
- **Targeted retries:** the retry prompt includes the exact validation error, which is more effective than simply asking again.
- **Robust response handling:** text is extracted by content-block type rather than assuming the first block is text. The first version broke when the model returned a thinking block first.
- **Small, fast model:** Claude Haiku is used because extraction doesn't need a larger, more expensive model.

## Limitations

- **Output can be inaccurate.** The model can misread or invent details, and its judgement-based fields (especially `red_flags`) are subjective. For example, it flagged a September 2027 start date as a red flag, even though graduate schemes normally recruit a year ahead. Results should be checked against the original advert.
- **Validation checks structure, not truth.** A response can pass every check and still contain wrong information.
- **Cost per call:** each advert uses roughly 2,000–3,000 tokens, and retries multiply this. Cost is small per advert but grows with volume. See Anthropic's current pricing.
- **Context and output limits:** very long adverts use more tokens, and output is capped at `max_tokens=1024`. A very detailed advert could produce a truncated reply, which fails validation and triggers a retry.
- **No schema enforcement at the API level:** validation is implemented manually. Anthropic's structured output / tool use features could enforce the schema directly.

## Possible improvements

- Use the API's structured output feature to guarantee the schema
- A fit score comparing each advert's skills against a personal skills list
- Batch mode to analyse a whole folder of adverts
- Unit tests for `validate()` using sample good and bad responses