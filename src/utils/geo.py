import math
import random
from typing import Tuple


R_EARTH_KM = 6371.0


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    d = 2 * R_EARTH_KM * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return d


def random_location_bias() -> Tuple[float, float, str]:
    """
    Heuristic land-biased sampler using rough continent boxes.
    Returns (lat, lng, region_bin).
    """
    regions = [
        ("na", 7, 49, -130, -60),   # North America
        ("sa", -55, 10, -80, -35),  # South America
        ("eu", 36, 70, -10, 40),    # Europe
        ("af", -35, 35, -20, 50),   # Africa
        ("as", 5, 55, 60, 150),     # Asia
        ("au", -45, -10, 112, 155), # Australia
    ]
    region = random.choices(
        regions,
        weights=[22, 12, 18, 18, 26, 4],
        k=1,
    )[0]
    name, lat_min, lat_max, lng_min, lng_max = region
    lat = random.uniform(lat_min, lat_max)
    lng = random.uniform(lng_min, lng_max)
    return lat, lng, name


def region_bin(lat: float, lng: float) -> str:
    if -130 <= lng <= -60 and 7 <= lat <= 49:
        return "na"
    if -80 <= lng <= -35 and -55 <= lat <= 10:
        return "sa"
    if -10 <= lng <= 40 and 36 <= lat <= 70:
        return "eu"
    if -20 <= lng <= 50 and -35 <= lat <= 35:
        return "af"
    if 60 <= lng <= 150 and 5 <= lat <= 55:
        return "as"
    if 112 <= lng <= 155 and -45 <= lat <= -10:
        return "au"
    return "other"

