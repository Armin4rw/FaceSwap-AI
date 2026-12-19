from __future__ import annotations

import shutil
import time
from pathlib import Path


def cleanup_expired_jobs(root: Path, ttl_seconds: int = 86_400, now: float | None = None) -> int:
    """Remove expired UUID-named job folders; return the number removed."""
    if ttl_seconds < 1:
        raise ValueError("ttl_seconds must be positive")
    current = time.time() if now is None else now
    removed = 0
    if not root.exists():
        return removed
    for job_dir in root.iterdir():
        if not job_dir.is_dir() or len(job_dir.name) != 32:
            continue
        try:
            int(job_dir.name, 16)
            if current - job_dir.stat().st_mtime >= ttl_seconds:
                shutil.rmtree(job_dir)
                removed += 1
        except (ValueError, FileNotFoundError, PermissionError, OSError):
            continue
    return removed
