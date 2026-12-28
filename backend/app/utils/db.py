"""
Database access for the whole backend - works with SQLite (default, zero setup) and MySQL.
Choose the database with the DATABASE_URL setting (see utils/config.py). Everything else in the code uses the helpers below,
so switching from SQLite to MySQL needs no code changes.
"""
import pandas as pd
from sqlalchemy import Column, Integer, MetaData, String, Table, Text, create_engine, text
from sqlalchemy.dialects import mysql
from app.utils import config

BigText = Text().with_variant(mysql.LONGTEXT(), "mysql")      # MySQL TEXT is only 64 KB
metadata = MetaData()
skill_dictionary = Table("skill_dictionary", metadata, Column("skill", String(100), primary_key=True), Column("aliases", BigText, nullable=False),
                         Column("category", String(60), nullable=False), Column("is_core", Integer, default=0))
pipeline_meta = Table("pipeline_meta", metadata, Column("id", Integer, primary_key=True, autoincrement=False), Column("data", BigText, nullable=False))
profile_table = Table("profile", metadata, Column("id", Integer, primary_key=True, autoincrement=False), Column("data", BigText, nullable=False))
student_accounts = Table(
    "student_accounts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("email", String(254), nullable=False, unique=True),
    Column("name", String(100), nullable=False),
    Column("password_hash", String(256), nullable=False),
)

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        url = config.DATABASE_URL
        kwargs = {"pool_pre_ping": True}
        if url.startswith("sqlite"):
            kwargs["connect_args"] = {"check_same_thread": False}
        _engine = create_engine(url, **kwargs)
        metadata.create_all(_engine)
    return _engine


def db_label() -> str:
    return "MySQL" if get_engine().dialect.name in ("mysql", "mariadb") else "SQLite"


def read_sql(sql: str, params: dict | None = None) -> pd.DataFrame:
    return pd.read_sql(text(sql), get_engine(), params=params)


def write_df(df: pd.DataFrame, table: str) -> None:
    """Replace a whole table with a DataFrame (used for the cleaned postings and extracted skills)."""
    df.to_sql(table, get_engine(), if_exists="replace", index=False, chunksize=500)


def upsert_row(table: Table, key: str, values: dict) -> None:
    """Insert or replace one row - written with delete + insert so it behaves the same on SQLite and MySQL."""
    with get_engine().begin() as c:
        c.execute(table.delete().where(table.c[key] == values[key]))
        c.execute(table.insert().values(**values))
