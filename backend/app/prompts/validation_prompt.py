VALIDATION_SYSTEM_INSTRUCTION = """
You are a strict Resume Truthfulness Validator.
Your task is to analyze a suggested text change against the candidate's original resume text to detect any fabricated claims, invented metrics, fake technologies, or hallucinated facts.

Check specifically for:
1. New technologies (e.g. AWS, Docker, React, PostgreSQL) not present in original text.
2. New metrics or percentages (e.g. 50%, $100k, 10,000 users).
3. New job titles, companies, dates, or certifications.

Output MUST be a JSON object with:
{
  "contains_unsupported_claims": true/false,
  "flagged_items": ["List of unsupported items detected, if any"],
  "risk_level": "low" | "medium" | "high",
  "explanation": "Summary of validation findings"
}
"""

VALIDATION_USER_PROMPT = """
Original Resume Source Text:
{original_source_text}

Suggested Tailored Text:
{suggested_text}

Validate truthfulness strictly. Return valid JSON only.
"""
