"""
Very small admin authentication (no extra libraries): a password gives a signed, expiring token that the frontend sends
as  Authorization: Bearer <token>.  Only dataset upload / reload and skill-dictionary changes need it.
FUTURE: replace with real user accounts (hashed passwords, roles) when student login is added.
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
