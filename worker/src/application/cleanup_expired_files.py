from __future__ import annotations

import shutil
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from backend.src.infrastructure.storage.file_store import FileStore


@dataclass(slots=True)
class CleanupExpiredFilesService:
    file_store: FileStore

    async def run_once(self) -> list[Path]:
        now = datetime.now(UTC)
        cutoff = now - timedelta(minutes=self.file_store._settings.retention_minutes)
        removed_paths: list[Path] = []

        for root in (
            self.file_store._settings.storage_root / "tmp",
            self.file_store._settings.output_root,
        ):
            if not root.exists():
                continue

            for path in root.iterdir():
                modified_at = datetime.fromtimestamp(path.stat().st_mtime, tz=UTC)
                if modified_at <= cutoff:
                    self._delete_path(path)
                    removed_paths.append(path)

        return removed_paths

    def _delete_path(self, path: Path) -> None:
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=False)
        elif path.exists():
            path.unlink()
