"""
LLMFactory — provider registry and backward-compatible entry point.

All agents should call LLMFactory.get_service() to obtain the central LLMService.
The legacy get_provider() method is preserved for backward compatibility but now
routes through LLMService's provider registry instead of bypassing it.
"""

import logging
from app.core.config import settings
from app.core.exceptions import LLMProviderException
from app.services.llm.base import BaseLLMProvider

logger = logging.getLogger("resumeforge.llm.factory")


class LLMFactory:
    """Factory for creating and sharing the central LLM service instance."""

    _shared_provider: BaseLLMProvider = None

    # ------------------------------------------------------------------ #
    # Central LLMService access                                            #
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_service():
        """
        Return the central LLMService class.
        All agents should call LLMService.generate_text() / generate_structured_json()
        directly, or use get_service() to obtain the class.
        """
        from app.services.llm.service import LLMService
        return LLMService

    # ------------------------------------------------------------------ #
    # Legacy backward-compatible provider access                           #
    # Agents that call get_provider() will continue to work.              #
    # ------------------------------------------------------------------ #

    @classmethod
    def get_provider(cls, provider_name: str = None) -> BaseLLMProvider:
        """
        Return a provider instance based on settings.
        Agents can still call this, but prefer get_service() for fallback support.
        """
        if cls._shared_provider is not None and not provider_name:
            return cls._shared_provider

        selected = (provider_name or settings.LLM_PROVIDER or settings.DEFAULT_LLM_PROVIDER or "gemini").lower()

        if selected == "gemini":
            from app.services.llm.gemini import GeminiProvider
            provider = GeminiProvider(
                api_key=settings.GEMINI_API_KEY,
                model_name=settings.GEMINI_MODEL,
            )
            if not provider_name:
                cls._shared_provider = provider
            return provider

        if selected == "groq":
            from app.services.llm.groq import GroqProvider
            return GroqProvider(
                api_key=settings.GROQ_API_KEY,
                model_name=settings.GROQ_MODEL,
            )

        if selected == "openrouter":
            from app.services.llm.openrouter import OpenRouterProvider
            return OpenRouterProvider(
                api_key=settings.OPENROUTER_API_KEY,
                model_name=settings.OPENROUTER_MODEL,
            )

        raise LLMProviderException(
            f"Unsupported LLM provider '{selected}'. Supported: gemini, groq, openrouter.",
            status_code=400,
        )

    @classmethod
    def reset(cls):
        """Clear the shared provider singleton (used after settings change or in tests)."""
        cls._shared_provider = None

    # ------------------------------------------------------------------ #
    # Startup validation                                                   #
    # ------------------------------------------------------------------ #

    @classmethod
    def validate_provider_on_startup(cls):
        """Validate LLM configuration on startup and print a summary banner."""
        if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
            logger.critical("LLM Startup: GEMINI_API_KEY is not set in backend/.env")
            raise RuntimeError("LLM Startup Failed: GEMINI_API_KEY is missing from backend/.env")

        if not settings.GEMINI_MODEL or not settings.GEMINI_MODEL.strip():
            logger.critical("LLM Startup: GEMINI_MODEL is not set in backend/.env")
            raise RuntimeError("LLM Startup Failed: GEMINI_MODEL is missing from backend/.env")

        fallback_order = settings.LLM_FALLBACK_ORDER or "gemini"

        print("\n" + "=" * 55)
        print(f"  LLM Provider   : {settings.DEFAULT_LLM_PROVIDER.capitalize()}")
        print(f"  Model          : {settings.GEMINI_MODEL}")
        print(f"  Fallback Order : {fallback_order}")
        print(f"  Max Retries    : {settings.LLM_MAX_RETRIES}")
        print(f"  Timeout (s)    : {settings.LLM_REQUEST_TIMEOUT_SECONDS}")
        print(f"  Source         : backend/.env")
        print("=" * 55 + "\n")

        logger.info(
            f"LLM initialized: provider={settings.DEFAULT_LLM_PROVIDER} "
            f"model={settings.GEMINI_MODEL} fallback_order={fallback_order} "
            f"max_retries={settings.LLM_MAX_RETRIES} timeout={settings.LLM_REQUEST_TIMEOUT_SECONDS}s"
        )
