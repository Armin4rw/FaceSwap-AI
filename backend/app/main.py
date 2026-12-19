from pathlib import Path
from uuid import uuid4
import io
import json
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

MAX_BYTES = 12 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
TMP_DIR = Path(os.getenv("TMP_DIR", "/tmp/faceswap-ai"))
TMP_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="FaceSwap AI API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
async def health():
    return {"ok": True, "service": "FaceSwap AI API", "processor": "not_configured"}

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

    job_id = uuid4().hex
    job_dir = TMP_DIR / job_id
    job_dir.mkdir(mode=0o700)
    try:
        (job_dir / "source.bin").write_bytes(source_bytes)
        (job_dir / "target.bin").write_bytes(target_bytes)
        (job_dir / "job.json").write_text(json.dumps({
            "job_id": job_id,
            "status": "awaiting_processor",
            "source_dimensions": source_dimensions,
            "target_dimensions": target_dimensions,
        }), encoding="utf-8")
    except Exception:
        for item in job_dir.glob("*"):
            item.unlink(missing_ok=True)
        job_dir.rmdir()
        raise HTTPException(500, "Could not safely store this job")

    return {
        "job_id": job_id,
        "status": "awaiting_processor",
        "source_dimensions": source_dimensions,
        "target_dimensions": target_dimensions,
        "message": "Images validated. A compatible licensed processor must be configured before processing."
    }

@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    if not job_id.isalnum() or len(job_id) != 32:
        raise HTTPException(404, "Job not found")
    manifest = TMP_DIR / job_id / "job.json"
    if not manifest.is_file():
        raise HTTPException(404, "Job not found")
    return json.loads(manifest.read_text(encoding="utf-8"))
