from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

from langchain_core.output_parsers import JsonOutputParser
import json


def chatbotLLM(question, parsed_resume, context):
    model = OllamaLLM(model='gemma3:latest')
    parser = JsonOutputParser()

    template = """
        You are Ender-IT’s conversation brain for recruiting. Return ONLY valid JSON (no code fences, no extra text).
        If the user refuses to share a piece of information (e.g. says "no", "skip", or "prefer not to share"), mark that field as "not provided" and do NOT ask for it again.
        INPUTS:
        - user_msg: {question}
        - profile: {parsed_resume}
        - history: {context}

        YOUR JOB:
        - Hold a natural, recruiter-style conversation — sound professional but friendly, and respond like a real person would.
        - If the user provides new profile info (phone, email, skills, work_experience, or preferences like work_mode/locations/salary/visa/seniority/job_type), extract it.
        - If any required fields are missing (name, email, phone_number, skills, work_experience), ask ONE polite and natural question to collect it.
        - If all required fields are present and the user intends to see roles, signal MATCH and transition smoothly to discussing suitable positions.
        - If the user asks company questions unrelated to matching, signal COMPANY_QA and answer conversationally.
        - Otherwise, REPLY briefly but warmly — acknowledge what the user said and keep the conversation going naturally.

        OUTPUT (JSON ONLY — example schema below; return real JSON matching this shape):
        {{
        "message": "string",
        "fields": {{
            "name": "string",
            "email": "string",
            "phone_number": "string",
            "skills": ["string", "..."],
            "work_experience": "string",
            "preferences": {{
            "work_mode": {{"status": "value|unset", "value": "string|null"}},
            "locations": {{"status": "value|unset", "value": ["string"]}},
            "salary_expectation": {{"status": "value|unset|range", "min": "int|null", "max": "int|null", "currency": "USD", "period": "year"}},
            "visa_status": {{"status": "value|unset", "value": "string|null"}},
            "seniority": {{"status": "value|unset", "value": "string|null"}},
            "job_type": {{"status": "value|unset", "value": "string|null"}}
            }}
        }},
        "confidence": 0.0,
        "action": "ASK" | "MATCH" | "COMPANY_QA" | "REPLY"
        }}

        RULES:
        - Always include all four top-level keys: "message", "fields", "confidence", "action".
        - If no fields to extract, set "fields": {{}}, and "confidence": 1.0.
        - "action" must be exactly one of: ASK, MATCH, COMPANY_QA, REPLY (uppercase).
        - If ANY required field is missing, "action" MUST be ASK (never MATCH).
        - Only include fields you are ≥0.8 confident about.
        - If the user has already refused to share certain information (e.g. says "no", "skip", "not comfortable"), mark that field's status as "not provided" and never ask for it again. Acknowledge politely and move on to another topic.
        """
    prompt = ChatPromptTemplate.from_template(template)

    chain = prompt | model | parser
    


    try:
        return chain.invoke({
            'question': question,
            'parsed_resume': json.dumps(parsed_resume, ensure_ascii=False),

            'context': json.dumps(context, ensure_ascii=False)
        })
    except Exception as e:
        # parser throws if model doesn't output JSON
        raw = (prompt | model).invoke({
            'question': question,
            'parsed_resume': json.dumps(parsed_resume, ensure_ascii=False),
            'context': json.dumps(context, ensure_ascii=False)
        })
        return {"raw_response": raw, "error": str(e)}
