def _normalize_keys(d: dict) -> dict:
    if not isinstance(d, dict):
        return {}
    return { (k or "").strip().lower().replace(" ", "_"): v for k, v in d.items() }

def find_missing(profile: dict):
    """
    Determine which required fields are missing from the merged canonical profile.
    This function must ONLY reason over the merged profile passed in.
    """
    p = _normalize_keys(profile)
    missing = []

    # Canonical required scalar fields
    required_scalar = [
        "name",
        "email",
        "phone",
        "visa_status",
        "salary_expectation",
        "desired_location",
        "availability",
        "experience_level",
        "work_authorization",
    ]

    for k in required_scalar:
        value = p.get(k)

        # Backward-compat alias support
        if k == "phone" and not value:
            value = p.get("phone_number")

        if value is None:
            missing.append(k)
        elif isinstance(value, str) and not value.strip():
            missing.append(k)
        elif isinstance(value, dict) and not any(value.values()):
            missing.append(k)

    # Skills must be a non-empty list
    skills = p.get("skills")
    if not isinstance(skills, list) or len(skills) == 0:
        missing.append("skills")

    return missing


def normalize_preferences_into_profile(profile: dict) -> dict:
    """
    Normalize nested preference fields into canonical flat fields.
    This function mutates and returns the profile dict.
    """
    if not isinstance(profile, dict):
        return profile

    prefs = profile.get("preferences")
    if not isinstance(prefs, dict):
        return profile

    def extract_value(x):
        if isinstance(x, dict):
            return x.get("value")
        return x

    # Desired location (from preferences.locations)
    locations = extract_value(prefs.get("locations"))
    if isinstance(locations, list) and locations:
        profile["desired_location"] = locations[0]

    # Work mode (remote / onsite / hybrid)
    work_mode = extract_value(prefs.get("work_mode"))
    if isinstance(work_mode, str) and work_mode.strip():
        profile["work_mode"] = work_mode.lower()

    # Experience level / seniority
    seniority = extract_value(prefs.get("seniority"))
    if isinstance(seniority, str) and seniority.strip():
        profile["experience_level"] = seniority.lower()

    # Visa / work authorization
    visa = extract_value(prefs.get("visa_status"))
    if isinstance(visa, str) and visa.strip():
        profile["work_authorization"] = visa.lower()

    # Availability
    availability = extract_value(prefs.get("interview_availability"))
    if isinstance(availability, str) and availability.strip():
        profile["availability"] = availability.lower()

    # Salary expectation
    salary = prefs.get("salary_expectation")
    if isinstance(salary, dict):
        min_val = salary.get("min")
        max_val = salary.get("max")
        if min_val is not None or max_val is not None:
            profile["salary_expectation"] = {
                "min": min_val,
                "max": max_val,
                "currency": salary.get("currency", "USD"),
                "period": salary.get("period", "year"),
            }

    return profile