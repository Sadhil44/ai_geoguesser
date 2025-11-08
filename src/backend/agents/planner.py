from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict


@dataclass
class PromptSpec:
    biome: str
    road_class: str
    settlement: str
    sky: str
    negatives: str


def osm_lookup_stub(lat: float, lng: float) -> Dict[str, str]:
    # Heuristic stub. Replace with MCP-OSM tool
    road = random.choice(["residential", "secondary", "tertiary", "primary"])  # bias to road
    lanes = random.choice([1, 2])
    side = random.choice(["right", "left"])  # driving side
    return {"road_class": road, "lanes": str(lanes), "side": side}


def elevation_biome_stub(lat: float, lng: float) -> str:
    return random.choice(["temperate", "arid", "tropical", "boreal", "mediterranean"])  # biome


def signage_style_heuristic(region_bin: str) -> str:
    # Generic signage style without readable text
    return "generic signage, no readable text, neutral colors"


def build_prompt_spec(lat: float, lng: float, region_bin: str) -> PromptSpec:
    osm = osm_lookup_stub(lat, lng)
    biome = elevation_biome_stub(lat, lng)
    road = osm["road_class"]
    settlement = random.choice(["rural", "suburban", "urban-low"])
    sky = random.choice(["clear sky", "scattered clouds", "overcast"])
    negatives = "no readable text, no logos, no faces, no flags, no license plates"
    return PromptSpec(biome=biome, road_class=road, settlement=settlement, sky=sky, negatives=negatives)


def compose_prompt(spec: PromptSpec, w: int, h: int) -> str:
    base = (
        f"Equirectangular 360° street-level panorama in a {spec.biome} biome, "
        f"on a {spec.road_class} road in a {spec.settlement} area; {spec.sky}; "
        "latitude-longitude projection, seamless edges, horizon centered; photorealistic lighting; "
        f"{w}x{h}; equirectangular; 2:1 panoramic."
    )
    neg = f" Negative: {spec.negatives}."
    return base + neg

