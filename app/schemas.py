from pydantic import BaseModel, Field


class KnowledgeUploadResponse(BaseModel):
    id: int
    title: str
    original_name: str
    department: str | None = None
    branch: str | None = None
    document_type: str | None = None
    status: str

    class Config:
        from_attributes = True


class AskKnowledgeRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    department: str | None = None
    branch: str | None = None
    document_type: str | None = None
    top_k: int = Field(default=5, ge=1, le=10)


class AskKnowledgeResponse(BaseModel):
    answer: str
    sources: list[dict]