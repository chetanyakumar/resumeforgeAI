from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class JobAnalyzeRequest(BaseModel):
    job_title: str = Field(..., min_length=2, max_length=200, description="Target job title")
    company_name: Optional[str] = Field(None, max_length=200, description="Company name")
    job_description: str = Field(..., description="Full text of target job posting")


class JobAnalysisSchema(BaseModel):
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    tools_and_technologies: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    education_requirements: List[str] = Field(default_factory=list)
    experience_requirements: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    important_keywords: List[str] = Field(default_factory=list)
    employment_type: Optional[str] = None
    location: Optional[str] = None


class JobAnalyzeResponse(BaseModel):
    status: str = "analyzed"
    job_id: str
    job_analysis: JobAnalysisSchema
    metadata: Dict[str, Any]
