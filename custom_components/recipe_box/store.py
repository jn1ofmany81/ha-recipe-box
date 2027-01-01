"""SQLite storage and Takeout import. All functions block."""
import json
import sqlite3
import zipfile
from contextlib import closing
from pathlib import Path

from .parser import parse_note


def _connect(db: str) -> sqlite3.Connection:
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE IF NOT EXISTS recipes "
        "(source_id TEXT PRIMARY KEY, title TEXT, data TEXT)"
    )
    return con


def list_recipes(db: str) -> list[dict]:
    with closing(_connect(db)) as con:
        rows = con.execute("SELECT data FROM recipes ORDER BY title COLLATE NOCASE")
        return [json.loads(r[0]) for r in rows]


def _read(folder: Path):
    for path in folder.glob("*.json"):
        yield path.read_bytes()
    for path in folder.glob("*.zip"):
        with zipfile.ZipFile(path) as zf:
            for name in zf.namelist():
                if "Keep/" in name and name.endswith(".json"):
                    yield zf.read(name)


def import_keep(db: str, folder: str, label: str) -> dict:
    Path(folder).mkdir(exist_ok=True)
    done = skipped = failed = 0
    with closing(_connect(db)) as con, con:
        for blob in _read(Path(folder)):
            try:
                note = json.loads(blob)
                recipe = parse_note(note)
                if note.get("isTrashed") or (label and label not in recipe["tags"]):
                    skipped += 1
                    continue
                key = f"keep:{note['createdTimestampUsec']}"
                con.execute(
                    "INSERT OR REPLACE INTO recipes VALUES (?, ?, ?)",
                    (key, recipe["title"], json.dumps(recipe)),
                )
                done += 1
            except (ValueError, KeyError, TypeError, AttributeError):
                failed += 1
    return {"imported": done, "skipped": skipped, "failed": failed}
