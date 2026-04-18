# Enterprise Knowledge Assistant with Qdrant

Asistente inteligente de conocimiento empresarial basado en RAG y Qdrant, capaz de responder preguntas usando documentos internos como fuente de contexto.

## Funcionalidades
- Carga de documentos PDF
- Extracción automática de texto
- Chunking semántico básico
- Generación de embeddings
- Indexación vectorial con Qdrant
- Búsqueda con filtros por metadata
- Respuestas contextualizadas con IA

## Stack
- Python
- FastAPI
- MySQL
- OpenAI API
- Qdrant
- pypdf

## Ejecutar
```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload

SQL
CREATE DATABASE enterprise_knowledge CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE enterprise_knowledge;

CREATE TABLE knowledge_documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    department VARCHAR(100) NULL,
    branch VARCHAR(100) NULL,
    document_type VARCHAR(100) NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'uploaded',
    extracted_text LONGTEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

EJEMPLOS

Subir documento
curl -X POST "http://127.0.0.1:8000/knowledge/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "title=Manual de onboarding comercial" \
  -F "department=Ventas" \
  -F "branch=Sucursal Centro" \
  -F "document_type=Manual" \
  -F "file=@manual_onboarding.pdf"

  Preguntar por área
  curl -X POST "http://127.0.0.1:8000/assistant/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Cuál es el proceso de inducción para nuevos vendedores?",
    "department": "Ventas",
    "document_type": "Manual",
    "top_k": 5
  }'

  Preguntar por sucursal
  curl -X POST "http://127.0.0.1:8000/assistant/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Cuáles son los horarios de atención en la sucursal Centro?",
    "branch": "Sucursal Centro",
    "top_k": 3
  }'

  Preguntar sin filtros
  curl -X POST "http://127.0.0.1:8000/assistant/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Cómo se calcula el bono trimestral?",
    "top_k": 5
  }'

  