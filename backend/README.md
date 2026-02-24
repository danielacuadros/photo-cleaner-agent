# Photo Cleaner Agent Backend

FastAPI backend for scanning media folders, detecting screenshots and duplicates, handling an internal recycle bin, and generating run reports.

## Requirements

- Python 3.11+
- `pip` (or another Python package manager)

## Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Optional development dependencies:

```bash
pip install -e ".[dev]"
```

## Run

```bash
uvicorn app.main:app --reload
```

API base URL:

- `http://127.0.0.1:8000/api/v1`

## Endpoints

- `GET /api/v1/health`
- `POST /api/v1/scan/run`
- `GET /api/v1/scan/{run_id}`
- `GET /api/v1/scan/{run_id}/duplicates`
- `GET /api/v1/scan/{run_id}/screenshots`
- `GET /api/v1/recycle-bin?base_dir=<path>`
- `POST /api/v1/recycle-bin/restore`
- `POST /api/v1/recycle-bin/empty`

## Tests

```bash
pytest
```

