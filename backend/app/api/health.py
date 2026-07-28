import socket
import logging
from datetime import datetime
from fastapi import APIRouter
from app.core.config import settings

logger = logging.getLogger("resumeforge.health")

router = APIRouter(prefix="/api/health", tags=["Health"])

GEMINI_HOSTNAME = "generativelanguage.googleapis.com"


def check_dns_resolution(hostname: str = GEMINI_HOSTNAME) -> bool:
    """Test DNS resolution using socket.getaddrinfo."""
    try:
        res = socket.getaddrinfo(hostname, 443)
        return bool(res)
    except Exception as e:
        logger.warning(f"DNS check failed for '{hostname}': {type(e).__name__} - {str(e)}")
        return False


@router.get("", summary="System Health Check")
async def health_check():
    """Return backend status, app configuration details, and timestamp."""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "storage_dir": settings.UPLOAD_DIR,
        "llm_provider": settings.DEFAULT_LLM_PROVIDER,
    }


@router.get("/llm", summary="LLM Provider Health Check")
async def llm_health_check():
    """Return configuration status and DNS health for all configured LLM providers."""
    from app.services.llm.service import LLMService

    dns_resolved = check_dns_resolution(GEMINI_HOSTNAME)
    providers = LLMService.get_provider_status()

    # Primary provider info
    primary_name = (settings.DEFAULT_LLM_PROVIDER or "gemini").lower()
    primary_model = settings.GEMINI_MODEL if primary_name == "gemini" else ""

    return {
        "status": "healthy",
        "primary": {
            "provider": primary_name,
            "model": primary_model,
            "loaded_from": "backend/.env",
            "api_key_configured": bool(settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip()),
        },
        "fallback_order": settings.LLM_FALLBACK_ORDER,
        "providers": providers,
        "request_settings": {
            "max_retries": settings.LLM_MAX_RETRIES,
            "timeout_seconds": settings.LLM_REQUEST_TIMEOUT_SECONDS,
        },
        "dns": {
            "gemini_host": GEMINI_HOSTNAME,
            "resolved": dns_resolved,
        },
    }
