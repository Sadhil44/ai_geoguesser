from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterable, Tuple

DB_PATH = os.getenv("DB_FILE", "./nova.db")


SCHEMA = """
CREATE TABLE IF NOT EXISTS games (
  id TEXT PRIMARY KEY,
  started_at TIMESTAMP,
  completed_at TIMESTAMP,
  difficulty TEXT,
  score_total INT DEFAULT 0
);

CREATE TABLE IF NOT EXISTS rounds (
  id TEXT PRIMARY KEY,
  game_id TEXT REFERENCES games(id),
  true_lat DOUBLE PRECISION,
  true_lng DOUBLE PRECISION,
  region_bin TEXT,
  biome_bin TEXT,
  road_class TEXT,
  prompt TEXT,
  image_path TEXT,
  seed TEXT,
  projection TEXT DEFAULT 'equirectangular',
  qualityTag TEXT,
  seamScore REAL,
  ocrScore REAL,
  nsfwScore REAL,
  created_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS guesses (
  id TEXT PRIMARY KEY,
  round_id TEXT REFERENCES rounds(id),
  guess_lat DOUBLE PRECISION,
  guess_lng DOUBLE PRECISION,
  distance_km DOUBLE PRECISION,
  points INT,
  created_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS leaderboard (
  id TEXT PRIMARY KEY,
  alias TEXT,
  score_total INT,
  created_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cache (
  key_hash TEXT PRIMARY KEY,
  prompt TEXT,
  model_name TEXT,
  image_path TEXT,
  created_at TIMESTAMP
);
"""


def init_db() -> None:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.executescript(SCHEMA)


@contextmanager
def get_db():
    con = sqlite3.connect(DB_PATH)
    try:
        yield con
    finally:
        con.close()


def execute(query: str, params: Tuple[Any, ...] = ()) -> None:
    with get_db() as con:
        con.execute(query, params)
        con.commit()


def fetchone(query: str, params: Tuple[Any, ...] = ()) -> Tuple:
    with get_db() as con:
        cur = con.execute(query, params)
        return cur.fetchone()


def fetchall(query: str, params: Tuple[Any, ...] = ()) -> Iterable[Tuple]:
    with get_db() as con:
        cur = con.execute(query, params)
        return cur.fetchall()

