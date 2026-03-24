from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from backend.src.infrastructure.storage.file_store import FileStore, StorageSettings
from worker.src.application.cleanup_expired_files import CleanupExpiredFilesService


def set_modified_time(path: Path, modified_at: datetime) -> None:
    timestamp = modified_at.timestamp()
    os.utime(path, (timestamp, timestamp))


@pytest.mark.asyncio
async def test_cleanup_service_removes_expired_paths_only(tmp_path: Path) -> None:
    store = FileStore(
        StorageSettings(
            storage_root=tmp_path / "data",
            output_root=tmp_path / "data" / "output",
            retention_minutes=30,
        )
    )
    store.ensure_roots()

    old_temp_dir = store._settings.storage_root / "tmp" / "expired-job"
    old_temp_dir.mkdir(parents=True)
    old_output_dir = store._settings.output_root / "expired-job"
    old_output_dir.mkdir(parents=True)
    fresh_output_dir = store._settings.output_root / "fresh-job"
    fresh_output_dir.mkdir(parents=True)

    expired_at = datetime.now(UTC) - timedelta(minutes=45)
    fresh_at = datetime.now(UTC)
    set_modified_time(old_temp_dir, expired_at)
    set_modified_time(old_output_dir, expired_at)
    set_modified_time(fresh_output_dir, fresh_at)

    service = CleanupExpiredFilesService(store)
    removed_paths = await service.run_once()

    removed_path_strings = {str(path) for path in removed_paths}
    assert str(old_temp_dir) in removed_path_strings
    assert str(old_output_dir) in removed_path_strings
    assert not old_temp_dir.exists()
    assert not old_output_dir.exists()
    assert fresh_output_dir.exists()
