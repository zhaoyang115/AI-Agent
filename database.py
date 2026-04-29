import sqlite3
from fastapi import Header, HTTPException
from app.core.config import settings


def get_current_user(x_api_key: str | None = Header(default=None)) -> dict:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")

    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute(
            "SELECT id, name, department, role, clearance, api_key FROM users WHERE api_key=?",
            (x_api_key,),
        ).fetchone()
    finally:
        conn.close()

    if not row:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return dict(row)
