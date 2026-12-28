"""Stores the single student profile in the database (SQLite file or MySQL, see utils/db.py)."""
import json
from sqlalchemy import select
from app.models.schemas import Profile
from app.utils.db import get_engine, profile_table, upsert_row


def default_profile() -> Profile:
    return Profile(name="Student", college="", target_role="Java Developer",
                   skills=[dict(name="Java", level="Intermediate"), dict(name="SQL", level="Beginner"),
                           dict(name="HTML", level="Intermediate"), dict(name="Git", level="Beginner")],
                   interests=["Backend"])


def load_profile() -> Profile:
    with get_engine().begin() as c:
        row = c.execute(select(profile_table.c.data).where(profile_table.c.id == 1)).first()
    return Profile(**json.loads(row[0])) if row else default_profile()


def save_profile(profile: Profile) -> Profile:
    upsert_row(profile_table, "id", dict(id=1, data=profile.model_dump_json()))
    return profile
