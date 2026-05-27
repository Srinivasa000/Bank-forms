# Offline Document Intelligence Platform

AI-powered document intelligence for Indian bank forms and medical documents. The stack is fully local: no OpenAI, Gemini, Supabase, or paid cloud AI APIs.

## Architecture

- Frontend: Next.js, TypeScript, TailwindCSS
- Backend: FastAPI, Python 3.13
- Local LLM: Ollama with `phi3:mini` by default; `llama3.2:3b` is a good alternative
- OCR: EasyOCR by default, with a clean service boundary for PaddleOCR
- Speech-to-text: local Whisper model through faster-whisper
- Database: SQLite by default; PostgreSQL can be added behind the repository boundary
- Storage: local filesystem under `backend/data/storage`
- Export: structured JSON

## Folder Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/               # FastAPI routes
│   │   ├── core/              # local config and offline auth shim
│   │   ├── db/                # SQLite setup
│   │   ├── models/            # Pydantic contracts
│   │   ├── repositories/      # persistence boundary
│   │   └── services/          # OCR, Ollama, validation, voice, export
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/
│       ├── components/
│       ├── hooks/
│       └── lib/
└── docker-compose.yml
```

## Features

- Upload PDF, PNG, JPG, or WEBP documents
- Choose bank form mode or medical document mode
- OCR extracts text locally
- Ollama detects fillable fields and returns structured JSON
- Multilingual explanations: English, Telugu, Hindi, Tamil, Kannada
- Text and voice answers
- Local Whisper maps speech to transcript
- Ollama maps transcript to fields
- Repeated-value autofill with safe heuristics
- Medical mode explains medicines, dosage, side effects, and reports in simple language
- JSON export with source OCR, fields, answers, validation, and medical insights
- Heuristic fallback when Ollama is unavailable

## Local Setup

Install Ollama:

```powershell
winget install Ollama.Ollama
```

Pull a small CPU-friendly model:

```powershell
ollama pull phi3:mini
```

Create environment files:

```powershell
cd "C:\Users\srini\AI Document Intelligence Platform"
copy .env.example .env
copy frontend\.env.example frontend\.env
```

Install backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Install frontend:

```powershell
cd ..\frontend
npm.cmd install
```

Run backend:

```powershell
cd "C:\Users\srini\AI Document Intelligence Platform\backend"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Run frontend:

```powershell
cd "C:\Users\srini\AI Document Intelligence Platform\frontend"
npm.cmd run dev -- --hostname 127.0.0.1 --port 3000
```

Open:

```text
http://127.0.0.1:3000
```

## Docker Setup

```powershell
docker compose up --build
```

Then pull a model inside the Ollama container:

```powershell
docker compose exec ollama ollama pull phi3:mini
```

## API Routes

- `GET /health`
- `POST /api/forms/upload`
- `GET /api/forms/{form_id}`
- `POST /api/forms/{form_id}/explain`
- `POST /api/forms/{form_id}/validate`
- `POST /api/forms/{form_id}/autofill`
- `POST /api/forms/{form_id}/assistant`
- `POST /api/forms/{form_id}/voice`
- `POST /api/forms/{form_id}/export`
- `GET /api/files/{path}`

## Environment

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
APP_ENV=development
API_CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
API_PUBLIC_URL=http://127.0.0.1:8000
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=phi3:mini
OLLAMA_TIMEOUT_SECONDS=120
WHISPER_MODEL=base
WHISPER_DEVICE=cpu
DATABASE_URL=sqlite:///./data/documents.db
LOCAL_STORAGE_DIR=./data/storage
OCR_LANGUAGES=en,hi,ta,te,kn
OCR_GPU=false
```

## Example Prompts

Bank field extraction:

```text
Extract fillable fields from OCR text for an Indian bank form. Return only JSON with id, label, type, required, repeated_key, placeholder, confidence, and validation_hint. Never invent IDs or account details.
```

Medical explanation:

```text
Explain medicines, dosage, side effects, and report values in simple language. Do not diagnose. Do not change dosage. Use only OCR text. Return only JSON.
```

Voice mapping:

```text
Map this transcript to known field IDs. Only fill values explicitly spoken. Never invent IDs, dosage, dates, or report values. Return only JSON.
```

## Low-Resource Recommendations

- Best default: `phi3:mini`
- Alternative: `llama3.2:3b`
- Whisper: start with `base`; use `tiny` for older laptops
- OCR: keep `OCR_GPU=false` for CPU-only machines
- Keep PDFs short or split large scanned documents before upload

EasyOCR and faster-whisper download model weights the first time a model is used. For strict offline environments, warm them once while online or point `WHISPER_MODEL` to a local model directory and keep OCR weights in the local cache.

## Security Best Practices

- Do not expose Ollama directly to the public internet.
- Keep documents under local encrypted disk storage where possible.
- Do not log raw medical documents in production.
- Add user authentication before multi-user deployment.
- Treat medical explanations as educational support, not diagnosis.
- Back up `backend/data/documents.db` and `backend/data/storage` together.

## Production Deployment

For fully offline production, deploy on a private workstation, LAN server, or VPS where Ollama and the FastAPI service run on the same host or private network.

Recommended layout:

- Reverse proxy: Caddy or Nginx
- Frontend: Next.js standalone build
- Backend: Uvicorn behind reverse proxy
- Ollama: bound to localhost or private Docker network
- Database: SQLite for single-machine use; PostgreSQL for team/multi-user use
- Storage: local disk or mounted encrypted volume

## Free/Open-Source Alternatives

- LLM: Ollama, llama.cpp, LM Studio local server
- Models: Phi-3 Mini, Llama 3.2 3B, Mistral 7B, Gemma 2B/7B
- OCR: EasyOCR, PaddleOCR, docTR
- Speech-to-text: faster-whisper, Whisper, whisper.cpp
- Database: SQLite, PostgreSQL
- Storage: local filesystem, MinIO
- Deployment: Docker Compose, Caddy, Nginx, systemd

## Testing

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest

cd ..\frontend
npm.cmd run lint
npm.cmd run build
```
