import os
import json
import pdfplumber

from services.llm_service import _call_deepseek, _extract_json


def extract_text_from_pdf(filepath):
    """Extract text from a PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise ValueError(f"Failed to read PDF file: {str(e)}")
    return text.strip()


def parse_resume_with_llm(raw_text):
    """Parse raw resume text into structured JSON using DeepSeek LLM."""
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

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    raw = _call_deepseek(messages, temperature=0.2, max_tokens=3000)
    return _extract_json(raw)
