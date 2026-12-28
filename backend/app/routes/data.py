"""Modules 1-3 API: dataset upload / validation, cleaning report, skill dictionary and skill analytics."""
import io
import pandas as pd
import json
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from app.pipeline import cleaning, dictionary as skilldict, runner
from app.pipeline.extraction import DictionaryExtractor
from app.pipeline.text_utils import clean_description
from app.utils.auth import require_admin
from app.utils.db import db_label

router = APIRouter(prefix="/api/data", tags=["data-pipeline"])
MAX_BYTES = 60 * 1024 * 1024
MAX_ROWS = 50000          # larger files: the first 50,000 rows are used (keeps the upload fast)


class SkillIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    aliases: list[str] = []
    category: str = Field(default="Other", max_length=40)


class TextIn(BaseModel):
    text: str = Field(min_length=5, max_length=20000)


def _status():
    m = runner.get_meta()
    if not m:
        return dict(loaded=False, database=db_label(), required_fields=cleaning.REQUIRED_FIELDS)
    return dict(loaded=True, database=db_label(), required_fields=cleaning.REQUIRED_FIELDS, source=m["source"], run_at=m["run_at"], raw_rows=m["raw_rows"],
                clean_rows=m["clean_rows"], skills_found=m["skills_found"], date_from=m["date_from"], date_to=m["date_to"])


@router.get("/status")
def status():
    return _status()


@router.post("/load-sample", dependencies=[Depends(require_admin)])
def load_sample():
    runner.load_sample()
    return _status()


async def _read_csv(file: UploadFile) -> tuple[pd.DataFrame, int]:
    """Read and sanity-check an uploaded CSV. Returns (rows used, total rows in the file)."""
    name = file.filename or ""
    if not name.lower().endswith(".csv"):
        raise HTTPException(422, "Please upload a .csv file.")
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(422, f"File is too large (max {MAX_BYTES // 1024 // 1024} MB). Keep only the columns and rows you need.")
    try:
        df = pd.read_csv(io.BytesIO(data), encoding="utf-8", encoding_errors="replace", low_memory=False)
    except Exception:
        raise HTTPException(422, "Could not read this file as CSV.")
    if df.empty:
        raise HTTPException(422, "The CSV has no rows.")
    return df.head(MAX_ROWS), int(len(df))


@router.post("/inspect", dependencies=[Depends(require_admin)])
async def inspect(file: UploadFile = File(...)):
    """Step 1 of an upload: read the file's columns and suggest which column holds which standard field (nothing is stored)."""
    df, total = await _read_csv(file)
    cols = []
    for c in df.columns:
        vals = df[c].dropna().astype(str).str.strip()
        cols.append(dict(name=str(c), samples=[v[:70] for v in vals[vals != ""].unique()[:3]], filled_pct=round(len(vals) / len(df) * 100)))
    return dict(filename=file.filename, rows=int(len(df)), rows_in_file=total, columns=cols, suggestion=cleaning.suggest_mapping([str(c) for c in df.columns]),
                labels=cleaning.FIELD_LABELS, mandatory=["job_title", "posting_date", "job_description or required_skills"])


@router.post("/upload", dependencies=[Depends(require_admin)])
async def upload(file: UploadFile = File(...), mapping: str | None = Form(None), tech_only: bool = Form(False)):
    """Step 2: import the file. With `mapping` (JSON {standard field: column name}) any layout works; without it the 10 standard column names are required."""
    df, total = await _read_csv(file)
    if mapping:
        try:
            raw = cleaning.apply_mapping(df, {k: (v or None) for k, v in json.loads(mapping).items()})
        except (ValueError, json.JSONDecodeError) as e:
            raise HTTPException(422, str(e))
    else:
        missing = cleaning.missing_fields(cleaning.normalize_columns(df))
        if missing:
            raise HTTPException(422, f"Missing required fields: {', '.join(missing)}. Found columns: {', '.join(map(str, df.columns))}")
        raw = df
    try:
        runner.run_pipeline(raw, f"Uploaded file ({file.filename})", tech_only=tech_only, preview=df)
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:  # keep the old dataset if the new one breaks
        raise HTTPException(422, f"The file could not be processed: {e}")
    out = _status()
    if total > MAX_ROWS:
        out["note"] = f"The file has {total:,} rows; the first {MAX_ROWS:,} were used."
    return out


@router.get("/preview")
def preview(stage: str = "clean", limit: int = 10):
    if not runner.has_data():
        raise HTTPException(404, "No dataset loaded yet.")
    limit = max(1, min(limit, 50))
    return dict(stage=stage, rows=runner.table("raw_preview" if stage == "raw" else "clean_postings", limit))


@router.get("/cleaning-report")
def cleaning_report():
    m = runner.get_meta()
    if not m:
        raise HTTPException(404, "No dataset loaded yet.")
    return dict(source=m["source"], run_at=m["run_at"], **m["report"])


@router.get("/dictionary")
def get_dictionary():
    d = skilldict.load()
    return dict(skills=[dict(name=k, **v) for k, v in d.items()], categories=sorted({v["category"] for v in d.values()}))


@router.post("/dictionary", dependencies=[Depends(require_admin)])
def add_skill(s: SkillIn):
    skilldict.upsert(s.name, s.aliases, s.category)
    meta = runner.reextract() if runner.has_data() else {}
    return dict(ok=True, skills_found=meta.get("skills_found"), unmapped=meta.get("unmapped", []))


@router.delete("/dictionary/{name}", dependencies=[Depends(require_admin)])
def remove_skill(name: str):
    if not skilldict.delete(name):
        raise HTTPException(404, f"Skill '{name}' not found")
    meta = runner.reextract() if runner.has_data() else {}
    return dict(ok=True, skills_found=meta.get("skills_found"))


@router.post("/extract-text")
def extract_text(req: TextIn):
    ex = DictionaryExtractor(skilldict.load())
    counts = ex.extract(clean_description(req.text))
    return dict(skills=[dict(skill=s, mentions=n) for s, n in sorted(counts.items(), key=lambda x: -x[1])], spans=ex.find_spans(req.text))


@router.get("/skill-analytics")
def skill_analytics():
    if not runner.has_data():
        raise HTTPException(404, "No dataset loaded yet.")
    return runner.skill_analytics()


@router.get("/sample-csv")
def sample_csv():
    return FileResponse(runner.SAMPLE_CSV, media_type="text/csv", filename="sample_jobs.csv")
