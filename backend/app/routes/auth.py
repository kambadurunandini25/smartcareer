import time
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field
from app.utils import auth, config

router = APIRouter(prefix="/api/auth", tags=["admin-auth"])


class Login(BaseModel):
    password: str = Field(min_length=1, max_length=200)


@router.post("/login")
def login(req: Login):
    if not auth.check_password(req.password):
        time.sleep(0.6)                    # slows down password guessing
        raise HTTPException(status_code=401, detail="Wrong password.")
    return dict(token=auth.create_token(), expires_in_hours=config.TOKEN_HOURS)


@router.get("/me")
def me(authorization: str | None = Header(default=None)):
    token = authorization.split(" ", 1)[1] if authorization and authorization.lower().startswith("bearer ") else None
    return dict(admin=auth.valid_token(token))
