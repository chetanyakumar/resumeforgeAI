from typing import Dict, List, Set
from app.utils.text_normalizer import normalize_text

# Configurable Skill Alias Registry
SKILL_ALIASES: Dict[str, List[str]] = {
    "javascript": ["js", "ecmascript"],
    "typescript": ["ts"],
    "react": ["react.js", "reactjs"],
    "next.js": ["nextjs", "next js"],
    "node.js": ["nodejs", "node js"],
    "postgresql": ["postgres", "postgre sql"],
    "mongodb": ["mongo db"],
    "fastapi": ["fast api"],
    "rest api": ["restful api", "rest apis", "restful apis", "restful web services"],
    "machine learning": ["ml"],
    "artificial intelligence": ["ai"],
    "continuous integration": ["ci"],
    "continuous deployment": ["cd"],
    "ci/cd": ["ci cd", "continuous integration and deployment", "continuous integration/continuous deployment"],
    "docker": ["docker container", "docker containers"],
    "kubernetes": ["k8s"],
    "amazon web services": ["aws"],
    "google cloud platform": ["gcp"],
    "user interface": ["ui"],
    "user experience": ["ux"],
}


class SkillNormalizer:
    """Service for normalizing skills, managing aliases, and comparing equivalences."""

    def __init__(self, alias_map: Dict[str, List[str]] = None):
        self.alias_map = alias_map or SKILL_ALIASES
        self._reverse_map: Dict[str, str] = {}
        self._build_reverse_map()

    def _build_reverse_map(self):
        """Build bidirectional lookup from alias to canonical name."""
        for canonical, aliases in self.alias_map.items():
            norm_canonical = normalize_text(canonical)
            self._reverse_map[norm_canonical] = norm_canonical
            for alias in aliases:
                norm_alias = normalize_text(alias)
                self._reverse_map[norm_alias] = norm_canonical

    def normalize(self, skill: str) -> str:
        """Return normalized lowercase string."""
        return normalize_text(skill)

    def get_canonical(self, skill: str) -> str:
        """Get canonical representation of a skill if registered in alias map."""
        norm = self.normalize(skill)
        return self._reverse_map.get(norm, norm)

    def are_aliases(self, skill_a: str, skill_b: str) -> bool:
        """
        Check if two skills are exact aliases of each other.
        Strictly enforces that broad and narrow technologies are NOT treated as identical
        (e.g., Python != Django, React != Next.js, AWS != Docker).
        """
        if not skill_a or not skill_b:
            return False

        norm_a = self.normalize(skill_a)
        norm_b = self.normalize(skill_b)

        if norm_a == norm_b:
            return True

        canonical_a = self._reverse_map.get(norm_a)
        canonical_b = self._reverse_map.get(norm_b)

        if canonical_a and canonical_b and canonical_a == canonical_b:
            return True

        return False


skill_normalizer = SkillNormalizer()
