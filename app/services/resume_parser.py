from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


def _normalize_array(value):
    """
    Forces any array-like structure into a clean list.
    Handles:
    - proper lists
    - dicts with numeric keys
    - legacy nested dicts
    """
    if value is None:
        return []

    if isinstance(value, list):
        return value

    if isinstance(value, dict):
        # unwrap legacy nesting
        if len(value) == 1 and isinstance(next(iter(value.values())), dict):
            value = next(iter(value.values()))

        if all(str(k).isdigit() for k in value.keys()):
            return list(value.values())

    return []


def normalize_parsed_resume(parsed: dict) -> dict:
    """
    Enforces a stable schema regardless of LLM variability.
    """
    parsed = dict(parsed)

    we = parsed.get("work_experience")

    # unwrap legacy company_names_and_roles
    if isinstance(we, dict) and "company_names_and_roles" in we:
        we = we.get("company_names_and_roles")

    parsed["work_experience"] = _normalize_array(we)

    parsed.setdefault("skills", [])
    parsed.setdefault("preferences", {})

    return parsed


def ollamaLLMParser(resume_text: str):
    model = ChatOpenAI(model="gpt-4.1-mini", temperature=0)
    parser = JsonOutputParser()

    template = """
        You are a resume parser.

        Return ONLY valid JSON.
        Do NOT include explanations, markdown, or code fences.

        IMPORTANT RULES:
        - Always use ARRAYS for multi-item fields.
        - Never use objects with numeric keys.
        - Never nest work experience inside another field.
        - If a value is missing, use null.

        Canonical schema (you MUST follow this structure):

        {{
        "name": null,
        "email": null,
        "phone_number": null,
        "skills": [],
        "education": null,
        "work_experience": [
            {{
            "company": null,
            "role": null,
            "start": null,
            "end": null,
            "description": null
            }}
        ],
        "preferences": {{
            "work_mode": {{ "value": null }},
            "locations": {{ "value": [] }},
            "salary_expectation": {{
            "min": null,
            "max": null,
            "currency": "USD",
            "period": "year"
            }},
            "visa_status": {{ "value": null }},
            "seniority": {{ "value": null }},
            "job_type": {{ "value": null }},
            "timezone": {{ "value": null }},
            "commute_max_minutes": {{ "value": null }},
            "interview_availability": {{ "value": null }},
            "willing_to_relocate": {{ "value": null }}
        }}
        }}

        Resume text:
        {resume_text}
        """
    prompt = ChatPromptTemplate.from_template(template)
    chain = prompt | model | parser

    try:
        raw = chain.invoke({"resume_text": resume_text})
        return normalize_parsed_resume(raw)
    except Exception as e:
        raw = (prompt | model).invoke({"resume_text": resume_text})
        return {"raw_response": raw, "error": str(e)}