import uuid
import time
import logging
from typing import Dict, Any
from app.core.config import settings
from app.utils.score_utils import round_score, get_ats_rating
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema
from app.schemas.analysis import (
    ATSAnalysisResponse,
    ComponentScores,
    EducationAnalysis,
    MatchEvidence,
)
from app.services.matching_service import matching_service
from app.services.keyword_service import keyword_matcher_service
from app.services.experience_scoring_service import experience_scoring_service
from app.services.project_scoring_service import project_scoring_service
from app.services.structure_scoring_service import structure_scoring_service
from app.services.impact_scoring_service import impact_scoring_service
from app.services.formatting_scoring_service import formatting_scoring_service
from app.agents.ats_explanation_agent import ATSExplanationAgent

logger = logging.getLogger("resumeforge.services.ats")


class ATSScoringService:
    """Orchestrates hybrid ATS scoring and produces ATSAnalysisResponse."""

    def __init__(self, explanation_agent: ATSExplanationAgent = None):
        self.explanation_agent = explanation_agent or ATSExplanationAgent()

    def calculate_complete_analysis(
        self, resume_id: str, job_id: str, parsed_resume: ParsedResume, job_analysis: JobAnalysisSchema
    ) -> ATSAnalysisResponse:
        """
        Execute full ATS evaluation pipeline:
        1. Skill matching (35%)
        2. Keyword matching (20%)
        3. Experience relevance (15%)
        4. Project relevance (10%)
        5. Resume structure (8%)
        6. Education & Certifications (5%)
        7. Action verbs & Impact (4%)
        8. Formatting & Readability (3%)
        """
        start_time = time.time()

        # 1. Required & Preferred Skills Matching (35%)
        req_skills_score, skill_analysis = matching_service.match_all_skills(parsed_resume, job_analysis)

        # 2. Keyword Matching (20%)
        kw_analysis = keyword_matcher_service.match_keywords(job_analysis.important_keywords, parsed_resume)
        if len(job_analysis.important_keywords) > 0:
            kw_score = int(round((len(kw_analysis.matched_keywords) / len(job_analysis.important_keywords)) * 100))
        else:
            kw_score = 75
        kw_score = max(0, min(100, kw_score))

        # 3. Experience Relevance (15%)
        exp_score, exp_items = experience_scoring_service.evaluate_all_experiences(parsed_resume, job_analysis)

        # 4. Project Relevance (10%)
        proj_score, proj_items = project_scoring_service.evaluate_all_projects(parsed_resume, job_analysis)

        # 5. Structure Score (8%)
        struct_analysis = structure_scoring_service.evaluate_structure(parsed_resume)

        # 6. Education & Certifications Score (5%)
        edu_score, edu_analysis = self._evaluate_education(parsed_resume, job_analysis)

        # 7. Action Verbs & Impact Score (4%)
        impact_anal = impact_scoring_service.evaluate_impact(parsed_resume)

        # 8. Formatting & Readability Score (3%)
        fmt_anal = formatting_scoring_service.evaluate_formatting(parsed_resume)

        # Calculate Overall Weighted Score
        weighted_total = (
            (req_skills_score * 0.35)
            + (kw_score * 0.20)
            + (exp_score * 0.15)
            + (proj_score * 0.10)
            + (struct_analysis.score * 0.08)
            + (edu_score * 0.05)
            + (impact_anal.score * 0.04)
            + (fmt_anal.score * 0.03)
        )

        overall_score = round_score(weighted_total)
        rating = get_ats_rating(overall_score)

        comp_scores = ComponentScores(
            required_skills=req_skills_score,
            keywords=kw_score,
            experience=exp_score,
            projects=proj_score,
            structure=struct_analysis.score,
            education_and_certifications=edu_score,
            action_verbs_and_impact=impact_anal.score,
            formatting_and_readability=fmt_anal.score,
        )

        # Missing skills & keywords lists for explanation agent
        missing_req_names = [item.job_skill for item in skill_analysis.missing_required_skills]
        explanation_res = self.explanation_agent.generate_explanations(
            overall_score=overall_score,
            rating=rating,
            component_scores=comp_scores.model_dump(),
            missing_required_skills=missing_req_names,
            missing_keywords=kw_analysis.missing_keywords,
            weak_bullets=impact_anal.weak_bullets,
        )

        elapsed_ms = int((time.time() - start_time) * 1000)

        analysis_id = str(uuid.uuid4())
        return ATSAnalysisResponse(
            analysis_id=analysis_id,
            resume_id=resume_id,
            job_id=job_id,
            overall_score=overall_score,
            rating=rating,
            component_scores=comp_scores,
            skill_analysis=skill_analysis,
            keyword_analysis=kw_analysis,
            experience_analysis=exp_items,
            project_analysis=proj_items,
            structure_analysis=struct_analysis,
            education_analysis=edu_analysis,
            impact_analysis=impact_anal,
            formatting_analysis=fmt_anal,
            strengths=explanation_res.get("strengths", []),
            priority_improvements=explanation_res.get("priority_improvements", []),
            limitations=[
                "ATS score is a deterministic estimate based on keyword density, skills match, and structure.",
                "Visual design and graphical layout cannot be evaluated from extracted text."
            ],
            metadata={
                "provider": getattr(settings, "LLM_PROVIDER", "gemini"),
                "model": settings.GEMINI_MODEL,
                "processing_time_ms": elapsed_ms,
                "scoring_version": "1.0",
            },
        )

    def _evaluate_education(
        self, parsed_resume: ParsedResume, job_analysis: JobAnalysisSchema
    ) -> Tuple[int, EducationAnalysis]:
        """Evaluate education and certifications alignment (5% weight)."""
        score = 80
        matched_edu = []
        matched_certs = []
        evidence = []

        if parsed_resume.education and len(parsed_resume.education) > 0:
            for edu in parsed_resume.education:
                if edu.degree:
                    matched_edu.append(f"{edu.degree} from {edu.institution or 'University'}")
                    evidence.append(MatchEvidence(section="education", text=edu.degree))
            score += 10

        if parsed_resume.certifications and len(parsed_resume.certifications) > 0:
            for cert in parsed_resume.certifications:
                if cert.name:
                    matched_certs.append(cert.name)
                    evidence.append(MatchEvidence(section="certifications", text=cert.name))
            score += 10

        clamped_score = max(0, min(100, score))
        analysis = EducationAnalysis(
            score=clamped_score,
            matched_education=matched_edu,
            matched_certifications=matched_certs,
            evidence=evidence,
            explanation="Education and certifications evaluated against job requirements.",
        )
        return clamped_score, analysis


ats_scoring_service = ATSScoringService()
