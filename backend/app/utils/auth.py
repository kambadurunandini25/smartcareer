"""
Authentication helpers for signed, expiring admin and student tokens.
"""
import base64
import hashlib
import hmac
import time
from fastapi import Header, HTTPException
from app.utils import config

_KEY = hashlib.sha256(("smart-career|" + config.ADMIN_PASSWORD).encode()).digest()


def _sign(payload: str) -> str:
    return hmac.new(_KEY, payload.encode(), hashlib.sha256).hexdigest()


def check_password(password: str) -> bool:
    return hmac.compare_digest(password.encode(), config.ADMIN_PASSWORD.encode())


def create_token() -> str:
    payload = f"admin|{int(time.time()) + config.TOKEN_HOURS * 3600}"
    return base64.urlsafe_b64encode(f"{payload}|{_sign(payload)}".encode()).decode()


def create_student_token(email: str) -> str:
    encoded_email = base64.urlsafe_b64encode(email.encode()).decode().rstrip("=")
    payload = f"student|{encoded_email}|{int(time.time()) + config.TOKEN_HOURS * 3600}"
    return base64.urlsafe_b64encode(f"{payload}|{_sign(payload)}".encode()).decode()


def student_email_from_token(token: str | None) -> str | None:
    try:
        role, encoded_email, exp, sig = base64.urlsafe_b64decode((token or "").encode()).decode().split("|")
        payload = f"{role}|{encoded_email}|{exp}"
        if role == "student" and int(exp) > time.time() and hmac.compare_digest(sig, _sign(payload)):
            return base64.urlsafe_b64decode((encoded_email + "=" * (-len(encoded_email) % 4)).encode()).decode()
    except Exception:
        pass
    return None


def require_student(authorization: str | None = Header(default=None)) -> None:
    token = authorization.split(" ", 1)[1] if authorization and authorization.lower().startswith("bearer ") else None
    if student_email_from_token(token) is None:
        raise HTTPException(status_code=401, detail="Student login required.")


def valid_token(token: str | None) -> bool:
    try:
        role, exp, sig = base64.urlsafe_b64decode((token or "").encode()).decode().split("|")
        return role == "admin" and int(exp) > time.time() and hmac.compare_digest(sig, _sign(f"{role}|{exp}"))
    except Exception:
        return False


def require_admin(authorization: str | None = Header(default=None)) -> None:
    """FastAPI dependency: add  dependencies=[Depends(require_admin)]  to a route to protect it."""
    token = authorization.split(" ", 1)[1] if authorization and authorization.lower().startswith("bearer ") else None
    if not valid_token(token):
        raise HTTPException(status_code=401, detail="Admin login required.")
