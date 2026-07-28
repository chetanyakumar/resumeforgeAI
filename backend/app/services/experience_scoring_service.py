from typing import List, Tuple
from app.schemas.analysis import ExperienceRelevanceItem, MatchEvidence
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema
from app.agents.experience_relevance_agent import ExperienceRelevanceAgent


class ExperienceScoringService:
    """Service for calculating work experience relevance score (15% overall weight)."""

    def __init__(self, agent: ExperienceRelevanceAgent = None):
        self.agent = agent or ExperienceRelevanceAgent()

    def evaluate_all_experiences(
        self, parsed_resume: ParsedResume, job_analysis: JobAnalysisSchema
    ) -> Tuple[int, List[ExperienceRelevanceItem]]:
        """
        Evaluate each work experience entry against target job requirements.
        Returns tuple of (overall_experience_score, list_of_relevance_items).
        """
        experiences = parsed_resume.experience
        if not experiences or len(experiences) == 0:
            # If candidate has no work experience (e.g. student), return neutral score 40
            # rather than severe penalty, allowing project relevance to carry score
            return 40, []

        items: List[ExperienceRelevanceItem] = []
        total_score = 0

        job_title = job_analysis.job_title or "Position"
        job_resps = job_analysis.responsibilities or job_analysis.required_skills

        for exp in experiences:
            res = self.agent.evaluate_experience(
                job_title=job_title,
                job_responsibilities=job_resps,
                exp_title=exp.job_title or "",
                exp_company=exp.company or "",
                exp_bullets=exp.bullets,
            )

            rel_score = res["relevance_score"]
            total_score += rel_score

            evidence_items = [
                MatchEvidence(section="experience", text=txt)
                for txt in res.get("evidence_texts", [])
            ]

            items.append(
                ExperienceRelevanceItem(
                    job_title=exp.job_title,
                    company=exp.company,
                    relevance_score=rel_score,
                    matched_responsibilities=res.get("matched_responsibilities", []),
                    evidence=evidence_items,
                    explanation=res.get("explanation", ""),
                )
            )

        avg_score = int(round(total_score / len(experiences)))
        clamped_score = max(0, min(100, avg_score))
        return clamped_score, items


experience_scoring_service = ExperienceScoringService()
