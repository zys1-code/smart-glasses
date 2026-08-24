from __future__ import annotations

from .base import ArtifactRepository
from .models import ArtifactRecord


class MySQLArtifactRepository(ArtifactRepository):
    """基于 MySQL 的文物仓库，用于生产环境。需要安装 pymysql。"""

    def __init__(self, url: str) -> None:
        # 示例：mysql+pymysql://user:pass@host:3306/dbname
        import pymysql

        self._url = url
        self._conn = None
        self._pymysql = pymysql
        self._connect()

    def _connect(self) -> None:
        # 简化处理：从 SQLAlchemy 风格的 URL 中提取连接参数。
        from urllib.parse import urlparse

        parsed = urlparse(self._url.replace("mysql+pymysql://", "mysql://"))
        self._conn = self._pymysql.connect(
            host=parsed.hostname or "127.0.0.1",
            port=parsed.port or 3306,
            user=parsed.username or "",
            password=parsed.password or "",
            database=(parsed.path or "/").lstrip("/"),
            charset="utf8mb4",
            autocommit=True,
        )
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS artifacts (
                    artifact_id VARCHAR(64) PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    era VARCHAR(255) DEFAULT '',
                    summary TEXT,
                    background TEXT,
                    location VARCHAR(255) DEFAULT '',
                    reference_image VARCHAR(512)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )

    def get(self, artifact_id: str) -> ArtifactRecord | None:
        with self._conn.cursor() as cur:
            cur.execute("SELECT * FROM artifacts WHERE artifact_id = %s", (artifact_id,))
            row = cur.fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def upsert(self, record: ArtifactRecord) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO artifacts
                    (artifact_id, name, era, summary, background, location, reference_image)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    name=VALUES(name),
                    era=VALUES(era),
                    summary=VALUES(summary),
                    background=VALUES(background),
                    location=VALUES(location),
                    reference_image=VALUES(reference_image)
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

    def list(self, limit: int = 100, offset: int = 0) -> list[ArtifactRecord]:
        with self._conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM artifacts ORDER BY artifact_id LIMIT %s OFFSET %s",
                (limit, offset),
            )
            rows = cur.fetchall()
        return [self._row_to_record(r) for r in rows]

    def count(self) -> int:
        with self._conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM artifacts")
            return int(cur.fetchone()[0])

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()

    @staticmethod
    def _row_to_record(row: tuple) -> ArtifactRecord:
        return ArtifactRecord(
            artifact_id=row[0],
            name=row[1],
            era=row[2],
            summary=row[3],
            background=row[4],
            location=row[5],
            reference_image=row[6],
        )
