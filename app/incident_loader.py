"""
incident_loader.py
Loads incident records from either:
  - the bundled demo_data/sample_incidents.json (works standalone, no setup), or
  - a SQLite incidents.db produced by the companion
    "it-infrastructure-monitoring" project, if you point --db at one.

This lets the AI copilot run completely on its own, or be plugged
straight into the real monitoring system as its "brain".
"""

from __future__ import annotations
import json
import os
import sqlite3


def load_from_json(path: str) -> list[dict]:
    with open(path) as f:
        return json.load(f)


def load_from_sqlite(db_path: str, limit: int = 100) -> list[dict]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM incidents ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def load_incidents(db_path: str | None, fallback_json: str) -> list[dict]:
    if db_path and os.path.exists(db_path):
        return load_from_sqlite(db_path)
    return load_from_json(fallback_json)
