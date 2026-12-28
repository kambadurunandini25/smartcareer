"""Module 4 - Job trend analysis, computed from the cleaned postings (openings = number of postings)."""
import pandas as pd
from app.utils.db import read_sql

FILTERS = ("role", "location", "industry", "experience_level", "employment_type")


def load_postings() -> pd.DataFrame:
    return read_sql("SELECT posting_id, role, location, industry, experience_level, employment_type, month, salary_min_lpa, salary_max_lpa FROM clean_postings")


def _growth(df: pd.DataFrame, key: str, months: list[str]) -> dict:
    """Openings in the last 12 months compared with the 12 months before (percent)."""
    last, prev = set(months[-12:]), set(months[-24:-12])
    a = df[df["month"].isin(last)].groupby(key).size(); b = df[df["month"].isin(prev)].groupby(key).size()
    out = {}
    for k in set(a.index) | set(b.index):
        out[k] = round((a.get(k, 0) - b.get(k, 0)) / b[k] * 100, 1) if b.get(k, 0) >= 5 else None
    return out


def overview(filters: dict) -> dict:
    full = load_postings()
    full = full[full["role"] != "Other"]
    months = sorted(full["month"].unique())
    opts = {k: sorted(full[k].dropna().value_counts().head(50).index.tolist()) for k in FILTERS}      # at most 50 choices per filter
    df = full
    for k in FILTERS:
        if filters.get(k):
            df = df[df[k] == filters[k]]
    total = int(len(df))
    if total == 0:
        return dict(total=0, filters=opts, roles=[], locations=[], industries=[], experience=[], over_time=dict(months=months, series=[], roles=[]), kpis={})

    def count_table(key, with_growth=False):
        g = df.groupby(key).size().sort_values(ascending=False)
        gr = _growth(df, key, months) if with_growth else {}
        return [dict(name=k, openings=int(n), share=round(n / total * 100, 1), growth_pct=gr.get(k)) for k, n in g.items()]

    roles = count_table("role", True)
    sal = df.groupby("role").agg(lo=("salary_min_lpa", "median"), hi=("salary_max_lpa", "median"))
    for r in roles:
        lo, hi = sal.loc[r["name"], "lo"], sal.loc[r["name"], "hi"]
        r["salary_lpa"] = None if pd.isna(lo) or pd.isna(hi) else dict(min=round(float(lo), 1), max=round(float(hi), 1))     # None = no salary data
    locs, inds, exp = count_table("location", True)[:12], count_table("industry", True)[:12], count_table("experience_level")
    top_roles = [r["name"] for r in roles[:6]]
    piv = df.groupby(["month", "role"]).size().unstack(fill_value=0).reindex(months, fill_value=0)
    series = [dict(month=m, Total=int(piv.loc[m].sum()), **{r: int(piv.loc[m].get(r, 0)) for r in top_roles}) for m in months]
    last12 = df[df["month"].isin(months[-12:])]
    return dict(total=total, filters=opts, roles=roles, locations=locs, industries=inds, experience=exp,
                over_time=dict(months=months, series=series, roles=top_roles),
                kpis=dict(top_role=roles[0]["name"], top_role_share=roles[0]["share"],
                          fastest_role=max((r for r in roles if r["growth_pct"] is not None), key=lambda r: r["growth_pct"], default=roles[0])["name"],
                          top_location=locs[0]["name"], top_industry=inds[0]["name"], last_12m=int(len(last12)),
                          period=f"{months[0]} to {months[-1]}"))
