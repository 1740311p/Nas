import os
import json
import pdfplumber
import requests

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")


def extract_text_from_pdf(filepath):
    text = ""
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


def parse_resume_with_llm(raw_text):
    if not DEEPSEEK_API_KEY:
        raise ValueError("DEEPSEEK_API_KEY is not set.")

    system_prompt = """You are an expert resume parser. Extract structured data from the raw resume text.
Be thorough and extract every piece of information available.

Return your response as valid JSON with this exact structure:
{
  "personal_info": {
    "name": "...",
    "email": "...",
    "phone": "...",
    "location": "...",
    "linkedin": "...",
    "website": "..."
  },
  "summary": "Professional summary if present",
  "education": [
    {
      "degree": "...",
      "field": "...",
      "institution": "...",
      "year": "...",
      "gpa": "..."
    }
  ],
  "work_experience": [
    {
      "company": "...",
      "position": "...",
      "duration": "...",
      "responsibilities": ["..."]
    }
  ],
  "technical_skills": ["..."],
  "soft_skills": ["..."],
  "certifications": ["..."],
  "languages": [
    {
      "language": "...",
      "proficiency": "..."
    }
  ],
  "projects": [
    {
      "name": "...",
      "description": "...",
      "technologies": ["..."]
    }
  ],
  "publications": ["..."],
  "awards": ["..."]
}

If a field has no data, use an empty string or empty array as appropriate."""

    user_prompt = f"""Parse the following resume text and extract all structured information:

{raw_text}"""

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 3000,
    }
    resp = requests.post(
        f"{DEEPSEEK_BASE_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"].strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        raw = "\n".join(lines)
    return json.loads(raw)
