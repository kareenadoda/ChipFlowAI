"""Keyword search using SQLite's built-in full-text index (BM25 ranking)."""

import re
import sqlite3


def fts_query(text: str) -> str:
    """Turn free text into a safe FTS5 query matching any word (high_cycles -> high, cycles)."""
    words = dict.fromkeys(re.findall(r"[a-z0-9]{2,}", text.lower()))
    return " OR ".join(f'"{w}"' for w in words)


def split_sections(spec: str) -> list[tuple[str, str]]:
    """Split a Markdown spec into (heading, body) pairs, one per '## ' section."""
    parts = re.split(r"^## +(.+)$", spec, flags=re.M)
    return [(h.strip(), b.strip()) for h, b in zip(parts[1::2], parts[2::2], strict=True)]


def search_spec(spec: str, query: str, limit: int = 3) -> list[tuple[str, str]]:
    """Return the spec sections that best match the query."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE s USING fts5(heading, body, tokenize='porter')")
    db.executemany("INSERT INTO s VALUES (?, ?)", split_sections(spec))
    if not (match := fts_query(query)):
        return []
    sql = "SELECT heading, body FROM s WHERE s MATCH ? ORDER BY bm25(s, 2.0, 1.0) LIMIT ?"
    return db.execute(sql, (match, limit)).fetchall()
