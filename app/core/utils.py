def _normalize_keys(d: dict) -> dict:
    if not isinstance(d, dict):
        return {}
    return { (k or "").strip().lower().replace(" ", "_"): v for k, v in d.items() }

def find_missing(parsed: dict):
    p = _normalize_keys(parsed)
    missing = []

    required_scalar = [
    "name",
    "email",
    "phone_number",
#    "work_experience",
#    "preferences",
    "visa_status",
    "salary_expectation",
    "desired_location",
    "availability",
    "experience_level",
    "work_authorization",
]

    for k in required_scalar:
        if not p.get(k):
            missing.append(k)

    skills = p.get("skills")    
    if not skills or (isinstance(skills, list) and len(skills) == 0):
        missing.append("skills")

    return missing