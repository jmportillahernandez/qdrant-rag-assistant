from fastapi import FastAPI
from app.config import settings
from app.database import Base, engine
from app.routers.knowledge import router as knowledge_router
from app.routers.assistant import router as assistant_router
from app.utils.storage import ensure_storage_dir

Base.metadata.create_all(bind=engine)
ensure_storage_dir()

app = FastAPI(title=settings.APP_NAME)

app.include_router(knowledge_router)
app.include_router(assistant_router)


@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "status": "ok",
        "message": "Enterprise Knowledge Assistant running successfully"
    }