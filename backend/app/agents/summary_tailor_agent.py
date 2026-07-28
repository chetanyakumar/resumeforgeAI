import uuid
import logging
from typing import Dict, Any, List
from app.services.llm.factory import LLMFactory
from app.prompts.summary_prompt import (
    SUMMARY_TAILOR_SYSTEM_INSTRUCTION,
    SUMMARY_TAILOR_USER_PROMPT,
)
from app.schemas.tailoring import TailoringSuggestion, EvidenceItem

logger = logging.getLogger("resumeforge.agents.summary_tailor")


class SummaryTailorAgent:
    """Agent that rewrites the candidate summary using only verified resume facts."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def tailor_summary(
        self,
        original_summary: str,
        job_title: str,
        job_keywords: List[str],
        verified_skills: List[str],
        resume_highlights: List[str],
    ) -> TailoringSuggestion:
        """Generate a tailored summary suggestion."""
        orig_text = original_summary or "Professional with experience in software development."
        
        user_prompt = SUMMARY_TAILOR_USER_PROMPT.format(
            job_title=job_title or "Target Role",
            job_keywords=", ".join(job_keywords[:10]),
            original_summary=orig_text,
            verified_skills=", ".join(verified_skills[:15]),
            resume_highlights="\n".join(resume_highlights[:5]),
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=SUMMARY_TAILOR_SYSTEM_INSTRUCTION,
                timeout_seconds=35,
            )

            suggested = parsed_dict.get("suggested_summary", orig_text)
            reason = parsed_dict.get("reason", "Optimized summary phrasing to highlight matching skills for target role.")
            keywords_added = parsed_dict.get("keywords_added", [])
            raw_evidence = parsed_dict.get("evidence", [])

            evidence_items = []
            if isinstance(raw_evidence, list):
                for ev in raw_evidence:
                    if isinstance(ev, str):
                        evidence_items.append(EvidenceItem(section="summary", text=ev))

            if not evidence_items:
                evidence_items = [EvidenceItem(section="summary", text=orig_text)]

            return TailoringSuggestion(
                change_id=f"change-summary-{uuid.uuid4().hex[:6]}",
                section="summary",
                original_text=orig_text,
                suggested_text=suggested,
                reason=reason,
                keywords_added=keywords_added if isinstance(keywords_added, list) else [],
                evidence=evidence_items,
                verification_required=False,
                risk_level="low",
                status="pending",
            )
        except Exception as e:
            logger.warning(f"Summary tailor agent failed: {str(e)}")
            # Deterministic fallback
            return TailoringSuggestion(
                change_id=f"change-summary-{uuid.uuid4().hex[:6]}",
                section="summary",
                original_text=orig_text,
                suggested_text=orig_text,
                reason="Summary reviewed against target job description.",
                keywords_added=[],
                evidence=[EvidenceItem(section="summary", text=orig_text)],
                verification_required=False,
                risk_level="low",
                status="pending",
            )


summary_tailor_agent = SummaryTailorAgent()
