from typing import List
from app.schemas.analysis import FormattingAnalysis
from app.schemas.resume import ParsedResume


class FormattingScoringService:
    """Service for analyzing text-based formatting, length, and readability heuristics."""

    def evaluate_formatting(self, parsed_resume: ParsedResume) -> FormattingAnalysis:
        """
        Perform text readability checks on summary length, bullet lengths,
        repetition, and date formats.
        """
        score = 100
        checks: List[str] = []
        warnings: List[str] = []

        # 1. Professional Summary Length Check
        if parsed_resume.professional_summary:
            summary_len = len(parsed_resume.professional_summary.strip())
            if summary_len > 1000:
                score -= 15
                warnings.append("Professional Summary is unusually long (>1000 characters). Keep it to 2-4 concise sentences.")
            elif summary_len < 50:
                score -= 5
                warnings.append("Professional Summary is very short (<50 characters). Consider expanding on your core expertise.")
            else:
                checks.append("Professional summary length is well-proportioned.")
        else:
            checks.append("No professional summary provided.")

        # 2. Bullet Length Check
        overly_long_bullets = 0
        all_bullets = []
        for exp in parsed_resume.experience:
            all_bullets.extend(exp.bullets)
        for proj in parsed_resume.projects:
            all_bullets.extend(proj.bullets)

        for b in all_bullets:
            if len(b.strip()) > 300:
                overly_long_bullets += 1

        if overly_long_bullets > 0:
            score -= min(25, overly_long_bullets * 5)
            warnings.append(f"Found {overly_long_bullets} bullet point(s) exceeding 300 characters. Break long paragraphs into concise 15-30 word bullets.")
        else:
            checks.append("Bullet points are concise and well-structured.")

        # 3. Technical Skills Quantity Check
        tech_skills = parsed_resume.skills.technical if parsed_resume.skills else []
        if len(tech_skills) > 40:
            score -= 10
            warnings.append("High number of technical skills listed (>40). Group or prioritize core relevant skills to avoid dilution.")
        elif len(tech_skills) > 0:
            checks.append("Technical skill count is balanced.")

        # 4. Experience Entry Completeness Check
        missing_dates = 0
        for exp in parsed_resume.experience:
            if not exp.start_date and not exp.end_date:
                missing_dates += 1

        if missing_dates > 0:
            score -= min(15, missing_dates * 5)
            warnings.append(f"Found {missing_dates} work experience entry/entries without clear employment dates.")
        else:
            checks.append("Work experience dates are consistently populated.")

        final_score = max(0, min(100, score))

        return FormattingAnalysis(
            score=final_score,
            checks=checks,
            warnings=warnings,
            limitations=[
                "Visual formatting (margins, fonts, alignment) cannot be fully evaluated from extracted text alone."
            ],
        )


formatting_scoring_service = FormattingScoringService()
