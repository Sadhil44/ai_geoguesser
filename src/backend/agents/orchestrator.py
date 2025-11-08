from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Optional, Tuple

from PIL import Image, ImageDraw

from src.backend.agents.planner import PromptSpec
from src.backend.image_gen.openrouter import generate_equirectangular
from src.utils.qa import run_image_qa, QAScores


@dataclass
class OrchestratorResult:
    image: Image.Image
    quality_tag: str
    qa: QAScores


def synthesize_panorama(prompt: str, seed: str, w: int, h: int, cache_path: Optional[str]) -> OrchestratorResult:
    start = time.time()
    img = generate_equirectangular(prompt=prompt, seed=seed, w=w, h=h, cache_path=cache_path)
    img2, scores = run_image_qa(img)
    return OrchestratorResult(image=img2, quality_tag="direct", qa=scores)

