import hashlib
import logging
from typing import Dict, Any, Optional
from app.core.config import settings
from app.services.llm.factory import LLMFactory
from app.prompts.semantic_skill_match_prompt import (
    SEMANTIC_SKILL_SYSTEM_INSTRUCTION,
    SEMANTIC_SKILL_USER_PROMPT,
)

logger = logging.getLogger("resumeforge.agents.semantic")

# In-memory cache for semantic match evaluations
SEMANTIC_CACHE: Dict[str, Dict[str, Any]] = {}


class SemanticMatchAgent:
    """Agent that uses LLM to evaluate semantic equivalence between job skill and resume text."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)
        self.confidence_threshold = getattr(settings, "SEMANTIC_MATCH_THRESHOLD", 0.78)

    def match_skill_semantic(self, job_skill: str, evidence_snippets: str) -> Optional[Dict[str, Any]]:
        """
        Evaluate semantic equivalence of candidate resume evidence against job skill.
        Returns result dictionary if match confidence >= threshold, else None.
        """
        if not job_skill or not evidence_snippets:
            return None

        # Generate cache key from input hash
        raw_key = f"{job_skill.strip().lower()}||{evidence_snippets.strip().lower()}"
        cache_key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

        if cache_key in SEMANTIC_CACHE:
            return SEMANTIC_CACHE[cache_key]

        user_prompt = SEMANTIC_SKILL_USER_PROMPT.format(
            job_skill=job_skill,
            resume_evidence_snippets=evidence_snippets,
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=SEMANTIC_SKILL_SYSTEM_INSTRUCTION,
                timeout_seconds=30,
            )

            is_match = parsed_dict.get("is_match", False)
            confidence = float(parsed_dict.get("confidence", 0.0))

            if is_match and confidence >= self.confidence_threshold:
                result = {
                    "matched": True,
                    "confidence": confidence,
                    "matched_resume_text": parsed_dict.get("matched_resume_text", ""),
                    "section": parsed_dict.get("section", "experience"),
                    "match_type": "semantic",
                    "explanation": parsed_dict.get("explanation", ""),
                }
                SEMANTIC_CACHE[cache_key] = result
                return result

            # Below threshold or not a match
            SEMANTIC_CACHE[cache_key] = None
            return None

        except Exception as e:
            logger.warning(f"Semantic skill match evaluation failed for '{job_skill}': {str(e)}")
            return None
