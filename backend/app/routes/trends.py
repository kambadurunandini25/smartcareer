"""Modules 4-6 API: trend analysis and the Forecasting Agent's predictions."""
from typing import Optional
from fastapi import APIRouter, HTTPException
from app.agents.forecasting_agent import get_agent
from app.pipeline import trends

router = APIRouter(tags=["trends-and-forecasts"])
DISCLAIMER = "Predictions come from models trained on the loaded job-posting dataset. The default dataset is simulated sample data, so these are prototype results, not real labour-market forecasts."


@router.get("/api/trends/overview")
def trend_overview(role: Optional[str] = None, location: Optional[str] = None, industry: Optional[str] = None,
                   experience_level: Optional[str] = None, employment_type: Optional[str] = None):
    return trends.overview(dict(role=role, location=location, industry=industry, experience_level=experience_level, employment_type=employment_type))


def _detail(f: dict):
    return {k: v for k, v in f.items() if k not in ("candidates_raw",)}


@router.get("/api/forecast/roles")
def role_forecasts():
    a = get_agent()
    return dict(disclaimer=DISCLAIMER, agent=a.name, log=a.log, insufficient=a.insufficient, history_months=a.history_months, roles=a.roles_table(),
                summary={t: sum(1 for r in a.roles.values() if r["trend"] == t) for t in ("Increasing", "Stable", "Decreasing")})


@router.get("/api/forecast/roles/{role}")
def role_forecast(role: str):
    f = get_agent().roles.get(role)
    if not f:
        raise HTTPException(404, f"No forecast for role '{role}'")
    return dict(disclaimer=DISCLAIMER, **_detail(f))


@router.get("/api/forecast/skills")
def skill_forecasts():
    a = get_agent()
    rows = a.skills_table()
    return dict(disclaimer=DISCLAIMER, agent=a.name, log=a.log, insufficient=a.insufficient, history_months=a.history_months, skills=rows,
                summary={c: sum(1 for r in rows if r["label"] == c) for c in ("High Demand", "Stable", "Emerging", "Declining")})


@router.get("/api/forecast/skills/{skill}")
def skill_forecast(skill: str):
    f = get_agent().skills.get(skill)
    if not f:
        raise HTTPException(404, f"No forecast for skill '{skill}'")
    return dict(disclaimer=DISCLAIMER, **_detail(f))
