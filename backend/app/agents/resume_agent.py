import logging
from typing import Dict, Any, Tuple
from app.core.exceptions import DocumentParsingException, LLMValidationException
from app.services.llm.factory import LLMFactory
from app.schemas.resume import ParsedResume
from app.prompts.resume_prompts import (
    RESUME_PARSER_SYSTEM_INSTRUCTION,
    RESUME_PARSER_USER_PROMPT,
)

logger = logging.getLogger("resumeforge.agents.resume")


class ResumeParserAgent:
    """Agent that converts raw extracted resume text into structured ParsedResume JSON."""

    def __init__(self, provider_name: str = None):
        self.llm_provider = LLMFactory.get_provider(provider_name)

    def parse_resume(self, raw_resume_text: str) -> Tuple[ParsedResume, Dict[str, Any]]:
        """
        Parse raw resume text into ParsedResume model.
        Returns tuple of (validated_ParsedResume, metadata_dict).
        """
        if not raw_resume_text or not raw_resume_text.strip():
            raise DocumentParsingException("Resume text is empty or unavailable for parsing.")

        user_prompt = RESUME_PARSER_USER_PROMPT.format(raw_resume_text=raw_resume_text.strip())

        try:
            parsed_dict, metadata = self.llm_provider.generate_structured_json(
                prompt=user_prompt,
                system_instruction=RESUME_PARSER_SYSTEM_INSTRUCTION,
                timeout_seconds=45,
            )

            validated_resume = self._validate_and_normalize(parsed_dict)
            return validated_resume, metadata

        except LLMValidationException:
            # First retry attempt with explicit correction warning
            logger.warning("First parsing attempt failed Pydantic validation. Retrying once...")
            retry_prompt = user_prompt + "\n\nCRITICAL: Ensure JSON strictly follows all field names and types."
            parsed_dict, metadata = self.llm_provider.generate_structured_json(
                prompt=retry_prompt,
                system_instruction=RESUME_PARSER_SYSTEM_INSTRUCTION,
                timeout_seconds=45,
            )
            validated_resume = self._validate_and_normalize(parsed_dict)
            return validated_resume, metadata

    def _validate_and_normalize(self, data_dict: Dict[str, Any]) -> ParsedResume:
        """Validate raw dictionary against ParsedResume model and sanitize nulls/empty lists."""
        if not isinstance(data_dict, dict):
            raise LLMValidationException("LLM returned non-dictionary top-level JSON structure.")

        try:
            return ParsedResume(**data_dict)
        except Exception as e:
            raise LLMValidationException(f"Failed to validate parsed resume schema: {str(e)}")
