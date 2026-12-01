"""SQLite storage for saved email drafts."""

from dataclasses import dataclass
from contextlib import contextmanager
from pathlib import Path
import sqlite3
from collections.abc import Iterator


DEFAULT_DB_PATH = Path(__file__).with_name("email_assistant.db")


@dataclass(frozen=True)
class SavedDraft:
    id: int
    action: str
    request_text: str
    subject: str
    body: str
    category: str
    reason: str
    created_at: str


@contextmanager
def _connect(db_path: str | Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the draft table if this is the first app run."""

    with _connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                request_text TEXT NOT NULL,
                subject TEXT NOT NULL DEFAULT '',
                body TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT '',
                reason TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_draft(
    *,
    request_text: str,
    action: str,
    subject: str,
    body: str,
    category: str = "",
    reason: str = "",
    db_path: str | Path = DEFAULT_DB_PATH,
) -> int:
    """Save the user's final edited draft and return its database id."""

    if action not in {"new_email", "reply"}:
        raise ValueError("Only email drafts can be saved here.")
    if not subject.strip() or not body.strip():
        raise ValueError("A saved email needs a subject and a body.")

    initialize_database(db_path)
    with _connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO drafts (action, request_text, subject, body, category, reason)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (action, request_text, subject, body, category, reason),
        )
        return int(cursor.lastrowid)


def list_drafts(db_path: str | Path = DEFAULT_DB_PATH) -> list[SavedDraft]:
    """Return saved drafts, newest first."""

    initialize_database(db_path)
    with _connect(db_path) as connection:
        rows = connection.execute(
            "SELECT * FROM drafts ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return [SavedDraft(**dict(row)) for row in rows]


def get_draft(draft_id: int, db_path: str | Path = DEFAULT_DB_PATH) -> SavedDraft | None:
    """Open one saved draft by its id."""

    initialize_database(db_path)
    with _connect(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM drafts WHERE id = ?", (draft_id,)
        ).fetchone()
    return SavedDraft(**dict(row)) if row else None
