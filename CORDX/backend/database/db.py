"""SQLite storage for conversations, messages and preferences."""
import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import List, Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL DEFAULT 'New chat',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    meta TEXT NOT NULL DEFAULT '{}',
    feedback INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, id);
CREATE TABLE IF NOT EXISTS preferences (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class Database:
    def __init__(self, path: str):
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.init()

    @contextmanager
    def conn(self):
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def init(self):
        with self.conn() as c:
            c.executescript(SCHEMA)

    # ---- conversations -------------------------------------------------
    def create_conversation(self, title: str = "New chat") -> dict:
        now = time.time()
        with self.conn() as c:
            cur = c.execute(
                "INSERT INTO conversations (title, created_at, updated_at) VALUES (?, ?, ?)",
                (title, now, now),
            )
            return self.get_conversation(cur.lastrowid, c)

    def get_conversation(self, conv_id: int, c=None) -> Optional[dict]:
        def run(conn):
            row = conn.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,)).fetchone()
            return dict(row) if row else None

        if c is not None:
            return run(c)
        with self.conn() as conn:
            return run(conn)

    def list_conversations(self, query: str = "") -> List[dict]:
        with self.conn() as c:
            if query:
                like = f"%{_escape_like(query)}%"
                rows = c.execute(
                    """SELECT DISTINCT c.* FROM conversations c
                       LEFT JOIN messages m ON m.conversation_id = c.id
                       WHERE c.title LIKE ? ESCAPE '\\' OR m.content LIKE ? ESCAPE '\\'
                       ORDER BY c.updated_at DESC""",
                    (like, like),
                ).fetchall()
            else:
                rows = c.execute("SELECT * FROM conversations ORDER BY updated_at DESC").fetchall()
            return [dict(r) for r in rows]

    def rename_conversation(self, conv_id: int, title: str):
        with self.conn() as c:
            c.execute("UPDATE conversations SET title = ? WHERE id = ?", (title, conv_id))

    def delete_conversation(self, conv_id: int) -> bool:
        with self.conn() as c:
            return c.execute("DELETE FROM conversations WHERE id = ?", (conv_id,)).rowcount > 0

    def clear_conversation(self, conv_id: int):
        with self.conn() as c:
            c.execute("DELETE FROM messages WHERE conversation_id = ?", (conv_id,))
            c.execute("UPDATE conversations SET title = 'New chat', updated_at = ? WHERE id = ?",
                      (time.time(), conv_id))

    # ---- messages ------------------------------------------------------
    @staticmethod
    def _message(row) -> dict:
        data = dict(row)
        try:
            data["meta"] = json.loads(data.get("meta") or "{}")
        except json.JSONDecodeError:
            data["meta"] = {}
        return data

    def add_message(self, conv_id: int, role: str, content: str, meta: Optional[dict] = None) -> dict:
        now = time.time()
        with self.conn() as c:
            cur = c.execute(
                "INSERT INTO messages (conversation_id, role, content, meta, created_at) VALUES (?, ?, ?, ?, ?)",
                (conv_id, role, content, json.dumps(meta or {}), now),
            )
            c.execute("UPDATE conversations SET updated_at = ? WHERE id = ?", (now, conv_id))
            row = c.execute("SELECT * FROM messages WHERE id = ?", (cur.lastrowid,)).fetchone()
            return self._message(row)

    def get_messages(self, conv_id: int) -> List[dict]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT * FROM messages WHERE conversation_id = ? ORDER BY id", (conv_id,)
            ).fetchall()
            return [self._message(r) for r in rows]

    def get_message(self, msg_id: int) -> Optional[dict]:
        with self.conn() as c:
            row = c.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
            return self._message(row) if row else None

    def delete_message(self, msg_id: int):
        with self.conn() as c:
            c.execute("DELETE FROM messages WHERE id = ?", (msg_id,))

    def set_feedback(self, msg_id: int, value: int) -> bool:
        with self.conn() as c:
            return c.execute("UPDATE messages SET feedback = ? WHERE id = ? AND role = 'assistant'",
                             (value, msg_id)).rowcount > 0

    # ---- preferences ---------------------------------------------------
    def get_preferences(self) -> dict:
        with self.conn() as c:
            rows = c.execute("SELECT key, value FROM preferences").fetchall()
        prefs = {}
        for r in rows:
            try:
                prefs[r["key"]] = json.loads(r["value"])
            except json.JSONDecodeError:
                prefs[r["key"]] = r["value"]
        return prefs

    def set_preferences(self, values: dict):
        with self.conn() as c:
            for key, value in values.items():
                c.execute(
                    "INSERT INTO preferences (key, value) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (key, json.dumps(value)),
                )
