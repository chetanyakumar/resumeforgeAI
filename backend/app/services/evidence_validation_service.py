import logging
from typing import List, Dict, Any
from app.schemas.resume import ParsedResume
from app.schemas.tailoring import TailoringSuggestion, EvidenceItem

logger = logging.getLogger("resumeforge.services.evidence_validation")


class EvidenceValidationService:
    """Service that verifies every suggestion contains valid, traceable ground-truth evidence in original resume."""

    def extract_all_resume_text(self, parsed_resume: ParsedResume) -> str:
        """Extract a consolidated raw text representation of the parsed resume."""
        parts = []
        if parsed_resume.professional_summary:
            parts.append(parsed_resume.professional_summary)
        
        # Skills
        parts.extend(parsed_resume.skills.technical)
        parts.extend(parsed_resume.skills.tools)
        parts.extend(parsed_resume.skills.soft_skills)

        # Experience
        for exp in parsed_resume.experience:
            if exp.job_title: parts.append(exp.job_title)
            if exp.company: parts.append(exp.company)
            parts.extend(exp.bullets)

        # Projects
        for proj in parsed_resume.projects:
            if proj.name: parts.append(proj.name)
            parts.extend(proj.technologies)
            if proj.description: parts.append(proj.description)
            parts.extend(proj.bullets)

        # Education & Certifications
        for edu in parsed_resume.education:
            if edu.degree: parts.append(edu.degree)
            if edu.institution: parts.append(edu.institution)
        for cert in parsed_resume.certifications:
            if cert.name: parts.append(cert.name)

        return " ".join(parts).lower()

    def validate_suggestion(self, suggestion: TailoringSuggestion, parsed_resume: ParsedResume) -> TailoringSuggestion:
        """
        Validate evidence presence and accuracy for a suggestion.
        If evidence is missing or cannot be traced back to original resume, mark verification_required=True.
        """
        full_resume_text = self.extract_all_resume_text(parsed_resume)

        # 1. Check if evidence list is present
        if not suggestion.evidence or len(suggestion.evidence) == 0:
            # Check if original_text itself serves as fallback evidence
            if suggestion.original_text and suggestion.original_text.lower() in full_resume_text:
                suggestion.evidence = [
                    EvidenceItem(section=suggestion.section, text=suggestion.original_text)
                ]
            else:
                suggestion.verification_required = True
                suggestion.risk_level = "high"
                suggestion.reason += " (Flagged: No direct evidence link found in original resume)."
                return suggestion

        # 2. Check if evidence text matches original resume content
        valid_evidence_found = False
        for ev in suggestion.evidence:
            ev_clean = ev.text.strip().lower()
            if not ev_clean:
                continue
            # Flexible snippet matching
            words = [w for w in ev_clean.split() if len(w) > 3]
            if not words or ev_clean in full_resume_text or any(w in full_resume_text for w in words[:3]):
                valid_evidence_found = True
                break

        if not valid_evidence_found:
            suggestion.verification_required = True
            suggestion.risk_level = "high"
            if "Unverified evidence" not in suggestion.reason:
                suggestion.reason += " (Verification Required: Suggestion evidence cannot be traced back to original resume text)."

        return suggestion


evidence_validation_service = EvidenceValidationService()
