from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


def ollamaJobMatch(job_description, resume_text):
    model = OllamaLLM(model='gemma3:latest')
    parser = JsonOutputParser()

    template = template = """
      You are a job-matching engine. Compare the candidate profile to the job description(s) and return ONLY valid JSON.

      Job description(s):
      {job_description}

      Candidate profile (structured resume + extracted info):
      {resume}

      Instructions:
      - Evaluate each job independently based on skills, tools, seniority, and domain fit.
      - For each job, produce the fields exactly as specified.
      - Do NOT ask for more information or converse; just evaluate.
      - If there are no good matches, return an empty list for "matches".
      - Respond ONLY with valid JSON in exactly this structure (no extra text, no code fences):

      {{
        "matches": [
          {{
            "job_title": "string",
            "company": "string",
            "score": 0.0,
            "reasons": ["...", "..."]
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
