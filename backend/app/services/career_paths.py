"""Helpers shared by the student API and the Career Counsellor: career-path ranking and salary figures."""
import pandas as pd
from app.agents.forecasting_agent import get_agent as forecasting
from app.agents.skill_gap_agent import agent as gap_agent, clamp
from app.pipeline.requirements import all_roles, role_requirements
from app.utils.db import read_sql


def salary_table() -> dict[str, dict]:
    df = read_sql("SELECT role, experience_level, salary_min_lpa AS lo, salary_max_lpa AS hi FROM clean_postings WHERE role != 'Other'")
    out = {}
    for role, g in df.groupby("role"):
        by_exp = {lvl: dict(min=round(float(x["lo"].median()), 1), max=round(float(x["hi"].median()), 1)) for lvl, x in g.groupby("experience_level") if lvl != "Not specified" and len(x) >= 8 and x["lo"].notna().any()}
        lo, hi = g["lo"].median(), g["hi"].median()
        if pd.isna(lo) or pd.isna(hi):
            continue                                   # no salary data for this role -> callers treat it as "not available"
        out[role] = dict(min=round(float(lo), 1), max=round(float(hi), 1), by_experience=by_exp)
    return out


def career_paths(skills) -> list[dict]:
    fa = forecasting()
    sal = salary_table()
    max_open = max((f["last_12m"] for f in fa.roles.values()), default=1) or 1
    out = []
    for role in all_roles():
        gap = gap_agent.analyze(role, skills)
        f = fa.roles.get(role, {})
        growth = f.get("growth_pct", 0)
        fit = gap["readiness_score"]
        score = 0.7 * fit + 20 * clamp((growth + 10) / 40) + 10 * clamp(f.get("last_12m", 0) / max_open)
        out.append(dict(role=role, fit_pct=fit, openings_12m=f.get("last_12m", 0), predicted_12m=f.get("next_12m", 0), growth_pct=growth, trend=f.get("trend", "Stable"),
                        salary_lpa=(dict(min=sal[role]["min"], max=sal[role]["max"]) if role in sal else None), top_skills=[s["skill"] for s in role_requirements(role)["skills"][:5]],
                        outlook=f"{f.get('trend', 'Stable')} demand: predicted openings {growth:+.0f}% over the next 12 months", score=round(score, 1)))
    out.sort(key=lambda r: -r["score"])
    return out
