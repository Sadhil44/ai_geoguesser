"""
Configuration file for AI GeoGuesser
Modify these settings to customize the game
"""

# ========================================
# API CONFIGURATION
# ========================================

# OpenAI Settings
OPENAI_MODEL = "dall-e-3"  # or "dall-e-2" for cheaper/faster generation
IMAGE_SIZE = "1792x1024"   # Wide format: "1792x1024", "1024x1792", Square: "1024x1024"
IMAGE_QUALITY = "hd"       # "hd" or "standard"

# Alternative: OpenRouter (uncomment to use)
# USE_OPENROUTER = False
# OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
# OPENROUTER_MODEL = "openai/dall-e-3"

# ========================================
# GAME SETTINGS
# ========================================

# Scoring Configuration
MAX_SCORE = 5000
SCORING_TIERS = {
    # Format: (max_distance_km, score_calculation)
    1: lambda d: 5000,
    10: lambda d: 4990 - (d * 10),
    50: lambda d: 4900 - (d * 15),
    200: lambda d: 4000 - (d * 10),
    500: lambda d: 3000 - (d * 4),
    1000: lambda d: 2000 - (d * 1),
    2000: lambda d: 1000 - (d * 0.3),
    float('inf'): lambda d: max(0, 500 - (d * 0.1))
}

# Difficulty Settings
DIFFICULTY_MODE = "medium"  # "easy", "medium", "hard", "extreme"

# Round Settings
ENABLE_ROUND_LIMIT = False  # Set to True to limit rounds
MAX_ROUNDS = 5             # Number of rounds if limited

# ========================================
# LOCATION SELECTION
# ========================================

# Region definitions with weights
# Higher weight = more likely to be selected
REGIONS = {
    "medium": [  # Default balanced mode
        {"name": "North America", "lat_range": (25, 50), "lon_range": (-125, -65), "weight": 15},
        {"name": "Europe", "lat_range": (36, 71), "lon_range": (-10, 40), "weight": 20},
        {"name": "East Asia", "lat_range": (20, 45), "lon_range": (100, 145), "weight": 15},
        {"name": "South America", "lat_range": (-35, 10), "lon_range": (-80, -35), "weight": 10},
        {"name": "Australia", "lat_range": (-40, -10), "lon_range": (115, 155), "weight": 8},
        {"name": "Africa", "lat_range": (-35, 35), "lon_range": (-20, 50), "weight": 7},
        {"name": "Southeast Asia", "lat_range": (-10, 25), "lon_range": (95, 125), "weight": 12},
        {"name": "Middle East", "lat_range": (15, 40), "lon_range": (35, 60), "weight": 8},
        {"name": "Global Random", "lat_range": (-60, 75), "lon_range": (-180, 180), "weight": 5},
    ],
    "easy": [  # Famous cities and landmarks
        {"name": "New York", "lat_range": (40, 41), "lon_range": (-74, -73), "weight": 15},
        {"name": "London", "lat_range": (51, 52), "lon_range": (-1, 1), "weight": 15},
        {"name": "Paris", "lat_range": (48, 49), "lon_range": (2, 3), "weight": 15},
        {"name": "Tokyo", "lat_range": (35, 36), "lon_range": (139, 140), "weight": 15},
        {"name": "Sydney", "lat_range": (-34, -33), "lon_range": (151, 152), "weight": 15},
        {"name": "Los Angeles", "lat_range": (33, 34), "lon_range": (-119, -118), "weight": 10},
        {"name": "Barcelona", "lat_range": (41, 42), "lon_range": (2, 3), "weight": 10},
        {"name": "Singapore", "lat_range": (1, 2), "lon_range": (103, 104), "weight": 5},
    ],
    "hard": [  # Less familiar regions
        {"name": "Scandinavia", "lat_range": (55, 70), "lon_range": (5, 30), "weight": 15},
        {"name": "Central Asia", "lat_range": (40, 50), "lon_range": (60, 90), "weight": 15},
        {"name": "Eastern Europe", "lat_range": (45, 55), "lon_range": (20, 40), "weight": 15},
        {"name": "Southern Africa", "lat_range": (-35, -15), "lon_range": (15, 35), "weight": 15},
        {"name": "Southeast Asia Interior", "lat_range": (10, 25), "lon_range": (95, 110), "weight": 15},
        {"name": "Andes Region", "lat_range": (-20, 0), "lon_range": (-80, -65), "weight": 10},
        {"name": "Arabian Peninsula", "lat_range": (15, 30), "lon_range": (35, 55), "weight": 10},
        {"name": "Central America", "lat_range": (10, 20), "lon_range": (-95, -80), "weight": 5},
    ],
    "extreme": [  # Very challenging
        {"name": "Arctic Circle", "lat_range": (65, 75), "lon_range": (-180, 180), "weight": 10},
        {"name": "Siberia", "lat_range": (50, 70), "lon_range": (60, 150), "weight": 15},
        {"name": "Sahara Region", "lat_range": (15, 30), "lon_range": (-10, 30), "weight": 15},
        {"name": "Amazon Basin", "lat_range": (-10, 5), "lon_range": (-75, -50), "weight": 15},
        {"name": "Australian Outback", "lat_range": (-30, -15), "lon_range": (120, 145), "weight": 15},
        {"name": "Pacific Islands", "lat_range": (-20, 20), "lon_range": (150, -120), "weight": 10},
        {"name": "Completely Random", "lat_range": (-60, 75), "lon_range": (-180, 180), "weight": 20},
    ]
}

# ========================================
# IMAGE GENERATION
# ========================================

# Prompt templates for different styles
PROMPT_STYLES = {
    "realistic": """Create a highly realistic 360-degree street view panorama photograph of a location with these characteristics: {location_desc}.

The image should look like an authentic Google Street View capture with:
- Realistic street-level perspective
- Natural lighting and weather conditions
- Local architecture and infrastructure
- Street signs, vehicles, and urban elements typical of this region
- Photorealistic quality with natural colors
- Wide-angle panoramic view
- Environmental details like trees, buildings, roads

Make it look like a genuine photograph, not an illustration.""",

    "vintage": """Create a vintage 1970s-style photograph of a street view with these characteristics: {location_desc}.

The image should look like an old photograph with:
- Faded colors and slight grain
- Vintage vehicles and fashion from the 1970s
- Period-appropriate architecture and signage
- Nostalgic, retro atmosphere
- Wide-angle street-level perspective""",

    "artistic": """Create an artistic, stylized street view photograph with these characteristics: {location_desc}.

The image should have:
- Enhanced colors and dramatic lighting
- Artistic composition
- Beautiful weather and golden hour lighting
- Street-level perspective
- Captures the essence and beauty of the location"""
}

# Default prompt style
DEFAULT_PROMPT_STYLE = "realistic"

# ========================================
# UI CUSTOMIZATION
# ========================================

# App title and branding
APP_TITLE = "AI GeoGuesser"
APP_SUBTITLE = "Can you guess where this AI-generated panorama is from?"
APP_ICON = "🌍"

# Color scheme (CSS colors)
COLORS = {
    "primary": "#1E88E5",
    "success": "#43A047",
    "warning": "#FB8C00",
    "error": "#E53935",
    "background": "#FFFFFF",
    "text": "#212121"
}

# Score display messages
SCORE_MESSAGES = {
    1: ("🎯 INCREDIBLE!", "You're a geography master!", True),      # distance < 1km, show balloons
    10: ("🌟 EXCELLENT!", "Amazing guess!", False),
    50: ("👏 GREAT JOB!", "Very close!", False),
    200: ("👍 GOOD GUESS!", "Not too far off!", False),
    500: ("🤔 Not bad!", "Keep practicing!", False),
    float('inf'): ("😅 Better luck next time!", "Study the clues more carefully!", False)
}

# ========================================
# FEATURE FLAGS
# ========================================

# Enable/disable features
ENABLE_HINTS = False           # Allow players to request hints for penalty
ENABLE_TIME_LIMIT = False      # Add countdown timer
ENABLE_STATISTICS = False      # Track and display player statistics
ENABLE_LEADERBOARD = False     # Save scores to leaderboard
ENABLE_MULTIPLAYER = False     # Support multiple players
ENABLE_IMAGE_CACHING = False   # Cache generated images to save API costs

# Hint settings (if ENABLE_HINTS is True)
HINT_PENALTY = 500             # Points deducted for using a hint
MAX_HINTS_PER_ROUND = 2        # Maximum hints allowed per round

# Time limit settings (if ENABLE_TIME_LIMIT is True)
TIME_LIMIT_SECONDS = 120       # Time limit per round in seconds
TIME_BONUS_MULTIPLIER = 1.1    # Bonus multiplier for fast guesses

# ========================================
# ADVANCED SETTINGS
# ========================================

# Cache settings
CACHE_DIRECTORY = "cached_images"
MAX_CACHE_SIZE_MB = 500

# Statistics file
STATS_FILE = "game_statistics.json"

# Leaderboard settings
LEADERBOARD_FILE = "leaderboard.json"
LEADERBOARD_MAX_ENTRIES = 100

# Debug mode
DEBUG_MODE = False             # Show additional debug information
SHOW_ACTUAL_LOCATION = False   # Show actual location during guessing (for testing)
SHOW_PROMPT = True            # Show the AI prompt used in results

# ========================================
# EXPORT CONFIGURATION
# ========================================

def get_active_regions():
    """Get the region configuration based on difficulty mode"""
    return REGIONS.get(DIFFICULTY_MODE, REGIONS["medium"])

def get_prompt_template(style=None):
    """Get the prompt template for the specified style"""
    style = style or DEFAULT_PROMPT_STYLE
    return PROMPT_STYLES.get(style, PROMPT_STYLES["realistic"])

# ========================================
# VALIDATION
# ========================================

def validate_config():
    """Validate configuration settings"""
    errors = []

    if IMAGE_SIZE not in ["1024x1024", "1792x1024", "1024x1792"]:
        errors.append(f"Invalid IMAGE_SIZE: {IMAGE_SIZE}")

    if IMAGE_QUALITY not in ["standard", "hd"]:
        errors.append(f"Invalid IMAGE_QUALITY: {IMAGE_QUALITY}")

    if DIFFICULTY_MODE not in REGIONS:
        errors.append(f"Invalid DIFFICULTY_MODE: {DIFFICULTY_MODE}")

    if DEFAULT_PROMPT_STYLE not in PROMPT_STYLES:
        errors.append(f"Invalid DEFAULT_PROMPT_STYLE: {DEFAULT_PROMPT_STYLE}")

    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")

    return True

# Validate on import
if __name__ != "__main__":
    validate_config()
