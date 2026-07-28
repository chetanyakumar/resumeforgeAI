import logging
from typing import List, Dict, Tuple, Optional
from app.utils.text_normalizer import normalize_text
from app.services.skill_normalizer import skill_normalizer, SKILL_ALIASES
from app.agents.semantic_match_agent import SemanticMatchAgent
from app.schemas.analysis import SkillMatchItem, SkillAnalysisGroup, MatchEvidence
from app.schemas.resume import ParsedResume
from app.schemas.job import JobAnalysisSchema

logger = logging.getLogger("resumeforge.services.matching")


class SkillMatchingService:
    """Orchestrates 5-step evidence-based skill matching (Exact -> Alias -> Partial -> Semantic -> Missing)."""

    def __init__(self, semantic_agent: SemanticMatchAgent = None):
        self.semantic_agent = semantic_agent or SemanticMatchAgent()

    def match_all_skills(
        self, parsed_resume: ParsedResume, job_analysis: JobAnalysisSchema
    ) -> Tuple[int, SkillAnalysisGroup]:
        """
        Match all required and preferred skills against parsed resume.
        Returns tuple of (required_skills_score, SkillAnalysisGroup).
        """
        required_skills = job_analysis.required_skills or []
        preferred_skills = job_analysis.preferred_skills or []

        resume_evidence_map = self._build_resume_evidence_map(parsed_resume)

        matched_required: List[SkillMatchItem] = []
        partially_matched_required: List[SkillMatchItem] = []
        missing_required: List[SkillMatchItem] = []

        matched_preferred: List[SkillMatchItem] = []
        missing_preferred: List[SkillMatchItem] = []

        # Process Required Skills
        total_req_weight = 0.0
        for skill in required_skills:
            match_item = self._match_single_skill(skill, is_required=True, evidence_map=resume_evidence_map)

            if match_item.match_type in ("exact", "alias", "semantic"):
                matched_required.append(match_item)
                total_req_weight += match_item.confidence
            elif match_item.match_type == "partial":
                partially_matched_required.append(match_item)
                total_req_weight += 0.5
            else:
                missing_required.append(match_item)

        # Calculate Required Skills Component Score (35% weight in overall ATS score)
        if len(required_skills) > 0:
            required_skills_score = int(round((total_req_weight / len(required_skills)) * 100))
        else:
            required_skills_score = 75

        required_skills_score = max(0, min(100, required_skills_score))

        # Process Preferred Skills
        for skill in preferred_skills:
            match_item = self._match_single_skill(skill, is_required=False, evidence_map=resume_evidence_map)
            if match_item.match_type != "missing":
                matched_preferred.append(match_item)
            else:
                missing_preferred.append(match_item)

        analysis_group = SkillAnalysisGroup(
            required=required_skills,
            preferred=preferred_skills,
            matched_skills=matched_required,
            partially_matched_skills=partially_matched_required,
            missing_required_skills=missing_required,
            missing_preferred_skills=missing_preferred,
        )

        return required_skills_score, analysis_group

    def _match_single_skill(
        self, job_skill: str, is_required: bool, evidence_map: Dict[str, List[Tuple[str, str]]]
    ) -> SkillMatchItem:
        """Execute 5-step matching for a single job skill."""
        norm_job_skill = normalize_text(job_skill)
        canonical_job = skill_normalizer.get_canonical(job_skill)

        # Collect all alias strings for job_skill
        job_aliases = {norm_job_skill, canonical_job}
        for k, v_list in SKILL_ALIASES.items():
            norm_k = normalize_text(k)
            norm_v = [normalize_text(v) for v in v_list]
            if norm_job_skill == norm_k or norm_job_skill in norm_v or canonical_job == norm_k:
                job_aliases.add(norm_k)
                job_aliases.update(norm_v)

        # Step 1: Exact Normalized Match
        for sec_name, items in evidence_map.items():
            for text_val, full_snippet in items:
                norm_text = normalize_text(text_val)
                if norm_job_skill == norm_text or (len(norm_job_skill) > 2 and norm_job_skill in norm_text.split()):
                    return SkillMatchItem(
                        job_skill=job_skill,
                        resume_skill=text_val,
                        match_type="exact",
                        confidence=1.0,
                        is_required=is_required,
                        evidence=[MatchEvidence(section=sec_name, text=full_snippet)],
                        explanation=f"Exact match found in resume {sec_name} section.",
                    )

        # Step 2: Alias Match (Check if any alias phrase appears in text snippet)
        for sec_name, items in evidence_map.items():
            for text_val, full_snippet in items:
                norm_text = normalize_text(text_val)
                if skill_normalizer.are_aliases(job_skill, text_val):
                    return SkillMatchItem(
                        job_skill=job_skill,
                        resume_skill=text_val,
                        match_type="alias",
                        confidence=1.0,
                        is_required=is_required,
                        evidence=[MatchEvidence(section=sec_name, text=full_snippet)],
                        explanation=f"Alias match: '{job_skill}' equates to '{text_val}' in {sec_name}.",
                    )
                for alias in job_aliases:
                    if len(alias) > 1 and alias in norm_text:
                        return SkillMatchItem(
                            job_skill=job_skill,
                            resume_skill=text_val,
                            match_type="alias",
                            confidence=1.0,
                            is_required=is_required,
                            evidence=[MatchEvidence(section=sec_name, text=full_snippet)],
                            explanation=f"Alias match: '{job_skill}' (via '{alias}') found in {sec_name}.",
                        )

        # Step 3: Controlled Partial Match
        for sec_name, items in evidence_map.items():
            for text_val, full_snippet in items:
                norm_text = normalize_text(text_val)
                if len(norm_job_skill) > 3 and len(norm_text) > 3:
                    if norm_job_skill in norm_text or norm_text in norm_job_skill:
                        return SkillMatchItem(
                            job_skill=job_skill,
                            resume_skill=text_val,
                            match_type="partial",
                            confidence=0.5,
                            is_required=is_required,
                            evidence=[MatchEvidence(section=sec_name, text=full_snippet)],
                            explanation=f"Partial match: '{job_skill}' shares phrase overlap with '{text_val}'.",
                        )

        # Step 4: Semantic LLM Match
        all_snippets = []
        for sec_name, items in evidence_map.items():
            for _, full_snippet in items[:8]:
                all_snippets.append(f"[{sec_name}] {full_snippet}")

        evidence_str = "\n".join(all_snippets[:20])
        sem_res = self.semantic_agent.match_skill_semantic(job_skill, evidence_str)
        if sem_res and sem_res.get("matched"):
            return SkillMatchItem(
                job_skill=job_skill,
                resume_skill=sem_res.get("matched_resume_text", job_skill),
                match_type="semantic",
                confidence=sem_res.get("confidence", 0.8),
                is_required=is_required,
                evidence=[
                    MatchEvidence(
                        section=sem_res.get("section", "experience"),
                        text=sem_res.get("matched_resume_text", evidence_str[:150]),
                    )
                ],
                explanation=sem_res.get("explanation", "Semantic equivalence verified by LLM agent."),
            )

        # Step 5: Mark as Missing
        return SkillMatchItem(
            job_skill=job_skill,
            resume_skill=None,
            match_type="missing",
            confidence=0.0,
            is_required=is_required,
            evidence=[],
            explanation="No direct or semantic evidence found in the resume for this skill requirement.",
        )

    def _build_resume_evidence_map(self, parsed_resume: ParsedResume) -> Dict[str, List[Tuple[str, str]]]:
        """Build map of (skill_text, full_snippet) per section."""
        evidence_map: Dict[str, List[Tuple[str, str]]] = {
            "skills": [],
            "experience": [],
            "projects": [],
            "education": [],
            "certifications": [],
        }

        if parsed_resume.skills:
            for sk in parsed_resume.skills.technical + parsed_resume.skills.tools + parsed_resume.skills.soft_skills:
                if sk and sk.strip():
                    evidence_map["skills"].append((sk.strip(), f"Skills: {sk.strip()}"))

        for exp in parsed_resume.experience:
            if exp.job_title:
                evidence_map["experience"].append((exp.job_title, f"{exp.job_title} at {exp.company or ''}"))
            for bullet in exp.bullets:
                evidence_map["experience"].append((bullet, bullet))

        for proj in parsed_resume.projects:
            if proj.name:
                evidence_map["projects"].append((proj.name, f"Project: {proj.name}"))
            for tech in proj.technologies:
                evidence_map["projects"].append((tech, f"Project {proj.name} tech: {tech}"))
            for bullet in proj.bullets:
                evidence_map["projects"].append((bullet, bullet))

        for edu in parsed_resume.education:
            if edu.degree:
                evidence_map["education"].append((edu.degree, f"Degree: {edu.degree}"))

        for cert in parsed_resume.certifications:
            if cert.name:
                evidence_map["certifications"].append((cert.name, f"Cert: {cert.name}"))

        return evidence_map


matching_service = SkillMatchingService()
