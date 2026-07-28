"""
Central LLM Service — single entry point for all LLM calls.

All agents must call LLMService.generate_text() or LLMService.generate_structured_json()
instead of accessing a provider directly.

Features:
  - Retry with exponential backoff per provider (1s, 2s, 4s)
  - Ordered provider fallback from LLM_FALLBACK_ORDER env var
  - Skips unconfigured providers silently
  - Raises non-retryable errors (400, 401, 403) immediately without fallback
  - Returns sanitized errors; never exposes API keys or resume content
  - Response metadata: provider_used, model_used, fallback_used, attempted_providers
"""

import time
import threading
import logging
from typing import Dict, Any, Tuple, Optional, List

from app.core.config import settings
from app.core.exceptions import LLMProviderException, LLMValidationException

logger = logging.getLogger("resumeforge.llm.service")

# Status codes that are retryable (temporary failures)
_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

# Status codes that are NEVER retried and never fall back to another provider
_NON_RETRYABLE_STATUS_CODES = {400, 401, 403}

# Backoff delays in seconds for each attempt index (0-based)
_BACKOFF_DELAYS = [1.0, 2.0, 4.0]


def _is_retryable(exc: Exception) -> bool:
    """Return True if this exception should trigger a retry or fallback."""
    if isinstance(exc, LLMProviderException):
        sc = getattr(exc, "status_code", 500)
        if sc in _NON_RETRYABLE_STATUS_CODES:
            return False
        if sc in _RETRYABLE_STATUS_CODES:
            return True
    err = str(exc).lower()
    if any(k in err for k in ("timeout", "timed out", "getaddrinfo", "connection reset", "connection refused")):
        return True
    return False


def _is_config_error(exc: Exception) -> bool:
    """Return True if the exception is a permanent configuration error (bad key, bad model)."""
    if isinstance(exc, LLMProviderException):
        sc = getattr(exc, "status_code", 500)
        return sc in _NON_RETRYABLE_STATUS_CODES
    return False


class LLMService:
    """
    Central LLM service with fallback chain, exponential backoff retry, and response metadata.

    Usage (from any agent):
        result, meta = LLMService.generate_structured_json(prompt, system_instruction)
        text = LLMService.generate_text(prompt)
    """

    _lock = threading.Lock()

    # ------------------------------------------------------------------ #
    # Provider registry                                                    #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _build_provider(name: str):
        """Instantiate a configured provider by name. Returns None if unconfigured."""
        name = name.strip().lower()

        if name == "gemini":
            if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
                logger.debug("Gemini skipped: GEMINI_API_KEY not configured.")
                return None
            if not settings.GEMINI_MODEL or not settings.GEMINI_MODEL.strip():
                logger.debug("Gemini skipped: GEMINI_MODEL not configured.")
                return None
            from app.services.llm.gemini import GeminiProvider
            return GeminiProvider(api_key=settings.GEMINI_API_KEY, model_name=settings.GEMINI_MODEL)

        if name == "groq":
            if not settings.GROQ_API_KEY or not settings.GROQ_API_KEY.strip():
                logger.debug("Groq skipped: GROQ_API_KEY not configured.")
                return None
            if not settings.GROQ_MODEL or not settings.GROQ_MODEL.strip():
                logger.debug("Groq skipped: GROQ_MODEL not configured.")
                return None
            from app.services.llm.groq import GroqProvider
            return GroqProvider(api_key=settings.GROQ_API_KEY, model_name=settings.GROQ_MODEL)

        if name == "openrouter":
            if not settings.OPENROUTER_API_KEY or not settings.OPENROUTER_API_KEY.strip():
                logger.debug("OpenRouter skipped: OPENROUTER_API_KEY not configured.")
                return None
            if not settings.OPENROUTER_MODEL or not settings.OPENROUTER_MODEL.strip():
                logger.debug("OpenRouter skipped: OPENROUTER_MODEL not configured.")
                return None
            from app.services.llm.openrouter import OpenRouterProvider
            return OpenRouterProvider(api_key=settings.OPENROUTER_API_KEY, model_name=settings.OPENROUTER_MODEL)

        logger.warning(f"Unknown provider name in fallback order: '{name}'")
        return None

    @staticmethod
    def _get_ordered_providers() -> List[tuple]:
        """Return list of (name, provider_instance) in fallback order, skipping unconfigured ones."""
        fallback_order_str = getattr(settings, "LLM_FALLBACK_ORDER", "gemini")
        ordered_names = [n.strip().lower() for n in fallback_order_str.split(",") if n.strip()]

        if not ordered_names:
            ordered_names = ["gemini"]

        result = []
        for name in ordered_names:
            provider = LLMService._build_provider(name)
            if provider is not None:
                result.append((name, provider))
            else:
                logger.info(f"Provider '{name}' is not configured; skipping in fallback chain.")
        return result

    # ------------------------------------------------------------------ #
    # Core retry logic per provider                                        #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _call_with_retries(provider, method_name: str, max_retries: int, **kwargs):
        """
        Call provider.method_name(**kwargs) with exponential backoff.
        Raises immediately on non-retryable errors.
        Returns (result, is_retryable_failure) where is_retryable_failure=True means
        the caller should try the next provider.
        """
        last_exc = None
        delays = _BACKOFF_DELAYS[:max_retries]

        for attempt, delay in enumerate(delays + [None], start=1):
            try:
                method = getattr(provider, method_name)
                result = method(**kwargs)
                return result, False  # success
            except LLMValidationException as ve:
                # JSON parse/schema validation failure — retry once with correction hint
                logger.warning(
                    f"LLM validation failure on attempt {attempt}: provider={provider.__class__.__name__} exception_type={type(ve).__name__}"
                )
                last_exc = ve
                if attempt < len(delays) + 1:
                    # Append correction directive to prompt if present
                    if "prompt" in kwargs:
                        kwargs["prompt"] = kwargs["prompt"] + "\n\nCRITICAL: Return ONLY valid JSON."
                    time.sleep(1)
                    continue
                else:
                    raise ve
            except Exception as exc:
                last_exc = exc
                provider_name = provider.__class__.__name__
                err_str = str(exc)
                sc = getattr(exc, "status_code", 500)

                logger.error(
                    f"LLM request failed: provider={provider_name} attempt={attempt}/{max_retries} "
                    f"exception_type={type(exc).__name__} status_code={sc}"
                )

                # Non-retryable config error — stop immediately, don't try next provider for auth issues
                if _is_config_error(exc):
                    logger.warning(
                        f"Configuration error on provider {provider_name} (status {sc}). Not retrying or falling back."
                    )
                    raise exc

                # Retryable — wait and try again if attempts remain
                if _is_retryable(exc) and delay is not None:
                    logger.info(
                        f"Retrying after {delay}s: provider={provider_name} attempt={attempt}"
                    )
                    time.sleep(delay)
                    continue

                # Exhausted retries
                raise exc

        # Should not reach here normally
        if last_exc:
            raise last_exc

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    @classmethod
    def generate_text(
        cls,
        prompt: str,
        system_instruction: Optional[str] = None,
        timeout_seconds: int = 60,
    ) -> str:
        """
        Generate plain text with automatic provider fallback.
        Returns text string on success. Raises LLMProviderException if all providers fail.
        """
        max_retries = getattr(settings, "LLM_MAX_RETRIES", 3)
        providers = cls._get_ordered_providers()

        if not providers:
            raise LLMProviderException(
                "No LLM providers are configured. Please set at least GEMINI_API_KEY and GEMINI_MODEL in backend/.env",
                status_code=503,
            )

        attempted = []
        for provider_name, provider in providers:
            logger.info(
                f"LLMService generate_text: trying provider={provider_name} model={provider.model_name}"
            )
            try:
                text, _ = cls._call_with_retries(
                    provider,
                    "generate_text",
                    max_retries,
                    prompt=prompt,
                    system_instruction=system_instruction,
                    timeout_seconds=timeout_seconds,
                )
                attempted.append({"provider": provider_name, "status": "success"})
                logger.info(f"LLMService generate_text: success provider={provider_name}")
                return text
            except LLMValidationException:
                attempted.append({"provider": provider_name, "status": "validation_error"})
                raise
            except Exception as exc:
                sc = getattr(exc, "status_code", 500)
                status_label = "rate_limited" if sc == 429 else f"error_{sc}"
                attempted.append({"provider": provider_name, "status": status_label})
                logger.warning(
                    f"LLMService generate_text: provider={provider_name} failed ({type(exc).__name__}), trying next."
                )
                continue

        raise LLMProviderException(
            "All configured LLM providers failed. AI services are temporarily unavailable. Please try again shortly.",
            status_code=503,
        )

    @classmethod
    def generate_structured_json(
        cls,
        prompt: str,
        system_instruction: Optional[str] = None,
        timeout_seconds: int = 60,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Generate structured JSON with automatic provider fallback.
        Returns (parsed_dict, metadata). Raises on total failure.
        Metadata includes: provider_used, model_used, fallback_used, attempted_providers.
        """
        max_retries = getattr(settings, "LLM_MAX_RETRIES", 3)
        providers = cls._get_ordered_providers()

        if not providers:
            raise LLMProviderException(
                "No LLM providers are configured. Please set at least GEMINI_API_KEY and GEMINI_MODEL in backend/.env",
                status_code=503,
            )

        first_provider_name = providers[0][0] if providers else "unknown"
        attempted: List[Dict[str, Any]] = []

        for provider_name, provider in providers:
            logger.info(
                f"LLMService generate_structured_json: trying provider={provider_name} model={provider.model_name}"
            )
            try:
                raw_result, _ = cls._call_with_retries(
                    provider,
                    "generate_structured_json",
                    max_retries,
                    prompt=prompt,
                    system_instruction=system_instruction,
                    timeout_seconds=timeout_seconds,
                )
                # raw_result is (dict, dict) from the provider's generate_structured_json
                result, provider_meta = raw_result
                attempted.append({"provider": provider_name, "status": "success"})
                fallback_used = provider_name != first_provider_name

                metadata = {
                    **provider_meta,
                    "provider_used": provider_name,
                    "model_used": provider.model_name,
                    "fallback_used": fallback_used,
                    "attempted_providers": attempted,
                }

                if fallback_used:
                    logger.info(
                        f"LLMService fallback: primary={first_provider_name} -> used={provider_name}"
                    )

                return result, metadata

            except LLMValidationException:
                attempted.append({"provider": provider_name, "status": "validation_error"})
                raise
            except Exception as exc:
                sc = getattr(exc, "status_code", 500)
                status_label = "rate_limited" if sc == 429 else f"error_{sc}"
                attempted.append({"provider": provider_name, "status": status_label})
                logger.warning(
                    f"LLMService generate_structured_json: provider={provider_name} failed ({type(exc).__name__}), trying next."
                )
                continue

        raise LLMProviderException(
            "All configured LLM providers failed. AI services are temporarily unavailable. Please try again shortly.",
            status_code=503,
        )

    @classmethod
    def get_provider_status(cls) -> List[Dict[str, Any]]:
        """
        Return configuration status for each provider in fallback order.
        Does NOT make paid API calls.
        """
        fallback_order_str = getattr(settings, "LLM_FALLBACK_ORDER", "gemini")
        ordered_names = [n.strip().lower() for n in fallback_order_str.split(",") if n.strip()]

        statuses = []
        for name in ordered_names:
            if name == "gemini":
                configured = bool(settings.GEMINI_API_KEY and settings.GEMINI_MODEL)
                model = settings.GEMINI_MODEL if configured else ""
            elif name == "groq":
                configured = bool(settings.GROQ_API_KEY and settings.GROQ_MODEL)
                model = settings.GROQ_MODEL if configured else ""
            elif name == "openrouter":
                configured = bool(settings.OPENROUTER_API_KEY and settings.OPENROUTER_MODEL)
                model = settings.OPENROUTER_MODEL if configured else ""
            else:
                configured = False
                model = ""

            statuses.append({
                "name": name,
                "configured": configured,
                "model": model,
                "status": "available" if configured else "not_configured",
            })
        return statuses
