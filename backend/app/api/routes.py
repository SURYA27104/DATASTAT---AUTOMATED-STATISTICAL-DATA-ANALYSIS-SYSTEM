from pathlib import Path
from uuid import uuid4
import shutil
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException, Body
from fastapi.responses import FileResponse
from app.core.config import UPLOAD_DIR, PROCESSED_DIR, REPORT_DIR, CHART_DIR, MAX_UPLOAD_BYTES, ALLOWED_EXTENSIONS
from app.core.schemas import AnalysisOptions
from app.preprocessing.processor import load_dataframe, inspect_dataframe, preprocess_dataframe
from app.statistics.engine import analyze_dataframe
from app.visualization.generator import generate_charts
from app.insights.generator import generate_insights
from app.reports.generator import write_reports

router = APIRouter()
STATE = {}

@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Please upload a CSV, XLSX or XLS file.")
    content = await file.read()
    if not content:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File exceeds the 50 MB upload limit.")
    run_id = uuid4().hex[:12]
    safe_name = Path(file.filename or f"dataset{suffix}").name
    saved_path = UPLOAD_DIR / f"{run_id}_{safe_name}"
    saved_path.write_bytes(content)
    try:
        df = load_dataframe(saved_path)
    except Exception as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(400, f"Could not read dataset: {exc}")
    if df.empty:
        raise HTTPException(400, "The dataset has no data rows.")
    STATE[run_id] = {"path": saved_path, "filename": safe_name}
    profile = inspect_dataframe(df)
    return {"run_id": run_id, "filename": safe_name, "profile": profile}

@router.post("/analyze/{run_id}")
def run_analysis(run_id: str, options: AnalysisOptions | None = Body(default=None)):
    item = STATE.get(run_id)
    if not item or not item["path"].exists():
        raise HTTPException(404, "Dataset session not found. Upload the dataset again.")
    try:
        options = options or AnalysisOptions()
        original = load_dataframe(item["path"])
        profile = inspect_dataframe(original)
        cleaned, actions = preprocess_dataframe(original, options)
        if cleaned.empty:
            raise HTTPException(400, "Automatic preprocessing produced an empty dataset.")
        processed_profile = inspect_dataframe(cleaned)
        results = analyze_dataframe(cleaned, options)
        charts = generate_charts(cleaned, CHART_DIR, run_id=run_id)
        insights = generate_insights(profile, results, actions)
        report_files = write_reports(results, insights, cleaned, REPORT_DIR, PROCESSED_DIR, run_id)
        STATE[run_id]["result"] = {"profile": profile, "processed_profile": processed_profile,
                                   "results": results, "insights": insights,
                                   "actions": actions, "charts": charts, "files": report_files}
        return STATE[run_id]["result"]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(500, f"Analysis failed: {exc}")

@router.get("/chart/{filename}")
def get_chart(filename: str):
    path = (CHART_DIR / Path(filename).name)
    if not path.exists() or path.suffix.lower() != ".png":
        raise HTTPException(404, "Chart not found.")
    return FileResponse(path, media_type="image/png")

@router.get("/download/{run_id}/{kind}")
def download_file(run_id: str, kind: str):
    item = STATE.get(run_id)
    if not item or "result" not in item:
        raise HTTPException(404, "No analysis results found.")
    files = item["result"]["files"]
    key_map = {"csv": ("cleaned_csv", PROCESSED_DIR), "json": ("json", REPORT_DIR), "markdown": ("markdown", REPORT_DIR)}
    if kind not in key_map:
        raise HTTPException(404, "Unsupported download type.")
    key, directory = key_map[kind]
    path = directory / files[key]
    if not path.exists():
        raise HTTPException(404, "Generated file not found.")
    media = "text/csv" if kind == "csv" else ("application/json" if kind == "json" else "text/markdown")
    return FileResponse(path, media_type=media, filename=path.name)

@router.get("/health")
def health():
    return {"status": "ok", "service": "DataStat API"}
