from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class FairnessResult:
    quality_tag: str
    difficulty: str
    hints: Dict[str, str]


def apply_fairness_tags(quality_tag: str, region_bin: str) -> FairnessResult:
    # Very light heuristic for MVP
    difficulty = {"na": "normal", "eu": "normal"}.get(region_bin, "normal")
    hints = {"signage": "blurred", "cue_density": "moderate"}
    return FairnessResult(quality_tag=quality_tag, difficulty=difficulty, hints=hints)

