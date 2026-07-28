import time
import socket
import logging
from typing import Dict, Any, Tuple
from app.core.config import settings
from app.core.exceptions import (
    LLMProviderException,
    LLMTimeoutException,
    LLMValidationException,
)
from app.services.llm.base import BaseLLMProvider

logger = logging.getLogger("resumeforge.llm.gemini")

GEMINI_HOSTNAME = "generativelanguage.googleapis.com"

# Status codes that trigger a retry (temporary failures)
_RETRYABLE_CODES = {"429", "500", "502", "503", "504"}
# Status codes that are permanent configuration errors — stop immediately
_NON_RETRYABLE_CODES = {"400", "401", "403"}


def _extract_retry_after(err_str: str) -> float:
    """Try to extract a Retry-After delay from an error string. Returns 0 if not found."""
    import re
    m = re.search(r"retry.after[:\s]+(\d+)", err_str, re.IGNORECASE)
    if m:
        return float(m.group(1))
    return 0.0


class GeminiProvider(BaseLLMProvider):
    """Google Gemini LLM provider with exponential backoff retry and sanitized errors."""

    def __init__(self, api_key: str = None, model_name: str = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model_name or settings.GEMINI_MODEL
        self.hostname = GEMINI_HOSTNAME
        self._client = None

    def _get_client(self):
        """Lazily initialize Google GenAI client."""
        if self._client is not None:
            return self._client

        if not self.api_key:
            logger.error(
                f"Gemini init failed: provider=gemini model={self.model_name} "
                f"host={self.hostname} exception_type=MissingApiKeyError"
            )
            raise LLMProviderException(
                "Gemini API key is not configured. Set GEMINI_API_KEY in backend/.env",
                status_code=500,
            )

        try:
            from google import genai
            self._client = genai.Client(api_key=self.api_key)
            return self._client
        except Exception as e:
            logger.error(
                f"Failed to initialize google.genai Client: provider=gemini "
                f"model={self.model_name} host={self.hostname} "
                f"exception_type={type(e).__name__}",
                exc_info=True,
            )
            # Fallback to legacy SDK
            try:
                import google.generativeai as legacy_genai
                legacy_genai.configure(api_key=self.api_key)
                self._client = legacy_genai.GenerativeModel(self.model_name)
                return self._client
            except Exception as legacy_err:
                logger.error(
                    f"Failed to initialize legacy google.generativeai SDK: "
                    f"exception_type={type(legacy_err).__name__}",
                    exc_info=True,
                )
                raise LLMProviderException(
                    "Failed to initialize Gemini SDK client. Verify google-genai is installed.",
                    status_code=500,
                )

    @staticmethod
    def _backoff_delay(attempt: int) -> float:
        """Return exponential backoff delay: 1s, 2s, 4s for attempts 0, 1, 2."""
        return min(2 ** attempt, 8)

    @staticmethod
    def _is_retryable_error(err_str: str) -> bool:
        """Return True if this error should trigger a retry."""
        for code in _RETRYABLE_CODES:
            if code in err_str:
                return True
        lower = err_str.lower()
        return any(k in lower for k in (
            "resource_exhausted", "resourceexhausted", "quota",
            "timeout", "timed out", "getaddrinfo", "connection reset",
            "temporarily unavailable", "unavailable",
        ))

    @staticmethod
    def _is_non_retryable_error(err_str: str) -> bool:
        """Return True if this is a permanent error (bad key, bad model, bad request)."""
        for code in _NON_RETRYABLE_CODES:
            if code in err_str:
                return True
        lower = err_str.lower()
        return any(k in lower for k in (
            "api_key_invalid", "permissiondenied", "permission denied",
            "invalid api key", "unauthorized",
            "not found",  # model not found — permanent
        ))

    def generate_text(
        self, prompt: str, system_instruction: str = None, timeout_seconds: int = 60
    ) -> str:
        """Generate plain text with exponential backoff retry."""
        client = self._get_client()
        max_retries = getattr(settings, "LLM_MAX_RETRIES", 3)
        last_exception = None

        logger.info(
            f"Gemini Request Started: provider=gemini model={self.model_name} "
            f"endpoint=generate_text host={self.hostname}"
        )
        start_time = time.time()

        for attempt in range(max_retries):
            try:
                if hasattr(client, "models"):
                    config = {}
                    if system_instruction:
                        config["system_instruction"] = system_instruction
                    response = client.models.generate_content(
                        model=self.model_name,
                        contents=prompt,
                        config=config if config else None,
                    )
                    text = response.text or ""
                else:
                    response = client.generate_content(prompt)
                    text = response.text or ""

                elapsed_ms = int((time.time() - start_time) * 1000)
                logger.info(
                    f"Gemini Request Finished: provider=gemini model={self.model_name} "
                    f"endpoint=generate_text status=success duration_ms={elapsed_ms}"
                )
                return text

            except Exception as e:
                last_exception = e
                err_str = str(e)
                elapsed_ms = int((time.time() - start_time) * 1000)

                logger.error(
                    f"Gemini generate_text attempt {attempt + 1}/{max_retries} failed: "
                    f"provider=gemini model={self.model_name} "
                    f"exception_type={type(e).__name__}",
                )

                # Permanent errors — don't retry
                if self._is_non_retryable_error(err_str):
                    logger.error(
                        f"Gemini permanent error: provider=gemini model={self.model_name} "
                        f"exception_type={type(e).__name__}"
                    )
                    raise LLMProviderException(
                        self._sanitize_error_message(e), status_code=self._extract_status_code(err_str)
                    )

                # Retryable — wait and retry if attempts remain
                if attempt < max_retries - 1:
                    retry_after = _extract_retry_after(err_str)
                    delay = retry_after if retry_after > 0 else self._backoff_delay(attempt)
                    logger.info(
                        f"Gemini retrying in {delay:.1f}s: provider=gemini model={self.model_name} "
                        f"attempt={attempt + 1}/{max_retries}"
                    )
                    time.sleep(delay)

        elapsed_ms = int((time.time() - start_time) * 1000)
        logger.error(
            f"Gemini generate_text exhausted retries: provider=gemini model={self.model_name} "
            f"duration_ms={elapsed_ms} exception_type={type(last_exception).__name__}"
        )
        err_str = str(last_exception) if last_exception else ""
        sc = self._extract_status_code(err_str)
        raise LLMProviderException(self._sanitize_error_message(last_exception), status_code=sc)

    def generate_structured_json(
        self, prompt: str, system_instruction: str = None, timeout_seconds: int = 60
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Generate structured JSON with exponential backoff retry.
        Returns (parsed_dict, metadata).
        """
        client = self._get_client()
        max_retries = getattr(settings, "LLM_MAX_RETRIES", 3)
        token_usage: Dict[str, Any] = {}
        last_exception = None
        working_prompt = prompt

        logger.info(
            f"Gemini Request Started: provider=gemini model={self.model_name} "
            f"endpoint=generate_structured_json host={self.hostname}"
        )
        start_time = time.time()

        for attempt in range(max_retries):
            try:
                raw_response_text = ""

                if hasattr(client, "models"):
                    config: Dict[str, Any] = {"response_mime_type": "application/json"}
                    if system_instruction:
                        config["system_instruction"] = system_instruction

                    response = client.models.generate_content(
                        model=self.model_name,
                        contents=working_prompt,
                        config=config,
                    )
                    raw_response_text = response.text or ""

                    if hasattr(response, "usage_metadata") and response.usage_metadata:
                        token_usage = {
                            "prompt_tokens": getattr(response.usage_metadata, "prompt_token_count", 0),
                            "candidates_tokens": getattr(response.usage_metadata, "candidates_token_count", 0),
                            "total_tokens": getattr(response.usage_metadata, "total_token_count", 0),
                        }
                else:
                    response = client.generate_content(
                        working_prompt + "\nIMPORTANT: Return valid raw JSON only."
                    )
                    raw_response_text = response.text or ""

                cleaned_json = self.clean_json_response(raw_response_text)
                parsed_dict = self.safe_parse_json(cleaned_json)

                elapsed_ms = int((time.time() - start_time) * 1000)
                metadata = {
                    "provider": "gemini",
                    "model": self.model_name,
                    "processing_time_ms": elapsed_ms,
                    "token_usage": token_usage,
                }
                logger.info(
                    f"Gemini Request Finished: provider=gemini model={self.model_name} "
                    f"endpoint=generate_structured_json status=success duration_ms={elapsed_ms}"
                )
                return parsed_dict, metadata

            except LLMValidationException as ve:
                last_exception = ve
                logger.warning(
                    f"Gemini JSON validation attempt {attempt + 1}/{max_retries} failed: "
                    f"provider=gemini model={self.model_name} exception_type={type(ve).__name__}"
                )
                if attempt < max_retries - 1:
                    working_prompt = prompt + "\n\nCRITICAL FIX: Previous response was not valid JSON. Return ONLY clean JSON."
                    time.sleep(1)
                    continue
                raise

            except Exception as e:
                last_exception = e
                err_str = str(e)

                logger.error(
                    f"Gemini generate_structured_json attempt {attempt + 1}/{max_retries} failed: "
                    f"provider=gemini model={self.model_name} "
                    f"exception_type={type(e).__name__}"
                )

                # Permanent errors — stop immediately
                if self._is_non_retryable_error(err_str):
                    logger.error(
                        f"Gemini permanent error: model={self.model_name} "
                        f"exception_type={type(e).__name__}"
                    )
                    raise LLMProviderException(
                        self._sanitize_error_message(e),
                        status_code=self._extract_status_code(err_str),
                    )

                # Retryable — wait and retry if attempts remain
                if attempt < max_retries - 1:
                    retry_after = _extract_retry_after(err_str)
                    delay = retry_after if retry_after > 0 else self._backoff_delay(attempt)
                    logger.info(
                        f"Gemini retrying in {delay:.1f}s: model={self.model_name} "
                        f"attempt={attempt + 1}/{max_retries}"
                    )
                    time.sleep(delay)

        elapsed_ms = int((time.time() - start_time) * 1000)
        logger.error(
            f"Gemini generate_structured_json exhausted retries: "
            f"provider=gemini model={self.model_name} duration_ms={elapsed_ms} "
            f"exception_type={type(last_exception).__name__}"
        )

        if isinstance(last_exception, LLMValidationException):
            raise last_exception

        err_str = str(last_exception) if last_exception else ""
        sc = self._extract_status_code(err_str)
        raise LLMProviderException(self._sanitize_error_message(last_exception), status_code=sc)

    @staticmethod
    def _extract_status_code(err_str: str) -> int:
        """Extract HTTP status code from error string, defaulting to 500."""
        for code_str in ("429", "503", "502", "504", "500", "404", "403", "401", "400"):
            if code_str in err_str:
                return int(code_str)
        return 500

    def _sanitize_error_message(self, exc: Exception) -> str:
        """Return a user-safe error message without API keys, prompts, or resume content."""
        if not exc:
            return "Gemini API request failed. Please try again."
        err_str = str(exc)
        if "getaddrinfo" in err_str or "11001" in err_str or "NameResolutionError" in err_str:
            return "Failed to resolve Gemini service host. Please check your internet connection."
        if "429" in err_str or "quota" in err_str.lower() or "resource_exhausted" in err_str.lower():
            return "Gemini API rate limit exceeded. The system will retry or switch providers."
        if "404" in err_str or "not found" in err_str.lower():
            return f"Gemini model '{self.model_name}' was not found. Update GEMINI_MODEL in backend/.env"
        if "403" in err_str or "API_KEY_INVALID" in err_str or "PermissionDenied" in err_str:
            return "Gemini API authentication failed. Check your GEMINI_API_KEY in backend/.env"
        if "503" in err_str or "unavailable" in err_str.lower():
            return "Gemini service is temporarily unavailable. Please try again shortly."
        if "timeout" in err_str.lower() or "timed out" in err_str.lower():
            return "Gemini request timed out. Please try again."
        return f"Gemini API request failed: {type(exc).__name__}"
