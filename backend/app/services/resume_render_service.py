import logging
from typing import Dict, Any
from app.schemas.resume import ParsedResume
from app.services.template_engine import template_engine

logger = logging.getLogger("resumeforge.services.resume_render")


class ResumeRenderService:
    """Prepares template context data and renders HTML representations of resumes."""

    def prepare_context(self, resume_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format raw or ParsedResume dict into flat Jinja2 context variables."""
        p_info = resume_data.get("personal_information", {}) or {}
        skills = resume_data.get("skills", {}) or {}
        
        if isinstance(skills, list):
            tech_skills = skills
            tools_list = []
        elif isinstance(skills, dict):
            tech_skills = skills.get("technical", [])
            tools_list = skills.get("tools", [])
        else:
            tech_skills = []
            tools_list = []

        return {
            "candidate_name": p_info.get("name") or "Candidate Name",
            "email": p_info.get("email"),
            "phone": p_info.get("phone"),
            "location": p_info.get("location"),
            "linkedin": p_info.get("linkedin"),
            "github": p_info.get("github"),
            "summary": resume_data.get("professional_summary"),
            "technical_skills": tech_skills,
            "tools": tools_list,
            "experience": resume_data.get("experience", []),
            "projects": resume_data.get("projects", []),
            "education": resume_data.get("education", []),
            "certifications": resume_data.get("certifications", []),
        }

    def render_resume_html(self, resume_data: Dict[str, Any], template_name: str = "modern") -> str:
        """Render resume data into target template HTML string."""
        context = self.prepare_context(resume_data)
        return template_engine.render_template(template_name, context)


resume_render_service = ResumeRenderService()
