from pathlib import Path
from uuid import uuid4
import io
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

MAX_BYTES = 12 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
TMP_DIR = Path(os.getenv("TMP_DIR", "/tmp/faceswap-ai"))
TMP_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="FaceSwap AI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
async def health():
    return {"ok": True, "service": "FaceSwap AI API"}

async def validate_image(upload: UploadFile) -> tuple[bytes, Image.Image]:
    raw = await upload.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "Image exceeds 12 MB limit")
    try:
        image = Image.open(io.BytesIO(raw))
        image.verify()
        image = Image.open(io.BytesIO(raw)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(400, "Invalid or unsupported image")
    if image.format not in ALLOWED_FORMATS and upload.content_type not in {
        "image/jpeg", "image/png", "image/webp"
    }:
        raise HTTPException(415, "Only JPEG, PNG, and WEBP are supported")
    if image.width > 6000 or image.height > 6000:
        raise HTTPException(400, "Image dimensions are too large")
    return raw, image

@app.post("/api/jobs")
async def create_job(
    source: UploadFile = File(...),
    target: UploadFile = File(...),
    consent_confirmed: bool = False,
):
    if not consent_confirmed:
        raise HTTPException(400, "Confirm that you have permission to use both images")

    source_bytes, source_image = await validate_image(source)
    target_bytes, target_image = await validate_image(target)

    job_id = uuid4().hex
    job_dir = TMP_DIR / job_id
    job_dir.mkdir(mode=0o700)

    # Store only in a private temporary directory. A production system should
    # use encrypted private object storage and automatic deletion policies.
    (job_dir / "source.bin").write_bytes(source_bytes)
    (job_dir / "target.bin").write_bytes(target_bytes)

    # Deliberately no face-swap model is bundled. Connect a licensed,
    # consent-based processor behind this interface before enabling jobs.
    return {
        "job_id": job_id,
        "status": "queued",
        "source_dimensions": list(source_image.size),
        "target_dimensions": list(target_image.size),
        "message": "Upload validated. AI worker is not configured yet."
    }
