"""FastAPI dependencies — auth, db, rate limiting."""
from __future__ import annotations

import datetime
from fastapi import Header, HTTPException
from app.db import get_conn, row_to_dict
from app.core.config import settings


def current_user(authorization: str | None = Header(default=None)):
    """Resolve bearer token → user dict. Raises 401 on failure."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing bearer token. Use Authorization: Bearer <token>",
        )
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Empty bearer token")

    with get_conn() as conn:
        if settings.is_postgres():
            row = conn.execute("""
                SELECT u.id, u.email, u.name, u.onboarding_completed
                FROM sessions s JOIN users u ON u.id = s.user_id
                WHERE s.token = %s AND s.expires_at > %s
            """, (token, datetime.datetime.utcnow().isoformat() + "Z")).fetchone()
        else:
            row = conn.execute("""
                SELECT u.id, u.email, u.name, u.onboarding_completed
                FROM sessions s JOIN users u ON u.id = s.user_id
                WHERE s.token = ? AND s.expires_at > ?
            """, (token, datetime.datetime.utcnow().isoformat() + "Z")).fetchone()

    if not row:
        raise HTTPException(status_code=401, detail="Invalid or expired token. Please log in again.")
    return row_to_dict(row)
