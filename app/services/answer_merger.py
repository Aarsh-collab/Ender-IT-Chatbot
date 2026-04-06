def compute_missing_fields(answers: dict) -> list:
    required = ["name", "email", "phone_number", "skills", "work_experience", "education"]
    missing = []
    for field in required:
        val = answers.get(field)
        if val in (None, "", "not provided", [], {}):
            missing.append(field)
    return missing

def merge_parsed_into_answers(existing_answers: dict | None, parsed_resume: dict) -> dict:
    """
    Merge key fields from parsed_resume into the user's main answers profile.

    Rules:
    - Don't overwrite good data the recruiter or chatbot already collected.
    - Use parsed values to fill in blanks or "not provided".
    - Merge lists like skills instead of replacing.
    """
    if existing_answers is None:
        existing_answers = {}
    answers = existing_answers.copy()

    # Simple top-level fields
    for field in ["name", "email", "phone_number"]:
        parsed_val = parsed_resume.get(field)
        current_val = answers.get(field)
        if parsed_val and (not current_val or current_val == "not provided"):
            answers[field] = parsed_val

    # Skills: merge lists
    parsed_skills = parsed_resume.get("skills") or []
    if isinstance(parsed_skills, list):
        current_skills = answers.get("skills") or []
        if not isinstance(current_skills, list):
            current_skills = []
        merged_skills = list(dict.fromkeys(current_skills + parsed_skills))
        answers["skills"] = merged_skills

    # Work experience: only fill if empty / not provided
    parsed_we = parsed_resume.get("work_experience")
    current_we = answers.get("work_experience")
    if parsed_we and (not current_we or current_we == "not provided"):
        answers["work_experience"] = parsed_we

    # Education: fill only if empty
    parsed_edu = parsed_resume.get("education")
    current_edu = answers.get("education")
    if parsed_edu and (not current_edu or current_edu == "not provided"):
        answers["education"] = parsed_edu

    # Company history merge (list of dicts)
    parsed_companies = parsed_resume.get("company_names_and_roles") or []
    if isinstance(parsed_companies, list):
        current_companies = answers.get("company_names_and_roles") or []
        if not isinstance(current_companies, list):
            current_companies = []
        # merge by stringifying dicts and removing duplicates
        merged = {str(item): item for item in current_companies}
        for item in parsed_companies:
            merged[str(item)] = item
        answers["company_names_and_roles"] = list(merged.values())

    # Preferences: nested dict merge
    parsed_prefs = parsed_resume.get("preferences") or {}
    current_prefs = answers.get("preferences") or {}
    if not isinstance(current_prefs, dict):
        current_prefs = {}

    def is_empty_value(v):
        return v in (None, "", "unset", "not provided", [], {})

    merged_prefs = current_prefs.copy()
    if isinstance(parsed_prefs, dict):
        for key, pref_val in parsed_prefs.items():
            existing_pref = merged_prefs.get(key) or {}
            if isinstance(pref_val, dict):
                merged_pref = existing_pref.copy()
                for k, v in pref_val.items():
                    if k not in merged_pref or is_empty_value(merged_pref.get(k)):
                        if not is_empty_value(v):
                            merged_pref[k] = v
                merged_prefs[key] = merged_pref
            else:
                # Simple preference value
                if key not in merged_prefs or is_empty_value(merged_prefs.get(key)):
                    if not is_empty_value(pref_val):
                        merged_prefs[key] = pref_val

    if merged_prefs:
        answers["preferences"] = merged_prefs

    # Recompute missing fields and attach it for caller
    answers["_missing_recomputed"] = compute_missing_fields(answers)

    return answers