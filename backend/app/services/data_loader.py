"""
Loads the sample datasets from JSON files.

FUTURE: replace these functions with code that reads a real job-market dataset
(CSV / database). The rest of the app only uses the functions below, so nothing
else needs to change.
"""
import json
from functools import lru_cache
from app.utils.config import DATA_DIR


@lru_cache
def _read(name: str):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def get_jobs() -> list[dict]:
    return _read("jobs.json")


def get_roles() -> dict:
    return _read("roles.json")


def get_skills() -> dict:
    return _read("skills.json")


def normalize(name: str) -> str:
    return name.strip().lower()


def find_skill(name: str) -> str | None:
    """Return the canonical skill name for any capitalisation, or None."""
    wanted = normalize(name)
    for skill in get_skills():
        if normalize(skill) == wanted:
            return skill
    return None


def find_role(name: str) -> str | None:
    wanted = normalize(name)
    for role in get_roles():
        if normalize(role) == wanted:
            return role
    return None
