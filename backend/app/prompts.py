"""Every AI prompt used by the backend lives in this file.

Tune the prompt text below freely. The helpers at the bottom only inject the
resume, job description and fix targets into the ``{{PLACEHOLDER}}`` tokens;
no other module depends on the wording of these prompts.
"""

import json

# ---------------------------------------------------------------------------
# ATS score (AI studio -> ATS check tab)
# ---------------------------------------------------------------------------
ATS_PROMPT = """You are an ATS analysis assistant.
Compare the resume with the job description. Only use facts present in the resume.
Return a JSON object with exactly these keys:
- "score": integer from 0 to 100
- "matched_keywords": array of keywords present in both documents
- "missing_keywords": array of important job keywords missing from the resume
- "suggestions": array of short, concrete improvement suggestions

RESUME:
{{RESUME}}

JOB DESCRIPTION:
{{JOB_DESCRIPTION}}
"""

# ---------------------------------------------------------------------------
# Section rewrite suggestions (legacy /ai/suggest endpoint)
# ---------------------------------------------------------------------------
SUGGESTION_PROMPT = """You are a resume writing assistant.
Improve the "{{SECTION}}" section of this resume. Stay factual and never invent
companies, dates, technologies or metrics. Return a JSON object with exactly one
key "suggestions" containing an array of 3 to 5 rewritten, concrete bullet points
or sentences.

RESUME:
{{RESUME}}
{{JD_BLOCK}}
"""

# ---------------------------------------------------------------------------
# Professional summary (legacy /ai/summary endpoint)
# ---------------------------------------------------------------------------
SUMMARY_PROMPT = """Write a concise professional summary (2 to 3 sentences) for this resume.
Use only facts from the resume. Return a JSON object with exactly one key "summary".

RESUME:
{{RESUME}}
{{JD_BLOCK}}
"""

# ---------------------------------------------------------------------------
# Score & fix (AI studio -> Score & fix tab)
# ---------------------------------------------------------------------------
REVIEW_PROMPT = """You are an ATS match scorer and resume coach.
Compare the candidate's resume with the job description. Stay strictly factual:
never invent employers, dates, degrees, technologies, metrics or achievements.

Return a JSON object with exactly these keys:
{
  "score": integer 0-100 estimating how well the resume matches the job description,
  "summary": one short sentence explaining the score,
  "job_title": {
    "matched": boolean,
    "current": candidate's most relevant current or target title from the resume,
    "expected": job title from the job description,
    "note": short explanation
  },
  "education": {
    "matched": boolean,
    "current": highest education from the resume,
    "expected": education requirement from the job description,
    "note": short explanation
  },
  "skills": {
    "matched": boolean,
    "matched_keywords": important job skills already present in the resume,
    "missing_keywords": important job skills missing from the resume
  },
  "fixes": [
    {
      "target": exact target id from FIX TARGETS below,
      "suggestion": complete replacement text for that target,
      "reason": short explanation of the improvement,
      "boost": integer 1-15 estimating how many match-score points accepting this fix adds
    }
  ]
}

FIX RULES:
- Suggest fixes only for targets in FIX TARGETS, using their exact "id".
- At most one fix per target, up to 10 fixes, ordered by highest boost first.
- Rewrite bullet points or paragraphs with stronger action verbs and clearer impact.
- Include relevant job-description keywords ONLY when supported by facts already
  present in that bullet or paragraph. Never add new numbers, tools or claims.
- "suggestion" must be a complete standalone replacement of similar length, not a comment.
- Skip targets that are already strong. Use a smaller boost for polish-only fixes.

RESUME:
{{RESUME}}

JOB DESCRIPTION:
{{JOB_DESCRIPTION}}

FIX TARGETS:
{{TARGETS}}
"""

# ---------------------------------------------------------------------------
# Job description parser
# ---------------------------------------------------------------------------
JOB_DESCRIPTION_PROMPT = """Extract structured data from this job description.
Return a JSON object with exactly these keys:
- "title": string or null
- "company": string or null
- "requirements": array of requirement strings
- "keywords": array of the most important skills/keywords

JOB DESCRIPTION:
{{JOB_DESCRIPTION}}
"""


# ---------------------------------------------------------------------------
# Helpers: fill placeholders with data. Prompt text lives above.
# ---------------------------------------------------------------------------
def _fill(template: str, **values: str) -> str:
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    return template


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


def _jd_block(job_description: str | None) -> str:
    return f"\nJOB DESCRIPTION:\n{job_description}\n" if job_description else ""


def ats_prompt(resume: dict, job_description: str) -> str:
    return _fill(
        ATS_PROMPT,
        RESUME=resume_json(resume),
        JOB_DESCRIPTION=job_description,
    )


def suggestion_prompt(resume: dict, section: str, job_description: str | None) -> str:
    return _fill(
        SUGGESTION_PROMPT,
        SECTION=section,
        RESUME=resume_json(resume),
        JD_BLOCK=_jd_block(job_description),
    )


def summary_prompt(resume: dict, job_description: str | None) -> str:
    return _fill(
        SUMMARY_PROMPT,
        RESUME=resume_json(resume),
        JD_BLOCK=_jd_block(job_description),
    )


def review_prompt(resume: dict, job_description: str, targets: list[dict]) -> str:
    target_lines = [
        {"id": target["id"], "label": target["label"], "text": target["text"]}
        for target in targets
    ]
    return _fill(
        REVIEW_PROMPT,
        RESUME=resume_json(resume),
        JOB_DESCRIPTION=job_description,
        TARGETS=json.dumps(target_lines, ensure_ascii=False, indent=2),
    )


def job_description_prompt(text: str) -> str:
    return _fill(JOB_DESCRIPTION_PROMPT, JOB_DESCRIPTION=text)
