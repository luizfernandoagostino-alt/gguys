"""Armazenamento em SQLite, com a biblioteca padrão do Python (não precisa instalar nada)."""
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    html TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    instruction TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Storage:
    def __init__(self, path: str):
        self.path = path
        with self._db() as con:
            con.executescript(SCHEMA)

    @contextmanager
    def _db(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def create(self, name: str, prompt: str, html: str) -> dict:
        pid, agora = uuid.uuid4().hex, _agora()
        with self._db() as con:
            con.execute(
                "INSERT INTO projects (id, name, prompt, html, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (pid, name, prompt, html, agora, agora),
            )
        return self.get(pid)

    def list_projects(self) -> list[dict]:
        with self._db() as con:
            rows = con.execute(
                "SELECT id, name, prompt, created_at, updated_at FROM projects ORDER BY created_at DESC"
            ).fetchall()
        return [dict(linha) for linha in rows]

    def get(self, pid: str) -> dict | None:
        with self._db() as con:
            linha = con.execute("SELECT * FROM projects WHERE id = ?", (pid,)).fetchone()
            if linha is None:
                return None
            ajustes = con.execute(
                "SELECT instruction, created_at FROM changes WHERE project_id = ? ORDER BY id", (pid,)
            ).fetchall()
        projeto = dict(linha)
        projeto["changes"] = [dict(ajuste) for ajuste in ajustes]
        return projeto

    def add_change(self, pid: str, instruction: str, html: str) -> dict | None:
        agora = _agora()
        with self._db() as con:
            con.execute(
                "INSERT INTO changes (project_id, instruction, created_at) VALUES (?, ?, ?)",
                (pid, instruction, agora),
            )
            con.execute("UPDATE projects SET html = ?, updated_at = ? WHERE id = ?", (html, agora, pid))
        return self.get(pid)

    def delete(self, pid: str) -> bool:
        with self._db() as con:
            cursor = con.execute("DELETE FROM projects WHERE id = ?", (pid,))
            return cursor.rowcount > 0
