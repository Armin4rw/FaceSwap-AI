# FaceSwap AI — MVP starter

This starter creates a private photo-processing web app scaffold. It includes:
- Next.js upload interface
- FastAPI upload endpoint
- image type/size validation
- per-job random IDs and temporary file handling
- a processor interface that intentionally remains unconfigured

## Important
The AI processor is not bundled. Connect only a properly licensed image-processing provider/model and process images only when the depicted people have explicitly consented. Do not use the app to impersonate people or create deceptive material. Add a visible synthetic-media label to exported results before enabling production use.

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
npm run dev
```

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `frontend/.env.local`.

This is a development scaffold, not a production deployment. Before deployment add authentication, rate limiting, private object storage, malware scanning, retention/deletion jobs, and a GPU worker queue.
