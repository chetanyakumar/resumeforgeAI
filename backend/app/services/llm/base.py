import re
import json
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
from app.core.exceptions import LLMValidationException, LLMProviderException


class BaseLLMProvider(ABC):
    """Abstract interface for reusable LLM providers (Gemini, OpenAI, Groq)."""

    @abstractmethod
    def generate_text(self, prompt: str, system_instruction: str = None, timeout_seconds: int = 30) -> str:
        """Generate plain text from LLM provider."""
        pass

    @abstractmethod
    def generate_structured_json(
        self, prompt: str, system_instruction: str = None, timeout_seconds: int = 45
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Generate structured JSON from LLM provider.
        Returns a tuple of (parsed_json_dict, metadata_dict).
        """
        pass

    @staticmethod
    def clean_json_response(raw_response: str) -> str:
        """
        Strip markdown code fences (e.g. ```json ... ```) and leading/trailing whitespace
        to extract pure JSON string.
        """
        if not raw_response:
            return ""

        text = raw_response.strip()

        # Remove markdown code block wrapping
        pattern = r"^```(?:json)?\s*([\s\S]*?)\s*```$"
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            text = match.group(1).strip()
        else:
            # Fallback for code block without closing fence or partial wrapping
            if text.startswith("```json"):
                text = text[7:].strip()
            elif text.startswith("```"):
                text = text[3:].strip()
            if text.endswith("```"):
                text = text[:-3].strip()

        return text

    @staticmethod
    def safe_parse_json(cleaned_text: str) -> Dict[str, Any]:
        """Safely attempt JSON parsing with error diagnostics."""
        try:
            return json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            raise LLMValidationException(
                f"Malformed JSON response from LLM: {str(e)}. Raw snippet: {cleaned_text[:200]}"
            )
