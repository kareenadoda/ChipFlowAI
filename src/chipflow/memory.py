"""Long-term memory: past diagnoses kept in SQLite between sessions."""

import sqlite3
from pathlib import Path

from .search import fts_query

SCHEMA = """
CREATE TABLE IF NOT EXISTS diagnoses (
  id         INTEGER PRIMARY KEY,
  created    TEXT DEFAULT CURRENT_TIMESTAMP,
  design     TEXT NOT NULL,
  symptom    TEXT NOT NULL,
  root_cause TEXT NOT NULL,
  old_code   TEXT NOT NULL,
  new_code   TEXT NOT NULL,
  verified   INTEGER NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS diagnoses_fts
  USING fts5(design, symptom, root_cause, tokenize='porter');
"""


class Memory:
    def __init__(self, path: Path | str):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def save(self, design, symptom, root_cause, old_code, new_code, verified) -> None:
        with self.db:
            row = self.db.execute(
                "INSERT INTO diagnoses (design, symptom, root_cause, old_code, new_code, verified)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (design, symptom, root_cause, old_code, new_code, int(verified)),
            )
            self.db.execute(
                "INSERT INTO diagnoses_fts (rowid, design, symptom, root_cause)"
                " VALUES (?, ?, ?, ?)",
                (row.lastrowid, design, symptom, root_cause),
            )

    def recall(self, text: str, limit: int = 2) -> list[sqlite3.Row]:
        """Find similar past failures. Only fixes the simulator confirmed are returned."""
        if not (match := fts_query(text)):
            return []
        return self.db.execute(
            "SELECT d.* FROM diagnoses_fts f JOIN diagnoses d ON d.id = f.rowid"
            " WHERE diagnoses_fts MATCH ? AND d.verified = 1"
            " ORDER BY bm25(diagnoses_fts) LIMIT ?",
            (match, limit),
        ).fetchall()

    def all(self) -> list[sqlite3.Row]:
        return self.db.execute("SELECT * FROM diagnoses ORDER BY id").fetchall()

    def close(self) -> None:
        self.db.close()
