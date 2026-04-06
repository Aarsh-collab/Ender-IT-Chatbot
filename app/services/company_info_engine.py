from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import pymupdf
from langchain_core.output_parsers import JsonOutputParser

from pathlib import Path

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
COMPANY_PDF = STATIC_DIR / "company_info.pdf"

def load_company_text():
    pdf = pymupdf.open(str(COMPANY_PDF))
    text = ""
    for page in pdf:
        text += page.get_text()
    return text

company_text = load_company_text()

def ollamaInfo(question):
    model = ChatOpenAI(model="gpt-4.1-mini", temperature=0)
    parser = JsonOutputParser()
    text = load_company_text()
    template = """
    You are a helpful assistant that provides information about the company Ender IT.
    Here is the company information: {company_info}
    Answer the question: {question}
    Respond ONLY with valid JSON in this format: {{"answer": '...' }}.
    Your answer MUST be parseable by Python's json.loads().
    """
    prompt = ChatPromptTemplate.from_template(template)

    chain = prompt | model | parser
    

    try:
        return chain.invoke({'company_info': text, 'question': question})
    except Exception as e:
        # parser throws if model doesn't output JSON
        # you can still fall back to manual cleaning if you want
        raw = (prompt | model).invoke({"question": question})
        return {"raw_response": raw, "error": str(e)}





