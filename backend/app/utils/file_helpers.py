import os
import re
import uuid
from pathlib import Path
from app.core.config import settings
from app.core.exceptions import InvalidFileException, FileSizeExceededException


def get_file_extension(filename: str) -> str:
    """Return lowercase file extension with dot."""
    return Path(filename).suffix.lower()


def validate_file_extension(filename: str) -> str:
    """Validate that file extension is supported (.pdf or .docx)."""
    ext = get_file_extension(filename)
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise InvalidFileException(
            f"Unsupported file extension '{ext}'. Allowed extensions are: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    return ext


def validate_file_size(file_size: int) -> None:
    """Validate file size against MAX_UPLOAD_SIZE_MB setting."""
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_bytes:
        raise FileSizeExceededException(
            f"File size ({file_size / (1024 * 1024):.2f} MB) exceeds maximum limit of {settings.MAX_UPLOAD_SIZE_MB} MB."
        )


def generate_safe_filename(original_filename: str) -> str:
    """Sanitize original filename and prefix with UUID to prevent overwrites and security risks."""
    ext = get_file_extension(original_filename)
    stem = Path(original_filename).stem
    # Remove non-alphanumeric characters except hyphens and underscores
    clean_stem = re.sub(r"[^\w\-]", "_", stem)
    unique_id = str(uuid.uuid4())[:8]
    return f"{clean_stem}_{unique_id}{ext}"


def validate_path_safety(target_path: str, base_dir: str) -> bool:
    """Prevent path traversal vulnerabilities."""
    resolved_target = Path(target_path).resolve()
    resolved_base = Path(base_dir).resolve()
    return resolved_base in resolved_target.parents or resolved_target.parent == resolved_base
