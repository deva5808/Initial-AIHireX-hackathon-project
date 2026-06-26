# AIHireX

Explainable AI-based Intelligent Candidate Discovery System for semantic resume ranking.

## Features

- Job description parsing
- PDF resume parsing with PyMuPDF
- Semantic matching with `BAAI/bge-small-en-v1.5`
- Weighted explainable scoring
- Suspicious profile detection
- Candidate ranking
- XLSX export
- Streamlit dashboard
- FastAPI service

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## API

```bash
uvicorn api.main:app --reload
```
