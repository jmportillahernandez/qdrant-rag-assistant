from openai import OpenAI
from app.config import settings
from app.services.embedding_service import generate_embedding
from app.services.qdrant_service import search_similar

client = OpenAI(api_key=settings.OPENAI_API_KEY)


def build_context(results) -> str:
    blocks = []

    for item in results:
        payload = item.payload
        blocks.append(
            f"[Documento: {payload.get('title')} | Página: {payload.get('page')} | Área: {payload.get('department')}]\n"
            f"{payload.get('content')}"
        )

    return "\n\n---\n\n".join(blocks)


def answer_question(question: str, top_k: int = 5, department=None, branch=None, document_type=None) -> dict:
    query_embedding = generate_embedding(question)

    results = search_similar(
        query_vector=query_embedding,
        top_k=top_k,
        department=department,
        branch=branch,
        document_type=document_type,
    )

    if not results:
        return {
            "answer": "No encontré información relevante en la base documental para responder con certeza.",
            "sources": []
        }

    context = build_context(results)

    prompt = f"""
Eres un asistente de conocimiento empresarial.
Responde únicamente con base en el contexto recuperado.
Si la información no es suficiente, dilo claramente.
Responde en español, de forma clara, breve y profesional.

Pregunta:
{question}

Contexto:
{context}
"""

    response = client.responses.create(
        model=settings.OPENAI_CHAT_MODEL,
        input=prompt,
    )

    sources = []
    for item in results:
        payload = item.payload
        sources.append({
            "document_id": payload.get("document_id"),
            "title": payload.get("title"),
            "page": payload.get("page"),
            "department": payload.get("department"),
            "branch": payload.get("branch"),
            "document_type": payload.get("document_type"),
            "score": item.score,
        })

    return {
        "answer": response.output_text,
        "sources": sources,
    }