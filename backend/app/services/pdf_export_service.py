import io
import logging
from typing import Dict, Any
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    KeepTogether,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

logger = logging.getLogger("resumeforge.services.pdf_export")


class PDFExportService:
    """Generates high-quality, ATS-friendly A4 PDFs with ReportLab."""

    def generate_pdf_bytes(self, resume_data: Dict[str, Any], template_name: str = "modern") -> bytes:
        """Construct ATS-safe PDF document in-memory and return raw bytes."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=36,
        )

        styles = getSampleStyleSheet()
        
        # Color palettes based on template
        primary_color = colors.HexColor("#6d28d9") if template_name == "modern" else (
            colors.HexColor("#1e3a8a") if template_name == "professional" else (
                colors.HexColor("#1a0dab") if template_name == "faang" else colors.HexColor("#000000")
            )
        )

        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#0f172a"),
            alignment=TA_CENTER if template_name in ("professional", "ats", "faang") else TA_LEFT,
            spaceAfter=4,
        )

        contact_style = ParagraphStyle(
            "ContactInfo",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#475569"),
            alignment=TA_CENTER if template_name in ("professional", "ats", "faang") else TA_LEFT,
            spaceAfter=12,
        )

        section_hdr_style = ParagraphStyle(
            "SectionHdr",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=primary_color,
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True,
        )

        body_style = ParagraphStyle(
            "BodyTextCustom",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.8,
            leading=13.5,
            textColor=colors.HexColor("#334155"),
            spaceAfter=4,
        )

        bullet_style = ParagraphStyle(
            "BulletCustom",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.8,
            leading=13.5,
            textColor=colors.HexColor("#334155"),
            leftIndent=14,
            firstLineIndent=-10,
            spaceAfter=2,
        )

        story = []

        p_info = resume_data.get("personal_information", {}) or {}
        candidate_name = p_info.get("name") or "Candidate Name"
        
        contact_parts = []
        if p_info.get("email"): contact_parts.append(p_info["email"])
        if p_info.get("phone"): contact_parts.append(p_info["phone"])
        if p_info.get("location"): contact_parts.append(p_info["location"])
        if p_info.get("linkedin"): contact_parts.append(p_info["linkedin"])
        if p_info.get("github"): contact_parts.append(p_info["github"])

        story.append(Paragraph(candidate_name, title_style))
        if contact_parts:
            story.append(Paragraph(" • ".join(contact_parts), contact_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=primary_color, spaceAfter=10))

        # Professional Summary
        summary = resume_data.get("professional_summary")
        if summary:
            story.append(Paragraph("PROFESSIONAL SUMMARY", section_hdr_style))
            story.append(Paragraph(summary, body_style))
            story.append(Spacer(1, 6))

        # Skills & Technologies
        skills = resume_data.get("skills", {}) or {}
        tech_skills = skills.get("technical", []) if isinstance(skills, dict) else (skills if isinstance(skills, list) else [])
        tools_list = skills.get("tools", []) if isinstance(skills, dict) else []

        if tech_skills or tools_list:
            story.append(Paragraph("SKILLS & TECHNOLOGIES", section_hdr_style))
            if tech_skills:
                story.append(Paragraph(f"<b>Technical Skills:</b> {', '.join(tech_skills)}", body_style))
            if tools_list:
                story.append(Paragraph(f"<b>Tools & Platforms:</b> {', '.join(tools_list)}", body_style))
            story.append(Spacer(1, 6))

        # Professional Experience
        experience = resume_data.get("experience", [])
        if experience:
            story.append(Paragraph("PROFESSIONAL EXPERIENCE", section_hdr_style))
            for exp in experience:
                exp_block = []
                j_title = exp.get("job_title", "Role")
                comp = exp.get("company", "Company")
                start = exp.get("start_date", "")
                end = exp.get("end_date") or "Present"

                header_text = f"<b>{j_title}</b> — <i>{comp}</i> ({start} – {end})"
                exp_block.append(Paragraph(header_text, body_style))

                for bullet in exp.get("bullets", []):
                    exp_block.append(Paragraph(f"• {bullet}", bullet_style))

                exp_block.append(Spacer(1, 4))
                story.append(KeepTogether(exp_block))

        # Technical Projects
        projects = resume_data.get("projects", [])
        if projects:
            story.append(Paragraph("TECHNICAL PROJECTS", section_hdr_style))
            for proj in projects:
                proj_block = []
                p_name = proj.get("name", "Project")
                techs = ", ".join(proj.get("technologies", []))
                tech_suffix = f" [{techs}]" if techs else ""

                proj_block.append(Paragraph(f"<b>{p_name}</b>{tech_suffix}", body_style))
                if proj.get("description"):
                    proj_block.append(Paragraph(f"<i>{proj['description']}</i>", body_style))

                for bullet in proj.get("bullets", []):
                    proj_block.append(Paragraph(f"• {bullet}", bullet_style))

                proj_block.append(Spacer(1, 4))
                story.append(KeepTogether(proj_block))

        # Education
        education = resume_data.get("education", [])
        if education:
            story.append(Paragraph("EDUCATION", section_hdr_style))
            for edu in education:
                degree = edu.get("degree", "Degree")
                inst = edu.get("institution", "Institution")
                s_date = edu.get("start_date", "")
                e_date = edu.get("end_date", "")
                story.append(Paragraph(f"<b>{degree}</b> — {inst} ({s_date} – {e_date})", body_style))

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()


pdf_export_service = PDFExportService()
