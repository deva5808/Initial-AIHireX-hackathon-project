"""FastAPI interface for AIHireX."""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from aihix.exporter import ExcelExporter
from aihix.logging_config import configure_logging
from aihix.pipeline import AIHireXPipeline

configure_logging()

app = FastAPI(title="AIHireX API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""

    return {"status": "ok"}


@app.post("/analyze")
async def analyze(jd_text: str = Form(...), resumes: list[UploadFile] = File(...)) -> dict[str, object]:
    """Analyze uploaded resumes against a JD."""

    if not resumes:
        raise HTTPException(status_code=400, detail="At least one resume PDF is required.")

    with tempfile.TemporaryDirectory() as temp_dir:
        paths: list[Path] = []
        for resume in resumes:
            if not resume.filename.lower().endswith(".pdf"):
                raise HTTPException(status_code=400, detail=f"{resume.filename} is not a PDF.")
            path = Path(temp_dir) / Path(resume.filename).name
            path.write_bytes(await resume.read())
            paths.append(path)

        pipeline = AIHireXPipeline()
        ranked = pipeline.analyze_paths(jd_text, paths)
        return {"candidates": ranked}


@app.post("/export")
async def export(jd_text: str = Form(...), resumes: list[UploadFile] = File(...)) -> FileResponse:
    """Analyze candidates and return an XLSX workbook."""

    with tempfile.TemporaryDirectory() as temp_dir:
        paths: list[Path] = []
        for resume in resumes:
            path = Path(temp_dir) / Path(resume.filename).name
            path.write_bytes(await resume.read())
            paths.append(path)

        ranked = AIHireXPipeline().analyze_paths(jd_text, paths)
        output_path = Path(temp_dir) / "aihix_ranked_candidates.xlsx"
        ExcelExporter().export(ranked, output_path)
        durable_path = Path("data/exports/aihix_ranked_candidates.xlsx")
        durable_path.parent.mkdir(parents=True, exist_ok=True)
        durable_path.write_bytes(output_path.read_bytes())
        return FileResponse(
            durable_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="aihix_ranked_candidates.xlsx",
        )
