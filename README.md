# FaceSwap AI — MVP starter

A consent-based photo editing web app scaffold. The current version includes a Next.js upload interface and a FastAPI backend. **No face-swap model is connected yet.**

## Included
- Next.js + TypeScript frontend
- FastAPI backend
- JPEG, PNG and WEBP validation (12 MB maximum per image)
- Private temporary job directories and a job-status endpoint
- Dockerfile and Docker Compose for the API
- Explicit permission confirmation in the upload flow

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

API health: `GET /health`
Create job: `POST /api/jobs` (multipart fields: `source`, `target`, `consent_confirmed=true`)
Read job: `GET /api/jobs/{job_id}`

## Processor status
The API validates and stores uploaded images but does not process them yet. The available GPU catalog was checked; its listed image models do not accept reference-image inputs, so they are not suitable for this workflow. Do not rent a GPU or claim processing is active until a compatible, licensed processor is selected.

## Before production
- Connect a licensed image processor with explicit consent requirements.
- Add authentication, rate limiting, private encrypted object storage, malware scanning, automatic deletion and a GPU worker queue.
- Add a clear synthetic-media label to exported images.
- Review provider terms, model licence and data-retention policy.
- Never use the app to impersonate someone or mislead viewers about whether an image is authentic.

This repository is a development scaffold, not a production-ready service.


## Processor adapter (new)

A processor interface has been added under `backend/app/processors/`. It deliberately fails closed: no model weights are bundled, and setting an environment variable does not activate an unreviewed processor. Before enabling cloud inference, review the source-code license and model-weight license separately, confirm cloud-hosting permission, and implement private storage, short retention, and synthetic-media disclosure. See `backend/app/processors/README.md`.
