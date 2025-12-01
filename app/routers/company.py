from fastapi import APIRouter
from app.services.company_info_engine import ollamaInfo
from pydantic import BaseModel

router = APIRouter()

class CompanyQA(BaseModel):
    question: str

@router.post("/company_info")
async def company_info(re_question: CompanyQA):
    answer = ollamaInfo(re_question.question)
    return {"answer": answer}
