import hashlib
import logging
from typing import Dict, Any, List
from app.services.llm.factory import LLMFactory
from app.prompts.experience_relevance_prompt import (
    RELEVANCE_SYSTEM_INSTRUCTION,
    EXPERIENCE_RELEVANCE_USER_PROMPT,
    PROJECT_RELEVANCE_USER_PROMPT,
)

logger = logging.getLogger("resumeforge.agents.relevance")

RELEVANCE_CACHE: Dict[str, Dict[str, Any]] = {}


class ExperienceRelevanceAgent:
    """Agent that evaluates work experience & project alignment against target job requirements."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def evaluate_experience(
        self, job_title: str, job_responsibilities: List[str], exp_title: str, exp_company: str, exp_bullets: List[str]
    ) -> Dict[str, Any]:
        """Evaluate single work experience entry relevance (0-100)."""
        raw_key = f"{job_title}||{exp_title}||{exp_company}||{' '.join(exp_bullets)}"
        cache_key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

        if cache_key in RELEVANCE_CACHE:
            return RELEVANCE_CACHE[cache_key]

        user_prompt = EXPERIENCE_RELEVANCE_USER_PROMPT.format(
            job_title=job_title,
            job_responsibilities="\n".join(f"- {r}" for r in job_responsibilities),
            exp_title=exp_title or "Position",
            exp_company=exp_company or "Company",
            exp_bullets="\n".join(f"- {b}" for b in exp_bullets),
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=RELEVANCE_SYSTEM_INSTRUCTION,
                timeout_seconds=30,
            )

            score = int(parsed_dict.get("relevance_score", 50))
            score = max(0, min(100, score))
            result = {
                "relevance_score": score,
                "matched_responsibilities": parsed_dict.get("matched_responsibilities", []),
                "evidence_texts": parsed_dict.get("evidence_texts", []),
                "explanation": parsed_dict.get("explanation", ""),
            }
            RELEVANCE_CACHE[cache_key] = result
            return result
        except Exception as e:
            logger.warning(f"Experience relevance evaluation failed for '{exp_title}': {str(e)}")
            fallback = {
                "relevance_score": 50,
                "matched_responsibilities": [],
                "evidence_texts": [],
                "explanation": "Evaluated with default fallback relevance.",
            }
            return fallback

    def evaluate_project(
        self, job_requirements: List[str], project_name: str, project_tech: List[str], project_desc: str, project_bullets: List[str]
    ) -> Dict[str, Any]:
        """Evaluate single project entry relevance (0-100)."""
        raw_key = f"{project_name}||{' '.join(project_tech)}||{project_desc}||{' '.join(project_bullets)}"
        cache_key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

        if cache_key in RELEVANCE_CACHE:
            return RELEVANCE_CACHE[cache_key]

        user_prompt = PROJECT_RELEVANCE_USER_PROMPT.format(
            job_requirements="\n".join(f"- {r}" for r in job_requirements),
            project_name=project_name or "Project",
            project_tech=", ".join(project_tech),
            project_desc=project_desc or "",
            project_bullets="\n".join(f"- {b}" for b in project_bullets),
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=RELEVANCE_SYSTEM_INSTRUCTION,
                timeout_seconds=30,
            )

            score = int(parsed_dict.get("relevance_score", 50))
            score = max(0, min(100, score))
            result = {
                "relevance_score": score,
                "matched_skills": parsed_dict.get("matched_skills", []),
                "matched_responsibilities": parsed_dict.get("matched_responsibilities", []),
                "evidence_texts": parsed_dict.get("evidence_texts", []),
                "explanation": parsed_dict.get("explanation", ""),
            }
            RELEVANCE_CACHE[cache_key] = result
            return result
        except Exception as e:
            logger.warning(f"Project relevance evaluation failed for '{project_name}': {str(e)}")
            fallback = {
                "relevance_score": 50,
                "matched_skills": [],
                "matched_responsibilities": [],
                "evidence_texts": [],
                "explanation": "Evaluated with default fallback relevance.",
            }
            return fallback
