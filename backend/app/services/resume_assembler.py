import json
import logging
from typing import List, Dict, Any
from app.schemas.resume import ParsedResume, WorkExperience, Project
from app.schemas.tailoring import TailoringSuggestion

logger = logging.getLogger("resumeforge.services.resume_assembler")


class ResumeAssembler:
    """Assembles final tailored ParsedResume JSON from original ParsedResume and accepted suggestions."""

    def assemble_final_resume(
        self,
        original_resume: ParsedResume,
        suggestions: List[TailoringSuggestion]
    ) -> ParsedResume:
        """Construct new ParsedResume incorporating only accepted (or edited) suggestions."""
        # Deep copy original resume via model_dump / model_validate
        tailored_data = original_resume.model_dump()
        tailored_resume = ParsedResume(**tailored_data)

        # Filter active suggestions (accepted or edited)
        active_suggestions = [
            s for s in suggestions if s.status in ("accepted", "edited")
        ]

        for sug in active_suggestions:
            target_text = sug.edited_text if sug.status == "edited" and sug.edited_text else sug.suggested_text

            if sug.section == "summary":
                tailored_resume.professional_summary = target_text

            elif sug.section == "skills":
                # Check if target_text is a JSON string of skill lists or line separated
                try:
                    skills_dict = json.loads(target_text)
                    if isinstance(skills_dict, dict):
                        if "technical" in skills_dict:
                            tailored_resume.skills.technical = skills_dict["technical"]
                        if "tools" in skills_dict:
                            tailored_resume.skills.tools = skills_dict["tools"]
                        if "soft_skills" in skills_dict:
                            tailored_resume.skills.soft_skills = skills_dict["soft_skills"]
                except Exception:
                    # If not JSON, append or update technical skills list
                    new_skills = [s.strip() for s in target_text.split(",") if s.strip()]
                    if new_skills:
                        tailored_resume.skills.technical = new_skills

            elif sug.section == "experience":
                # Find matching experience bullet and replace it
                replaced = False
                for exp in tailored_resume.experience:
                    for idx, bullet in enumerate(exp.bullets):
                        if bullet.strip() == sug.original_text.strip() or sug.original_text.strip() in bullet:
                            exp.bullets[idx] = target_text
                            replaced = True
                            break
                    if replaced:
                        break

            elif sug.section == "projects":
                # Find matching project bullet or description and replace it
                replaced = False
                for proj in tailored_resume.projects:
                    if proj.description and (proj.description.strip() == sug.original_text.strip() or sug.original_text.strip() in proj.description):
                        proj.description = target_text
                        replaced = True
                        break
                    for idx, bullet in enumerate(proj.bullets):
                        if bullet.strip() == sug.original_text.strip() or sug.original_text.strip() in bullet:
                            proj.bullets[idx] = target_text
                            replaced = True
                            break
                    if replaced:
                        break

        return tailored_resume


resume_assembler = ResumeAssembler()
