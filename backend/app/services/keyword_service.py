import re
from typing import List, Dict, Any, Set
from app.utils.text_normalizer import normalize_text, simple_singular
from app.services.skill_normalizer import skill_normalizer
from app.schemas.analysis import KeywordMatchItem, KeywordAnalysisGroup, MatchEvidence
from app.schemas.resume import ParsedResume

# Stop words and generic job posting noise words to filter out
GENERIC_KEYWORD_STOP_WORDS: Set[str] = {
    "team", "work", "company", "candidate", "opportunity", "role", "position",
    "ability", "experience", "skills", "job", "responsibilities", "requirements",
    "working", "environment", "years", "strong", "good", "excellent", "knowledge",
    "understanding", "proficient", "familiarity", "looking", "seeking", "qualified",
    "join", "help", "drive", "deliver", "success", "business", "client", "customer",
}


class KeywordMatcherService:
    """Service for filtering generic keywords and matching important job keywords against resume content."""

    def filter_generic_keywords(self, keywords: List[str]) -> List[str]:
        """Filter out generic job posting stop words."""
        filtered = []
        for kw in keywords:
            if not kw or not isinstance(kw, str):
                continue
            norm_kw = normalize_text(kw)
            if norm_kw and norm_kw not in GENERIC_KEYWORD_STOP_WORDS and len(norm_kw) > 1:
                filtered.append(kw.strip())
        return filtered

    def match_keywords(self, keywords: List[str], parsed_resume: ParsedResume) -> KeywordAnalysisGroup:
        """
        Match job keywords across resume sections using exact, normalized, singular/plural, and alias matches.
        """
        clean_keywords = self.filter_generic_keywords(keywords)

        matched_list: List[str] = []
        missing_list: List[str] = []
        keyword_matches: List[KeywordMatchItem] = []

        # Collect resume text snippets by section
        resume_sections = self._collect_resume_sections(parsed_resume)

        for kw in clean_keywords:
            norm_kw = normalize_text(kw)
            sing_kw = simple_singular(norm_kw)
            match_found = False
            evidence_items: List[MatchEvidence] = []
            matched_type = ""

            for sec_name, sec_texts in resume_sections.items():
                for text_snippet in sec_texts:
                    if not text_snippet or not text_snippet.strip():
                        continue

                    norm_snippet = normalize_text(text_snippet)

                    # 1. Exact phrase match
                    if norm_kw in norm_snippet:
                        match_found = True
                        matched_type = "exact"
                        evidence_items.append(MatchEvidence(section=sec_name, text=text_snippet.strip()))
                        break

                    # 2. Singular/Plural match
                    if sing_kw and sing_kw in norm_snippet:
                        match_found = True
                        matched_type = "singular_plural"
                        evidence_items.append(MatchEvidence(section=sec_name, text=text_snippet.strip()))
                        break

                    # 3. Alias match
                    if skill_normalizer.are_aliases(kw, text_snippet):
                        match_found = True
                        matched_type = "alias"
                        evidence_items.append(MatchEvidence(section=sec_name, text=text_snippet.strip()))
                        break

                if match_found:
                    break

            if match_found:
                matched_list.append(kw)
                keyword_matches.append(
                    KeywordMatchItem(
                        keyword=kw,
                        matched=True,
                        evidence=evidence_items,
                        match_type=matched_type,
                    )
                )
            else:
                missing_list.append(kw)
                keyword_matches.append(
                    KeywordMatchItem(
                        keyword=kw,
                        matched=False,
                        evidence=[],
                        match_type="missing",
                    )
                )

        return KeywordAnalysisGroup(
            matched_keywords=matched_list,
            missing_keywords=missing_list,
            keyword_matches=keyword_matches,
        )

    def _collect_resume_sections(self, parsed_resume: ParsedResume) -> Dict[str, List[str]]:
        """Extract lists of text snippets grouped by resume section."""
        sections = {
            "summary": [parsed_resume.professional_summary] if parsed_resume.professional_summary else [],
            "skills": (
                parsed_resume.skills.technical
                + parsed_resume.skills.tools
                + parsed_resume.skills.soft_skills
            ),
            "experience": [],
            "projects": [],
            "education": [],
            "certifications": [],
        }

        for exp in parsed_resume.experience:
            if exp.job_title:
                sections["experience"].append(exp.job_title)
            if exp.company:
                sections["experience"].append(exp.company)
            sections["experience"].extend(exp.bullets)

        for proj in parsed_resume.projects:
            if proj.name:
                sections["projects"].append(proj.name)
            sections["projects"].extend(proj.technologies)
            if proj.description:
                sections["projects"].append(proj.description)
            sections["projects"].extend(proj.bullets)

        for edu in parsed_resume.education:
            if edu.degree:
                sections["education"].append(edu.degree)
            if edu.institution:
                sections["education"].append(edu.institution)

        for cert in parsed_resume.certifications:
            if cert.name:
                sections["certifications"].append(cert.name)

        return sections


keyword_matcher_service = KeywordMatcherService()
