"""Auth routes — register, login, logout, me."""
from __future__ import annotations

import uuid
import datetime
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel, EmailStr

from app.db import get_conn, hash_password, now, row_to_dict
from app.core.config import settings
from app.deps import current_user

router = APIRouter()


def _expiry() -> str:
    exp = datetime.datetime.utcnow() + datetime.timedelta(seconds=settings.session_ttl_seconds)
    return exp.replace(microsecond=0).isoformat() + "Z"


def _ph(password: str) -> str:
    return hash_password(password)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str = ""


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


def _placeholder(col: str) -> str:
    return "%s" if settings.is_postgres() else "?"


@router.post("/register", summary="Create a new PRISMFlow account")
def register(payload: RegisterRequest):
    if len(payload.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    user_id = str(uuid.uuid4())
    token = str(uuid.uuid4())
    try:
        with get_conn() as conn:
            p = _placeholder("x")
            conn.execute(
                f"INSERT INTO users(id,email,name,password_hash,onboarding_completed,created_at) VALUES({p},{p},{p},{p},{p},{p})",
                (user_id, payload.email.lower(), payload.name, _ph(payload.password), 0, now())
            )
            conn.execute(
                f"INSERT INTO sessions(token,user_id,expires_at,created_at) VALUES({p},{p},{p},{p})",
                (token, user_id, _expiry(), now())
            )
            conn.execute(
                f"INSERT INTO onboarding_state(user_id,step,completed_steps_json,updated_at) VALUES({p},{p},{p},{p})",
                (user_id, "welcome", "[]", now())
            )
            conn.commit()
    except Exception as e:
        err = str(e)
        if "UNIQUE" in err.upper() or "unique" in err.lower():
            raise HTTPException(status_code=409, detail="Email already registered")
        raise HTTPException(status_code=400, detail=f"Registration failed: {err}")
    return {
        "token": token,
        "user": {"id": user_id, "email": payload.email.lower(), "name": payload.name, "onboarding_completed": False},
        "onboarding_step": "welcome",
    }


@router.post("/login", summary="Login and receive a session token")
def login(payload: LoginRequest):
    p = _placeholder("x")
    with get_conn() as conn:
        if settings.is_postgres():
            row = conn.execute(
                "SELECT id,email,name,password_hash,onboarding_completed FROM users WHERE email=%s",
                (payload.email.lower(),)
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT id,email,name,password_hash,onboarding_completed FROM users WHERE email=?",
                (payload.email.lower(),)
            ).fetchone()
        if not row or row_to_dict(row)["password_hash"] != _ph(payload.password):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        user = row_to_dict(row)
        token = str(uuid.uuid4())
        conn.execute(
            f"INSERT INTO sessions(token,user_id,expires_at,created_at) VALUES({p},{p},{p},{p})",
            (token, user["id"], _expiry(), now())
        )
        conn.commit()
    return {
        "token": token,
        "user": {"id": user["id"], "email": user["email"], "name": user["name"], "onboarding_completed": bool(user.get("onboarding_completed"))},
    }


@router.post("/logout", summary="Invalidate current session token")
def logout(user=Depends(current_user), authorization: str | None = Header(default=None)):
    if authorization:
        token = authorization.split(" ", 1)[-1].strip()
        p = _placeholder("x")
        with get_conn() as conn:
            conn.execute(f"DELETE FROM sessions WHERE token={p}", (token,))
            conn.commit()
    return {"message": "Logged out successfully"}


@router.get("/me", summary="Get current user profile")
def me(user=Depends(current_user)):
    return {"id": user["id"], "email": user["email"], "name": user["name"], "onboarding_completed": bool(user.get("onboarding_completed", 0))}
