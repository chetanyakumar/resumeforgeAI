import json
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, status
from app.core.config import settings
from app.core.exceptions import NotFoundException
from app.schemas.job import JobAnalyzeRequest, JobAnalyzeResponse
from app.agents.job_agent import JobDescriptionAgent

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

JOB_STORE = {}


def _get_job_metadata_dir() -> Path:
    meta_dir = Path(settings.UPLOAD_DIR) / "jobs"
    meta_dir.mkdir(parents=True, exist_ok=True)
    return meta_dir


def _save_job_analysis(job_id: str, data: dict):
    JOB_STORE[job_id] = data
    job_path = _get_job_metadata_dir() / f"{job_id}.json"
    with open(job_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _load_job_analysis(job_id: str) -> dict:
    if job_id in JOB_STORE:
        return JOB_STORE[job_id]

    job_path = _get_job_metadata_dir() / f"{job_id}.json"
    if job_path.exists():
        with open(job_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            JOB_STORE[job_id] = data
            return data

    raise NotFoundException(f"Job analysis with ID '{job_id}' not found.")


@router.post("/analyze", response_model=JobAnalyzeResponse, status_code=status.HTTP_200_OK)
async def analyze_job(payload: JobAnalyzeRequest):
    """
    Analyze a job posting description to extract required/preferred skills,
    tools, responsibilities, and ATS keywords.
    """
    agent = JobDescriptionAgent()
    job_analysis, process_meta = agent.analyze_job_description(
        job_title=payload.job_title,
        company_name=payload.company_name,
        job_description=payload.job_description,
    )

    job_id = str(uuid.uuid4())
    stored_record = {
        "job_id": job_id,
        "job_title": payload.job_title,
        "company_name": payload.company_name,
        "job_description": payload.job_description,
        "job_analysis": job_analysis.model_dump(),
        "created_at": datetime.utcnow().isoformat(),
    }
    _save_job_analysis(job_id, stored_record)

    return JobAnalyzeResponse(
        status="analyzed",
        job_id=job_id,
        job_analysis=job_analysis,
        metadata=process_meta,
    )


@router.get("/{job_id}")
async def get_job_analysis(job_id: str):
    """Retrieve previously analyzed job description details by ID."""
    return _load_job_analysis(job_id)
