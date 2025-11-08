from __future__ import annotations

import base64
import io
import os
import time
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional, Tuple

from PIL import Image

from src.backend.db import init_db, execute, fetchone
from src.backend.agents.planner import build_prompt_spec, compose_prompt
from src.backend.agents.orchestrator import synthesize_panorama
from src.backend.agents.fairness import apply_fairness_tags
from src.backend.agents.judge import score_guess
from src.utils.cache import key_hash, cache_path, ensure_dir
from src.utils.geo import random_location_bias, region_bin


PANO_W = int(os.getenv("PANO_W", "1024"))
PANO_H = int(os.getenv("PANO_H", "512"))
CACHE_DIR = os.getenv("CACHE_DIR", "./generated")
MODEL_IMAGE = os.getenv("MODEL_IMAGE", "stability/stable-diffusion-xl")


def b64_jpeg(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def start_game(difficulty: str = "normal") -> str:
    init_db()
    gid = str(uuid.uuid4())
    execute(
        "INSERT INTO games (id, started_at, difficulty, score_total) VALUES (?,?,?,?)",
        (gid, datetime.utcnow().isoformat(), difficulty, 0),
    )
    return gid


def new_round(game_id: str, seed: Optional[str] = None) -> Dict:
    seed = seed or str(uuid.uuid4())
    lat, lng, reg = random_location_bias()
    spec = build_prompt_spec(lat, lng, reg)
    prompt = compose_prompt(spec, w=PANO_W, h=PANO_H)
    key = key_hash(reg, spec.biome, spec.road_class, spec.settlement, seed)
    img_path = cache_path(CACHE_DIR, key)
    ensure_dir(os.path.dirname(img_path))
    orch = synthesize_panorama(prompt=prompt, seed=seed, w=PANO_W, h=PANO_H, cache_path=img_path)
    fair = apply_fairness_tags(orch.quality_tag, reg)
    rid = str(uuid.uuid4())
    execute(
        "INSERT INTO rounds (id, game_id, true_lat, true_lng, region_bin, biome_bin, road_class, prompt, image_path, seed, qualityTag, seamScore, ocrScore, nsfwScore, created_at) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            rid,
            game_id,
            lat,
            lng,
            reg,
            spec.biome,
            spec.road_class,
            prompt,
            img_path,
            seed,
            fair.quality_tag,
            orch.qa.seam_score,
            orch.qa.ocr_score,
            orch.qa.nsfw_score,
            datetime.utcnow().isoformat(),
        ),
    )
    return {
        "round_id": rid,
        "pano_meta": {"w": PANO_W, "h": PANO_H},
        "pano_b64": b64_jpeg(orch.image),
        "qualityTag": fair.quality_tag,
        "expires_in": 300,
    }


def submit_guess(round_id: str, guess_lat: float, guess_lng: float, streak_count: int = 0) -> Dict:
    row = fetchone("SELECT true_lat, true_lng, game_id FROM rounds WHERE id=?", (round_id,))
    if not row:
        raise ValueError("round not found")
    true_lat, true_lng, game_id = row
    res = score_guess(true_lat, true_lng, guess_lat, guess_lng, streak_count=streak_count)
    gid = str(uuid.uuid4())
    execute(
        "INSERT INTO guesses (id, round_id, guess_lat, guess_lng, distance_km, points, created_at) VALUES (?,?,?,?,?,?,?)",
        (
            gid,
            round_id,
            guess_lat,
            guess_lng,
            res.distance_km,
            res.points,
            datetime.utcnow().isoformat(),
        ),
    )
    # update game total
    row = fetchone("SELECT COALESCE(score_total,0) FROM games WHERE id=?", (game_id,))
    total = (row[0] if row else 0) + res.points
    execute("UPDATE games SET score_total=? WHERE id=?", (total, game_id))
    return {
        "distance_km": res.distance_km,
        "points": res.points,
        "actual": {"lat": true_lat, "lng": true_lng},
        "next_ready": True,
    }


def submit_leaderboard(alias: str, game_id: str) -> None:
    row = fetchone("SELECT score_total FROM games WHERE id=?", (game_id,))
    total = row[0] if row else 0
    execute(
        "INSERT INTO leaderboard (id, alias, score_total, created_at) VALUES (?,?,?,?)",
        (str(uuid.uuid4()), alias, total, datetime.utcnow().isoformat()),
    )


def top_leaderboard(limit: int = 10) -> list[tuple[str, int]]:
    from src.backend.db import fetchall
    rows = fetchall("SELECT alias, score_total FROM leaderboard ORDER BY score_total DESC, created_at DESC LIMIT ?", (limit,))
    return [(r[0], r[1]) for r in rows]
