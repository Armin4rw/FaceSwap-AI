from pathlib import Path
import os

from app.storage import cleanup_expired_jobs


def test_cleanup_removes_only_expired_uuid_job_directories(tmp_path: Path):
    expired = tmp_path / ("a" * 32)
    fresh = tmp_path / ("b" * 32)
    unrelated = tmp_path / "keep-me"
    for folder in (expired, fresh, unrelated):
        folder.mkdir()
        (folder / "payload").write_text("temporary", encoding="utf-8")

    old_time = 1_000
    os.utime(expired, (old_time, old_time))
    os.utime(fresh, (1_950, 1_950))

    removed = cleanup_expired_jobs(tmp_path, ttl_seconds=900, now=2_000)

    assert removed == 1
    assert not expired.exists()
    assert fresh.exists()
    assert unrelated.exists()


def test_cleanup_handles_missing_root(tmp_path: Path):
    assert cleanup_expired_jobs(tmp_path / "missing", now=10) == 0
