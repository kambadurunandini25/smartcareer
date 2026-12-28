"""
What does a job role require?  Derived from the cleaned postings (not typed in by hand):
  share_pct      = % of the role's postings that mention the skill
  importance     = Core (>=60%), Important (35-60%), Useful (15-35%), Optional (<15%)
  required_level = the level an ENTRY-LEVEL candidate is expected to reach (a documented assumption):
                   Intermediate (working knowledge) for Core skills, Beginner (awareness) otherwise.
Real job postings rarely state proficiency levels, so this rule is easy to change in `required_level_for`.
"""
from app.pipeline import runner
from app.utils.config import LEVEL_NAMES
from app.utils.db import read_sql

_cache: dict = {}


def importance_for(share: float) -> str:
    return "Core" if share >= 60 else "Important" if share >= 35 else "Useful" if share >= 15 else "Optional"


def required_level_for(rank: int, share: float) -> int:
    return 2 if share >= 60 else 1


def _load() -> dict:
    meta = runner.get_meta()
    key = (meta["run_at"], meta["skill_links"]) if meta else None
    if _cache.get("key") == key and key:
        return _cache["data"]
    cp = read_sql("SELECT posting_id, role FROM clean_postings WHERE role != 'Other'")
    ps = read_sql("SELECT posting_id, skill FROM posting_skills")
    totals = cp["role"].value_counts()
    joined = ps.merge(cp, on="posting_id").groupby(["role", "skill"]).size().reset_index(name="n")
    data = {}
    for role, g in joined.groupby("role"):
        g = g.assign(share=g["n"] / totals[role] * 100).sort_values("share", ascending=False)
        skills = []
        for rank, (_, r) in enumerate(g.iterrows(), 1):
            if r["share"] < 5:
                continue
            lvl = required_level_for(rank, r["share"])
            skills.append(dict(skill=r["skill"], share_pct=round(float(r["share"]), 1), importance=importance_for(r["share"]),
                               required_level=lvl, required_label=LEVEL_NAMES[lvl], mentions=int(r["n"])))
        data[role] = dict(role=role, postings=int(totals[role]), skills=skills)
    _cache.update(key=key, data=data)
    return data


def role_requirements(role: str) -> dict | None:
    return _load().get(role)


def all_roles() -> list[str]:
    return sorted(_load())
