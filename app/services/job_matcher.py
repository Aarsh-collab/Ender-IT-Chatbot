from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


def ollamaJobMatch(job_description, resume_text):
    if not job_description:
        return {
            "matches": [],
            "message": "There are no open roles available right now. I’ll keep your profile on file and you can check back later."
        }
    model = ChatOpenAI(model="gpt-4.1-mini", temperature=0)
    parser = JsonOutputParser()

    template = """
    You are a job‑matching enginef used by a recruiting platform.

    Your task is to evaluate how well a candidate fits one or more job listings.
    You must be strict, realistic, and recruiter‑grade — do not inflate scores.

    Inputs:
    - Job description(s): structured or semi‑structured job listings.
    - Candidate profile: structured resume data and extracted information.

    Job description(s):
    {job_description}

    Candidate profile:
    {resume}

    Rules:
    - Evaluate each job independently.
    - Prioritize role relevance, core skills, seniority alignment, and domain experience.
    - Penalize weak matches heavily — only strong or reasonable matches should score above 6.
    - Junior candidates should not score highly for senior roles.
    - If a job is clearly unrelated, give it a low score or exclude it.

    Output requirements:
    - Return ONLY valid JSON.
    - Do NOT include explanations outside JSON.
    - Do NOT ask questions or add conversational text.
    - If there are no meaningful matches, return an empty list for "matches".
    - Include the job’s apply URL if available; otherwise use an empty string.

    Exact output format (no deviations):

    {{
      "matches": [
        {{
          "job_title": "string",
          "company": "string",
          "apply_url": "string",
          "score": 0.0,
          "reasons": ["string", "string"]
        }}
      ]
    }}
    """
    prompt = ChatPromptTemplate.from_template(template)

    chain = prompt | model | parser
    


    try:
        return chain.invoke({'job_description': job_description, 'resume': resume_text})
    except Exception as e:
        # parser throws if model doesn't output JSON
        # you can still fall back to manual cleaning if you want
        raw = (prompt | model).invoke({"job_description": job_description, "resume": resume_text})
        return {"raw_response": raw, "error": str(e)}
