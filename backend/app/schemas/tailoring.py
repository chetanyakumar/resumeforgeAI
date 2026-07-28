from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    section: str = Field(..., description="Resume section source (summary, skills, experience, projects, education, certifications)")
    text: str = Field(..., description="Verbatim or snippet evidence text from resume")


class TailoringSuggestion(BaseModel):
    change_id: str = Field(..., description="Unique ID for this change suggestion")
    section: str = Field(..., description="Section being tailored (summary, skills, experience, projects)")
    original_text: str = Field(..., description="Original text from resume")
    suggested_text: str = Field(..., description="AI suggested improved text")
    reason: str = Field(..., description="Justification for why this improvement was proposed")
    keywords_added: List[str] = Field(default_factory=list, description="Target job keywords naturally incorporated")
    evidence: List[EvidenceItem] = Field(default_factory=list, description="Ground-truth evidence snippets from resume")
    verification_required: bool = Field(default=False, description="Flagged true if unverified claims or new tech detected")
    risk_level: str = Field(default="low", description="Risk level: low, medium, high")
    status: str = Field(default="pending", description="Status: pending, accepted, rejected, edited")
    edited_text: Optional[str] = Field(None, description="User customized version of suggestion if edited")


class TailoringRequest(BaseModel):
    analysis_id: Optional[str] = Field(None, description="Existing ATS Analysis ID")
    resume_id: Optional[str] = Field(None, description="Parsed Resume ID (if analysis_id not provided)")
    job_id: Optional[str] = Field(None, description="Job Analysis ID (if analysis_id not provided)")
    sections: List[str] = Field(
        default_factory=lambda: ["summary", "skills", "experience", "projects"],
        description="Sections to tailor"
    )


class TailoringResponse(BaseModel):
    tailoring_id: str
    status: str = "review_required"
    suggestions: List[TailoringSuggestion] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class UpdateChangeRequest(BaseModel):
    status: str = Field(..., description="accepted, rejected, edited, pending")
    edited_text: Optional[str] = Field(None, description="Updated custom text if status is edited")


class AssembleRequest(BaseModel):
    suggestions: Optional[List[TailoringSuggestion]] = Field(None, description="Optional override list of suggestions")
