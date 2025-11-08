import hashlib
import os
from dataclasses import dataclass
from typing import Optional


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def key_hash(*parts: str) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(p.encode("utf-8"))
        h.update(b"|")
    return h.hexdigest()


@dataclass
class CacheEntry:
    key_hash: str
    image_path: str
    model_name: str
    prompt: str


def cache_path(base: str, key: str) -> str:
    return os.path.join(base, f"{key}.jpg")

