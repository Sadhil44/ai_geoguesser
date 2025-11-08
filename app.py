import streamlit as st
import random
import math
from geopy.distance import geodesic
import folium
from streamlit_folium import st_folium
from openai import OpenAI
import os
from PIL import Image
import requests
from io import BytesIO
import json

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Page configuration
st.set_page_config(
    page_title="AI GeoGuesser - NOVA Hackathon",
    page_icon="🌍",
    layout="wide"
)

# Custom CSS for better UI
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
    .distance-display {
        font-size: 1.5rem;
        text-align: center;
        padding: 0.5rem;
        margin: 0.5rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1E88E5;
        color: white;
        font-size: 1.2rem;
        padding: 0.5rem;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

def get_random_location():
    """
    Generate a random location on Earth with bias toward populated areas.
    Uses a weighted random selection of regions.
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

def get_location_description(lat, lon):
    """
    Generate a description of the location based on coordinates.
    This simulates what would be visible in street view.
    """
    # Determine general region
    regions_desc = []

    # Climate zones
    if abs(lat) < 23.5:
        climate = "tropical"
    elif abs(lat) < 45:
        climate = "temperate"
    else:
        climate = "cold"

    # Hemisphere
    hemisphere = "northern" if lat > 0 else "southern"

    # Longitude-based features (very simplified)
    if -125 <= lon <= -65:
        continent_hints = "urban North American style architecture, possibly street signs in English"
    elif -10 <= lon <= 40 and 36 <= lat <= 71:
        continent_hints = "European architecture, cobblestone streets possible, varied signage"
    elif 100 <= lon <= 145 and 20 <= lat <= 45:
        continent_hints = "East Asian architecture, dense urban areas or rice fields, unique signage"
    elif -80 <= lon <= -35 and -35 <= lat <= 10:
        continent_hints = "Latin American style, Spanish or Portuguese influences"
    elif 115 <= lon <= 155 and -40 <= lat <= -10:
        continent_hints = "Australian landscape, modern infrastructure, English signage"
    else:
        continent_hints = "diverse architectural styles, varied vegetation"

    return f"{climate} region in the {hemisphere} hemisphere, {continent_hints}"

def generate_ai_panorama(lat, lon, location_desc):
    """
    Generate an AI panorama using OpenAI's DALL-E based on location description.
    """
    prompt = f"""Create a highly realistic 360-degree street view panorama photograph of a location with these characteristics: {location_desc}.

The image should look like an authentic Google Street View capture with:
- Realistic street-level perspective
- Natural lighting and weather conditions
- Local architecture and infrastructure
- Street signs, vehicles, and urban elements typical of this region
- Photorealistic quality with natural colors
- Wide-angle panoramic view
- Environmental details like trees, buildings, roads

Make it look like a genuine photograph, not an illustration."""

    try:
        with st.spinner("🎨 Generating AI panorama... This may take 30-60 seconds..."):
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1792x1024",  # Wide format for panoramic feel
                quality="hd",
                n=1,
            )

            # Updated for newer OpenAI API - use .url instead of .image_url
            image_url = response.data[0].url

            # Download the image
            img_response = requests.get(image_url)
            img = Image.open(BytesIO(img_response.content))

            return img, prompt
    except Exception as e:
        st.error(f"Error generating image: {str(e)}")
        return None, prompt

def calculate_score(actual_location, guessed_location):
    """
    Calculate score based on distance between actual and guessed location.
    Maximum 5000 points for perfect guess, decreasing with distance.
    """
    distance_km = geodesic(actual_location, guessed_location).kilometers

    # Scoring system (similar to GeoGuesser)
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
    """
    Create an interactive folium map for user to make guesses.
    """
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
    """
    Create a map showing both actual and guessed locations with a line connecting them.
    """
    # Center map between the two points
    center_lat = (actual_location[0] + guessed_location[0]) / 2
    center_lon = (actual_location[1] + guessed_location[1]) / 2

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=4
    )

    # Actual location marker (green)
    folium.Marker(
        actual_location,
        popup=f"Actual Location<br>Lat: {actual_location[0]}<br>Lon: {actual_location[1]}",
        icon=folium.Icon(color="green", icon="flag")
    ).add_to(m)

    # Guessed location marker (red)
    folium.Marker(
        guessed_location,
        popup=f"Your Guess<br>Lat: {guessed_location[0]}<br>Lon: {guessed_location[1]}",
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(m)

    # Line connecting them
    folium.PolyLine(
        [actual_location, guessed_location],
        color="blue",
        weight=3,
        opacity=0.7,
        popup=f"Distance: {distance_km} km"
    ).add_to(m)

    return m

# Initialize session state
if 'game_state' not in st.session_state:
    st.session_state.game_state = 'start'
    st.session_state.total_score = 0
    st.session_state.round_number = 0
    st.session_state.actual_location = None
    st.session_state.panorama_image = None
    st.session_state.location_desc = None
    st.session_state.prompt_used = None

# Main app header
st.markdown('<div class="main-header">🌍 AI GeoGuesser</div>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Can you guess where this AI-generated panorama is from?</p>', unsafe_allow_html=True)

# Display total score
st.markdown(f'<div class="score-display">Total Score: {st.session_state.total_score} | Round: {st.session_state.round_number}</div>', unsafe_allow_html=True)

# Game flow
if st.session_state.game_state == 'start':
    st.markdown("---")
    st.markdown("""
    ### 🎮 How to Play:
    1. Click **Start New Round** to generate an AI panorama
    2. Study the AI-generated street view carefully
    3. Click on the map where you think this location is
    4. Submit your guess to see how close you were!
    5. Earn points based on accuracy (max 5000 per round)

    ### 🎯 Scoring:
    - **< 1 km**: 5000 points (Perfect!)
    - **< 10 km**: 4900-4990 points (Excellent!)
    - **< 50 km**: 3900-4900 points (Great!)
    - **< 200 km**: 2000-4000 points (Good!)
    - **< 500 km**: 1000-3000 points (Not bad!)
    - **> 500 km**: Decreasing points

    ---
    """)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start New Round", use_container_width=True):
            st.session_state.game_state = 'generating'
            st.session_state.round_number += 1
            st.rerun()

elif st.session_state.game_state == 'generating':
    # Generate new location and panorama
    lat, lon = get_random_location()
    st.session_state.actual_location = (lat, lon)

    location_desc = get_location_description(lat, lon)
    st.session_state.location_desc = location_desc

    st.info(f"🎲 Generated random location: Hidden until you guess!")
    st.info(f"🏞️ Location characteristics: {location_desc}")

    # Generate AI panorama
    panorama, prompt = generate_ai_panorama(lat, lon, location_desc)

    if panorama:
        st.session_state.panorama_image = panorama
        st.session_state.prompt_used = prompt
        st.session_state.game_state = 'guessing'
        st.success("✅ Panorama generated! Study it carefully and make your guess.")
        st.rerun()
    else:
        st.error("Failed to generate panorama. Please try again.")
        st.session_state.game_state = 'start'
        if st.button("Try Again"):
            st.rerun()

elif st.session_state.game_state == 'guessing':
    st.markdown("---")
    st.subheader("🖼️ AI-Generated Panorama:")

    # Display the panorama
    if st.session_state.panorama_image:
        st.image(st.session_state.panorama_image, use_container_width=True, caption="AI-Generated Street View")

    st.markdown("---")
    st.subheader("📍 Make Your Guess:")
    st.markdown("Click on the map to select where you think this location is, then click the marker popup to confirm.")

    # Create interactive map for guessing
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
        1. **Click** anywhere on the map
        2. Your click will be your guess
        3. Click **Submit Guess** below
        4. See how close you were!
        """)

        if map_data and map_data.get("last_clicked"):
            clicked_lat = map_data["last_clicked"]["lat"]
            clicked_lon = map_data["last_clicked"]["lng"]

            st.success(f"📍 Selected:\nLat: {round(clicked_lat, 4)}\nLon: {round(clicked_lon, 4)}")

            if st.button("✅ Submit Guess", use_container_width=True):
                st.session_state.guessed_location = (clicked_lat, clicked_lon)
                st.session_state.game_state = 'result'
                st.rerun()
        else:
            st.info("👆 Click on the map to make your guess!")

elif st.session_state.game_state == 'result':
    # Calculate score
    score, distance = calculate_score(
        st.session_state.actual_location,
        st.session_state.guessed_location
    )
    st.session_state.total_score += score

    st.markdown("---")
    st.subheader("🎊 Round Results!")

    # Display results
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Round Score", f"{score:,} pts")
    with col2:
        st.metric("Distance", f"{distance:,} km")
    with col3:
        st.metric("Total Score", f"{st.session_state.total_score:,} pts")

    # Performance message
    if distance < 1:
        st.balloons()
        st.success("🎯 INCREDIBLE! You're a geography master!")
    elif distance < 10:
        st.success("🌟 EXCELLENT! Amazing guess!")
    elif distance < 50:
        st.success("👏 GREAT JOB! Very close!")
    elif distance < 200:
        st.info("👍 GOOD GUESS! Not too far off!")
    elif distance < 500:
        st.info("🤔 Not bad! Keep practicing!")
    else:
        st.warning("😅 Better luck next time!")

    # Show the panorama again for reference
    st.markdown("---")
    st.subheader("🖼️ The AI Panorama:")
    if st.session_state.panorama_image:
        st.image(st.session_state.panorama_image, use_container_width=True)

    # Show map with both locations
    st.markdown("---")
    st.subheader("🗺️ Actual Location vs Your Guess:")
    result_map = create_result_map(
        st.session_state.actual_location,
        st.session_state.guessed_location,
        distance
    )
    st_folium(result_map, width=900, height=500)

    # Display actual location details
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"""
        **🎯 Actual Location:**
        - Latitude: {st.session_state.actual_location[0]}
        - Longitude: {st.session_state.actual_location[1]}
        - Description: {st.session_state.location_desc}
        """)
    with col2:
        st.info(f"""
        **📍 Your Guess:**
        - Latitude: {st.session_state.guessed_location[0]}
        - Longitude: {st.session_state.guessed_location[1]}
        - Distance Off: {distance} km
        - Score: {score} points
        """)

    # Show prompt used (optional debug info)
    with st.expander("🤖 AI Prompt Used (For Debugging)"):
        st.code(st.session_state.prompt_used)

    # Next round button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎮 Play Next Round", use_container_width=True):
            st.session_state.game_state = 'generating'
            st.session_state.round_number += 1
            st.rerun()

        if st.button("🏁 End Game", use_container_width=True):
            st.balloons()
            st.success(f"🎊 Final Score: {st.session_state.total_score:,} points in {st.session_state.round_number} rounds!")
            st.info(f"Average: {st.session_state.total_score // max(1, st.session_state.round_number):,} points per round")

            # Reset game
            if st.button("🔄 Start New Game"):
                st.session_state.game_state = 'start'
                st.session_state.total_score = 0
                st.session_state.round_number = 0
                st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🎓 Built for NOVA Hackathon | 🤖 Powered by OpenAI DALL-E 3 | 🗺️ Interactive Maps by Folium</p>
    <p>An AI twist on GeoGuesser - Test your geography skills with AI-generated panoramas!</p>
</div>
""", unsafe_allow_html=True)
