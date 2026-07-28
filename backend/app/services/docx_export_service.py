import io
import logging
from typing import Dict, Any
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger("resumeforge.services.docx_export")


class DOCXExportService:
    """Generates clean, editable Word (.docx) documents using python-docx."""

    def generate_docx_bytes(self, resume_data: Dict[str, Any], template_name: str = "modern") -> bytes:
        """Construct Word document in-memory and return raw bytes."""
        doc = docx.Document()

        # Set 0.75 in margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.75)
            section.bottom_margin = Inches(0.75)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)

        p_info = resume_data.get("personal_information", {}) or {}
        candidate_name = p_info.get("name") or "Candidate Name"

        # Candidate Name Heading
        title_p = doc.add_paragraph()
        if template_name in ("professional", "ats", "faang"):
            title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        run_name = title_p.add_run(candidate_name)
        run_name.font.name = "Arial"
        run_name.font.size = Pt(20)
        run_name.font.bold = True
        if template_name == "modern":
            run_name.font.color.rgb = RGBColor(0x6d, 0x28, 0xd9)

        # Contact Info Line
        contact_parts = []
        if p_info.get("email"): contact_parts.append(p_info["email"])
        if p_info.get("phone"): contact_parts.append(p_info["phone"])
        if p_info.get("location"): contact_parts.append(p_info["location"])
        if p_info.get("linkedin"): contact_parts.append(p_info["linkedin"])
        if p_info.get("github"): contact_parts.append(p_info["github"])

        if contact_parts:
            contact_p = doc.add_paragraph()
            if template_name in ("professional", "ats", "faang"):
                contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_contact = contact_p.add_run(" | ".join(contact_parts))
            run_contact.font.name = "Arial"
            run_contact.font.size = Pt(9.5)
            run_contact.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        def add_section_header(text: str):
            hdr_p = doc.add_paragraph()
            hdr_p.paragraph_format.space_before = Pt(10)
            hdr_p.paragraph_format.space_after = Pt(3)
            run_hdr = hdr_p.add_run(text.upper())
            run_hdr.font.name = "Arial"
            run_hdr.font.size = Pt(11)
            run_hdr.font.bold = True
            if template_name == "modern":
                run_hdr.font.color.rgb = RGBColor(0x6d, 0x28, 0xd9)

        # Summary
        summary = resume_data.get("professional_summary")
        if summary:
            add_section_header("Professional Summary")
            p_sum = doc.add_paragraph(summary)
            p_sum.paragraph_format.space_after = Pt(6)

        # Skills
        skills = resume_data.get("skills", {}) or {}
        tech_skills = skills.get("technical", []) if isinstance(skills, dict) else (skills if isinstance(skills, list) else [])
        tools_list = skills.get("tools", []) if isinstance(skills, dict) else []

        if tech_skills or tools_list:
            add_section_header("Skills & Technologies")
            if tech_skills:
                p_tech = doc.add_paragraph()
                r1 = p_tech.add_run("Technical Skills: ")
                r1.bold = True
                p_tech.add_run(", ".join(tech_skills))
            if tools_list:
                p_tools = doc.add_paragraph()
                r2 = p_tools.add_run("Tools & Platforms: ")
                r2.bold = True
                p_tools.add_run(", ".join(tools_list))

        # Experience
        experience = resume_data.get("experience", [])
        if experience:
            add_section_header("Professional Experience")
            for exp in experience:
                j_title = exp.get("job_title", "")
                comp = exp.get("company", "")
                start = exp.get("start_date", "")
                end = exp.get("end_date") or "Present"

                p_job = doc.add_paragraph()
                p_job.paragraph_format.space_before = Pt(4)
                p_job.paragraph_format.space_after = Pt(2)
                
                r_title = p_job.add_run(f"{j_title} — {comp}")
                r_title.bold = True
                r_date = p_job.add_run(f" ({start} – {end})")
                r_date.italic = True

                for bullet in exp.get("bullets", []):
                    doc.add_paragraph(bullet, style="List Bullet")

        # Projects
        projects = resume_data.get("projects", [])
        if projects:
            add_section_header("Technical Projects")
            for proj in projects:
                p_name = proj.get("name", "")
                techs = ", ".join(proj.get("technologies", []))

                p_proj = doc.add_paragraph()
                r_pname = p_proj.add_run(p_name)
                r_pname.bold = True
                if techs:
                    p_proj.add_run(f" [{techs}]")

                if proj.get("description"):
                    p_desc = doc.add_paragraph(proj["description"])
                    p_desc.runs[0].italic = True

                for bullet in proj.get("bullets", []):
                    doc.add_paragraph(bullet, style="List Bullet")

        # Education
        education = resume_data.get("education", [])
        if education:
            add_section_header("Education")
            for edu in education:
                degree = edu.get("degree", "")
                inst = edu.get("institution", "")
                s_date = edu.get("start_date", "")
                e_date = edu.get("end_date", "")
                p_edu = doc.add_paragraph(f"{degree}, {inst} ({s_date} – {e_date})")

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()


docx_export_service = DOCXExportService()
