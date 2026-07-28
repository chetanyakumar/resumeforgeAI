import logging
from typing import Dict, Any, List
from app.schemas.resume import ParsedResume
from app.schemas.tailoring import TailoringSuggestion, TailoringResponse
from app.services.unsupported_claim_service import unsupported_claim_service

logger = logging.getLogger("resumeforge.services.change_manager")


class ChangeManager:
    """Manages suggestion lifecycle (accept, reject, edit, restore) and re-evaluates risks on manual edit."""

    def update_suggestion_status(
        self,
        tailoring_record: Dict[str, Any],
        change_id: str,
        new_status: str,
        edited_text: str = None,
        parsed_resume: ParsedResume = None
    ) -> Dict[str, Any]:
        """Update suggestion status and re-run unsupported claim detector if edited."""
        suggestions = tailoring_record.get("suggestions", [])
        updated = False

        for idx, sug_dict in enumerate(suggestions):
            sug = TailoringSuggestion(**sug_dict)
            if sug.change_id == change_id:
                sug.status = new_status
                if new_status == "edited" and edited_text:
                    sug.edited_text = edited_text
                    if parsed_resume:
                        sug = unsupported_claim_service.scan_suggestion(sug, parsed_resume)
                elif new_status == "pending" or new_status == "accepted" or new_status == "rejected":
                    if edited_text is None and new_status != "edited":
                        sug.edited_text = None

                suggestions[idx] = sug.model_dump()
                updated = True
                break

        if not updated:
            raise KeyError(f"Suggestion change ID '{change_id}' not found in tailoring record.")

        tailoring_record["suggestions"] = suggestions
        return tailoring_record


change_manager = ChangeManager()
