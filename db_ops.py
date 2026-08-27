from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _connect(database: str) -> sqlite3.Connection:
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db(database: str) -> None:
    with _connect(database) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL,
                experience TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                final_score REAL,
                FOREIGN KEY(candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER NOT NULL,
                question_number INTEGER NOT NULL,
                category TEXT NOT NULL,
                question TEXT NOT NULL,
                response TEXT NOT NULL,
                score REAL NOT NULL,
                feedback TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(interview_id) REFERENCES interviews(id) ON DELETE CASCADE
            );
            """
        )


def save_candidate(
    full_name: str,
    email: str,
    role: str,
    experience: str,
    database: str,
    *_legacy_args: Any,
) -> int:
    with _connect(database) as conn:
        cursor = conn.execute(
            """
            INSERT INTO candidates (full_name, email, role, experience, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (full_name, email, role, experience, _now()),
        )
        return int(cursor.lastrowid)


def create_interview(candidate_id: int, database: str) -> int:
    with _connect(database) as conn:
        cursor = conn.execute(
            """
            INSERT INTO interviews (candidate_id, started_at)
            VALUES (?, ?)
            """,
            (candidate_id, _now()),
        )
        return int(cursor.lastrowid)


def save_response(
    interview_id: int,
    question_number: int,
    category: str,
    question: str,
    response: str,
    score: float,
    feedback: str,
    database: str,
) -> int:
    with _connect(database) as conn:
        cursor = conn.execute(
            """
            INSERT INTO responses
            (interview_id, question_number, category, question, response, score, feedback, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                interview_id,
                question_number,
                category,
                question,
                response,
                float(score),
                feedback,
                _now(),
            ),
        )
        return int(cursor.lastrowid)


def finalize_interview(interview_id: int, database: str) -> float:
    with _connect(database) as conn:
        row = conn.execute(
            "SELECT AVG(score) AS average_score FROM responses WHERE interview_id = ?",
            (interview_id,),
        ).fetchone()

        average = float(row["average_score"] or 0.0)
        conn.execute(
            """
            UPDATE interviews
            SET completed_at = ?, final_score = ?
            WHERE id = ?
            """,
            (_now(), average, interview_id),
        )
        return average


def get_interview_summary(database: str) -> list[dict[str, Any]]:
    with _connect(database) as conn:
        rows = conn.execute(
            """
            SELECT
                i.id AS interview_id,
                c.full_name,
                c.email,
                c.role,
                c.experience,
                i.started_at,
                i.completed_at,
                ROUND(i.final_score, 2) AS final_score,
                COUNT(r.id) AS answered_questions
            FROM interviews i
            JOIN candidates c ON c.id = i.candidate_id
            LEFT JOIN responses r ON r.interview_id = i.id
            GROUP BY i.id
            ORDER BY i.started_at DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]
