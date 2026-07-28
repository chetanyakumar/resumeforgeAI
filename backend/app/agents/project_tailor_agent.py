import json
import uuid
import logging
from typing import List, Dict, Any
from app.services.llm.factory import LLMFactory
from app.prompts.project_prompt import (
    PROJECT_TAILOR_SYSTEM_INSTRUCTION,
    PROJECT_TAILOR_USER_PROMPT,
)
from app.schemas.tailoring import TailoringSuggestion, EvidenceItem
from app.schemas.resume import Project

logger = logging.getLogger("resumeforge.agents.project_tailor")


class ProjectTailorAgent:
    """Agent that ranks projects by job relevance and sharpens bullet wording truthfully."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def tailor_projects(
        self,
        projects: List[Project],
        job_title: str,
        job_requirements: List[str],
    ) -> List[TailoringSuggestion]:
        """Generate project alignment suggestions."""
        suggestions = []
        if not projects:
            return suggestions

        projects_data = []
        for p in projects:
            projects_data.append({
                "name": p.name,
                "technologies": p.technologies,
                "description": p.description,
                "bullets": p.bullets,
            })

        user_prompt = PROJECT_TAILOR_USER_PROMPT.format(
            job_title=job_title or "Target Role",
            job_requirements=", ".join(job_requirements[:10]),
            projects_json=json.dumps(projects_data),
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=PROJECT_TAILOR_SYSTEM_INSTRUCTION,
                timeout_seconds=40,
            )

            tailored_projects = parsed_dict.get("tailored_projects", [])
            if isinstance(tailored_projects, list):
                for item in tailored_projects:
                    if isinstance(item, dict):
                        p_name = item.get("project_name", "")
                        orig_desc = item.get("original_description", "")
                        sug_desc = item.get("suggested_description", "")
                        reason = item.get("reason", "Optimized project description for target technical stack.")
                        kw_added = item.get("keywords_added", [])
                        raw_ev = item.get("evidence", [])

                        if orig_desc and sug_desc and orig_desc.strip() != sug_desc.strip():
                            evidence_items = []
                            if isinstance(raw_ev, list):
                                for ev in raw_ev:
                                    if isinstance(ev, str):
                                        evidence_items.append(EvidenceItem(section="projects", text=ev))

                            if not evidence_items:
                                evidence_items = [EvidenceItem(section="projects", text=orig_desc)]

                            suggestions.append(
                                TailoringSuggestion(
                                    change_id=f"change-proj-{uuid.uuid4().hex[:6]}",
                                    section="projects",
                                    original_text=orig_desc,
                                    suggested_text=sug_desc,
                                    reason=f"{p_name}: {reason}",
                                    keywords_added=kw_added if isinstance(kw_added, list) else [],
                                    evidence=evidence_items,
                                    verification_required=False,
                                    risk_level="low",
                                    status="pending",
                                )
                            )
            return suggestions

        except Exception as e:
            logger.warning(f"Project tailor agent failed: {str(e)}")
            return suggestions


project_tailor_agent = ProjectTailorAgent()
