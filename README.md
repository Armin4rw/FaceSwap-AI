# FaceSwap AI — photo MVP

A consent-gated photo editing prototype. The backend now includes a first geometry-based image processor using MediaPipe Face Mesh and OpenCV. It runs on CPU for the initial prototype; cloud GPU execution is not configured.

## Included
- Next.js + TypeScript frontend
- FastAPI backend\n- Redis + RQ background job queue and separate worker
- JPEG, PNG and WEBP validation (12 MB maximum per image)
- Explicit permission confirmation for both uploaded images
- MediaPipe facial landmarks, triangle-based image warping and OpenCV blending
- Result endpoint: `GET /api/jobs/{job_id}/result`
- Visible `AI-EDITED` provenance label on exported images
- Dockerfile and Docker Compose for the API

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# activate the environment
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

### Backend with Docker
From the repository root:
```bash
docker compose up --build
```

## API
- Health: `GET /health`
- Create and process a job: `POST /api/jobs` (multipart fields: `source`, `target`, `consent_confirmed=true`)
- Read job: `GET /api/jobs/{job_id}`
- Download result: `GET /api/jobs/{job_id}/result`

Image jobs are queued in Redis and processed by a separate RQ worker; the API returns a job ID immediately and the frontend polls for completion. The first uploaded image supplies the facial geometry; the second image is the target. The current processor handles one detected face per image and may fail on occlusion, extreme angles, low resolution or mismatched lighting. It is an initial prototype, not a professional-grade identity-preserving system.

## Safety and privacy
Use only images of yourself or people who have explicitly agreed to this edit. Do not use the output to impersonate anyone or mislead viewers. The exported image carries a visible synthetic-edit label. Uploaded files are stored in a temporary job directory; automatic expiry, authentication, encrypted object storage, rate limiting and a background worker still need to be implemented before public deployment.

## Deployment status
The processor is wired into the API, but the cloud service has not yet been deployed or tested with real images. The current Docker image is CPU-based. GPU hosting, queue management, storage lifecycle and production monitoring are separate deployment tasks.


## Cloudflare Pages frontend deployment

The frontend is configured for Next.js static export. In Cloudflare Pages, connect this GitHub repository and use:
- Root directory: `frontend`
- Build command: `npm run build`
- Build output directory: `out`
- Production branch: `main`

Set `NEXT_PUBLIC_API_URL` to the HTTPS URL of the separately deployed FastAPI service when it is available. Until then, the static website can load, but image processing will show that the backend is not connected.

The Python API, Redis, and RQ worker are not hosted by this Pages deployment.
