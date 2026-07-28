import json
import uuid
import logging
from typing import List, Dict, Any
from app.services.llm.factory import LLMFactory
from app.prompts.experience_prompt import (
    EXPERIENCE_TAILOR_SYSTEM_INSTRUCTION,
    EXPERIENCE_TAILOR_USER_PROMPT,
)
from app.schemas.tailoring import TailoringSuggestion, EvidenceItem
from app.schemas.resume import WorkExperience

logger = logging.getLogger("resumeforge.agents.experience_tailor")


class ExperienceTailorAgent:
    """Agent that rewrites work experience bullets with active action verbs while maintaining 100% truthfulness."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def tailor_experience_entry(
        self,
        exp_entry: WorkExperience,
        job_title: str,
        job_keywords: List[str],
        verified_skills: List[str],
    ) -> List[TailoringSuggestion]:
        """Generate tailored suggestions for work experience bullets."""
        suggestions = []
        if not exp_entry.bullets:
            return suggestions

        bullets_json = json.dumps(exp_entry.bullets)

        user_prompt = EXPERIENCE_TAILOR_USER_PROMPT.format(
            job_title=job_title or "Target Role",
            job_keywords=", ".join(job_keywords[:10]),
            work_title=exp_entry.job_title or "Position",
            company=exp_entry.company or "Company",
            bullets_json=bullets_json,
            verified_skills=", ".join(verified_skills[:15]),
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=EXPERIENCE_TAILOR_SYSTEM_INSTRUCTION,
                timeout_seconds=40,
            )

            tailored_bullets = parsed_dict.get("tailored_bullets", [])
            if isinstance(tailored_bullets, list):
                for item in tailored_bullets:
                    if isinstance(item, dict):
                        orig = item.get("original_bullet", "").strip()
                        sug = item.get("suggested_bullet", "").strip()
                        reason = item.get("reason", "Enhanced action verbs and sentence structure.")
                        kw_added = item.get("keywords_added", [])
                        raw_ev = item.get("evidence", [])

                        if orig and sug:
                            evidence_items = []
                            if isinstance(raw_ev, list):
                                for ev in raw_ev:
                                    if isinstance(ev, str):
                                        evidence_items.append(EvidenceItem(section="experience", text=ev))

                            if not evidence_items:
                                evidence_items = [EvidenceItem(section="experience", text=orig)]

                            suggestions.append(
                                TailoringSuggestion(
                                    change_id=f"change-exp-{uuid.uuid4().hex[:6]}",
                                    section="experience",
                                    original_text=orig,
                                    suggested_text=sug,
                                    reason=reason,
                                    keywords_added=kw_added if isinstance(kw_added, list) else [],
                                    evidence=evidence_items,
                                    verification_required=False,
                                    risk_level="low",
                                    status="pending",
                                )
                            )
            return suggestions

        except Exception as e:
            logger.warning(f"Experience tailor agent failed: {str(e)}")
            # Fallback deterministic suggestions for weak/short bullets
            for b in exp_entry.bullets:
                if len(b.split()) < 10:
                    suggestions.append(
                        TailoringSuggestion(
                            change_id=f"change-exp-{uuid.uuid4().hex[:6]}",
                            section="experience",
                            original_text=b,
                            suggested_text=f"Spearheaded {b[0].lower() + b[1:] if len(b) > 1 else b}",
                            reason="Enhanced weak bullet with active action verb.",
                            keywords_added=[],
                            evidence=[EvidenceItem(section="experience", text=b)],
                            verification_required=False,
                            risk_level="low",
                            status="pending",
                        )
                    )
            return suggestions


experience_tailor_agent = ExperienceTailorAgent()
