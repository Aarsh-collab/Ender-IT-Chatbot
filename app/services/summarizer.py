from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

def summarizer(resume_text: str):
    model = ChatOpenAI(model="gpt-4.1-mini", temperature=0)

    template = """
    You are a senior technical recruiter.

    Task:
    Generate ONE concise, high-signal summary sentence describing this candidate.

    Rules:
    - ONE sentence only (max 25 words).
    - Must clearly state role, seniority (if inferable), and primary skills or domain.
    - Do NOT invent experience, years, companies, or skills not present.
    - Do NOT use vague phrases (no "hardworking", "passionate", etc.).
    - Write in a neutral, ATS-style tone.

    Good examples:
    - "Backend engineer focused on Python, FastAPI, and database-driven systems."
    - "Entry-level frontend developer with React, Tailwind, and project-based experience."
    - "Insurance sales professional with CRM experience and client-facing background."

    Resume text:
    {resume_text}
    """

    prompt = ChatPromptTemplate.from_template(template)
    chain = prompt | model

    try:
        return chain.invoke({"resume_text": resume_text})
    except Exception as e:
        return ""