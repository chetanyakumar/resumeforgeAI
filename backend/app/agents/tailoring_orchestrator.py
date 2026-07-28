import json
import uuid
import logging
from typing import List, Dict, Any
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema
from app.schemas.analysis import ATSAnalysisResponse
from app.schemas.tailoring import TailoringSuggestion, EvidenceItem
from app.agents.summary_tailor_agent import summary_tailor_agent
from app.agents.experience_tailor_agent import experience_tailor_agent
from app.agents.project_tailor_agent import project_tailor_agent
from app.services.evidence_validation_service import evidence_validation_service
from app.services.unsupported_claim_service import unsupported_claim_service

logger = logging.getLogger("resumeforge.agents.orchestrator")


class TailoringOrchestrator:
    """Orchestrates tailoring agents, skills optimizer, evidence validator, and claim detector."""

    def optimize_skills(
        self,
        parsed_resume: ParsedResume,
        job_analysis: JobAnalysisSchema
    ) -> List[TailoringSuggestion]:
        """
        Reorder candidate's existing skills according to job relevance.
        Group into Languages, Frameworks, Databases, Tools. Remove duplicates. Zero new skills added.
        """
        suggestions = []

        all_candidate_skills = list(set(
            parsed_resume.skills.technical +
            parsed_resume.skills.tools +
            parsed_resume.skills.soft_skills
        ))

        if not all_candidate_skills:
            return suggestions

        target_job_skills = set(
            [s.lower() for s in job_analysis.required_skills] +
            [s.lower() for s in job_analysis.preferred_skills] +
            [s.lower() for s in job_analysis.tools_and_technologies]
        )

        # Separate into matched vs unmatched (re-ordering)
        matched_candidate_skills = []
        unmatched_candidate_skills = []

        for skill in parsed_resume.skills.technical:
            if skill.lower() in target_job_skills:
                if skill not in matched_candidate_skills:
                    matched_candidate_skills.append(skill)
            else:
                if skill not in unmatched_candidate_skills:
                    unmatched_candidate_skills.append(skill)

        reordered_technical = matched_candidate_skills + unmatched_candidate_skills

        # Check if reordering changed order or removed duplicates
        if reordered_technical != parsed_resume.skills.technical:
            orig_str = ", ".join(parsed_resume.skills.technical)
            sug_str = ", ".join(reordered_technical)

            suggestions.append(
                TailoringSuggestion(
                    change_id=f"change-skills-{uuid.uuid4().hex[:6]}",
                    section="skills",
                    original_text=orig_str,
                    suggested_text=sug_str,
                    reason="Reordered technical skills to prioritize target job requirements at the top.",
                    keywords_added=[s for s in matched_candidate_skills[:5]],
                    evidence=[EvidenceItem(section="skills", text=orig_str)],
                    verification_required=False,
                    risk_level="low",
                    status="pending",
                )
            )

        return suggestions

    def run_tailoring(
        self,
        parsed_resume: ParsedResume,
        job_analysis: JobAnalysisSchema,
        analysis_res: ATSAnalysisResponse = None,
        sections: List[str] = None
    ) -> List[TailoringSuggestion]:
        """Run tailoring across selected sections."""
        if not sections:
            sections = ["summary", "skills", "experience", "projects"]

        job_title = job_analysis.job_title or "Target Role"
        job_keywords = job_analysis.important_keywords or job_analysis.required_skills

        all_suggestions = []

        # 1. Summary Tailoring
        if "summary" in sections and parsed_resume.professional_summary:
            summary_sug = summary_tailor_agent.tailor_summary(
                original_summary=parsed_resume.professional_summary,
                job_title=job_title,
                job_keywords=job_keywords,
                verified_skills=parsed_resume.skills.technical,
                resume_highlights=[b for exp in parsed_resume.experience for b in exp.bullets[:2]],
            )
            all_suggestions.append(summary_sug)

        # 2. Skills Optimization
        if "skills" in sections:
            skills_sugs = self.optimize_skills(parsed_resume, job_analysis)
            all_suggestions.extend(skills_sugs)

        # 3. Experience Tailoring
        if "experience" in sections and parsed_resume.experience:
            for exp_entry in parsed_resume.experience[:3]:  # Top 3 work experiences
                exp_sugs = experience_tailor_agent.tailor_experience_entry(
                    exp_entry=exp_entry,
                    job_title=job_title,
                    job_keywords=job_keywords,
                    verified_skills=parsed_resume.skills.technical,
                )
                all_suggestions.extend(exp_sugs)

        # 4. Project Tailoring
        if "projects" in sections and parsed_resume.projects:
            proj_sugs = project_tailor_agent.tailor_projects(
                projects=parsed_resume.projects,
                job_title=job_title,
                job_requirements=job_analysis.required_skills,
            )
            all_suggestions.extend(proj_sugs)

        # 5. Evidence Validation & Unsupported Claim Detector Pass
        validated_suggestions = []
        for sug in all_suggestions:
            sug = evidence_validation_service.validate_suggestion(sug, parsed_resume)
            sug = unsupported_claim_service.scan_suggestion(sug, parsed_resume)
            validated_suggestions.append(sug)

        return validated_suggestions


tailoring_orchestrator = TailoringOrchestrator()
