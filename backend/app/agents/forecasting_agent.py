"""
FORECASTING AGENT (Modules 5 and 6).

What it does, step by step (every step is written to `log`, which the UI shows):
  1. loads the monthly history of openings per job role and mentions per skill from the cleaned dataset
  2. creates time-based features (month index + month-of-year seasonality)
  3. trains 3 candidate forecasting models on every series and back-tests them (MAE, RMSE, MAPE)
  4. keeps the best model per series and predicts the next 12 months
  5. decides whether demand is Increasing / Stable / Decreasing
  6. categorizes skills as High Demand / Stable / Emerging / Declining and ranks them by future demand
  7. publishes the results for the Skill Gap Agent and the Recommendation Agent (see `skill_outlook`, `role_outlook`)

FUTURE: add ARIMA / Prophet / LSTM to app/ml/forecasting.py CANDIDATES - this agent does not need to change.
"""
import pandas as pd
from app.ml.forecasting import MIN_MONTHS, forecast_series
from app.pipeline import dictionary as skilldict, runner
from app.utils.db import read_sql

HORIZON = 12
STABLE_BAND = 5.0          # +-5% counts as "stable"


def trend_label(growth_pct: float) -> str:
    return "Increasing" if growth_pct > STABLE_BAND else "Decreasing" if growth_pct < -STABLE_BAND else "Stable"


def skill_category(growth: float, share: float, high_share: float) -> str:
    if growth <= -STABLE_BAND:
        return "Declining"
    if share >= high_share:
        return "High Demand"
    if growth >= 20:
        return "Emerging"
    return "Stable"


class ForecastingAgent:
    name = "Forecasting Agent"

    def __init__(self):
        self._key = None
        self.roles: dict[str, dict] = {}
        self.skills: dict[str, dict] = {}
        self.log: list[dict] = []
        self.insufficient = False       # True when the dataset has too little history to forecast
        self.history_months = 0

    # ---------------------------------------------------------------- run
    def run(self, force: bool = False) -> "ForecastingAgent":
        meta = runner.get_meta()
        if not meta:
            raise RuntimeError("No dataset loaded")
        key = (meta["run_at"], meta["skill_links"])
        if key == self._key and not force:
            return self
        cp = read_sql("SELECT posting_id, role, month FROM clean_postings")
        ps = read_sql("SELECT posting_id, skill FROM posting_skills")
        cp = cp[cp["role"] != "Other"]
        months = pd.period_range(cp["month"].min(), cp["month"].max(), freq="M").strftime("%Y-%m").tolist()
        log = [dict(step="Load history", detail=f"{len(months)} months of data: openings per job role and mentions per skill ({len(cp):,} postings)")]
        self.history_months = len(months)
        if len(months) < MIN_MONTHS:
            self.insufficient, self.roles, self.skills = True, {}, {}
            self.log = log + [dict(step="Not enough history", detail=f"Forecasting needs at least {MIN_MONTHS} months of posting dates, but this dataset covers {len(months)}. Trend analysis, skill gaps and recommendations still work; load a dataset with a longer date range to enable predictions.")]
            self._key = key
            return self
        self.insufficient = False

        role_series = cp.groupby(["role", "month"]).size().unstack(fill_value=0).reindex(columns=months, fill_value=0)
        sk = ps.merge(cp[["posting_id", "month"]], on="posting_id")
        skill_series = sk.groupby(["skill", "month"]).size().unstack(fill_value=0).reindex(columns=months, fill_value=0)
        log.append(dict(step="Create time features", detail="Month index (trend) and month-of-year indicators (seasonality) for every series"))

        self.roles = {r: self._forecast(r, months, row.tolist()) for r, row in role_series.iterrows()}
        self.skills = {s: self._forecast(s, months, row.tolist()) for s, row in skill_series.iterrows() if row.sum() >= 30}
        models = {}
        for f in list(self.roles.values()) + list(self.skills.values()):
            models[f["best_model"]] = models.get(f["best_model"], 0) + 1
        log.append(dict(step="Train and evaluate models", detail=f"3 candidate models x {len(self.roles) + len(self.skills)} series, rolling back-test (3 folds x 6 months), metrics: MAE, RMSE, MAPE"))
        log.append(dict(step="Select best model", detail="Lowest RMSE wins: " + ", ".join(f"{m} ({n})" for m, n in sorted(models.items(), key=lambda x: -x[1]))))

        for r, f in self.roles.items():
            f["trend"] = trend_label(f["growth_pct"])
        counts = {t: sum(1 for f in self.roles.values() if f["trend"] == t) for t in ("Increasing", "Stable", "Decreasing")}
        log.append(dict(step="Classify job-demand trend", detail=f"Next 12 months vs last 12 months, +-{STABLE_BAND:.0f}% = stable -> {counts['Increasing']} increasing, {counts['Stable']} stable, {counts['Decreasing']} decreasing"))

        cats = {s: i["category"] for s, i in skilldict.load().items()}
        postings_last12 = int((cp["month"].isin(months[-12:])).sum())
        for s, f in self.skills.items():
            f["share_pct"] = round(f["last_12m"] / max(postings_last12, 1) * 100, 1)
            f["skill_category"] = cats.get(s, "Other")
        high_share = sorted(f["share_pct"] for f in self.skills.values())[int(len(self.skills) * 0.7)] if self.skills else 100
        for f in self.skills.values():
            f["label"] = skill_category(f["growth_pct"], f["share_pct"], high_share)
            f["trend"] = trend_label(f["growth_pct"])
        for rank, (s, f) in enumerate(sorted(self.skills.items(), key=lambda kv: -kv[1]["next_12m"]), 1):
            f["rank"] = rank
        lc = {c: sum(1 for f in self.skills.values() if f["label"] == c) for c in ("High Demand", "Stable", "Emerging", "Declining")}
        log.append(dict(step="Categorize and rank skills", detail=f"High Demand {lc['High Demand']}, Emerging {lc['Emerging']}, Stable {lc['Stable']}, Declining {lc['Declining']}; ranked by predicted demand"))
        log.append(dict(step="Send results to other agents", detail="Skill Gap Agent (future requirements) and Recommendation Agent (future demand and growth)"))
        self.log, self._key = log, key
        self.high_share = high_share
        return self

    @staticmethod
    def _forecast(name, months, values) -> dict:
        f = forecast_series(name, months, values, horizon=HORIZON, cap=False)
        last12, next12 = float(sum(values[-12:])), float(sum(p["value"] for p in f["forecast"][:HORIZON]))
        best = next(c for c in f["candidates"] if c["model"] == f["best_model"])
        f.update(last_12m=int(last12), next_12m=round(next12), growth_pct=round((next12 - last12) / max(last12, 1) * 100, 1), mae=best["mae"], rmse=best["rmse"], mape=best["mape"])
        return f

    # ------------------------------------------------- views for the API
    @staticmethod
    def _row(f: dict) -> dict:
        keys = ("name", "last_12m", "next_12m", "growth_pct", "trend", "best_model", "mae", "rmse", "mape", "rank", "label", "share_pct", "skill_category")
        return {k: f[k] for k in keys if k in f}

    def roles_table(self) -> list[dict]:
        return sorted((self._row(f) for f in self.roles.values()), key=lambda r: -r["next_12m"])

    def skills_table(self) -> list[dict]:
        return sorted((self._row(f) for f in self.skills.values()), key=lambda r: r["rank"])

    # ------------------------------------- outputs for the later agents
    def role_outlook(self, role: str) -> dict | None:
        f = self.roles.get(role)
        return self._row(f) if f else None

    def skill_outlook(self, skill: str) -> dict | None:
        f = self.skills.get(skill)
        return self._row(f) if f else None


agent = ForecastingAgent()


def get_agent() -> ForecastingAgent:
    return agent.run()
