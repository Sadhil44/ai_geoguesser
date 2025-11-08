"""
Demo Mode for AI GeoGuesser
Use this for testing/demo without using OpenAI API credits
Uses pre-defined test images or placeholder images
"""

import streamlit as st
import random
from geopy.distance import geodesic
import folium
from streamlit_folium import st_folium
from PIL import Image, ImageDraw, ImageFont
import io

# Demo locations with descriptions
DEMO_LOCATIONS = [
    {
        "lat": 48.8566, "lon": 2.3522,
        "name": "Paris, France",
        "description": "temperate region in the northern hemisphere, European architecture, cobblestone streets possible, varied signage",
        "image_desc": "Parisian street with Haussmann architecture, cafes, and cobblestone streets"
    },
    {
        "lat": 35.6762, "lon": 139.6503,
        "name": "Tokyo, Japan",
        "description": "temperate region in the northern hemisphere, East Asian architecture, dense urban areas, unique signage",
        "image_desc": "Tokyo street with neon signs, vending machines, and modern buildings"
    },
    {
        "lat": 40.7128, "lon": -74.0060,
        "name": "New York City, USA",
        "description": "temperate region in the northern hemisphere, urban North American style architecture, street signs in English",
        "image_desc": "NYC street with skyscrapers, yellow cabs, and busy sidewalks"
    },
    {
        "lat": -33.8688, "lon": 151.2093,
        "name": "Sydney, Australia",
        "description": "temperate region in the southern hemisphere, Australian landscape, modern infrastructure, English signage",
        "image_desc": "Sydney street with modern buildings, palm trees, and harbor views"
    },
    {
        "lat": -23.5505, "lon": -46.6333,
        "name": "São Paulo, Brazil",
        "description": "tropical region in the southern hemisphere, Latin American style, Portuguese influences",
        "image_desc": "São Paulo street with colorful buildings, Portuguese signs, and tropical vegetation"
    },
    {
        "lat": 51.5074, "lon": -0.1278,
        "name": "London, UK",
        "description": "temperate region in the northern hemisphere, European architecture, English signage, possibly rainy",
        "image_desc": "London street with red buses, Victorian architecture, and overcast skies"
    },
    {
        "lat": 25.2048, "lon": 55.2708,
        "name": "Dubai, UAE",
        "description": "tropical region in the northern hemisphere, Middle Eastern modern architecture, desert landscape",
        "image_desc": "Dubai street with modern skyscrapers, palm trees, and luxury vehicles"
    },
    {
        "lat": 1.3521, "lon": 103.8198,
        "name": "Singapore",
        "description": "tropical region in the northern hemisphere, Southeast Asian architecture, extremely modern infrastructure",
        "image_desc": "Singapore street with modern buildings, tropical plants, and clean infrastructure"
    }
]

def create_placeholder_image(location_name, description):
    """
    Create a placeholder image with location info (for demo purposes)
    In a real demo, you'd use pre-generated AI images saved locally
    """
    # Create a 1792x1024 image
    img = Image.new('RGB', (1792, 1024), color=(100, 150, 200))
    draw = ImageDraw.Draw(img)

    # Try to use a font, fallback to default if not available
    try:
        title_font = ImageFont.truetype("arial.ttf", 60)
        desc_font = ImageFont.truetype("arial.ttf", 30)
    except:
        title_font = ImageFont.load_default()
        desc_font = ImageFont.load_default()

    # Draw text
    # Title
    title_text = "AI-GENERATED PANORAMA"
    title_bbox = draw.textbbox((0, 0), title_text, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((1792 - title_width) / 2, 200), title_text, fill=(255, 255, 255), font=title_font)

    # Demo notice
    demo_text = "[DEMO MODE - Using Placeholder]"
    demo_bbox = draw.textbbox((0, 0), demo_text, font=desc_font)
    demo_width = demo_bbox[2] - demo_bbox[0]
    draw.text(((1792 - demo_width) / 2, 300), demo_text, fill=(255, 200, 100), font=desc_font)

    # Description
    desc_text = f"Location: {description}"
    # Wrap text
    words = desc_text.split()
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        test_line = ' '.join(current_line)
        bbox = draw.textbbox((0, 0), test_line, font=desc_font)
        if bbox[2] - bbox[0] > 1600:
            current_line.pop()
            lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))

    y_offset = 450
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=desc_font)
        line_width = bbox[2] - bbox[0]
        draw.text(((1792 - line_width) / 2, y_offset), line, fill=(255, 255, 255), font=desc_font)
        y_offset += 50

    # Note
    note_text = "In production, this would be an AI-generated street view image"
    note_bbox = draw.textbbox((0, 0), note_text, font=desc_font)
    note_width = note_bbox[2] - note_bbox[0]
    draw.text(((1792 - note_width) / 2, 800), note_text, fill=(200, 200, 200), font=desc_font)

    return img

def calculate_score(actual_location, guessed_location):
    """Calculate score based on distance"""
    distance_km = geodesic(actual_location, guessed_location).kilometers

    if distance_km < 1:
        score = 5000
    elif distance_km < 10:
        score = 4990 - (distance_km * 10)
    elif distance_km < 50:
        score = 4900 - (distance_km * 15)
    elif distance_km < 200:
        score = 4000 - (distance_km * 10)
    elif distance_km < 500:
        score = 3000 - (distance_km * 4)
    elif distance_km < 1000:
        score = 2000 - (distance_km * 1)
    elif distance_km < 2000:
        score = 1000 - (distance_km * 0.3)
    else:
        score = max(0, 500 - (distance_km * 0.1))

    return max(0, int(score)), round(distance_km, 2)

def create_map(center_lat=20, center_lon=0, zoom=2, marker=None):
    """Create interactive map"""
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom,
        tiles="OpenStreetMap"
    )

    if marker:
        folium.Marker(
            marker,
            popup="Your Guess",
            icon=folium.Icon(color="red", icon="info-sign")
        ).add_to(m)

    return m

def create_result_map(actual_location, guessed_location, distance_km):
    """Create result map with both locations"""
    center_lat = (actual_location[0] + guessed_location[0]) / 2
    center_lon = (actual_location[1] + guessed_location[1]) / 2

    m = folium.Map(location=[center_lat, center_lon], zoom_start=4)

    folium.Marker(
        actual_location,
        popup=f"Actual Location",
        icon=folium.Icon(color="green", icon="flag")
    ).add_to(m)

    folium.Marker(
        guessed_location,
        popup=f"Your Guess",
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(m)

    folium.PolyLine(
        [actual_location, guessed_location],
        color="blue",
        weight=3,
        opacity=0.7,
        popup=f"Distance: {distance_km} km"
    ).add_to(m)

    return m

# Streamlit App
st.set_page_config(
    page_title="AI GeoGuesser - DEMO MODE",
    page_icon="🌍",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .score-display {
        font-size: 2rem;
        font-weight: bold;
        text-align: center;
        color: #43A047;
        padding: 1rem;
        background-color: #E8F5E9;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .demo-notice {
        background-color: #FFF3E0;
        border-left: 5px solid #FF9800;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'demo_game_state' not in st.session_state:
    st.session_state.demo_game_state = 'start'
    st.session_state.demo_total_score = 0
    st.session_state.demo_round_number = 0
    st.session_state.demo_actual_location = None
    st.session_state.demo_current_location = None
    st.session_state.demo_panorama_image = None

# Header
st.markdown('<div class="main-header">🌍 AI GeoGuesser - DEMO MODE</div>', unsafe_allow_html=True)

# Demo notice
st.markdown("""
<div class="demo-notice">
    <h3>⚠️ DEMO MODE</h3>
    <p>This is a demonstration version that uses placeholder images instead of generating AI images with OpenAI API.
    This allows you to test the game mechanics without incurring API costs.</p>
    <p><strong>To use the full version with AI-generated images, run <code>app.py</code> instead.</strong></p>
</div>
""", unsafe_allow_html=True)

st.markdown(f'<div class="score-display">Total Score: {st.session_state.demo_total_score} | Round: {st.session_state.demo_round_number}</div>', unsafe_allow_html=True)

# Game flow
if st.session_state.demo_game_state == 'start':
    st.markdown("---")
    st.markdown("""
    ### 🎮 How to Play (Demo Mode):
    1. Click **Start New Round** to load a demo location
    2. Study the placeholder panorama (in full version, this would be AI-generated)
    3. Click on the map where you think this location is
    4. Submit your guess to see how close you were!
    5. Earn points based on accuracy (max 5000 per round)
    """)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start Demo Round", use_container_width=True):
            st.session_state.demo_game_state = 'showing'
            st.session_state.demo_round_number += 1
            # Pick random demo location
            location = random.choice(DEMO_LOCATIONS)
            st.session_state.demo_current_location = location
            st.session_state.demo_actual_location = (location['lat'], location['lon'])
            # Create placeholder image
            img = create_placeholder_image(location['name'], location['description'])
            st.session_state.demo_panorama_image = img
            st.rerun()

elif st.session_state.demo_game_state == 'showing':
    st.markdown("---")
    st.subheader("🖼️ Panorama (Demo Placeholder):")

    if st.session_state.demo_panorama_image:
        st.image(st.session_state.demo_panorama_image, use_container_width=True)

    location_info = st.session_state.demo_current_location
    st.info(f"📍 Location characteristics: {location_info['description']}")

    st.markdown("---")
    st.subheader("📍 Make Your Guess:")

    col1, col2 = st.columns([3, 1])

    with col1:
        guess_map = create_map()
        map_data = st_folium(
            guess_map,
            width=700,
            height=500,
            returned_objects=["last_clicked"]
        )

    with col2:
        st.markdown("### 🎯 Instructions:")
        st.markdown("""
        1. **Click** on the map
        2. **Submit** your guess
        3. **See** results!
        """)

        if map_data and map_data.get("last_clicked"):
            clicked_lat = map_data["last_clicked"]["lat"]
            clicked_lon = map_data["last_clicked"]["lng"]

            st.success(f"📍 Selected:\nLat: {round(clicked_lat, 4)}\nLon: {round(clicked_lon, 4)}")

            if st.button("✅ Submit Guess", use_container_width=True):
                st.session_state.demo_guessed_location = (clicked_lat, clicked_lon)
                st.session_state.demo_game_state = 'result'
                st.rerun()
        else:
            st.info("👆 Click on the map!")

elif st.session_state.demo_game_state == 'result':
    score, distance = calculate_score(
        st.session_state.demo_actual_location,
        st.session_state.demo_guessed_location
    )
    st.session_state.demo_total_score += score

    st.markdown("---")
    st.subheader("🎊 Round Results!")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Round Score", f"{score:,} pts")
    with col2:
        st.metric("Distance", f"{distance:,} km")
    with col3:
        st.metric("Total Score", f"{st.session_state.demo_total_score:,} pts")

    if distance < 1:
        st.balloons()
        st.success("🎯 INCREDIBLE! Perfect guess!")
    elif distance < 50:
        st.success("🌟 EXCELLENT! Very close!")
    elif distance < 200:
        st.success("👏 GREAT! Nice work!")
    elif distance < 500:
        st.info("👍 GOOD! Not bad!")
    else:
        st.info("🤔 Keep practicing!")

    st.markdown("---")
    location_info = st.session_state.demo_current_location
    st.info(f"**Actual Location:** {location_info['name']}")

    # Show result map
    result_map = create_result_map(
        st.session_state.demo_actual_location,
        st.session_state.demo_guessed_location,
        distance
    )
    st_folium(result_map, width=900, height=500)

    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎮 Next Demo Round", use_container_width=True):
            st.session_state.demo_game_state = 'showing'
            st.session_state.demo_round_number += 1
            location = random.choice(DEMO_LOCATIONS)
            st.session_state.demo_current_location = location
            st.session_state.demo_actual_location = (location['lat'], location['lon'])
            img = create_placeholder_image(location['name'], location['description'])
            st.session_state.demo_panorama_image = img
            st.rerun()

        if st.button("🏁 End Demo", use_container_width=True):
            st.balloons()
            st.success(f"🎊 Final Score: {st.session_state.demo_total_score:,} points!")

            if st.button("🔄 Restart Demo"):
                st.session_state.demo_game_state = 'start'
                st.session_state.demo_total_score = 0
                st.session_state.demo_round_number = 0
                st.rerun()

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🎓 DEMO MODE - No API costs | For full experience with AI-generated images, use app.py</p>
</div>
""", unsafe_allow_html=True)
