"""初始化数据库并导入样例文物数据。

用法：
    python scripts/init_db.py [--source ../data/artifacts_sample.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import settings  # noqa: E402
from app.database.models import ArtifactRecord  # noqa: E402
from app.database.sqlite_repo import SQLiteArtifactRepository  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="导入文物样例数据")
    parser.add_argument(
        "--source",
        default=str(Path(__file__).resolve().parents[2] / "data" / "artifacts_sample.json"),
    )
    args = parser.parse_args()

    records = json.loads(Path(args.source).read_text(encoding="utf-8"))
    path = settings.database_url.replace("sqlite:///", "")
    repo = SQLiteArtifactRepository(path)
    for item in records:
        repo.upsert(ArtifactRecord(**item))
    print(f"imported {len(records)} artifacts into {path}")
    repo.close()


if __name__ == "__main__":
    main()
