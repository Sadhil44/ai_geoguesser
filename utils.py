"""
Utility functions for AI GeoGuesser
These can be used to extend the main application
"""

import json
import os
import random
from datetime import datetime

def save_game_results(round_number, actual_location, guessed_location, score, distance):
    """
    Save game results to a JSON file for later analysis/leaderboard
    """
    results_file = "game_results.json"

    result = {
        "timestamp": datetime.now().isoformat(),
        "round": round_number,
        "actual_location": {
            "lat": actual_location[0],
            "lon": actual_location[1]
        },
        "guessed_location": {
            "lat": guessed_location[0],
            "lon": guessed_location[1]
        },
        "score": score,
        "distance_km": distance
    }

    # Load existing results
    if os.path.exists(results_file):
        with open(results_file, 'r') as f:
            results = json.load(f)
    else:
        results = []

    results.append(result)

    # Save updated results
    with open(results_file, 'w') as f:
        json.dump(results, indent=2, fp=f)

    return result

def load_game_statistics():
    """
    Load and analyze game statistics
    """
    results_file = "game_results.json"

    if not os.path.exists(results_file):
        return None

    with open(results_file, 'r') as f:
        results = json.load(f)

    if not results:
        return None

    total_games = len(results)
    total_score = sum(r['score'] for r in results)
    avg_score = total_score / total_games
    avg_distance = sum(r['distance_km'] for r in results) / total_games
    best_score = max(r['score'] for r in results)
    worst_score = min(r['score'] for r in results)

    return {
        "total_games": total_games,
        "total_score": total_score,
        "average_score": round(avg_score, 2),
        "average_distance": round(avg_distance, 2),
        "best_score": best_score,
        "worst_score": worst_score,
        "all_results": results
    }

def get_difficulty_regions(difficulty='medium'):
    """
    Return region configurations for different difficulty levels

    Args:
        difficulty: 'easy', 'medium', 'hard', or 'extreme'

    Returns:
        List of region dictionaries
    """

    if difficulty == 'easy':
        # Familiar, well-known regions
        return [
            {"lat_range": (40, 45), "lon_range": (-75, -70), "weight": 20},  # Northeast US
            {"lat_range": (51, 52), "lon_range": (-1, 1), "weight": 20},     # London
            {"lat_range": (48, 49), "lon_range": (2, 3), "weight": 20},      # Paris
            {"lat_range": (35, 36), "lon_range": (139, 140), "weight": 20},  # Tokyo
            {"lat_range": (-33, -34), "lon_range": (151, 152), "weight": 20} # Sydney
        ]

    elif difficulty == 'hard':
        # Less familiar regions
        return [
            {"lat_range": (55, 70), "lon_range": (20, 40), "weight": 15},    # Scandinavia
            {"lat_range": (-40, -10), "lon_range": (20, 40), "weight": 15},  # Southern Africa
            {"lat_range": (40, 50), "lon_range": (80, 120), "weight": 15},   # Central Asia
            {"lat_range": (-20, 10), "lon_range": (100, 125), "weight": 15}, # Indonesia
            {"lat_range": (15, 30), "lon_range": (30, 50), "weight": 15},    # Middle East
            {"lat_range": (-40, -25), "lon_range": (-60, -45), "weight": 15} # South America interior
        ]

    elif difficulty == 'extreme':
        # Very challenging, remote locations
        return [
            {"lat_range": (60, 75), "lon_range": (-180, 180), "weight": 10}, # Arctic regions
            {"lat_range": (-60, -40), "lon_range": (-180, 180), "weight": 10}, # Southern oceans
            {"lat_range": (-30, 30), "lon_range": (-180, 180), "weight": 80}  # Completely random tropical/subtropical
        ]

    else:  # medium (default)
        # Balanced mix (same as main app)
        return [
            {"lat_range": (25, 50), "lon_range": (-125, -65), "weight": 15},
            {"lat_range": (36, 71), "lon_range": (-10, 40), "weight": 20},
            {"lat_range": (20, 45), "lon_range": (100, 145), "weight": 15},
            {"lat_range": (-35, 10), "lon_range": (-80, -35), "weight": 10},
            {"lat_range": (-40, -10), "lon_range": (115, 155), "weight": 8},
            {"lat_range": (-35, 35), "lon_range": (-20, 50), "weight": 7},
            {"lat_range": (-10, 25), "lon_range": (95, 125), "weight": 12},
            {"lat_range": (15, 40), "lon_range": (35, 60), "weight": 8},
            {"lat_range": (-60, 75), "lon_range": (-180, 180), "weight": 5}
        ]

def generate_enhanced_prompt(lat, lon, location_desc, style='realistic'):
    """
    Generate enhanced prompts for different image styles

    Args:
        lat: Latitude
        lon: Longitude
        location_desc: Location description string
        style: 'realistic', 'vintage', 'futuristic', 'artistic'

    Returns:
        Prompt string for DALL-E
    """

    base_context = f"Location characteristics: {location_desc}"

    if style == 'vintage':
        return f"""Create a vintage 1970s-style photograph of a street view with these characteristics: {location_desc}.

The image should look like an old photograph with:
- Faded colors and slight grain
- Vintage vehicles and fashion from the 1970s
- Period-appropriate architecture and signage
- Nostalgic, retro atmosphere
- Wide-angle street-level perspective
- Natural lighting typical of old film photography
"""

    elif style == 'futuristic':
        return f"""Create a futuristic street view photograph set in 2050 with these geographical characteristics: {location_desc}.

The image should show:
- Advanced architecture and infrastructure
- Flying vehicles or autonomous transport
- High-tech street elements and holographic displays
- Clean energy solutions visible
- Maintained geographical and cultural context
- Photorealistic quality with futuristic elements
- Street-level perspective
"""

    elif style == 'artistic':
        return f"""Create an artistic, stylized street view photograph with these characteristics: {location_desc}.

The image should have:
- Enhanced colors and dramatic lighting
- Artistic composition following rule of thirds
- Slight impressionistic quality while maintaining realism
- Beautiful weather and golden hour lighting
- Street-level perspective
- Captures the essence and beauty of the location
"""

    else:  # realistic (default)
        return f"""Create a highly realistic 360-degree street view panorama photograph of a location with these characteristics: {location_desc}.

The image should look like an authentic Google Street View capture with:
- Realistic street-level perspective
- Natural lighting and weather conditions
- Local architecture and infrastructure
- Street signs, vehicles, and urban elements typical of this region
- Photorealistic quality with natural colors
- Wide-angle panoramic view
- Environmental details like trees, buildings, roads

Make it look like a genuine photograph, not an illustration."""

def estimate_api_cost(num_images, quality='hd', size='1792x1024'):
    """
    Estimate OpenAI API costs for image generation

    Args:
        num_images: Number of images to generate
        quality: 'standard' or 'hd'
        size: Image size ('1024x1024', '1792x1024', '1024x1792')

    Returns:
        Estimated cost in USD
    """

    # DALL-E 3 pricing (as of 2024)
    pricing = {
        'standard': {
            '1024x1024': 0.04,
            '1792x1024': 0.08,
            '1024x1792': 0.08
        },
        'hd': {
            '1024x1024': 0.08,
            '1792x1024': 0.12,
            '1024x1792': 0.12
        }
    }

    cost_per_image = pricing.get(quality, pricing['hd']).get(size, 0.08)
    total_cost = num_images * cost_per_image

    return {
        'num_images': num_images,
        'cost_per_image': cost_per_image,
        'total_cost': round(total_cost, 2),
        'quality': quality,
        'size': size
    }

# Country name database for location hints (simplified)
COUNTRY_HINTS = {
    'north_america': ['United States', 'Canada', 'Mexico'],
    'south_america': ['Brazil', 'Argentina', 'Chile', 'Peru', 'Colombia'],
    'europe': ['France', 'Germany', 'UK', 'Spain', 'Italy', 'Poland', 'Netherlands'],
    'asia': ['China', 'Japan', 'South Korea', 'Thailand', 'Vietnam', 'India'],
    'oceania': ['Australia', 'New Zealand'],
    'africa': ['South Africa', 'Egypt', 'Kenya', 'Morocco', 'Nigeria'],
    'middle_east': ['UAE', 'Saudi Arabia', 'Turkey', 'Israel', 'Iran']
}

def get_region_hint(lat, lon):
    """
    Get a continent/region hint based on coordinates
    """
    if -125 <= lon <= -65 and 25 <= lat <= 50:
        return "North America"
    elif -10 <= lon <= 40 and 36 <= lat <= 71:
        return "Europe"
    elif 100 <= lon <= 145 and 20 <= lat <= 45:
        return "East Asia"
    elif -80 <= lon <= -35 and -35 <= lat <= 10:
        return "South America"
    elif 115 <= lon <= 155 and -40 <= lat <= -10:
        return "Australia/Oceania"
    elif -20 <= lon <= 50 and -35 <= lat <= 35:
        return "Africa"
    elif 35 <= lon <= 60 and 15 <= lat <= 40:
        return "Middle East"
    elif 95 <= lon <= 125 and -10 <= lat <= 25:
        return "Southeast Asia"
    else:
        return "Unknown Region"


def get_random_location():
    """
    Generate a random location on Earth with bias toward populated areas.
    Uses a weighted random selection of regions.

    Returns:
        Tuple of (latitude, longitude)
    """
    # Define interesting regions with higher population/street view coverage
    regions = [
        # North America
        {"lat_range": (25, 50), "lon_range": (-125, -65), "weight": 15},
        # Europe
        {"lat_range": (36, 71), "lon_range": (-10, 40), "weight": 20},
        # Asia (East)
        {"lat_range": (20, 45), "lon_range": (100, 145), "weight": 15},
        # South America
        {"lat_range": (-35, 10), "lon_range": (-80, -35), "weight": 10},
        # Australia
        {"lat_range": (-40, -10), "lon_range": (115, 155), "weight": 8},
        # Africa
        {"lat_range": (-35, 35), "lon_range": (-20, 50), "weight": 7},
        # Southeast Asia
        {"lat_range": (-10, 25), "lon_range": (95, 125), "weight": 12},
        # Middle East
        {"lat_range": (15, 40), "lon_range": (35, 60), "weight": 8},
        # Global random (for variety)
        {"lat_range": (-60, 75), "lon_range": (-180, 180), "weight": 5},
    ]

    # Weighted random selection
    weights = [r["weight"] for r in regions]
    selected_region = random.choices(regions, weights=weights)[0]

    lat = random.uniform(selected_region["lat_range"][0], selected_region["lat_range"][1])
    lon = random.uniform(selected_region["lon_range"][0], selected_region["lon_range"][1])

    return round(lat, 6), round(lon, 6)

if __name__ == "__main__":
    # Example usage
    print("Cost estimation for 10 rounds:")
    print(estimate_api_cost(10, 'hd', '1792x1024'))

    print("\nDifficulty regions:")
    easy_regions = get_difficulty_regions('easy')
    print(f"Easy mode has {len(easy_regions)} regions")

    print("\nRegion hint for New York (40.7, -74.0):")
    print(get_region_hint(40.7, -74.0))
