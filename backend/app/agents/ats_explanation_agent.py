import json
import logging
from typing import Dict, Any, List
from app.services.llm.factory import LLMFactory
from app.prompts.ats_explanation_prompt import (
    ATS_EXPLANATION_SYSTEM_INSTRUCTION,
    ATS_EXPLANATION_USER_PROMPT,
)

logger = logging.getLogger("resumeforge.agents.explanation")


class ATSExplanationAgent:
    """Agent that synthesizes ATS scoring metrics into strengths & truthful priority improvements."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def generate_explanations(
        self,
        overall_score: int,
        rating: str,
        component_scores: Dict[str, int],
        missing_required_skills: List[str],
        missing_keywords: List[str],
        weak_bullets: List[str],
    ) -> Dict[str, List[str]]:
        """Generate strengths and priority recommendations."""
        user_prompt = ATS_EXPLANATION_USER_PROMPT.format(
            overall_score=overall_score,
            rating=rating,
            component_scores_json=json.dumps(component_scores),
            missing_required_skills_json=json.dumps(missing_required_skills[:10]),
            missing_keywords_json=json.dumps(missing_keywords[:10]),
            weak_bullets_json=json.dumps(weak_bullets[:5]),
        )

        try:
            parsed_dict, _ = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=ATS_EXPLANATION_SYSTEM_INSTRUCTION,
                timeout_seconds=30,
            )

            strengths = parsed_dict.get("strengths", [])
            improvements = parsed_dict.get("priority_improvements", [])

            return {
                "strengths": strengths if isinstance(strengths, list) else [],
                "priority_improvements": improvements if isinstance(improvements, list) else [],
            }
        except Exception as e:
            logger.warning(f"ATS explanation generation failed: {str(e)}")
            # Fallback deterministic recommendations if LLM call fails
            fallback_improvements = []
            if missing_required_skills:
                fallback_improvements.append(
                    f"Consider building experience or project evidence for required skills: {', '.join(missing_required_skills[:3])}."
                )
            if missing_keywords:
                fallback_improvements.append(
                    f"Naturally include verified target keywords like {', '.join(missing_keywords[:3])} if you possess experience in them."
                )
            if weak_bullets:
                fallback_improvements.append(
                    "Strengthen experience bullet points using active action verbs and measurable performance metrics."
                )

            return {
                "strengths": [
                    f"Overall ATS compatibility rating achieved: {rating} ({overall_score}/100)."
                ],
                "priority_improvements": fallback_improvements or ["Review resume layout and align experience with job requirements."],
            }
