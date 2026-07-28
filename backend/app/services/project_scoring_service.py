from typing import List, Tuple
from app.schemas.analysis import ProjectRelevanceItem, MatchEvidence
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema
from app.agents.experience_relevance_agent import ExperienceRelevanceAgent


class ProjectScoringService:
    """Service for calculating project relevance score (10% overall weight)."""

    def __init__(self, agent: ExperienceRelevanceAgent = None):
        self.agent = agent or ExperienceRelevanceAgent()

    def evaluate_all_projects(
        self, parsed_resume: ParsedResume, job_analysis: JobAnalysisSchema
    ) -> Tuple[int, List[ProjectRelevanceItem]]:
        """
        Evaluate project entries against target job requirements.
        Returns tuple of (overall_project_score, list_of_project_items).
        """
        projects = parsed_resume.projects
        if not projects or len(projects) == 0:
            # Neutral score if no projects listed
            return 50, []

        items: List[ProjectRelevanceItem] = []
        total_score = 0
        job_reqs = job_analysis.required_skills + job_analysis.tools_and_technologies

        for proj in projects:
            res = self.agent.evaluate_project(
                job_requirements=job_reqs,
                project_name=proj.name or "",
                project_tech=proj.technologies,
                project_desc=proj.description or "",
                project_bullets=proj.bullets,
            )

            rel_score = res["relevance_score"]
            total_score += rel_score

            evidence_items = [
                MatchEvidence(section="projects", text=txt)
                for txt in res.get("evidence_texts", [])
            ]

            items.append(
                ProjectRelevanceItem(
                    project_name=proj.name,
                    relevance_score=rel_score,
                    matched_skills=res.get("matched_skills", []),
                    matched_responsibilities=res.get("matched_responsibilities", []),
                    evidence=evidence_items,
                    explanation=res.get("explanation", ""),
                )
            )

        avg_score = int(round(total_score / len(projects)))
        clamped_score = max(0, min(100, avg_score))
        return clamped_score, items


project_scoring_service = ProjectScoringService()
