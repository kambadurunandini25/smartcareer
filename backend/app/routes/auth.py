import time
import hashlib
import hmac
import re
import secrets
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.utils import auth, config
from app.utils.db import get_engine, student_accounts

router = APIRouter(prefix="/api/auth", tags=["authentication"])


class Login(BaseModel):
    password: str = Field(min_length=1, max_length=200)


class StudentLogin(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=200)

    @validator("email")
    def normalize_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Enter a valid email address.")
        return value


class StudentRegistration(StudentLogin):
    name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=200)

    @validator("name")
    def normalize_name(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Enter your name.")
        return value


def _password_hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"{salt.hex()}:{digest.hex()}"


def _password_matches(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, digest_hex = stored_hash.split(":", 1)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 310_000)
        return hmac.compare_digest(digest.hex(), digest_hex)
    except ValueError:
        return False


def _student_response(row):
    return {
        "token": auth.create_student_token(row["email"]),
        "student": {"name": row["name"], "email": row["email"]},
        "expires_in_hours": config.TOKEN_HOURS,
    }


@router.post("/login")
def login(req: Login):
    if not auth.check_password(req.password):
        time.sleep(0.6)                    # slows down password guessing
        raise HTTPException(status_code=401, detail="Wrong password.")
    return dict(token=auth.create_token(), expires_in_hours=config.TOKEN_HOURS)


@router.post("/student/register")
def register_student(req: StudentRegistration):
    account = {
        "email": req.email,
        "name": req.name,
        "password_hash": _password_hash(req.password),
    }
    try:
        with get_engine().begin() as connection:
            connection.execute(student_accounts.insert().values(**account))
    except IntegrityError:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    return _student_response(account)


@router.post("/student/login")
def login_student(req: StudentLogin):
    with get_engine().connect() as connection:
        row = connection.execute(
            select(student_accounts).where(student_accounts.c.email == req.email)
        ).mappings().first()
    if row is None or not _password_matches(req.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return _student_response(row)


@router.get("/student/me")
def student_me(authorization: str | None = Header(default=None)):
    token = authorization.split(" ", 1)[1] if authorization and authorization.lower().startswith("bearer ") else None
    email = auth.student_email_from_token(token)
    if email is None:
        raise HTTPException(status_code=401, detail="Student login required.")
    with get_engine().connect() as connection:
        row = connection.execute(
            select(student_accounts.c.name, student_accounts.c.email).where(student_accounts.c.email == email)
        ).mappings().first()
    if row is None:
        raise HTTPException(status_code=401, detail="Student account not found.")
    return {"student": dict(row)}


@router.get("/me")
def me(authorization: str | None = Header(default=None)):
    token = authorization.split(" ", 1)[1] if authorization and authorization.lower().startswith("bearer ") else None
    return dict(admin=auth.valid_token(token))
