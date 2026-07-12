import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class StateStore:
    """SQLite-backed durable state for DurableAgent."""

    def __init__(self, db_path: Path | str = "durableagent.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    body TEXT,
                    source TEXT NOT NULL,
                    priority TEXT DEFAULT 'medium',
                    status TEXT DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    meta TEXT
                );
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plan_id INTEGER,
                    content TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    priority TEXT DEFAULT 'medium',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS fixmes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL,
                    status TEXT DEFAULT 'open',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    body TEXT,
                    priority TEXT DEFAULT 'high',
                    status TEXT DEFAULT 'active',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reflections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trigger TEXT,
                    observation TEXT,
                    lesson TEXT,
                    action TEXT,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tool_calls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    turn INTEGER NOT NULL,
                    tool_name TEXT NOT NULL,
                    arguments TEXT,
                    result TEXT,
                    error TEXT,
                    duration_ms INTEGER,
                    created_at TEXT NOT NULL
                );
                """
            )

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def create_plan(
        self, *, title: str, body: str, source: str, priority: str = "medium"
    ) -> int:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO plans (title, body, source, priority, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (title, body, source, priority, "pending", now, now),
            )
            return int(cur.lastrowid)

    def list_plans(
        self, *, status: str | None = None
    ) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            sql = "SELECT * FROM plans WHERE 1=1"
            params: list[Any] = []
            if status is not None:
                sql += " AND status = ?"
                params.append(status)
            sql += " ORDER BY id"
            rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def get_plan(self, plan_id: int) -> dict[str, Any]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM plans WHERE id = ?", (plan_id,)
            ).fetchone()
        if row is None:
            raise KeyError(plan_id)
        return dict(row)

    def update_plan_status(self, plan_id: int, status: str) -> None:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE plans SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, plan_id),
            )

    def create_todo(
        self,
        content: str,
        *,
        plan_id: int | None = None,
        priority: str = "medium",
    ) -> int:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO todos (plan_id, content, status, priority, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (plan_id, content, "pending", priority, now, now),
            )
            return int(cur.lastrowid)

    def list_todos(
        self, *, plan_id: int | None = None, status: str | None = None
    ) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            sql = "SELECT * FROM todos WHERE 1=1"
            params: list[Any] = []
            if plan_id is not None:
                sql += " AND plan_id = ?"
                params.append(plan_id)
            if status is not None:
                sql += " AND status = ?"
                params.append(status)
            sql += " ORDER BY id"
            rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def update_todo_status(self, todo_id: int, status: str) -> None:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE todos SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, todo_id),
            )

    def delete_todo(self, todo_id: int) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))

    def list_reflections(
        self, *, trigger: str | None = None
    ) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            sql = "SELECT * FROM reflections WHERE 1=1"
            params: list[Any] = []
            if trigger is not None:
                sql += " AND trigger = ?"
                params.append(trigger)
            sql += " ORDER BY id"
            rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def create_fixme(self, content: str, *, source: str = "user") -> int:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO fixmes (content, source, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (content, source, "open", now, now),
            )
            return int(cur.lastrowid)

    def list_fixmes(self, *, status: str | None = None) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            sql = "SELECT * FROM fixmes WHERE 1=1"
            params: list[Any] = []
            if status is not None:
                sql += " AND status = ?"
                params.append(status)
            sql += " ORDER BY id"
            rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def create_goal(
        self, *, title: str, body: str, priority: str = "high"
    ) -> int:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO goals (title, body, priority, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (title, body, priority, "active", now, now),
            )
            return int(cur.lastrowid)

    def list_goals(
        self, *, status: str | None = None
    ) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            sql = "SELECT * FROM goals WHERE 1=1"
            params: list[Any] = []
            if status is not None:
                sql += " AND status = ?"
                params.append(status)
            sql += " ORDER BY id"
            rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def record_reflection(
        self,
        trigger: str,
        observation: str,
        lesson: str,
        action: str,
    ) -> int:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO reflections (trigger, observation, lesson, action, created_at) VALUES (?, ?, ?, ?, ?)",
                (trigger, observation, lesson, action, now),
            )
            return int(cur.lastrowid)

    def record_tool_call(
        self,
        *,
        turn: int,
        tool_name: str,
        arguments: dict[str, Any],
        result: Any,
        error: str | None = None,
        duration_ms: int | None = None,
    ) -> int:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO tool_calls (turn, tool_name, arguments, result, error, duration_ms, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    turn,
                    tool_name,
                    json.dumps(arguments, ensure_ascii=False),
                    json.dumps(result, ensure_ascii=False),
                    error,
                    duration_ms,
                    now,
                ),
            )
            return int(cur.lastrowid)

    def save_cronjob(self, schedule: str, prompt: str, job_id: str) -> None:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cronjobs (
                    id TEXT PRIMARY KEY,
                    schedule TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_run TEXT
                )
                """
            )
            conn.execute(
                "INSERT OR REPLACE INTO cronjobs (id, schedule, prompt, created_at) VALUES (?, ?, ?, ?)",
                (job_id, schedule, prompt, now),
            )

    def list_cronjobs(self) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            try:
                rows = conn.execute("SELECT * FROM cronjobs ORDER BY created_at").fetchall()
            except sqlite3.OperationalError:
                return []
        return [dict(row) for row in rows]

    def update_cronjob_last_run(self, job_id: str) -> None:
        now = self._now()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE cronjobs SET last_run = ? WHERE id = ?",
                (now, job_id),
            )
