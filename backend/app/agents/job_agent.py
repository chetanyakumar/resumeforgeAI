import json
import logging
from typing import Dict, Any, Tuple, List
from app.core.config import settings
from app.core.exceptions import JobDescriptionValidationException, LLMValidationException
from app.services.llm.factory import LLMFactory
from app.schemas.job import JobAnalysisSchema
from app.prompts.job_prompts import (
    JOB_ANALYZER_SYSTEM_INSTRUCTION,
    JOB_ANALYZER_USER_PROMPT,
)

logger = logging.getLogger("resumeforge.agents.job")


class JobDescriptionAgent:
    """Agent that extracts structured requirements and ATS keywords from job descriptions."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def analyze_job_description(
        self, job_title: str, company_name: str = None, job_description: str = ""
    ) -> Tuple[JobAnalysisSchema, Dict[str, Any]]:
        """
        Analyze target job posting and return JobAnalysisSchema with processing metadata.
        """
        if not job_description or not job_description.strip():
            raise JobDescriptionValidationException("Job description text cannot be empty.")

        desc_length = len(job_description.strip())
        if desc_length < settings.MIN_JOB_DESC_LENGTH:
            raise JobDescriptionValidationException(
                f"Job description is too short ({desc_length} characters). Minimum required length is {settings.MIN_JOB_DESC_LENGTH} characters."
            )
        if desc_length > settings.MAX_JOB_DESC_LENGTH:
            raise JobDescriptionValidationException(
                f"Job description exceeds maximum limit of {settings.MAX_JOB_DESC_LENGTH} characters."
            )

        user_prompt = JOB_ANALYZER_USER_PROMPT.format(
            job_title_input=json.dumps(job_title),
            company_name_input=json.dumps(company_name or ""),
            job_title_provided=job_title,
            company_name_provided=company_name or "Not Specified",
            job_description_text=job_description.strip(),
        )

        parsed_dict, metadata = self.llm_provider.generate_structured_json(
            prompt=user_prompt,
            system_instruction=JOB_ANALYZER_SYSTEM_INSTRUCTION,
            timeout_seconds=45,
        )

        validated_job = self._validate_and_deduplicate(parsed_dict)
        return validated_job, metadata

    def _validate_and_deduplicate(self, data_dict: Dict[str, Any]) -> JobAnalysisSchema:
        """Validate raw dictionary against JobAnalysisSchema and remove case-insensitive duplicates."""
        if not isinstance(data_dict, dict):
            raise LLMValidationException("LLM returned non-dictionary structure for Job Description analysis.")

        try:
            job_model = JobAnalysisSchema(**data_dict)
        except Exception as e:
            raise LLMValidationException(f"Failed to validate job analysis schema: {str(e)}")

        # Deduplicate list fields case-insensitively
        job_model.required_skills = self._dedupe_list(job_model.required_skills)
        job_model.preferred_skills = self._dedupe_list(job_model.preferred_skills)
        job_model.tools_and_technologies = self._dedupe_list(job_model.tools_and_technologies)
        job_model.responsibilities = self._dedupe_list(job_model.responsibilities)
        job_model.education_requirements = self._dedupe_list(job_model.education_requirements)
        job_model.experience_requirements = self._dedupe_list(job_model.experience_requirements)
        job_model.soft_skills = self._dedupe_list(job_model.soft_skills)
        job_model.important_keywords = self._dedupe_list(job_model.important_keywords)

        return job_model

    @staticmethod
    def _dedupe_list(items: List[str]) -> List[str]:
        """Remove duplicates case-insensitively while preserving original string casing."""
        seen = set()
        unique_items = []
        for item in items:
            if isinstance(item, str) and item.strip():
                clean_item = item.strip()
                lower_key = clean_item.lower()
                if lower_key not in seen:
                    seen.add(lower_key)
                    unique_items.append(clean_item)
        return unique_items
