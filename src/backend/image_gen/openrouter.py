from __future__ import annotations

import base64
import io
import os
import random
from typing import Optional

import requests
from PIL import Image, ImageDraw

from src.utils.cache import ensure_dir


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL_IMAGE = os.getenv("MODEL_IMAGE", "stability/stable-diffusion-xl")


def _placeholder_pano(w: int, h: int, seed: str) -> Image.Image:
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h), (120, 140, 160))
    draw = ImageDraw.Draw(img)
    # Simple sky/ground gradient
    for y in range(h):
        t = y / (h - 1)
        r = int(80 + 40 * (1 - t))
        g = int(120 + 60 * (1 - t))
        b = int(180 + 50 * (1 - t))
        if t > 0.5:
            # ground
            r = int(90 * (1 - (t - 0.5) * 1.4))
            g = int(110 * (1 - (t - 0.5) * 0.8))
            b = int(90 * (1 - (t - 0.5) * 1.2))
        draw.line([(0, y), (w, y)], fill=(max(0, r), max(0, g), max(0, b)))
    # Horizon hints
    for i in range(20):
        x = rnd.randint(0, w - 1)
        color = (100 + rnd.randint(0, 100), 100 + rnd.randint(0, 100), 100 + rnd.randint(0, 100))
        draw.rectangle([x, h // 2 + rnd.randint(-5, 5), x + 2, h // 2 + rnd.randint(6, 10)], fill=color)
    return img


def generate_equirectangular(prompt: str, seed: str, w: int, h: int, cache_path: Optional[str]) -> Image.Image:
    # If no network or no key, use placeholder
    if not OPENROUTER_API_KEY:
        return _placeholder_pano(w, h, seed)

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL_IMAGE,
        "prompt": prompt,
        "size": f"{w}x{h}",
        "seed": seed,
    }
    try:
        # OpenRouter Image endpoint (OpenAI-compatible); may differ per model — adjust as needed.
        resp = requests.post("https://openrouter.ai/api/v1/images", json=payload, headers=headers, timeout=25)
        resp.raise_for_status()
        data = resp.json()
        b64 = data.get("data", [{}])[0].get("b64_json")
        if not b64:
            return _placeholder_pano(w, h, seed)
        img = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
        if cache_path:
            ensure_dir(os.path.dirname(cache_path))
            img.save(cache_path, format="JPEG", quality=90)
        return img
    except Exception:
        # Fallback
        return _placeholder_pano(w, h, seed)

