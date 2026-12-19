from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from .processors.base import ProcessorNotConfigured
from .processors.registry import get_processor

TMP_DIR = Path(os.getenv("TMP_DIR", "/tmp/faceswap-ai"))


def process_job(job_id: str) -> dict:
    if not job_id.isalnum() or len(job_id) != 32:
        raise ValueError("Invalid job identifier")
    job_dir = TMP_DIR / job_id
    manifest_path = job_dir / "job.json"
    if not manifest_path.is_file():
        raise FileNotFoundError("Job does not exist")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["status"] = "processing"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    try:
        processor = get_processor()
        output_path = asyncio.run(
            processor.process(job_dir / "source.jpg", job_dir / "target.jpg", job_dir / "output")
        )
        output_dir = (job_dir / "output").resolve()
        if not output_path.is_file() or output_dir not in output_path.resolve().parents:
            raise RuntimeError("Processor returned an invalid output path")
        manifest.update({
            "status": "completed",
            "processor": processor.name,
            "result_url": f"/api/jobs/{job_id}/result",
        })
    except (ValueError, ProcessorNotConfigured) as exc:
        manifest.update({"status": "failed", "error": str(exc)})
    except Exception:
        manifest.update({"status": "failed", "error": "Image processing failed"})
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return {"job_id": job_id, "status": manifest["status"]}
