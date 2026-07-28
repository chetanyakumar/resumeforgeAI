from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ExportPDFRequest(BaseModel):
    tailoring_id: Optional[str] = Field(None, description="Tailoring session ID")
    resume_data: Optional[Dict[str, Any]] = Field(None, description="Optional raw resume JSON override")
    template: str = Field("modern", description="Template style: modern, minimal, professional, ats, faang")


class ExportDOCXRequest(BaseModel):
    tailoring_id: Optional[str] = Field(None, description="Tailoring session ID")
    resume_data: Optional[Dict[str, Any]] = Field(None, description="Optional raw resume JSON override")
    template: str = Field("modern", description="Template style: modern, minimal, professional, ats, faang")


class ExportHTMLRequest(BaseModel):
    tailoring_id: Optional[str] = Field(None, description="Tailoring session ID")
    resume_data: Optional[Dict[str, Any]] = Field(None, description="Optional raw resume JSON override")
    template: str = Field("modern", description="Template style: modern, minimal, professional, ats, faang")


class CreateVersionRequest(BaseModel):
    tailoring_id: Optional[str] = Field(None, description="Tailoring session ID")
    resume_data: Optional[Dict[str, Any]] = Field(None, description="Optional resume data snapshot")
    template: str = Field("modern", description="Template used for version")
    ats_score: Optional[int] = Field(None, description="ATS Score snapshot")
    notes: Optional[str] = Field(None, description="User notes for version")


class VersionSnapshot(BaseModel):
    version_id: str
    version_number: int
    created_at: str
    template: str
    ats_score: Optional[int] = None
    notes: Optional[str] = None
    resume_data: Dict[str, Any]


class VersionCompareRequest(BaseModel):
    version_a_id: str
    version_b_id: str


class VersionCompareResponse(BaseModel):
    version_a: VersionSnapshot
    version_b: VersionSnapshot
    diff_summary: Dict[str, Any] = Field(default_factory=dict)
