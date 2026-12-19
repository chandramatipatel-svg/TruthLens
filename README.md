# TruthLens
### Evidence-Grounded AI Response Verification System

TruthLens is an AI-powered application that verifies factual claims against a collection of uploaded documents. It combines semantic search, natural language inference (NLI), and evidence retrieval to help users understand whether a claim is supported, contradicted, or unsupported by available evidence.

## Features

- Upload PDF and TXT documents.
- Extract and process document text.
- Split documents into searchable chunks.
- Generate semantic embeddings using Sentence Transformers.
- Retrieve relevant evidence using FAISS.
- Verify claims using a DeBERTa-based NLI model.
- Classify claims as Supported, Contradicted, or Unsupported.
- Display confidence scores and review indicators.
- Maintain verification history.

## Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite / PostgreSQL
- PyMuPDF

### AI / Machine Learning
- Sentence Transformers
- FAISS
- PyTorch
- Hugging Face Transformers
- DeBERTa NLI

### Frontend
- Next.js
- React
- TypeScript

## Project Structure

```text
TruthLens/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   └── requirements.txt
├── frontend/
├── ml_pipeline/
│   ├── claim_extraction/
│   ├── document_processing/
│   ├── embeddings/
│   ├── retrieval/
│   └── verification/
├── tests/
│   └── ml/
├── storage/
├── .env.example
└── README.md


## Local Setup

### Backend
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
$env:PYTHONPATH = "$PWD\backend;$PWD"
python -m uvicorn app.main:app --reload --app-dir backend
```

Backend: http://127.0.0.1:8000

### Frontend

Run from frontend folder: cd frontend, then
pm install and
pm run dev.

Frontend: http://localhost:3000

## API Endpoints

- GET /documents
- POST /documents/upload
- POST /verification/verify
- GET /verification/history

## Testing

5 ML tests currently pass.

## Limitations

- Unsupported does not necessarily mean false.
- Model confidence is not a calibrated probability.
- Results depend on uploaded evidence quality.

## Future Improvements

- Cloud deployment
- Improved evidence ranking
- User authentication
