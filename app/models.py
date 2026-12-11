"""Database models and business logic for the To-Do List application."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from typing import Any

VALID_PRIORITIES = ("low", "medium", "high")
MAX_TITLE_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 1000


class TaskValidationError(ValueError):
    """Raised when task input fails validation rules."""


def _utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def get_db_connection(db_path: str) -> sqlite3.Connection:
    """Create a SQLite connection configured with row factory."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    """Initialize the SQLite database and create the tasks table if needed."""
    parent_dir = os.path.dirname(os.path.abspath(db_path))
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    with get_db_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'medium',
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def check_db_health(db_path: str) -> bool:
    """Verify the SQLite database is reachable and responds to queries."""
    try:
        with get_db_connection(db_path) as conn:
            conn.execute("SELECT 1").fetchone()
        return True
    except sqlite3.Error:
        return False


def validate_task_input(
    title: Any = None,
    description: Any = "",
    priority: Any = "medium",
    *,
    partial: bool = False,
) -> dict[str, str]:
    """Validate and normalize task fields.

    Args:
        title: Task title (required unless partial=True and title is None).
        description: Optional task description.
        priority: Priority level ('low', 'medium', or 'high').
        partial: If True, only validate fields that are not None.

    Returns:
        Dictionary of validated and normalized fields.

    Raises:
        TaskValidationError: If any supplied field is invalid.
    """
    cleaned: dict[str, str] = {}

    if not partial or title is not None:
        if not isinstance(title, str):
            raise TaskValidationError("Task title must be a string.")
        stripped_title = title.strip()
        if not stripped_title:
            raise TaskValidationError("Task title cannot be empty.")
        if len(stripped_title) > MAX_TITLE_LENGTH:
            raise TaskValidationError(
                f"Task title cannot exceed {MAX_TITLE_LENGTH} characters."
            )
        cleaned["title"] = stripped_title

    if not partial or description is not None:
        if description is None:
            description = ""
        if not isinstance(description, str):
            raise TaskValidationError("Task description must be a string.")
        stripped_description = description.strip()
        if len(stripped_description) > MAX_DESCRIPTION_LENGTH:
            raise TaskValidationError(
                f"Task description cannot exceed {MAX_DESCRIPTION_LENGTH} characters."
            )
        cleaned["description"] = stripped_description

    if not partial or priority is not None:
        if not isinstance(priority, str):
            raise TaskValidationError("Priority must be a string.")
        normalized_priority = priority.strip().lower()
        if normalized_priority not in VALID_PRIORITIES:
            allowed = ", ".join(VALID_PRIORITIES)
            raise TaskValidationError(f"Priority must be one of: {allowed}.")
        cleaned["priority"] = normalized_priority

    return cleaned


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a SQLite row into a JSON-serializable task dictionary."""
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "priority": row["priority"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_task(
    db_path: str,
    title: Any,
    description: Any = "",
    priority: Any = "medium",
) -> dict[str, Any]:
    """Validate and insert a new task into the database."""
    cleaned = validate_task_input(title, description, priority, partial=False)
    now = _utc_now_iso()

    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, description, priority, completed, created_at, updated_at)
            VALUES (?, ?, ?, 0, ?, ?)
            """,
            (
                cleaned["title"],
                cleaned["description"],
                cleaned["priority"],
                now,
                now,
            ),
        )
        conn.commit()
        task_id = cursor.lastrowid
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
    return row_to_dict(row)


def get_all_tasks(db_path: str, status: str | None = None) -> list[dict[str, Any]]:
    """Retrieve tasks ordered by pending first and newest first.

    Args:
        db_path: Path to SQLite database.
        status: Optional filter ('pending' or 'completed').
    """
    query = "SELECT * FROM tasks"
    params: tuple[Any, ...] = ()

    if status is not None:
        normalized = status.strip().lower()
        if normalized == "pending":
            query += " WHERE completed = 0"
        elif normalized == "completed":
            query += " WHERE completed = 1"
        else:
            raise TaskValidationError("Status filter must be 'pending' or 'completed'.")

    query += " ORDER BY completed ASC, id DESC"

    with get_db_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [row_to_dict(row) for row in rows]


def get_task_by_id(db_path: str, task_id: int) -> dict[str, Any] | None:
    """Fetch a single task by ID, returning None if it does not exist."""
    with get_db_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
    return row_to_dict(row) if row is not None else None


def update_task(
    db_path: str,
    task_id: int,
    *,
    title: Any = None,
    description: Any = None,
    priority: Any = None,
    completed: Any = None,
) -> dict[str, Any] | None:
    """Update an existing task's fields and/or completion status."""
    existing = get_task_by_id(db_path, task_id)
    if existing is None:
        return None

    cleaned = validate_task_input(
        title=title,
        description=description,
        priority=priority,
        partial=True,
    )

    if completed is not None:
        if isinstance(completed, bool):
            completed_val = int(completed)
        elif isinstance(completed, int) and completed in (0, 1):
            completed_val = completed
        else:
            raise TaskValidationError("Completed must be a boolean value.")
    else:
        completed_val = int(existing["completed"])

    new_title = cleaned.get("title", existing["title"])
    new_description = cleaned.get("description", existing["description"])
    new_priority = cleaned.get("priority", existing["priority"])
    now = _utc_now_iso()

    with get_db_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, priority = ?, completed = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_title, new_description, new_priority, completed_val, now, task_id),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
    return row_to_dict(row)


def mark_task_completed(
    db_path: str, task_id: int, completed: bool = True
) -> dict[str, Any] | None:
    """Mark a task as completed (True) or pending (False)."""
    return update_task(db_path, task_id, completed=bool(completed))


def delete_task(db_path: str, task_id: int) -> bool:
    """Delete a task by ID. Returns True if a row was removed."""
    with get_db_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cursor.rowcount > 0
