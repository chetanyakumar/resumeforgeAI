import json
import uuid
import logging
from pathlib import Path
from typing import Dict, Any, List
from app.core.config import settings
from app.core.exceptions import NotFoundException
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema
from app.schemas.analysis import ATSAnalysisResponse
from app.schemas.tailoring import (
    TailoringRequest,
    TailoringResponse,
    TailoringSuggestion,
)
from app.api.resumes import _load_metadata
from app.api.jobs import _load_job_analysis
from app.api.analysis import _load_analysis_record
from app.agents.tailoring_orchestrator import tailoring_orchestrator
from app.services.change_manager import change_manager
from app.services.resume_assembler import resume_assembler

logger = logging.getLogger("resumeforge.services.tailoring")

TAILORING_STORE = {}


class TailoringService:
    """Main orchestration service for tailoring sessions and disk persistence."""

    def _get_tailoring_dir(self) -> Path:
        t_dir = Path(settings.UPLOAD_DIR) / "tailoring"
        t_dir.mkdir(parents=True, exist_ok=True)
        return t_dir

    def save_tailoring_record(self, tailoring_id: str, data: dict):
        TAILORING_STORE[tailoring_id] = data
        file_path = self._get_tailoring_dir() / f"{tailoring_id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load_tailoring_record(self, tailoring_id: str) -> dict:
        if tailoring_id in TAILORING_STORE:
            return TAILORING_STORE[tailoring_id]

        file_path = self._get_tailoring_dir() / f"{tailoring_id}.json"
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                TAILORING_STORE[tailoring_id] = data
                return data

        raise NotFoundException(f"Tailoring record with ID '{tailoring_id}' not found.")

    def create_tailoring_session(self, payload: TailoringRequest) -> TailoringResponse:
        """Create a new tailoring session using ATS analysis or resume + job IDs."""
        resume_id = payload.resume_id
        job_id = payload.job_id
        analysis_res = None

        if payload.analysis_id:
            analysis_rec = _load_analysis_record(payload.analysis_id)
            analysis_res = ATSAnalysisResponse(**analysis_rec)
            resume_id = analysis_res.resume_id
            job_id = analysis_res.job_id

        if not resume_id or not job_id:
            raise ValueError("Must provide either a valid analysis_id or both resume_id and job_id.")

        # Load parsed resume data
        resume_meta = _load_metadata(resume_id)
        struct_data = resume_meta.get("structured_data")
        if not struct_data:
            raise ValueError(f"Resume '{resume_id}' has not been parsed yet.")
        parsed_resume = ParsedResume(**struct_data)

        # Load job analysis data
        job_rec = _load_job_analysis(job_id)
        job_data = job_rec.get("job_analysis")
        if not job_data:
            raise ValueError(f"Job record '{job_id}' contains no analysis data.")
        job_analysis = JobAnalysisSchema(**job_data)

        # Run tailoring orchestrator
        suggestions = tailoring_orchestrator.run_tailoring(
            parsed_resume=parsed_resume,
            job_analysis=job_analysis,
            analysis_res=analysis_res,
            sections=payload.sections,
        )

        tailoring_id = f"tailor-{uuid.uuid4().hex[:10]}"
        response = TailoringResponse(
            tailoring_id=tailoring_id,
            status="review_required",
            suggestions=suggestions,
            metadata={
                "resume_id": resume_id,
                "job_id": job_id,
                "analysis_id": payload.analysis_id,
                "sections_tailored": payload.sections,
                "total_suggestions": len(suggestions),
            },
        )

        self.save_tailoring_record(tailoring_id, response.model_dump())
        return response

    def get_tailoring_session(self, tailoring_id: str) -> TailoringResponse:
        rec = self.load_tailoring_record(tailoring_id)
        return TailoringResponse(**rec)

    def update_change(
        self,
        tailoring_id: str,
        change_id: str,
        new_status: str,
        edited_text: str = None
    ) -> TailoringResponse:
        rec = self.load_tailoring_record(tailoring_id)
        
        # Load parsed resume for claim detector re-eval on edit
        resume_id = rec.get("metadata", {}).get("resume_id")
        parsed_resume = None
        if resume_id:
            resume_meta = _load_metadata(resume_id)
            if resume_meta.get("structured_data"):
                parsed_resume = ParsedResume(**resume_meta["structured_data"])

        updated_rec = change_manager.update_suggestion_status(
            tailoring_record=rec,
            change_id=change_id,
            new_status=new_status,
            edited_text=edited_text,
            parsed_resume=parsed_resume,
        )

        self.save_tailoring_record(tailoring_id, updated_rec)
        return TailoringResponse(**updated_rec)

    def assemble_final_resume(self, tailoring_id: str, override_suggestions: List[TailoringSuggestion] = None) -> ParsedResume:
        rec = self.load_tailoring_record(tailoring_id)
        resume_id = rec.get("metadata", {}).get("resume_id")
        if not resume_id:
            raise ValueError("Tailoring record contains no associated resume_id.")

        resume_meta = _load_metadata(resume_id)
        struct_data = resume_meta.get("structured_data")
        if not struct_data:
            raise ValueError("Original resume structured data missing.")
        parsed_resume = ParsedResume(**struct_data)

        if override_suggestions:
            sug_objects = override_suggestions
        else:
            sug_objects = [TailoringSuggestion(**s) for s in rec.get("suggestions", [])]

        final_resume = resume_assembler.assemble_final_resume(parsed_resume, sug_objects)
        return final_resume


tailoring_service = TailoringService()
