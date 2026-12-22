"""SQLite katmani: topluluk taktikleri ve kullanicinin kendi test kayitlari."""
from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path

HOME = Path(os.environ.get("FM_TACTICS_HOME", Path.home() / ".fm-tactics-lab"))
DB_PATH = HOME / "tactics.sqlite"

SCHEMA = """
CREATE TABLE IF NOT EXISTS tactics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    author TEXT,
    fm_version TEXT,
    patch TEXT,
    ip_formation TEXT,
    oop_formation TEXT,
    mentality TEXT,
    club TEXT,
    league TEXT,
    club_level TEXT,
    played INTEGER,
    wins INTEGER,
    draws INTEGER,
    losses INTEGER,
    gf INTEGER,
    ga INTEGER,
    tests INTEGER,
    notes TEXT,
    published TEXT,
    first_seen TEXT,
    updated TEXT
);
CREATE INDEX IF NOT EXISTS idx_tactics_ip ON tactics(ip_formation);
CREATE INDEX IF NOT EXISTS idx_tactics_patch ON tactics(patch);

CREATE TABLE IF NOT EXISTS my_tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tactic_name TEXT NOT NULL,
    ip_formation TEXT,
    oop_formation TEXT,
    club TEXT,
    league TEXT,
    theme TEXT,
    patch TEXT,
    played INTEGER NOT NULL,
    wins INTEGER NOT NULL,
    draws INTEGER NOT NULL,
    losses INTEGER NOT NULL,
    gf INTEGER,
    ga INTEGER,
    notes TEXT,
    created TEXT
);
"""

TACTIC_FIELDS = [
    "source", "url", "title", "author", "fm_version", "patch", "ip_formation",
    "oop_formation", "mentality", "club", "league", "club_level", "played",
    "wins", "draws", "losses", "gf", "ga", "tests", "notes", "published",
]


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    p = Path(path) if path else DB_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(p)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def upsert_tactic(conn: sqlite3.Connection, rec: dict) -> None:
    data = {f: rec.get(f) for f in TACTIC_FIELDS}
    if not data["url"] or not data["title"] or not data["source"]:
        raise ValueError("source, url ve title zorunludur")
    ts = now()
    cols = ", ".join(TACTIC_FIELDS + ["first_seen", "updated"])
    marks = ", ".join("?" for _ in range(len(TACTIC_FIELDS) + 2))
    updates = ", ".join(f"{f}=excluded.{f}" for f in TACTIC_FIELDS if f != "url") + ", updated=excluded.updated"
    conn.execute(
        f"INSERT INTO tactics ({cols}) VALUES ({marks}) ON CONFLICT(url) DO UPDATE SET {updates}",
        [data[f] for f in TACTIC_FIELDS] + [ts, ts],
    )
    conn.commit()


def add_my_test(conn: sqlite3.Connection, rec: dict) -> int:
    cur = conn.execute(
        "INSERT INTO my_tests (tactic_name, ip_formation, oop_formation, club, league, theme, patch, "
        "played, wins, draws, losses, gf, ga, notes, created) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            rec["tactic_name"], rec.get("ip_formation"), rec.get("oop_formation"), rec.get("club"),
            rec.get("league"), rec.get("theme"), rec.get("patch"), rec["played"], rec["wins"],
            rec["draws"], rec["losses"], rec.get("gf"), rec.get("ga"), rec.get("notes"), now(),
        ),
    )
    conn.commit()
    return int(cur.lastrowid)
