import re
from typing import List, Set, Tuple
from app.schemas.analysis import ImpactAnalysis
from app.schemas.resume import ParsedResume

# Action verbs list
ACTION_VERBS: Set[str] = {
    "built", "developed", "implemented", "designed", "created", "optimized",
    "improved", "integrated", "automated", "deployed", "analyzed", "managed",
    "led", "reduced", "increased", "delivered", "architected", "refactored",
    "scaled", "spearheaded", "engineered", "accelerated", "established",
    "orchestrated", "transformed", "streamlined", "migrated", "modernized",
}

# Regex patterns for measurable metric impact
METRIC_PATTERNS = [
    r"\d+%",                            # Percentages e.g. 30%, 82%
    r"\d+\s*percent",                    # e.g. 50 percent
    r"\d+\s*x\b",                        # e.g. 3x speedup
    r"\$\d+",                            # Dollar amounts e.g. $10k
    r"\b\d+k\b",                         # e.g. 10k users
    r"\b\d+m\b",                         # e.g. 1M requests
    r"\b\d+\s*users?\b",                 # e.g. 500 users
    r"\b\d+\s*customers?\b",             # e.g. 100 customers
    r"\b\d+\s*ms\b",                     # e.g. 200 ms latency
    r"\b\d+\s*seconds?\b",               # e.g. 2 seconds
    r"\b\d+\s*hours?\b",                 # e.g. 5 hours saved
    r"\b\d+\s*apis?\b",                  # e.g. 12 APIs
    r"\b\d+\s*endpoints?\b",             # e.g. 8 endpoints
    r"\b\d+\s*records?\b",               # e.g. 10000 records
    r"\b\d+\s*microservices?\b",         # e.g. 4 microservices
]


class ImpactScoringService:
    """Service for analyzing action verb usage and numerical measurable impact in bullet points."""

    def evaluate_impact(self, parsed_resume: ParsedResume) -> ImpactAnalysis:
        """
        Scan all bullet points from experience and projects.
        Calculate action verb score and metric impact score.
        """
        bullets = self._extract_all_bullets(parsed_resume)
        total_bullets = len(bullets)

        if total_bullets == 0:
            return ImpactAnalysis(
                score=50,
                total_bullets=0,
                bullets_with_action_verbs=0,
                bullets_with_metrics=0,
                bullets_without_metrics=0,
                weak_bullets=[],
                metric_examples=[],
                improvement_opportunities=[
                    "Add detailed bullet points to your work experience and projects detailing your technical actions and quantifiable outcomes."
                ],
            )

        bullets_with_verbs = 0
        bullets_with_metrics = 0
        weak_bullets: List[str] = []
        metric_examples: List[str] = []

        for bullet in bullets:
            b_clean = bullet.strip().lower()
            words = b_clean.split()
            first_word = words[0].strip(".,!?:;") if words else ""

            # Check action verb (especially at start of bullet)
            has_verb = first_word in ACTION_VERBS or any(v in b_clean for v in ACTION_VERBS)
            if has_verb:
                bullets_with_verbs += 1

            # Check measurable metric pattern
            has_metric = any(re.search(pat, b_clean, re.IGNORECASE) for pat in METRIC_PATTERNS)
            if has_metric:
                bullets_with_metrics += 1
                metric_examples.append(bullet.strip())
            else:
                if len(weak_bullets) < 5:
                    weak_bullets.append(bullet.strip())

        verb_pct = (bullets_with_verbs / total_bullets) * 100
        metric_pct = (bullets_with_metrics / total_bullets) * 100

        # Weighted impact score: 50% action verb coverage + 50% metric coverage
        score = int(round((verb_pct * 0.5) + (metric_pct * 0.5)))
        score = max(0, min(100, score))

        opportunities: List[str] = []
        if verb_pct < 70:
            opportunities.append("Begin more bullet points with strong action verbs (e.g. Architected, Developed, Optimized).")
        if metric_pct < 40:
            opportunities.append("Quantify your achievements with measurable results (e.g., %, time saved, user count, API response time).")

        return ImpactAnalysis(
            score=score,
            total_bullets=total_bullets,
            bullets_with_action_verbs=bullets_with_verbs,
            bullets_with_metrics=bullets_with_metrics,
            bullets_without_metrics=total_bullets - bullets_with_metrics,
            weak_bullets=weak_bullets,
            metric_examples=metric_examples[:5],
            improvement_opportunities=opportunities,
        )

    def _extract_all_bullets(self, parsed_resume: ParsedResume) -> List[str]:
        """Collect all bullets from experience and projects."""
        bullets = []
        for exp in parsed_resume.experience:
            bullets.extend(exp.bullets)
        for proj in parsed_resume.projects:
            bullets.extend(proj.bullets)
        return bullets


impact_scoring_service = ImpactScoringService()
