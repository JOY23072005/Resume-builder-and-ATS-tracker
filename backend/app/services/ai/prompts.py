"""Prompt builders. All prompts constrain the model to existing resume facts."""

import json


def resume_json(resume: dict) -> str:
    return json.dumps(
        {
            "basics": resume.get("basics", {}),
            "education": resume.get("education", []),
            "experience": resume.get("experience", []),
            "projects": resume.get("projects", []),
            "skills": resume.get("skills", []),
            "achievements": resume.get("achievements", []),
        },
        ensure_ascii=False,
    )


def ats_prompt(resume: dict, job_description: str) -> str:
    return f"""You are an ATS analysis assistant.
Compare the resume with the job description. Only use facts present in the resume.
Return a JSON object with exactly these keys:
- "score": integer from 0 to 100
- "matched_keywords": array of keywords present in both documents
- "missing_keywords": array of important job keywords missing from the resume
- "suggestions": array of short, concrete improvement suggestions

RESUME:
{resume_json(resume)}

JOB DESCRIPTION:
{job_description}
"""


def suggestion_prompt(resume: dict, section: str, job_description: str | None) -> str:
    jd_block = f"\nJOB DESCRIPTION:\n{job_description}\n" if job_description else ""
    return f"""You are a resume writing assistant.
Improve the "{section}" section of this resume. Stay factual and never invent
companies, dates, technologies or metrics. Return a JSON object with exactly one
key "suggestions" containing an array of 3 to 5 rewritten, concrete bullet points
or sentences.

RESUME:
{resume_json(resume)}
{jd_block}
"""


def summary_prompt(resume: dict, job_description: str | None) -> str:
    jd_block = f"\nJOB DESCRIPTION:\n{job_description}\n" if job_description else ""
    return f"""Write a concise professional summary (2 to 3 sentences) for this resume.
Use only facts from the resume. Return a JSON object with exactly one key "summary".

RESUME:
{resume_json(resume)}
{jd_block}
"""


def job_description_prompt(text: str) -> str:
    return f"""Extract structured data from this job description.
Return a JSON object with exactly these keys:
- "title": string or null
- "company": string or null
- "requirements": array of requirement strings
- "keywords": array of the most important skills/keywords

JOB DESCRIPTION:
{text}
"""
