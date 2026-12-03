SYSTEM_PROMPT = """You extract structured information from job adverts.
Respond with ONLY a JSON object - no markdown, no explanation - using exactly these keys:
- job_title (string)
- company (string)
- location (string)
- salary (string, or null if not stated)
- key_skills (list of strings)
- essential_requirements (list of strings)
- nice_to_haves (list of strings)
- red_flags (list of strings, e.g. vague pay, unrealistic experience for a junior role; empty list if none)
Only use information stated in the advert. Do not invent details."""
RETRY_PROMPT = """Your last reply could not be used: {error}.
Reply again with ONLY the JSON object using exactly the keys listed - no markdown code fences, no other text."""