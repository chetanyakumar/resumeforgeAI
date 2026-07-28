import json
from pathlib import Path
from fastapi import APIRouter, HTTPException, status
from app.core.config import settings
from app.core.exceptions import NotFoundException
from app.schemas.analysis import ATSAnalysisRequest, ATSAnalysisResponse
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema
from app.api.resumes import _load_metadata
from app.api.jobs import _load_job_analysis
from app.services.ats_scoring_service import ats_scoring_service

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])

ANALYSIS_STORE = {}


def _get_analysis_dir() -> Path:
    analysis_dir = Path(settings.UPLOAD_DIR) / "analyses"
    analysis_dir.mkdir(parents=True, exist_ok=True)
    return analysis_dir


def _save_analysis_record(analysis_id: str, data: dict):
    ANALYSIS_STORE[analysis_id] = data
    file_path = _get_analysis_dir() / f"{analysis_id}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _load_analysis_record(analysis_id: str) -> dict:
    if analysis_id in ANALYSIS_STORE:
        return ANALYSIS_STORE[analysis_id]

    file_path = _get_analysis_dir() / f"{analysis_id}.json"
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            ANALYSIS_STORE[analysis_id] = data
            return data

    raise NotFoundException(f"Analysis record with ID '{analysis_id}' not found.")


@router.post("", response_model=ATSAnalysisResponse, status_code=status.HTTP_200_OK)
async def create_analysis(payload: ATSAnalysisRequest):
    """
    Run hybrid ATS scoring & matching algorithm comparing an uploaded resume against a job description.
    """
    # 1. Retrieve resume metadata
    resume_meta = _load_metadata(payload.resume_id)
    structured_resume_data = resume_meta.get("structured_data")

    if not structured_resume_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Resume '{payload.resume_id}' has not been parsed into structured JSON yet. Please run /api/resumes/{payload.resume_id}/parse first.",
        )

    # 2. Retrieve job analysis record
    job_record = _load_job_analysis(payload.job_id)
    job_analysis_data = job_record.get("job_analysis")

    if not job_analysis_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job record '{payload.job_id}' contains no valid job analysis data.",
        )

    # 3. Instantiate Pydantic models
    parsed_resume = ParsedResume(**structured_resume_data)
    job_analysis = JobAnalysisSchema(**job_analysis_data)

    # 4. Execute ATS scoring pipeline
    analysis_res = ats_scoring_service.calculate_complete_analysis(
        resume_id=payload.resume_id,
        job_id=payload.job_id,
        parsed_resume=parsed_resume,
        job_analysis=job_analysis,
    )

    # 5. Persist analysis result
    _save_analysis_record(analysis_res.analysis_id, analysis_res.model_dump())

    return analysis_res


@router.get("/{analysis_id}", response_model=ATSAnalysisResponse)
async def get_analysis(analysis_id: str):
    """Retrieve previously generated ATS analysis results by analysis ID."""
    record = _load_analysis_record(analysis_id)
    return ATSAnalysisResponse(**record)
