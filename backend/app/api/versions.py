from typing import List
from fastapi import APIRouter, HTTPException, status
from app.schemas.export import (
    CreateVersionRequest,
    VersionSnapshot,
    VersionCompareRequest,
    VersionCompareResponse,
)
from app.services.version_service import version_service

router = APIRouter(prefix="/api/versions", tags=["Versions"])


@router.post("", response_model=VersionSnapshot, status_code=status.HTTP_201_CREATED)
async def create_version(payload: CreateVersionRequest):
    """Save a resume version snapshot."""
    try:
        snapshot = version_service.create_version_snapshot(
            tailoring_id=payload.tailoring_id,
            resume_data=payload.resume_data,
            template=payload.template,
            ats_score=payload.ats_score,
            notes=payload.notes,
        )
        return snapshot
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to save version: {str(e)}")


@router.get("", response_model=List[VersionSnapshot])
async def list_versions():
    """List all saved resume version snapshots."""
    return version_service.list_versions()


@router.get("/{id}", response_model=VersionSnapshot)
async def get_version(id: str):
    """Retrieve details for a specific saved version snapshot."""
    try:
        return version_service.load_version(id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Version '{id}' not found.")


@router.post("/compare", response_model=VersionCompareResponse)
async def compare_versions(payload: VersionCompareRequest):
    """Compare Version A vs Version B and return section diffs."""
    try:
        return version_service.compare_versions(payload.version_a_id, payload.version_b_id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Version comparison failed: {str(e)}")
