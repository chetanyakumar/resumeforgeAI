from typing import Dict, Any, List
from app.schemas.analysis import StructureAnalysis
from app.schemas.resume import ParsedResume


class StructureScoringService:
    """Service for deterministically evaluating resume section completeness."""

    def evaluate_structure(self, parsed_resume: ParsedResume) -> StructureAnalysis:
        """
        Evaluate presence of critical and recommended resume sections.
        Rules:
        - Personal Information: Required (25 pts)
        - Skills: Required (25 pts)
        - Education: Required (20 pts)
        - Experience OR Projects: At least one required (20 pts)
        - Professional Summary: Recommended (10 pts)
        - Certifications / Achievements: Optional bonus completeness
        """
        present_sections: List[str] = []
        missing_recommended: List[str] = []
        critical_missing: List[str] = []
        suggestions: List[str] = []

        score = 0

        # 1. Personal Information (25 pts)
        p_info = parsed_resume.personal_information
        if p_info and (p_info.name or p_info.email or p_info.phone):
            present_sections.append("Personal Information")
            score += 25
        else:
            critical_missing.append("Personal Information")
            suggestions.append("Add clear contact details (Name, Email, Phone, Location) at the top of your resume.")

        # 2. Skills (25 pts)
        skills = parsed_resume.skills
        if (
            skills
            and (skills.technical or skills.tools or skills.soft_skills)
        ):
            present_sections.append("Skills")
            score += 25
        else:
            critical_missing.append("Skills")
            suggestions.append("Include a dedicated Skills section categorizing technical skills, tools, and soft skills.")

        # 3. Education (20 pts)
        if parsed_resume.education and len(parsed_resume.education) > 0:
            present_sections.append("Education")
            score += 20
        else:
            critical_missing.append("Education")
            suggestions.append("Include your degree, institution name, and graduation dates under Education.")

        # 4. Experience or Projects (20 pts)
        has_experience = bool(parsed_resume.experience and len(parsed_resume.experience) > 0)
        has_projects = bool(parsed_resume.projects and len(parsed_resume.projects) > 0)

        if has_experience:
            present_sections.append("Work Experience")
        if has_projects:
            present_sections.append("Projects")

        if has_experience or has_projects:
            score += 20
        else:
            critical_missing.append("Experience or Projects")
            suggestions.append("Add at least one Work Experience entry or technical Project demonstrating practical applications.")

        # 5. Professional Summary (10 pts)
        if parsed_resume.professional_summary and parsed_resume.professional_summary.strip():
            present_sections.append("Professional Summary")
            score += 10
        else:
            missing_recommended.append("Professional Summary")
            suggestions.append("Add a concise 2-3 sentence Professional Summary highlighting your core qualifications.")

        # 6. Optional Sections
        if parsed_resume.certifications and len(parsed_resume.certifications) > 0:
            present_sections.append("Certifications")
        if parsed_resume.achievements and len(parsed_resume.achievements) > 0:
            present_sections.append("Achievements")

        return StructureAnalysis(
            score=min(100, score),
            present_sections=present_sections,
            missing_recommended_sections=missing_recommended,
            critical_missing_sections=critical_missing,
            suggestions=suggestions,
        )


structure_scoring_service = StructureScoringService()
