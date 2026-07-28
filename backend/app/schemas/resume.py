from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ParsedDocumentData(BaseModel):
    raw_text: str = Field(..., description="Extracted raw text content from document")
    char_count: int = Field(..., description="Total character count")
    word_count: int = Field(..., description="Total word count")
    page_count: int = Field(..., description="Estimated page count")
    file_type: str = Field(..., description="File extension/type (pdf, docx)")


class ResumeUploadResponse(BaseModel):
    success: bool = True
    message: str = "Resume uploaded and text extracted successfully"
    resume_id: str
    filename: str
    original_filename: str
    file_size_bytes: int
    file_type: str
    extracted_data: ParsedDocumentData


class PersonalInformation(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None


class ResumeSkills(BaseModel):
    technical: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)


class WorkExperience(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    location: Optional[str] = None
    bullets: List[str] = Field(default_factory=list)


class Project(BaseModel):
    name: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)
    description: Optional[str] = None
    bullets: List[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None
    location: Optional[str] = None


class Certification(BaseModel):
    name: Optional[str] = None
    issuer: Optional[str] = None
    date: Optional[str] = None


class ParsedResume(BaseModel):
    personal_information: PersonalInformation = Field(default_factory=PersonalInformation)
    professional_summary: Optional[str] = None
    skills: ResumeSkills = Field(default_factory=ResumeSkills)
    experience: List[WorkExperience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)


class ResumeParseResponse(BaseModel):
    resume_id: str
    status: str = "parsed"
    parsed_resume: ParsedResume
    metadata: Dict[str, Any]


class ResumeDetailResponse(BaseModel):
    resume_id: str
    filename: str
    original_filename: str
    file_type: str
    file_size_bytes: int
    raw_text: str
    structured_data: Optional[ParsedResume] = None
    created_at: str
