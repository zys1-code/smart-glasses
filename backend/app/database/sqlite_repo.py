from __future__ import annotations

import sqlite3
from pathlib import Path

from .base import ArtifactRepository
from .models import ArtifactRecord


class SQLiteArtifactRepository(ArtifactRepository):
    """基于 SQLite 的文物仓库，适合本地原型。"""

    def __init__(self, path: str) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS artifacts (
                artifact_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                era TEXT DEFAULT '',
                summary TEXT DEFAULT '',
                background TEXT DEFAULT '',
                location TEXT DEFAULT '',
                reference_image TEXT
            )
            """
        )
        self._conn.commit()

    def get(self, artifact_id: str) -> ArtifactRecord | None:
        row = self._conn.execute(
            "SELECT * FROM artifacts WHERE artifact_id = ?", (artifact_id,)
        ).fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def upsert(self, record: ArtifactRecord) -> None:
        self._conn.execute(
            """
            INSERT INTO artifacts
                (artifact_id, name, era, summary, background, location, reference_image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(artifact_id) DO UPDATE SET
                name=excluded.name,
                era=excluded.era,
                summary=excluded.summary,
                background=excluded.background,
                location=excluded.location,
                reference_image=excluded.reference_image
            """,
            (
                record.artifact_id,
                record.name,
                record.era,
                record.summary,
                record.background,
                record.location,
                record.reference_image,
            ),
        )
        self._conn.commit()

    def list(self, limit: int = 100, offset: int = 0) -> list[ArtifactRecord]:
        rows = self._conn.execute(
            "SELECT * FROM artifacts ORDER BY artifact_id LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
        return [self._row_to_record(r) for r in rows]

    def count(self) -> int:
        return int(self._conn.execute("SELECT COUNT(*) FROM artifacts").fetchone()[0])

    def close(self) -> None:
        self._conn.close()

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> ArtifactRecord:
        return ArtifactRecord(
            artifact_id=row["artifact_id"],
            name=row["name"],
            era=row["era"],
            summary=row["summary"],
            background=row["background"],
            location=row["location"],
            reference_image=row["reference_image"],
        )
