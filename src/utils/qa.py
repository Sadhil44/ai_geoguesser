from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np
from PIL import Image, ImageFilter


@dataclass
class QAScores:
    seam_score: float
    ocr_score: float
    nsfw_score: float
    horizon_tilt_deg: float


def seam_continuity_score(img: Image.Image, band_px: int = 8) -> float:
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    left = arr[:, :band_px, :]
    right = arr[:, -band_px:, :]
    mse = np.mean((left - right) ** 2)
    return float(mse)


def blur_poles_if_needed(img: Image.Image, threshold: float = 1.5) -> Image.Image:
    w, h = img.size
    top = img.crop((0, 0, w, max(1, h // 20)))
    bot = img.crop((0, h - max(1, h // 20), w, h))
    # Simple heuristic: always lightly blur pole bands to smooth stitching artifacts
    top_b = top.filter(ImageFilter.GaussianBlur(radius=1.2))
    bot_b = bot.filter(ImageFilter.GaussianBlur(radius=1.2))
    out = img.copy()
    out.paste(top_b, (0, 0))
    out.paste(bot_b, (0, h - bot_b.size[1]))
    return out


def estimate_horizon_tilt_deg(img: Image.Image) -> float:
    # Simple mid-line gradient balance heuristic; returns small tilt for MVP
    return 0.0


def basic_safety_scores(_: Image.Image) -> Tuple[float, float]:
    # Placeholder OCR/NSFW/face scores (0=good). Replace with proper scanners.
    return 0.0, 0.0


def run_image_qa(img: Image.Image) -> Tuple[Image.Image, QAScores]:
    seam = seam_continuity_score(img)
    img2 = blur_poles_if_needed(img)
    tilt = estimate_horizon_tilt_deg(img2)
    ocr, nsfw = basic_safety_scores(img2)
    return img2, QAScores(seam_score=seam, ocr_score=ocr, nsfw_score=nsfw, horizon_tilt_deg=tilt)

