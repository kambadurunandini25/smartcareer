"""Runs the whole data pipeline (clean -> extract skills -> store) and answers analytics queries from SQLite."""
import json
from datetime import datetime
import pandas as pd
from sqlalchemy import select
from app.pipeline import cleaning, dictionary as skilldict
from app.pipeline.extraction import DictionaryExtractor
from app.utils.config import DATA_DIR
from app.utils.db import get_engine, pipeline_meta, read_sql, upsert_row, write_df

SAMPLE_CSV = DATA_DIR / "sample_jobs.csv"


def _save_meta(meta: dict):
    upsert_row(pipeline_meta, "id", dict(id=1, data=json.dumps(meta, default=str)))


def get_meta() -> dict | None:
    with get_engine().begin() as c:
        row = c.execute(select(pipeline_meta.c.data).where(pipeline_meta.c.id == 1)).first()
    return json.loads(row[0]) if row else None


def has_data() -> bool:
    return get_meta() is not None


def _extract_all(clean_df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Skills for each posting = skills found in the description  U  skills listed in the column."""
    d = skilldict.load()
    ex = DictionaryExtractor(d)
    amap = skilldict.alias_map(d)
    rows, unmapped = [], {}
    for pid, desc, raw in zip(clean_df["posting_id"], clean_df["description_clean"], clean_df["required_skills_raw"]):
        found = ex.extract(desc)
        col, unk = cleaning.standardize_skill_tokens(raw, amap)
        for s in set(found) | set(col):
            src = "both" if s in found and s in col else "description" if s in found else "column"
            rows.append((pid, s, src, found.get(s, 0)))
        for u in unk:
            unmapped[u] = unmapped.get(u, 0) + 1
    ps = pd.DataFrame(rows, columns=["posting_id", "skill", "source", "mentions"])
    unm = sorted(({"token": k, "count": v} for k, v in unmapped.items()), key=lambda x: -x["count"])[:15]
    return ps, unm


def _store_extraction(ps: pd.DataFrame):
    write_df(ps, "posting_skills")


def run_pipeline(raw: pd.DataFrame, source: str, tech_only: bool = False, preview: pd.DataFrame | None = None) -> dict:
    clean_df, report = cleaning.clean(raw, tech_only=tech_only)
    ps, unm = _extract_all(clean_df)
    pv = (preview if preview is not None else raw).head(200).astype(str).copy()      # first rows exactly as uploaded
    pv.columns = [(str(c)[:55] or "col") + ("" if list(pv.columns)[:i].count(c) == 0 else f"_{i}") for i, c in enumerate(pv.columns)]
    write_df(pv, "raw_preview")
    write_df(clean_df, "clean_postings")
    _store_extraction(ps)
    meta = dict(source=source, run_at=datetime.now().isoformat(timespec="seconds"), raw_rows=int(len(raw)), clean_rows=report["rows_out"],
                skills_found=int(ps["skill"].nunique()), skill_links=int(len(ps)), tech_only=tech_only, report=report, unmapped=unm,
                date_from=str(clean_df["posting_date"].min()), date_to=str(clean_df["posting_date"].max()))
    _save_meta(meta)
    return meta


def reextract() -> dict:
    """Called after the skill dictionary changes: recompute skills without re-cleaning."""
    clean_df = read_sql("SELECT posting_id, description_clean, required_skills_raw FROM clean_postings")
    ps, unm = _extract_all(clean_df)
    _store_extraction(ps)
    meta = get_meta() or {}
    meta.update(skills_found=int(ps["skill"].nunique()), skill_links=int(len(ps)), unmapped=unm)
    _save_meta(meta)
    return meta


def load_sample() -> dict:
    return run_pipeline(pd.read_csv(SAMPLE_CSV), "Sample dataset (sample_jobs.csv)")


def ensure_loaded():
    if not has_data():
        load_sample()


def table(name: str, limit: int = 10) -> list[dict]:
    df = read_sql(f"SELECT * FROM {name} LIMIT :n", {"n": int(limit)})
    return df.astype(object).where(df.notna(), None).to_dict("records")   # NaN -> null (valid JSON)


def skill_analytics(top_n: int = 15) -> dict:
    ps = read_sql("SELECT * FROM posting_skills")
    cp = read_sql("SELECT posting_id, role, industry, month, location FROM clean_postings")
    df = ps.merge(cp, on="posting_id")
    total = len(cp)
    top = df.groupby("skill").size().sort_values(ascending=False)
    cats = {s: i["category"] for s, i in skilldict.load().items()}
    top_list = [dict(skill=s, count=int(n), pct=round(n / total * 100, 1), category=cats.get(s, "Other")) for s, n in top.items()]
    roles = cp[cp["role"] != "Other"]["role"].value_counts()
    by_role = {r: [dict(skill=s, count=int(n), pct=round(n / roles[r] * 100, 1)) for s, n in g.groupby("skill").size().sort_values(ascending=False).head(top_n).items()]
               for r, g in df[df["role"] != "Other"].groupby("role")}
    inds = cp["industry"].value_counts()
    by_ind = {i: [dict(skill=s, count=int(n), pct=round(n / inds[i] * 100, 1)) for s, n in g.groupby("skill").size().sort_values(ascending=False).head(top_n).items()]
              for i, g in df.groupby("industry")}
    months = sorted(cp["month"].unique())
    piv = df.groupby(["skill", "month"]).size().unstack(fill_value=0).reindex(columns=months, fill_value=0)
    monthly = {s: [int(v) for v in piv.loc[s]] for s in piv.index}
    return dict(total_postings=int(total), unique_skills=int(top.size), avg_skills_per_posting=round(len(ps) / max(total, 1), 1),
                top_skills=top_list, by_role=by_role, by_industry=by_ind, months=months, monthly=monthly,
                unmapped=(get_meta() or {}).get("unmapped", []))
