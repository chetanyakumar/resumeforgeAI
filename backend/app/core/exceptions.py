from fastapi import Request, status
from fastapi.responses import JSONResponse


class ResumeForgeException(Exception):
    """Base exception for ResumeForge AI application errors."""

    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST, details: dict = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class InvalidFileException(ResumeForgeException):
    def __init__(self, message: str = "Invalid file type or format"):
        super().__init__(message=message, status_code=status.HTTP_400_BAD_REQUEST)


class FileSizeExceededException(ResumeForgeException):
    def __init__(self, message: str = "File size exceeds maximum allowed limit"):
        super().__init__(message=message, status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)


class DocumentParsingException(ResumeForgeException):
    def __init__(self, message: str = "Failed to extract text from document"):
        super().__init__(message=message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


class NotFoundException(ResumeForgeException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message=message, status_code=status.HTTP_404_NOT_FOUND)


class LLMProviderException(ResumeForgeException):
    def __init__(self, message: str = "LLM provider error occurred", status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        super().__init__(message=message, status_code=status_code)


class LLMTimeoutException(ResumeForgeException):
    def __init__(self, message: str = "LLM provider request timed out"):
        super().__init__(message=message, status_code=status.HTTP_504_GATEWAY_TIMEOUT)


class LLMValidationException(ResumeForgeException):
    def __init__(self, message: str = "LLM output failed schema validation"):
        super().__init__(message=message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


class JobDescriptionValidationException(ResumeForgeException):
    def __init__(self, message: str = "Invalid job description input"):
        super().__init__(message=message, status_code=status.HTTP_400_BAD_REQUEST)


async def resume_forge_exception_handler(request: Request, exc: ResumeForgeException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.message,
            "details": exc.details,
        },
    )


async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "An unexpected server error occurred.",
            "message": str(exc),
        },
    )
