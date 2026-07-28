import time
import logging
from typing import Dict, Any, Tuple
from app.core.config import settings
from app.core.exceptions import LLMProviderException, LLMValidationException
from app.services.llm.base import BaseLLMProvider

logger = logging.getLogger("resumeforge.llm.groq")

GROQ_API_BASE = "https://api.groq.com/openai/v1"


class GroqProvider(BaseLLMProvider):
    """Groq LLM provider using OpenAI-compatible REST API via httpx."""

    def __init__(self, api_key: str = None, model_name: str = None):
        self.api_key = api_key or settings.GROQ_API_KEY
        self.model_name = model_name or settings.GROQ_MODEL
        self.base_url = GROQ_API_BASE

    def _post(self, payload: dict, timeout: int = 60) -> dict:
        """Send POST to Groq OpenAI-compatible chat completions endpoint."""
        try:
            import httpx
        except ImportError:
            raise LLMProviderException(
                "httpx is required for GroqProvider. Run: pip install httpx",
                status_code=500,
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        url = f"{self.base_url}/chat/completions"
        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(url, json=payload, headers=headers)
            if resp.status_code == 429:
                retry_after = resp.headers.get("Retry-After", "")
                raise LLMProviderException(
                    f"Groq rate limit exceeded (429). Retry-After: {retry_after}",
                    status_code=429,
                )
            if resp.status_code in (500, 502, 503, 504):
                raise LLMProviderException(
                    f"Groq temporary server error ({resp.status_code}). Please retry.",
                    status_code=resp.status_code,
                )
            if resp.status_code == 401:
                raise LLMProviderException(
                    "Groq API key is invalid or unauthorized (401).",
                    status_code=401,
                )
            if resp.status_code == 400:
                raise LLMProviderException(
                    f"Groq bad request (400): {resp.text[:200]}",
                    status_code=400,
                )
            resp.raise_for_status()
            return resp.json()
        except LLMProviderException:
            raise
        except Exception as e:
            err = str(e)
            if "timed out" in err.lower() or "timeout" in err.lower():
                raise LLMProviderException(
                    "Groq request timed out. Please try again.",
                    status_code=504,
                )
            raise LLMProviderException(
                f"Groq network error: {type(e).__name__}",
                status_code=503,
            )

    def generate_text(
        self, prompt: str, system_instruction: str = None, timeout_seconds: int = 60
    ) -> str:
        """Generate plain text using Groq chat completions API."""
        if not self.api_key:
            raise LLMProviderException(
                "Groq API key is not configured. Set GROQ_API_KEY in backend/.env",
                status_code=500,
            )

        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": 0.3,
        }

        logger.info(
            f"Groq Request Started: provider=groq model={self.model_name} endpoint=generate_text"
        )
        start_time = time.time()
        try:
            data = self._post(payload, timeout=timeout_seconds)
            text = data["choices"][0]["message"]["content"] or ""
            elapsed_ms = int((time.time() - start_time) * 1000)
            logger.info(
                f"Groq Request Finished: provider=groq model={self.model_name} status=success duration_ms={elapsed_ms}"
            )
            return text
        except LLMProviderException:
            raise
        except Exception as e:
            elapsed_ms = int((time.time() - start_time) * 1000)
            logger.error(
                f"Groq generate_text failed: provider=groq model={self.model_name} exception_type={type(e).__name__} duration_ms={elapsed_ms}",
                exc_info=True,
            )
            raise LLMProviderException(f"Groq API request failed: {type(e).__name__}", status_code=500)

    def generate_structured_json(
        self, prompt: str, system_instruction: str = None, timeout_seconds: int = 60
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Generate structured JSON using Groq chat completions API."""
        if not self.api_key:
            raise LLMProviderException(
                "Groq API key is not configured. Set GROQ_API_KEY in backend/.env",
                status_code=500,
            )

        json_prompt = prompt + "\n\nIMPORTANT: Return ONLY valid raw JSON. No markdown fences. No explanation text."
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": json_prompt})

        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
        }

        logger.info(
            f"Groq Request Started: provider=groq model={self.model_name} endpoint=generate_structured_json"
        )
        start_time = time.time()
        try:
            data = self._post(payload, timeout=timeout_seconds)
            raw_text = data["choices"][0]["message"]["content"] or ""
            usage = data.get("usage", {})

            cleaned = self.clean_json_response(raw_text)
            parsed = self.safe_parse_json(cleaned)

            elapsed_ms = int((time.time() - start_time) * 1000)
            metadata = {
                "provider": "groq",
                "model": self.model_name,
                "processing_time_ms": elapsed_ms,
                "token_usage": {
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "candidates_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0),
                },
            }
            logger.info(
                f"Groq Request Finished: provider=groq model={self.model_name} status=success duration_ms={elapsed_ms}"
            )
            return parsed, metadata

        except LLMValidationException:
            raise
        except LLMProviderException:
            raise
        except Exception as e:
            elapsed_ms = int((time.time() - start_time) * 1000)
            logger.error(
                f"Groq generate_structured_json failed: provider=groq model={self.model_name} exception_type={type(e).__name__} duration_ms={elapsed_ms}",
                exc_info=True,
            )
            raise LLMProviderException(f"Groq API request failed: {type(e).__name__}", status_code=500)
