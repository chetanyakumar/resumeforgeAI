from typing import Optional
from fastapi import APIRouter, HTTPException, status
from app.schemas.tailoring import (
    TailoringRequest,
    TailoringResponse,
    UpdateChangeRequest,
    AssembleRequest,
)
from app.schemas.resume import ParsedResume
from app.services.tailoring_service import tailoring_service

router = APIRouter(prefix="/api/tailoring", tags=["Tailoring"])


@router.post("", response_model=TailoringResponse, status_code=status.HTTP_200_OK)
async def create_tailoring(payload: TailoringRequest):
    """
    Initiate an AI-powered truthful resume tailoring process.
    Tailors selected sections (summary, skills, experience, projects) without fabricating facts.
    """
    try:
        response = tailoring_service.create_tailoring_session(payload)
        return response
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Tailoring failed: {str(e)}")


@router.get("/{id}", response_model=TailoringResponse)
async def get_tailoring(id: str):
    """Retrieve tailoring session details and suggestions by tailoring ID."""
    try:
        return tailoring_service.get_tailoring_session(id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Tailoring session '{id}' not found.")


@router.put("/{id}/changes/{change_id}", response_model=TailoringResponse)
async def update_change(id: str, change_id: str, payload: UpdateChangeRequest):
    """
    Update status of an individual suggestion (accept, reject, edit, restore).
    If edited text is provided, re-validates claims for unsupported items.
    """
    try:
        return tailoring_service.update_change(
            tailoring_id=id,
            change_id=change_id,
            new_status=payload.status,
            edited_text=payload.edited_text,
        )
    except KeyError as ke:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ke))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Change update failed: {str(e)}")


@router.post("/{id}/assemble", response_model=ParsedResume)
async def assemble_resume(id: str, payload: Optional[AssembleRequest] = None):
    """Assemble final tailored ParsedResume JSON from accepted and edited suggestions."""
    try:
        override_sugs = payload.suggestions if payload else None
        return tailoring_service.assemble_final_resume(id, override_sugs)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Resume assembly failed: {str(e)}")
