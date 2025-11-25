from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM

def ollamaLLMParser(resume_text: str):
    model = OllamaLLM(model="gemma3:latest")
    parser = JsonOutputParser()

    template = template = """
        You are a resume parser. Return ONLY valid JSON (no code fences).
        If a value is missing from the resume, set its status to "unset".
        Return real JSON — the block below is just a schema example.

        Schema (example):
        {{
        "name": "string",
        "email": "string",
        "phone_number": "string",
        "skills": ["string", "..."],
        "education": "string",
        "work_experience": "string",
        "company_names_and_roles": [{{"company": "string", "role": "string", "start": "string|null", "end": "string|null"}}],
        "preferences": {{
            "work_mode": {{"status": "value|unset", "value": "string|null"}},
            "locations": {{"status": "value|unset", "value": ["string"]}},
            "salary_expectation": {{"status": "value|unset|range", "min": "int|null", "max": "int|null", "currency": "USD", "period": "year"}},
            "visa_status": {{"status": "value|unset", "value": "string|null"}},
            "seniority": {{"status": "value|unset", "value": "string|null"}},
            "job_type": {{"status": "value|unset", "value": "string|null"}},
            "timezone": {{"status": "value|unset", "value": "string|null"}},
            "commute_max_minutes": {{"status": "value|unset", "value": "int|null"}},
            "interview_availability": {{"status": "value|unset", "value": "string|null"}},
            "willing_to_relocate": {{"status": "value|unset", "value": "string|null"}}
        }}
        }}

        Resume: {resume_text}
        """
    prompt = ChatPromptTemplate.from_template(template)

    chain = prompt | model | parser
    try:
        return chain.invoke({"resume_text": resume_text})
    except Exception as e:
        # parser throws if model doesn't output JSON
        # you can still fall back to manual cleaning if you want
        raw = (prompt | model).invoke({"resume_text": resume_text})
        return {"raw_response": raw, "error": str(e)}