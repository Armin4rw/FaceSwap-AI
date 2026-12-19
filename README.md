# FaceSwap AI — consent-based photo editing MVP

A private-use, consent-gated photo editing prototype. The frontend is Next.js + TypeScript and the backend is FastAPI. The current processor uses MediaPipe Face Mesh and OpenCV geometry on CPU; it is an experimental prototype, not a professional identity-preserving model and not a GPU service.

## Included
- Next.js + TypeScript frontend
- FastAPI backend with background processing
- JPEG, PNG and WEBP validation (12 MB maximum per image)
- Explicit permission confirmation for both uploaded images
- MediaPipe facial landmarks, triangle-based image warping and OpenCV blending
- Result endpoint: `GET /api/jobs/{job_id}/result`
- Visible `AI-EDITED` provenance label on exported images
- Dockerfile and Docker Compose for local testing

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

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `frontend/.env.local`.

### Backend with Docker
From the repository root:
```bash
docker compose up --build
```

## API
- Health: `GET /health`
- Create a job: `POST /api/jobs` (multipart fields: `source`, `target`, `consent_confirmed=true`)
- Read job: `GET /api/jobs/{job_id}`
- Download result: `GET /api/jobs/{job_id}/result`

The first uploaded image supplies facial geometry; the second image is the target. The current processor handles one detected face per image and may fail on occlusion, extreme angles, low resolution or mismatched lighting. It is an initial CPU prototype, not a professional-grade identity-preserving system.

## Backend deployment on Render
A starter Render Blueprint is provided in `render.yaml`. In Render, create a new Blueprint from this GitHub repository and deploy the `faceswap-ai-api` service. After deployment, check `https://YOUR-SERVICE.onrender.com/health`.

Then add `NEXT_PUBLIC_API_URL=https://YOUR-SERVICE.onrender.com` to the Cloudflare Worker build environment for the frontend and redeploy the frontend. The Render service is configured to allow requests from the current Cloudflare Worker URL.

The free Render service uses temporary local storage and may sleep when idle. Do not treat this MVP as production storage. The current processor is CPU-based; GPU hosting, durable private object storage, authentication, rate limiting, retention controls and production monitoring are not configured.

## Safety and privacy
Use only images of yourself or people who have explicitly agreed to this edit. Do not use the output to impersonate anyone or mislead viewers. The exported image carries a visible synthetic-edit label. Uploaded files are stored temporarily; the current prototype is not suitable for sensitive or private images until authentication, secure storage, and reliable deletion are implemented.
