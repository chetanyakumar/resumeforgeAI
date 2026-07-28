from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ATSAnalysisRequest(BaseModel):
    resume_id: str = Field(..., description="Uploaded & parsed resume ID")
    job_id: str = Field(..., description="Analyzed job description ID")


class MatchEvidence(BaseModel):
    section: str = Field(..., description="Resume section source (skills, experience, projects, education, certifications)")
    text: str = Field(..., description="Verbatim or snippet evidence text from resume")


class SkillMatchItem(BaseModel):
    job_skill: str
    resume_skill: Optional[str] = None
    match_type: str = Field(..., description="exact, alias, semantic, partial, missing")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    is_required: bool = True
    evidence: List[MatchEvidence] = Field(default_factory=list)
    explanation: Optional[str] = None


class KeywordMatchItem(BaseModel):
    keyword: str
    matched: bool
    evidence: List[MatchEvidence] = Field(default_factory=list)
    match_type: Optional[str] = None


class ExperienceRelevanceItem(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    relevance_score: int = Field(default=0, ge=0, le=100)
    matched_responsibilities: List[str] = Field(default_factory=list)
    evidence: List[MatchEvidence] = Field(default_factory=list)
    explanation: Optional[str] = None


class ProjectRelevanceItem(BaseModel):
    project_name: Optional[str] = None
    relevance_score: int = Field(default=0, ge=0, le=100)
    matched_skills: List[str] = Field(default_factory=list)
    matched_responsibilities: List[str] = Field(default_factory=list)
    evidence: List[MatchEvidence] = Field(default_factory=list)
    explanation: Optional[str] = None


class StructureAnalysis(BaseModel):
    score: int = Field(default=0, ge=0, le=100)
    present_sections: List[str] = Field(default_factory=list)
    missing_recommended_sections: List[str] = Field(default_factory=list)
    critical_missing_sections: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class EducationAnalysis(BaseModel):
    score: int = Field(default=0, ge=0, le=100)
    matched_education: List[str] = Field(default_factory=list)
    matched_certifications: List[str] = Field(default_factory=list)
    evidence: List[MatchEvidence] = Field(default_factory=list)
    explanation: Optional[str] = None


class ImpactAnalysis(BaseModel):
    score: int = Field(default=0, ge=0, le=100)
    total_bullets: int = 0
    bullets_with_action_verbs: int = 0
    bullets_with_metrics: int = 0
    bullets_without_metrics: int = 0
    weak_bullets: List[str] = Field(default_factory=list)
    metric_examples: List[str] = Field(default_factory=list)
    improvement_opportunities: List[str] = Field(default_factory=list)


class FormattingAnalysis(BaseModel):
    score: int = Field(default=0, ge=0, le=100)
    checks: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Visual formatting cannot be fully evaluated from extracted text alone."
        ]
    )


class SkillAnalysisGroup(BaseModel):
    required: List[str] = Field(default_factory=list)
    preferred: List[str] = Field(default_factory=list)
    matched_skills: List[SkillMatchItem] = Field(default_factory=list)
    partially_matched_skills: List[SkillMatchItem] = Field(default_factory=list)
    missing_required_skills: List[SkillMatchItem] = Field(default_factory=list)
    missing_preferred_skills: List[SkillMatchItem] = Field(default_factory=list)


class KeywordAnalysisGroup(BaseModel):
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    keyword_matches: List[KeywordMatchItem] = Field(default_factory=list)


class ComponentScores(BaseModel):
    required_skills: int = 0
    keywords: int = 0
    experience: int = 0
    projects: int = 0
    structure: int = 0
    education_and_certifications: int = 0
    action_verbs_and_impact: int = 0
    formatting_and_readability: int = 0


class ATSAnalysisResponse(BaseModel):
    analysis_id: str
    resume_id: str
    job_id: str
    overall_score: int = Field(..., ge=0, le=100)
    rating: str
    disclaimer: str = (
        "ATS compatibility is an estimate based on resume content and the supplied job description. "
        "Different employers and ATS platforms may evaluate resumes differently."
    )
    component_scores: ComponentScores
    skill_analysis: SkillAnalysisGroup
    keyword_analysis: KeywordAnalysisGroup
    experience_analysis: List[ExperienceRelevanceItem] = Field(default_factory=list)
    project_analysis: List[ProjectRelevanceItem] = Field(default_factory=list)
    structure_analysis: StructureAnalysis
    education_analysis: EducationAnalysis
    impact_analysis: ImpactAnalysis
    formatting_analysis: FormattingAnalysis
    strengths: List[str] = Field(default_factory=list)
    priority_improvements: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any]
