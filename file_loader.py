import json
import shutil
from pathlib import Path
from fastapi import UploadFile
from app.core.config import settings
from app.db.database import get_conn
from app.tools.file_loader import load_text, chunk_text


class KnowledgeService:
    def add_document(
        self,
        file: UploadFile,
        title: str,
        department: str,
        allowed_roles: list[str],
        clearance: int,
    ) -> tuple[int, int]:
        safe_name = file.filename or "uploaded.txt"
        target = settings.upload_dir / safe_name
        with target.open("wb") as f:
            shutil.copyfileobj(file.file, f)
        return self.add_document_from_path(target, title, department, allowed_roles, clearance)

    def add_document_from_path(
        self,
        path: Path,
        title: str,
        department: str,
        allowed_roles: list[str],
        clearance: int,
    ) -> tuple[int, int]:
        text = load_text(path)
        chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
        conn = get_conn()
        try:
            cur = conn.execute(
                "INSERT INTO documents(title, filename, department, allowed_roles, clearance) VALUES (?, ?, ?, ?, ?)",
                (title, path.name, department, json.dumps(allowed_roles, ensure_ascii=False), clearance),
            )
            doc_id = int(cur.lastrowid)
            for i, chunk in enumerate(chunks):
                conn.execute(
                    "INSERT INTO chunks(document_id, chunk_index, content) VALUES (?, ?, ?)",
                    (doc_id, i, chunk),
                )
            conn.commit()
            return doc_id, len(chunks)
        finally:
            conn.close()

    def list_documents(self) -> list[dict]:
        conn = get_conn()
        try:
            rows = conn.execute(
                "SELECT id, title, filename, department, allowed_roles, clearance, created_at FROM documents ORDER BY id DESC"
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
