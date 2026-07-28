import json
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from app.core.config import settings
from app.core.exceptions import NotFoundException
from app.schemas.export import VersionSnapshot, VersionCompareResponse
from app.services.tailoring_service import tailoring_service

logger = logging.getLogger("resumeforge.services.version")

VERSION_STORE = {}


class VersionService:
    """Manages saved resume version snapshots and version comparison diffing."""

    def _get_versions_dir(self) -> Path:
        v_dir = Path(settings.UPLOAD_DIR) / "versions"
        v_dir.mkdir(parents=True, exist_ok=True)
        return v_dir

    def save_version(self, snapshot: VersionSnapshot):
        VERSION_STORE[snapshot.version_id] = snapshot.model_dump()
        file_path = self._get_versions_dir() / f"{snapshot.version_id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(snapshot.model_dump(), f, indent=2)

    def load_version(self, version_id: str) -> VersionSnapshot:
        if version_id in VERSION_STORE:
            return VersionSnapshot(**VERSION_STORE[version_id])

        file_path = self._get_versions_dir() / f"{version_id}.json"
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                VERSION_STORE[version_id] = data
                return VersionSnapshot(**data)

        raise NotFoundException(f"Resume version with ID '{version_id}' not found.")

    def create_version_snapshot(
        self,
        tailoring_id: str = None,
        resume_data: dict = None,
        template: str = "modern",
        ats_score: int = None,
        notes: str = None
    ) -> VersionSnapshot:
        """Create and persist a new version snapshot."""
        if not resume_data and tailoring_id:
            res_obj = tailoring_service.assemble_final_resume(tailoring_id)
            resume_data = res_obj.model_dump()

        if not resume_data:
            raise ValueError("Must provide either a valid tailoring_id or resume_data object.")

        existing_versions = self.list_versions()
        version_number = len(existing_versions) + 1
        version_id = f"v{version_number}-{uuid.uuid4().hex[:8]}"

        snapshot = VersionSnapshot(
            version_id=version_id,
            version_number=version_number,
            created_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
            template=template,
            ats_score=ats_score,
            notes=notes or f"Snapshot v{version_number} saved",
            resume_data=resume_data,
        )

        self.save_version(snapshot)
        return snapshot

    def list_versions(self) -> List[VersionSnapshot]:
        """List all saved version snapshots ordered by version number."""
        v_dir = self._get_versions_dir()
        versions = []
        for file_path in v_dir.glob("*.json"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    versions.append(VersionSnapshot(**data))
            except Exception as e:
                logger.warning(f"Failed to read version snapshot file '{file_path}': {str(e)}")

        versions.sort(key=lambda x: x.version_number, reverse=True)
        return versions

    def compare_versions(self, version_a_id: str, version_b_id: str) -> VersionCompareResponse:
        """Compare Version A vs Version B and compute section diffs."""
        v_a = self.load_version(version_a_id)
        v_b = self.load_version(version_b_id)

        data_a = v_a.resume_data
        data_b = v_b.resume_data

        diff_summary = {
            "summary_changed": data_a.get("professional_summary") != data_b.get("professional_summary"),
            "skills_changed": data_a.get("skills") != data_b.get("skills"),
            "experience_changed": data_a.get("experience") != data_b.get("experience"),
            "projects_changed": data_a.get("projects") != data_b.get("projects"),
        }

        return VersionCompareResponse(
            version_a=v_a,
            version_b=v_b,
            diff_summary=diff_summary,
        )


version_service = VersionService()
