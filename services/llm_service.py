import os
import re
import json
import requests


DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")


def _load_company_context():
    path = os.path.join(os.path.dirname(__file__), "..", "data", "company_context.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _call_deepseek(messages, temperature=0.7, max_tokens=4000):
    if not DEEPSEEK_API_KEY:
        raise ValueError("DEEPSEEK_API_KEY is not set. Please configure it in your .env file.")
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    try:
        resp = requests.post(
            f"{DEEPSEEK_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=120,
        )
        resp.raise_for_status()
    except requests.exceptions.Timeout:
        raise ValueError("DeepSeek API request timed out. Please try again.")
    except requests.exceptions.ConnectionError:
        raise ValueError("Could not connect to DeepSeek API. Check your internet connection.")
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response else "unknown"
        if status == 401:
            raise ValueError("Invalid DeepSeek API key. Check your .env configuration.")
        elif status == 429:
            raise ValueError("DeepSeek API rate limit exceeded. Please wait and try again.")
        elif status == 402:
            raise ValueError("DeepSeek API quota exceeded. Check your account balance.")
        raise ValueError(f"DeepSeek API error (HTTP {status}). Please try again.")

    data = resp.json()
    return data["choices"][0]["message"]["content"]


def _extract_json(raw_text):
    """Extract JSON from LLM response, handling markdown code blocks."""
    text = raw_text.strip()
    # Handle ```json ... ``` blocks
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]  # remove opening ```json
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try to find JSON object in the text
    match = re.search(r'\{[\s\S]*\}', text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    raise json.JSONDecodeError("Could not extract valid JSON from LLM response", text, 0)


def enhance_job_description(title, description, qualifications):
    company = _load_company_context()
    system_prompt = f"""You are an expert HR consultant specializing in industrial and electrical engineering recruitment.
You have deep knowledge of {company['company_name']} ({company['company_name_persian']}), which is:
{company['overview']}

Their technical domains include: {', '.join(company['technical_domains'])}
Industries served: {', '.join(company['industries_served'])}
Company values: {', '.join(company['values'])}

Your task is to enhance a job description by:
1. Researching what similar positions typically require in the industry
2. Expanding the requirements with comprehensive skill sets
3. Identifying both technical and soft skills needed
4. Adding industry-specific competencies relevant to the company's work
5. Structuring the output professionally

Return your response as valid JSON with this exact structure:
{{
  "enhanced_title": "...",
  "summary": "Brief 2-3 sentence overview of the role",
  "core_responsibilities": ["..."],
  "technical_skills_required": ["..."],
  "technical_skills_preferred": ["..."],
  "soft_skills": ["..."],
  "experience_requirements": "...",
  "education_requirements": "...",
  "industry_competencies": ["..."],
  "certifications_preferred": ["..."],
  "working_conditions": "..."
}}"""

    user_prompt = f"""Please enhance this job posting for {company['company_name']}:

Job Title: {title}
Basic Description: {description}
Initial Qualifications: {qualifications}

Provide a comprehensive, enhanced job description with detailed requirements."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    raw = _call_deepseek(messages, temperature=0.5, max_tokens=3000)
    return _extract_json(raw)


def analyze_candidate(job_data, resume_data):
    company = _load_company_context()
    system_prompt = f"""You are a senior talent acquisition specialist for {company['company_name']}.

Company Context:
{json.dumps(company, indent=2, ensure_ascii=False)}

Your task is to perform a deep, semantic analysis of a candidate's resume against a job position.
Do NOT do simple keyword matching. Instead:
- Understand transferable skills and their applicability
- Evaluate conceptual alignment between candidate experience and job requirements
- Assess cultural fit with the company values
- Consider growth potential and learning ability
- Identify red flags or concerns
- Highlight unique strengths relevant to this specific role

Return your response as valid JSON with this exact structure:
{{
  "overall_score": <number 0-100>,
  "technical_score": <number 0-100>,
  "experience_score": <number 0-100>,
  "cultural_score": <number 0-100>,
  "recommendation": "PROCEED" | "MAYBE" | "REJECT",
  "summary": "2-3 sentence executive summary",
  "technical_analysis": "Detailed analysis of technical skill alignment",
  "experience_analysis": "Detailed analysis of experience relevance",
  "cultural_analysis": "Analysis of cultural and organizational fit",
  "growth_potential": "Assessment of candidate's growth trajectory",
  "strengths": ["List of key strengths for this role"],
  "concerns": ["List of red flags or concerns"],
  "skill_gaps": ["Skills the candidate is missing"],
  "transferable_skills": ["Skills that transfer well to this role"]
}}"""

    user_prompt = f"""Analyze this candidate for the following position:

JOB POSITION:
{json.dumps(job_data, indent=2, ensure_ascii=False)}

CANDIDATE RESUME:
{json.dumps(resume_data, indent=2, ensure_ascii=False)}

Provide a comprehensive matching analysis."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    raw = _call_deepseek(messages, temperature=0.3, max_tokens=4000)
    return _extract_json(raw)


def generate_interview_questions(job_data, resume_data, analysis_data):
    company = _load_company_context()
    system_prompt = f"""You are an expert interviewer for {company['company_name']}, a knowledge-based electrical engineering company.

Your task is to generate tailored interview questions based on:
- The candidate's specific background and experience
- The job requirements
- Identified skill gaps from the matching analysis
- The company's values and culture

Generate a mix of:
- Technical questions (testing domain knowledge)
- Behavioral questions (assessing soft skills and cultural fit)
- Situational questions (evaluating problem-solving ability)
- Gap-probing questions (exploring identified skill gaps)

Return your response as valid JSON with this exact structure:
{{
  "questions": [
    {{
      "question": "The interview question",
      "type": "technical" | "behavioral" | "situational" | "gap-probing",
      "purpose": "Why this question is being asked",
      "evaluation_rubric": "What constitutes a good vs poor answer",
      "follow_ups": ["Follow-up question 1", "Follow-up question 2"]
    }}
  ],
  "interview_tips": "General tips for interviewing this candidate"
}}"""

    user_prompt = f"""Generate 8-10 tailored interview questions for this candidate:

JOB: {json.dumps(job_data, indent=2, ensure_ascii=False)}

CANDIDATE: {json.dumps(resume_data, indent=2, ensure_ascii=False)}

ANALYSIS: {json.dumps(analysis_data, indent=2, ensure_ascii=False)}

Focus questions on:
- Skill gaps: {json.dumps(analysis_data.get('skill_gaps', []))}
- Strengths to validate: {json.dumps(analysis_data.get('strengths', []))}
- Concerns to address: {json.dumps(analysis_data.get('concerns', []))}"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    raw = _call_deepseek(messages, temperature=0.5, max_tokens=4000)
    return _extract_json(raw)
