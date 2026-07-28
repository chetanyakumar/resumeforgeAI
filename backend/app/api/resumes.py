import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.core.config import settings
from app.core.exceptions import NotFoundException, InvalidFileException
from app.utils.file_helpers import (
    validate_file_extension,
    validate_file_size,
    generate_safe_filename,
    validate_path_safety,
)
from app.services.document_parser import DocumentParser
from app.schemas.resume import (
    ResumeUploadResponse,
    ResumeDetailResponse,
    ParsedDocumentData,
    ResumeParseResponse,
)
from app.agents.resume_agent import ResumeParserAgent

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])

RESUME_STORE = {}


def _get_metadata_dir() -> Path:
    meta_dir = Path(settings.UPLOAD_DIR) / "metadata"
    meta_dir.mkdir(parents=True, exist_ok=True)
    return meta_dir


def _save_metadata(resume_id: str, data: dict):
    RESUME_STORE[resume_id] = data
    meta_path = _get_metadata_dir() / f"{resume_id}.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _load_metadata(resume_id: str) -> dict:
    if resume_id in RESUME_STORE:
        return RESUME_STORE[resume_id]

    meta_path = _get_metadata_dir() / f"{resume_id}.json"
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            RESUME_STORE[resume_id] = data
            return data

    raise NotFoundException(f"Resume with ID '{resume_id}' not found.")


@router.post("/upload", response_model=ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload a PDF or DOCX resume document.
    Validates file type and size, extracts text content, and returns parsed metadata.
    """
    if not file.filename:
        raise InvalidFileException("Uploaded file must have a valid filename.")

    # 1. Validate file extension
    ext = validate_file_extension(file.filename)

    # 2. Read file content & validate file size
    contents = await file.read()
    file_size = len(contents)
    validate_file_size(file_size)

    # 3. Create upload directory and safe file path
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    safe_filename = generate_safe_filename(file.filename)
    saved_file_path = upload_dir / safe_filename

    if not validate_path_safety(str(saved_file_path), str(upload_dir)):
        raise InvalidFileException("Invalid target file path detected.")

    # 4. Save file to disk
    with open(saved_file_path, "wb") as f:
        f.write(contents)

    # 5. Extract text using DocumentParser
    parsed_result = DocumentParser.parse_document(str(saved_file_path))

    # 6. Generate ID and save metadata
    resume_id = str(uuid.uuid4())
    metadata = {
        "resume_id": resume_id,
        "filename": safe_filename,
        "original_filename": file.filename,
        "file_type": ext.lstrip("."),
        "file_size_bytes": file_size,
        "file_path": str(saved_file_path),
        "raw_text": parsed_result["raw_text"],
        "char_count": parsed_result["char_count"],
        "word_count": parsed_result["word_count"],
        "page_count": parsed_result["page_count"],
        "structured_data": None,
        "created_at": datetime.utcnow().isoformat(),
    }
    _save_metadata(resume_id, metadata)

    parsed_document_data = ParsedDocumentData(
        raw_text=parsed_result["raw_text"],
        char_count=parsed_result["char_count"],
        word_count=parsed_result["word_count"],
        page_count=parsed_result["page_count"],
        file_type=parsed_result["file_type"],
    )

    return ResumeUploadResponse(
        success=True,
        message="Resume uploaded and text extracted successfully.",
        resume_id=resume_id,
        filename=safe_filename,
        original_filename=file.filename,
        file_size_bytes=file_size,
        file_type=ext.lstrip("."),
        extracted_data=parsed_document_data,
    )


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
async def get_resume(resume_id: str):
    """Retrieve details and extracted text of an uploaded resume by ID."""
    metadata = _load_metadata(resume_id)
    return ResumeDetailResponse(
        resume_id=metadata["resume_id"],
        filename=metadata["filename"],
        original_filename=metadata["original_filename"],
        file_type=metadata["file_type"],
        file_size_bytes=metadata["file_size_bytes"],
        raw_text=metadata["raw_text"],
        structured_data=metadata.get("structured_data"),
        created_at=metadata["created_at"],
    )


@router.post("/{resume_id}/parse", response_model=ResumeParseResponse)
async def parse_resume_endpoint(resume_id: str):
    """
    Parse an extracted resume into structured JSON using ResumeParserAgent & LLM provider.
    """
    metadata = _load_metadata(resume_id)
    raw_text = metadata.get("raw_text")

    if not raw_text or not raw_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Resume with ID '{resume_id}' has no extracted raw text to parse.",
        )

    agent = ResumeParserAgent()
    parsed_resume, process_meta = agent.parse_resume(raw_text)

    # Persist structured JSON in metadata store
    metadata["structured_data"] = parsed_resume.model_dump()
    _save_metadata(resume_id, metadata)

    return ResumeParseResponse(
        resume_id=resume_id,
        status="parsed",
        parsed_resume=parsed_resume,
        metadata=process_meta,
    )
