from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

from src.utils.geo import haversine_km


@dataclass
class ScoreResult:
    distance_km: float
    points: int
    streak_mult_applied: float


def score_guess(true_lat: float, true_lng: float, guess_lat: float, guess_lng: float,
                pmax: int = 5000, d_const: float = 700.0, streak_bonus: float = 0.1, streak_cap: float = 0.5,
                under_km: float = 200.0, streak_count: int = 0) -> ScoreResult:
    d = haversine_km(true_lat, true_lng, guess_lat, guess_lng)
    base = max(0.0, pmax * math.exp(-d / d_const))
    streak_mult = min(streak_cap, streak_bonus * streak_count) if d <= under_km else 0.0
    total = int(math.ceil(base * (1.0 + streak_mult)))
    return ScoreResult(distance_km=d, points=total, streak_mult_applied=streak_mult)

