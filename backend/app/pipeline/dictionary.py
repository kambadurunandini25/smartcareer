"""
Configurable skill dictionary (Module 3).  Stored in SQLite so the admin can add / edit / delete skills at any time.
Each skill has a canonical name, a category and a list of aliases (spelling variants). The same dictionary is used for
  - standardizing skill names in the CSV   (ML, machine-learning -> Machine Learning)   [Module 2]
  - finding skills inside job descriptions (keyword + phrase matching)                    [Module 3]
"""
import json
from sqlalchemy import func, select
from app.pipeline.text_utils import norm
from app.services.data_loader import _read
from app.utils.db import get_engine, skill_dictionary as T

EXTRA_ALIASES = {"Machine Learning": ["ml"], "CI/CD": ["ci cd", "cicd"], "Node.js": ["node js"], "Data Visualization": ["data viz"],
                 "REST APIs": ["restful api", "rest apis"], "Power BI": ["power bi"], "Deep Learning": ["neural network"]}
EXTRA_SKILLS = {"Hadoop": (["hadoop", "hdfs", "mapreduce"], "Data"), "jQuery": (["jquery"], "Web"),
                "Apache Spark": (["apache spark", "spark", "pyspark"], "Data")}


def _seed(c):
    have = {r[0] for r in c.execute(select(T.c.skill))}
    lex, skills = _read("lexicon.json"), _read("skills.json")
    rows = []
    for skill, aliases in lex.items():
        al = sorted({norm(a) for a in aliases + EXTRA_ALIASES.get(skill, []) + [skill]})
        rows.append(dict(skill=skill, aliases=json.dumps(al), category=skills[skill]["category"], is_core=1))
    for skill, (aliases, cat) in EXTRA_SKILLS.items():
        rows.append(dict(skill=skill, aliases=json.dumps(sorted({norm(a) for a in aliases + [skill]})), category=cat, is_core=0))
    for r in rows:
        if r["skill"] not in have:
            c.execute(T.insert().values(**r))


def load() -> dict[str, dict]:
    """{skill: {aliases:[...], category, is_core}}"""
    with get_engine().begin() as c:
        if c.execute(select(func.count()).select_from(T)).scalar() == 0:
            _seed(c)
        rows = c.execute(select(T.c.skill, T.c.aliases, T.c.category, T.c.is_core).order_by(T.c.skill)).fetchall()
    return {s: dict(aliases=json.loads(a), category=cat, is_core=bool(core)) for s, a, cat, core in rows}


def alias_map(d: dict | None = None) -> dict[str, str]:
    """normalized alias -> canonical skill"""
    d = d or load()
    out = {}
    for skill, info in d.items():
        for a in info["aliases"] + [skill]:
            out[norm(a)] = skill
    return out


def upsert(skill: str, aliases: list[str], category: str):
    skill = skill.strip()
    al = sorted({norm(a) for a in aliases if a.strip()} | {norm(skill)})
    with get_engine().begin() as c:
        old = c.execute(select(T.c.is_core).where(T.c.skill == skill)).first()
        c.execute(T.delete().where(T.c.skill == skill))
        c.execute(T.insert().values(skill=skill, aliases=json.dumps(al), category=category.strip() or "Other", is_core=old[0] if old else 0))


def delete(skill: str) -> bool:
    with get_engine().begin() as c:
        return c.execute(T.delete().where(T.c.skill == skill)).rowcount > 0


def reset():
    with get_engine().begin() as c:
        c.execute(T.delete())
