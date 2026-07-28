import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.exceptions import (
    ResumeForgeException,
    resume_forge_exception_handler,
    global_exception_handler,
)
from app.api import health, resumes, jobs, analysis, tailoring, export, versions

# Initialize FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered resume tailoring platform with transparent ATS scoring and truthful rewriting.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Exception Handlers
app.add_exception_handler(ResumeForgeException, resume_forge_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

from app.services.llm.factory import LLMFactory

# Include API Routers
app.include_router(health.router)
app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(analysis.router)
app.include_router(tailoring.router)
app.include_router(export.router)
app.include_router(versions.router)


@app.on_event("startup")
async def startup_event():
    """Ensure upload directories exist and validate LLM configuration on startup."""
    upload_path = Path(settings.UPLOAD_DIR)
    upload_path.mkdir(parents=True, exist_ok=True)
    (upload_path / "metadata").mkdir(parents=True, exist_ok=True)
    (upload_path / "jobs").mkdir(parents=True, exist_ok=True)
    (upload_path / "analyses").mkdir(parents=True, exist_ok=True)
    (upload_path / "tailoring").mkdir(parents=True, exist_ok=True)
    (upload_path / "versions").mkdir(parents=True, exist_ok=True)
    (upload_path / "exports").mkdir(parents=True, exist_ok=True)
    
    # Validate LLM provider configuration and print startup logs
    LLMFactory.validate_provider_on_startup()
    print(f"[{settings.APP_NAME}] Backend initialized successfully. Storage path: {upload_path.resolve()}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
