from fastapi import APIRouter
from app.schemas import AskKnowledgeRequest, AskKnowledgeResponse
from app.services.rag_service import answer_question

router = APIRouter(prefix="/assistant", tags=["Assistant"])


@router.post("/ask", response_model=AskKnowledgeResponse)
def ask_assistant(payload: AskKnowledgeRequest):
    return answer_question(
        question=payload.question,
        top_k=payload.top_k,
        department=payload.department,
        branch=payload.branch,
        document_type=payload.document_type,
    )