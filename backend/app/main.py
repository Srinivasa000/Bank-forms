from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import file_router, router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Smart Bank Form Assistant API",
    version="1.0.0",
    description="AI-powered OCR, validation, voice, and export APIs for bank form completion.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(file_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "environment": settings.app_env,
        "llm": "ollama",
        "model": settings.ollama_model,
        "database": "sqlite",
    }
