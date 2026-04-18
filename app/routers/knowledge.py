from uuid import uuid4
from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import KnowledgeDocument
from app.schemas import KnowledgeUploadResponse
from app.services.file_service import extract_pdf_text
from app.services.chunk_service import chunk_pages
from app.services.embedding_service import generate_embeddings
from app.services.qdrant_service import upsert_chunks
from app.utils.storage import ensure_storage_dir, safe_filename, UPLOAD_DIR

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


@router.post("/upload", response_model=KnowledgeUploadResponse)
async def upload_knowledge_document(
    title: str = Form(...),
    department: str = Form(None),
    branch: str = Form(None),
    document_type: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    ensure_storage_dir()

    filename = safe_filename(file.filename)
    file_path = UPLOAD_DIR / filename
    content = await file.read()
    file_path.write_bytes(content)

    pages = extract_pdf_text(str(file_path))
    joined_text = "\n\n".join([page["text"] for page in pages])

    document = KnowledgeDocument(
        title=title,
        original_name=file.filename,
        file_path=str(file_path),
        department=department,
        branch=branch,
        document_type=document_type,
        status="processing",
        extracted_text=joined_text,
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    chunks = chunk_pages(pages)

    if not chunks:
        document.status = "empty"
        db.commit()
        db.refresh(document)
        return document

    embeddings = generate_embeddings([chunk["content"] for chunk in chunks])

    points = []
    for chunk, vector in zip(chunks, embeddings):
        points.append({
            "id": str(uuid4()),
            "vector": vector,
            "payload": {
                "document_id": document.id,
                "title": document.title,
                "original_name": document.original_name,
                "department": document.department,
                "branch": document.branch,
                "document_type": document.document_type,
                "page": chunk["page"],
                "chunk_index": chunk["chunk_index"],
                "content": chunk["content"],
            }
        })

    upsert_chunks(points, vector_size=len(embeddings[0]))

    document.status = "indexed"
    db.commit()
    db.refresh(document)

    return document