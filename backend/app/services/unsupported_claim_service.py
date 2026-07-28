import re
import logging
from typing import List, Set, Tuple
from app.schemas.resume import ParsedResume
from app.schemas.tailoring import TailoringSuggestion

logger = logging.getLogger("resumeforge.services.unsupported_claim")

# Common tech/framework/cloud terms to monitor for unauthorized insertion
KNOWN_TECH_TERMS = {
    "aws", "azure", "gcp", "docker", "kubernetes", "k8s", "postgresql", "postgres",
    "mysql", "mongodb", "redis", "kafka", "graphql", "react", "vue", "angular",
    "next.js", "node.js", "express", "fastapi", "django", "flask", "spring", "spark",
    "hadoop", "terraform", "jenkins", "gitlab", "github actions", "elasticsearch",
    "dynamodb", "snowflake", "databricks", "ci/cd", "microservices", "typescript"
}


class UnsupportedClaimService:
    """Service to detect newly introduced unverified metrics, percentages, tech, or entities."""

    def extract_percentages(self, text: str) -> Set[str]:
        """Extract percentage patterns e.g. 20%, 50.5%."""
        return set(re.findall(r'\b\d+(?:\.\d+)?%\b', text))

    def extract_metrics_and_numbers(self, text: str) -> Set[str]:
        """Extract numbers, dollar amounts, metric expressions."""
        matches = re.findall(r'(?:\$\d+(?:\.\d+)?[kMmbB]?|\b\d+(?:\.\d+)?[kMmbB]?\s*(?:users|clients|requests|qps|rps|ms|seconds|hrs|hours|team|members)?)\b', text, re.IGNORECASE)
        # Filter out trivial 1-2 digit standalone numbers if they look like plain bullet counters
        filtered = set()
        for m in matches:
            m_str = m.strip().lower()
            if m_str and not (m_str.isdigit() and int(m_str) < 10):
                filtered.add(m_str)
        return filtered

    def extract_tech_keywords(self, text: str) -> Set[str]:
        """Extract recognizable technology keywords from text."""
        text_lower = text.lower()
        found = set()
        for tech in KNOWN_TECH_TERMS:
            if re.search(r'\b' + re.escape(tech) + r'\b', text_lower):
                found.add(tech)
        return found

    def check_unsupported_claims(
        self,
        original_text: str,
        suggested_text: str,
        parsed_resume: ParsedResume
    ) -> Tuple[bool, str, List[str]]:
        """
        Compare suggested_text against original_text & full parsed resume.
        Returns: (verification_required: bool, risk_level: str, flags: List[str])
        """
        flags = []
        original_combined = (original_text + " " + self._get_full_resume_text(parsed_resume)).lower()
        suggested_lower = suggested_text.lower()

        # 1. Detect New Percentages
        orig_percents = self.extract_percentages(original_combined)
        sug_percents = self.extract_percentages(suggested_text)
        new_percents = sug_percents - orig_percents
        if new_percents:
            flags.append(f"New percentage metric introduced: {', '.join(new_percents)}")

        # 2. Detect New Metrics/Numbers
        orig_metrics = self.extract_metrics_and_numbers(original_combined)
        sug_metrics = self.extract_metrics_and_numbers(suggested_text)
        new_metrics = sug_metrics - orig_metrics
        if new_metrics:
            flags.append(f"New unverified metric/count introduced: {', '.join(new_metrics)}")

        # 3. Detect New Technologies not present anywhere in original resume
        orig_tech = self.extract_tech_keywords(original_combined)
        sug_tech = self.extract_tech_keywords(suggested_text)
        new_tech = sug_tech - orig_tech
        if new_tech:
            flags.append(f"New unsupported technology added: {', '.join(new_tech)}")

        # 4. Check for user phrases ("users", "active users")
        if ("user" in suggested_lower or "active users" in suggested_lower) and ("user" not in original_combined):
            flags.append("Unsupported claim regarding users/active users introduced.")

        if flags:
            return True, "high", flags
        return False, "low", []

    def _get_full_resume_text(self, parsed_resume: ParsedResume) -> str:
        parts = []
        if parsed_resume.professional_summary:
            parts.append(parsed_resume.professional_summary)
        parts.extend(parsed_resume.skills.technical)
        parts.extend(parsed_resume.skills.tools)
        for exp in parsed_resume.experience:
            parts.extend(exp.bullets)
        for proj in parsed_resume.projects:
            parts.extend(proj.technologies)
            parts.extend(proj.bullets)
            if proj.description: parts.append(proj.description)
        return " ".join(parts)

    def scan_suggestion(self, suggestion: TailoringSuggestion, parsed_resume: ParsedResume) -> TailoringSuggestion:
        """Scan a tailoring suggestion and update risk & verification flags if unsupported claims detected."""
        target_text = suggestion.edited_text if suggestion.status == "edited" and suggestion.edited_text else suggestion.suggested_text
        
        verification_required, risk, flags = self.check_unsupported_claims(
            original_text=suggestion.original_text,
            suggested_text=target_text,
            parsed_resume=parsed_resume
        )

        if verification_required:
            suggestion.verification_required = True
            suggestion.risk_level = "high"
            reason_suffix = " | Unverified claims detected: " + "; ".join(flags)
            if reason_suffix not in suggestion.reason:
                suggestion.reason += reason_suffix
        elif suggestion.risk_level != "high":
            suggestion.risk_level = "low"

        return suggestion


unsupported_claim_service = UnsupportedClaimService()
