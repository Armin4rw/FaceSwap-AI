from pathlib import Path
from uuid import uuid4
import io
import json
import os

from .storage import cleanup_expired_jobs

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PIL import Image, ImageOps, UnidentifiedImageError

from .processors.base import ProcessorNotConfigured

MAX_BYTES = 12 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
TMP_DIR = Path(os.getenv("TMP_DIR", "/tmp/faceswap-ai"))
JOB_TTL_SECONDS = int(os.getenv("JOB_TTL_SECONDS", "86400"))
TMP_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="FaceSwap AI API", version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health():
    from .processors.registry import get_processor
    try:
        processor = get_processor()
        processor_status = {"status": "configured", "name": processor.name, "version": processor.version}
    except ProcessorNotConfigured:
        processor_status = {"status": "not_configured"}
    return {"ok": True, "service": "FaceSwap AI API", "processor": processor_status}


async def validate_image(upload: UploadFile) -> tuple[bytes, tuple[int, int]]:
    raw = await upload.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "Image exceeds 12 MB limit")
    try:
        image = Image.open(io.BytesIO(raw))
        image.verify()
        image = Image.open(io.BytesIO(raw))
        actual_format = image.format
        dimensions = image.size
        if actual_format not in ALLOWED_FORMATS:
            raise HTTPException(415, "Only JPEG, PNG, and WEBP are supported")
        if image.width > 6000 or image.height > 6000:
            raise HTTPException(400, "Image dimensions are too large")
        image.load()
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(400, "Invalid or unsupported image")
    return raw, dimensions


@app.post("/api/jobs")
async def create_job(
    source: UploadFile = File(...),
    target: UploadFile = File(...),
    consent_confirmed: bool = False,
):
    if not consent_confirmed:
        raise HTTPException(400, "Permission confirmation is required for both images")

    source_bytes, source_dimensions = await validate_image(source)
    target_bytes, target_dimensions = await validate_image(target)
    cleanup_expired_jobs(TMP_DIR, ttl_seconds=JOB_TTL_SECONDS)
    job_id = uuid4().hex
    job_dir = TMP_DIR / job_id
    job_dir.mkdir(mode=0o700)
    try:
        source_path = job_dir / "source.jpg"
        target_path = job_dir / "target.jpg"
        for path, raw in ((source_path, source_bytes), (target_path, target_bytes)):
            with Image.open(io.BytesIO(raw)) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                image.save(path, format="JPEG", quality=96)
        manifest_path = job_dir / "job.json"
        manifest = {
            "job_id": job_id,
            "status": "processing",
            "source_dimensions": source_dimensions,
            "target_dimensions": target_dimensions,
        }
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    except Exception:
        for item in job_dir.glob("*"):
            item.unlink(missing_ok=True)
        job_dir.rmdir()
        raise HTTPException(500, "Could not safely store this job")

    try:
        from .processors.registry import get_processor
        processor = get_processor()
        result_path = await processor.process(source_path, target_path, job_dir / "output")
        if not result_path.is_file() or job_dir / "output" not in result_path.parents:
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
    return manifest


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    if not job_id.isalnum() or len(job_id) != 32:
        raise HTTPException(404, "Job not found")
    manifest = TMP_DIR / job_id / "job.json"
    if not manifest.is_file():
        raise HTTPException(404, "Job not found")
    return json.loads(manifest.read_text(encoding="utf-8"))


@app.get("/api/jobs/{job_id}/result")
async def get_result(job_id: str):
    if not job_id.isalnum() or len(job_id) != 32:
        raise HTTPException(404, "Result not found")
    result = TMP_DIR / job_id / "output" / "result.jpg"
    if not result.is_file():
        raise HTTPException(404, "Result not found")
    return FileResponse(result, media_type="image/jpeg", filename="faceswap-ai-edited.jpg")
