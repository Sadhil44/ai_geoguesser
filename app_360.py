import os
import time
import random
import math
from pathlib import Path
from io import BytesIO

import streamlit as st
from openai import OpenAI
from PIL import Image
import requests
from geopy.distance import geodesic
import folium
from streamlit_folium import st_folium

from panorama_viewer import display_panorama_viewer
import base64


# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# Page configuration
st.set_page_config(
    page_title="AI GeoGuesser (360°)",
    page_icon="🌍",
    layout="wide",
)


def get_random_location():
    """Generate a random location on Earth with bias toward populated areas."""
    regions = [
        {"lat_range": (25, 50), "lon_range": (-125, -65), "weight": 15},  # North America
        {"lat_range": (36, 71), "lon_range": (-10, 40), "weight": 20},   # Europe
        {"lat_range": (20, 45), "lon_range": (100, 145), "weight": 15},  # East Asia
        {"lat_range": (-35, 10), "lon_range": (-80, -35), "weight": 10}, # South America
        {"lat_range": (-40, -10), "lon_range": (115, 155), "weight": 8}, # Australia
        {"lat_range": (-35, 35), "lon_range": (-20, 50), "weight": 7},   # Africa
        {"lat_range": (-10, 25), "lon_range": (95, 125), "weight": 12},  # SE Asia
        {"lat_range": (15, 40), "lon_range": (35, 60), "weight": 8},     # Middle East
        {"lat_range": (-60, 75), "lon_range": (-180, 180), "weight": 5}, # Global variety
    ]
    weights = [r["weight"] for r in regions]
    r = random.choices(regions, weights=weights)[0]
    lat = random.uniform(*r["lat_range"]) 
    lon = random.uniform(*r["lon_range"]) 
    return round(lat, 6), round(lon, 6)


def get_location_description(lat, lon):
    """Generate a descriptive prompt from coordinates (heuristic)."""
    if abs(lat) < 23.5:
        climate = "tropical"
    elif abs(lat) < 45:
        climate = "temperate"
    else:
        climate = "cold"
    hemisphere = "northern" if lat > 0 else "southern"

    if -125 <= lon <= -65:
        continent_hints = "urban North American style architecture, English street signs"
    elif -10 <= lon <= 40 and 36 <= lat <= 71:
        continent_hints = "European architecture, cobblestone streets possible, varied signage"
    elif 100 <= lon <= 145 and 20 <= lat <= 45:
        continent_hints = "East Asian density, unique signage, modern urban areas"
    elif -80 <= lon <= -35 and -35 <= lat <= 10:
        continent_hints = "Latin American influences, Spanish/Portuguese signage"
    elif 115 <= lon <= 155 and -40 <= lat <= -10:
        continent_hints = "Australian landscape, English signage"
    else:
        continent_hints = "diverse architectural styles, mixed vegetation"

    return f"{climate} region in the {hemisphere} hemisphere, {continent_hints}"


def generate_ai_panorama(lat, lon, location_desc, style_text: str = ""):
    """
    Generate an AI equirectangular panorama using OpenAI Images API.
    Returns (saved_image_path, prompt).
    """
    style_clause = ("\n\nStyle modifiers: " + style_text.strip()) if style_text else ""
    prompt = f"""Create a highly realistic, street-level, EQUIRECTANGULAR 360-degree panorama of a location with these characteristics: {location_desc}.{style_clause}

Technical requirements:
- Equirectangular projection (latitude-longitude mapping), seamless left/right wrap
- 2:1 aspect ratio with horizon centered vertically
- Street-level perspective (camera height ~1.6m)
- Natural lighting and weather conditions
- Local architecture, signage, vehicles, vegetation typical of the region
- Photorealistic quality with natural colors

Make it look like a genuine Google Street View style photograph, not an illustration."""

    try:
        with st.spinner("Generating AI panorama… This may take up to a minute…"):
            resp = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1792x1024",  # OpenAI-supported wide size; we'll resize to 2048x1024
                quality="hd",
                n=1,
            )

            image_url = resp.data[0].url
            img_resp = requests.get(image_url, timeout=60)
            img = Image.open(BytesIO(img_resp.content)).convert("RGB")

            # Ensure 2:1
            target = (2048, 1024)
            if img.size != target:
                img = img.resize(target, Image.Resampling.LANCZOS)

            out_dir = Path("generated"); out_dir.mkdir(parents=True, exist_ok=True)
            ts = int(time.time())
            filename = f"pano_round_{st.session_state.get('round_number', 1)}_{ts}.jpg"
            out_path = out_dir / filename
            img.save(out_path, format="JPEG", quality=92, optimize=True)
            return str(out_path), prompt
    except Exception as e:
        st.error(f"Image generation failed: {e}")
        return None, prompt


# Simple Pannellum-based viewer (fallback if three.js fails to load)
def _to_data_uri(path: str) -> str:
    p = Path(path)
    mime = "image/jpeg"
    if p.suffix.lower() == ".png":
        mime = "image/png"
    elif p.suffix.lower() == ".webp":
        mime = "image/webp"
    b = p.read_bytes()
    return f"data:{mime};base64,{base64.b64encode(b).decode('utf-8')}"


# --- Street View grounding helpers (optional) ---
def _img_to_data_uri(img: Image.Image, mime: str = "image/jpeg") -> str:
    buf = BytesIO()
    fmt = "JPEG" if mime == "image/jpeg" else "PNG"
    img.save(buf, format=fmt, quality=90)
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def _streetview_metadata(lat: float, lon: float, api_key: str, radius: int = 250) -> dict:
    url = "https://maps.googleapis.com/maps/api/streetview/metadata"
    params = {"location": f"{lat},{lon}", "radius": radius, "source": "outdoor", "key": api_key}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()


def _streetview_frame(lat: float, lon: float, heading: int, api_key: str, size: int = 640, fov: int = 90, pitch: int = 0) -> Image.Image:
    url = "https://maps.googleapis.com/maps/api/streetview"
    params = {
        "location": f"{lat},{lon}",
        "size": f"{size}x{size}",
        "fov": fov,
        "pitch": pitch,
        "heading": heading,
        "source": "outdoor",
        "key": api_key,
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return Image.open(BytesIO(r.content)).convert("RGB")


def _streetview_sample_context(lat: float, lon: float, api_key: str):
    md = _streetview_metadata(lat, lon, api_key)
    if md.get("status") != "OK":
        raise RuntimeError(md.get("status", "NO_COVERAGE"))
    plat = md.get("location", {}).get("lat", lat)
    plon = md.get("location", {}).get("lng", lon)
    frames = []
    for h in [0, 90, 180, 270]:
        try:
            frames.append(_streetview_frame(plat, plon, h, api_key))
        except Exception:
            pass
    if not frames:
        raise RuntimeError("NO_FRAMES")
    return frames, (plat, plon)


def _describe_with_vision(images: list[Image.Image]) -> str:
    try:
        content = [
            {"type": "text", "text": (
                "Summarize the environment seen across these images in ~150 words. "
                "Cover environment, architecture, road type/markings, signage language scripts, vehicles, vegetation, terrain, weather, and region hints. "
                "Avoid specific addresses or personally identifiable text."
            )}
        ]
        for im in images[:6]:
            content.append({"type": "image_url", "image_url": {"url": _img_to_data_uri(im)}})
        resp = client.chat.completions.create(
            model=os.getenv("VISION_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": content}],
            temperature=0.4,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception:
        return ""


PANNELLUM_HTML = """
<div id=\"pano-wrap\" style=\"width:100%;height:560px;border-radius:12px;overflow:hidden;\">
  <div id=\"panorama\" style=\"width:100%;height:100%;\"></div>
  <div id=\"pano-error\" style=\"display:none;color:#fff;background:#c62828;padding:8px;position:absolute;top:8px;left:8px;border-radius:6px;font-size:12px;\">Failed to load viewer assets.</div>
  <div id=\"pano-loading\" style=\"color:#fff;background:rgba(0,0,0,0.55);padding:8px 10px;position:absolute;top:8px;right:8px;border-radius:6px;font-size:12px;\">Loading 360° panorama…</div>
  <noscript>Please enable JavaScript to view the panorama.</noscript>
  <link rel=\"stylesheet\" href=\"https://unpkg.com/pannellum@2.5.6/build/pannellum.css\"/>
  <script>
    (function() {
      function fail(msg){
        var e=document.getElementById('pano-error'); if(e){e.style.display='block'; e.textContent=msg||e.textContent}
      }
      var s=document.createElement('script');
      s.src='https://unpkg.com/pannellum@2.5.6/build/pannellum.js';
      s.onload=function(){
        try{
          var v=pannellum.viewer('panorama', {
            type:'equirectangular',
            panorama:'__DATA_URI__',
            autoLoad:true,
            compass:true,
            pitch:0,
            yaw:120,
            hfov:90,
            showZoomCtrl:true
          });
          var l=document.getElementById('pano-loading'); if(l) l.style.display='none';
        }catch(err){ fail('Viewer init error'); }
      };
      s.onerror=function(){ fail('Could not load viewer library'); };
      document.currentScript.parentElement.appendChild(s);
    })();
  </script>
</div>
"""


# Override viewer in this app to prefer Pannellum and fall back to three.js
def display_panorama_viewer(image_path: str, height: int = 560, **kwargs) -> None:  # type: ignore[override]
    try:
        img_uri = _to_data_uri(image_path)
        html = PANNELLUM_HTML.replace("__DATA_URI__", img_uri)
        st.components.v1.html(html, height=height, scrolling=False)
    except Exception:
        # Fallback to the three.js-based viewer from panorama_viewer.py
        from panorama_viewer import display_panorama_viewer as _three_viewer
        _three_viewer(image_path=image_path, height=height, **kwargs)


def calculate_score(actual_location, guessed_location):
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
    m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom, tiles="OpenStreetMap")
    if marker:
        folium.Marker(marker, popup="Your Guess", icon=folium.Icon(color="red", icon="info-sign")).add_to(m)
    return m


def create_result_map(actual_location, guessed_location, distance_km):
    center_lat = (actual_location[0] + guessed_location[0]) / 2
    center_lon = (actual_location[1] + guessed_location[1]) / 2
    m = folium.Map(location=[center_lat, center_lon], zoom_start=4)
    folium.Marker(actual_location, popup=f"Actual\n{actual_location}", icon=folium.Icon(color="green", icon="flag")).add_to(m)
    folium.Marker(guessed_location, popup=f"Guess\n{guessed_location}", icon=folium.Icon(color="red", icon="info-sign")).add_to(m)
    folium.PolyLine([actual_location, guessed_location], color="blue", weight=3, opacity=0.7, popup=f"{distance_km} km").add_to(m)
    return m


# Session state
if 'game_state' not in st.session_state:
    st.session_state.game_state = 'start'
    st.session_state.total_score = 0
    st.session_state.round_number = 0
    st.session_state.actual_location = None
    st.session_state.panorama_image_path = None
    st.session_state.location_desc = None
    st.session_state.prompt_used = None
    st.session_state.style_name = 'Photorealistic (default)'
    st.session_state.style_custom = ''
    st.session_state.style_strength = 70


# Header
st.title("AI GeoGuesser (360°)")
st.caption("Pan, tilt, and zoom around an AI-generated 360° street view, then guess the location on the map.")
st.markdown(f"**Score:** {st.session_state.total_score} | **Round:** {st.session_state.round_number}")

# Style selector (sidebar)
STYLE_PRESETS = {
    "Photorealistic (default)": "photorealistic, natural colors, realistic lighting, street photography",
    "Cyberpunk": "cyberpunk aesthetic, neon glow, rainy streets, reflective puddles, dense signage, futuristic city vibes",
    "Film Noir": "film noir, high-contrast black and white, dramatic shadows, moody atmosphere",
    "Futuristic Sci‑Fi": "futuristic sci‑fi, advanced architecture, holographic signage, clean lines",
    "Vintage/Retro": "vintage retro, warm tones, faded film look, slight grain, historical ambiance",
    "Watercolor Painting": "watercolor painting style, soft edges, flowing pigments, artistic brush strokes",
    "Oil Painting": "oil painting, impasto texture, visible brush strokes, canvas feel",
    "Anime": "anime style, cel shading, vibrant colors, bold outlines",
    "Isometric": "isometric render, sharp geometry, stylized perspective",
    "Low‑Poly 3D": "low‑poly 3D style, simplified geometry, flat shading",
    "Surreal/Dreamlike": "surreal dreamlike, ethereal lighting, imaginative elements",
}

with st.sidebar:
    st.header("Image Style")
    st.caption("Affects how new panoramas are generated")
    preset_names = list(STYLE_PRESETS.keys()) + ["Custom"]
    try:
        default_idx = preset_names.index(st.session_state.style_name) if st.session_state.style_name in preset_names else 0
    except Exception:
        default_idx = 0
    style_name = st.selectbox("Preset", preset_names, index=default_idx)
    style_strength = st.slider("Style strength", 0, 100, st.session_state.style_strength, help="Higher values push the style more strongly")
    custom = ""
    if style_name == "Custom":
        custom = st.text_input("Custom style modifiers", value=st.session_state.style_custom, placeholder="e.g., cinematic golden hour, tilt‑shift, desaturated")
    # Persist
    st.session_state.style_name = style_name
    st.session_state.style_custom = custom
    st.session_state.style_strength = style_strength
    st.divider()
    st.header("Grounding")
    st.caption("Use nearby street-level photos to inform the panorama")
    if 'use_streetview' not in st.session_state:
        st.session_state.use_streetview = False
    if 'google_maps_api_key' not in st.session_state:
        st.session_state.google_maps_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
    st.session_state.use_streetview = st.toggle("Use Google Street View grounding", value=st.session_state.use_streetview)
    st.session_state.google_maps_api_key = st.text_input("Google Maps API Key", value=st.session_state.google_maps_api_key, type="password")

def _compose_style_text() -> str:
    name = st.session_state.get('style_name', 'Photorealistic (default)')
    strength = st.session_state.get('style_strength', 70)
    if name == 'Custom':
        base = st.session_state.get('style_custom', '').strip()
    else:
        base = STYLE_PRESETS.get(name, '')
    if not base:
        return ""
    return f"{base}. Emphasize this style at intensity {strength}/100 while keeping the scene geographically plausible."


# Game flow
if st.session_state.game_state == 'start':
    st.divider()
    st.subheader("How to play")
    st.write("""
    1) Start a round to generate a 360° panorama. 
    2) Look around (drag to pan, scroll to zoom). 
    3) Click the map where you think the scene is.
    4) Submit your guess to see your score.
    """)
    if st.button("Start New Round", type="primary"):
        st.session_state.game_state = 'generating'
        st.session_state.round_number += 1
        st.rerun()

elif st.session_state.game_state == 'generating':
    lat, lon = get_random_location()
    st.session_state.actual_location = (lat, lon)
    desc = get_location_description(lat, lon)
    st.session_state.location_desc = desc
    # Optional Street View grounding to bias to on-road, on-land imagery
    actual_loc = (lat, lon)
    context_desc = ""
    if st.session_state.get('use_streetview') and st.session_state.get('google_maps_api_key'):
        frames = []
        tries = 0
        while tries < 10 and not frames:
            try:
                frames, found_loc = _streetview_sample_context(lat, lon, st.session_state.google_maps_api_key)
                actual_loc = found_loc
            except Exception:
                lat, lon = get_random_location()
            finally:
                tries += 1
        if frames:
            context_desc = _describe_with_vision(frames)
            desc = get_location_description(actual_loc[0], actual_loc[1])
            st.session_state.location_desc = desc
            st.session_state.actual_location = actual_loc
    st.info("Generating a 360° panorama…")
    style_text = _compose_style_text()
    full_desc = desc if not context_desc else f"{desc}. Visual context: {context_desc}"
    # Prefer grounded coordinates if available
    target_lat, target_lon = (actual_loc if 'actual_loc' in locals() else (lat, lon))
    pano_path, prompt = generate_ai_panorama(target_lat, target_lon, full_desc, style_text=style_text)
    if pano_path:
        st.session_state.panorama_image_path = pano_path
        st.session_state.prompt_used = prompt
        st.session_state.game_state = 'guessing'
        st.rerun()
    else:
        st.error("Failed to generate the panorama. Try again.")
        st.session_state.game_state = 'start'

elif st.session_state.game_state == 'guessing':
    st.subheader("Explore the panorama (360°)")
    if st.session_state.panorama_image_path:
        display_panorama_viewer(
            image_path=st.session_state.panorama_image_path,
            height=560,
            initial_yaw=120,
            initial_pitch=0,
            initial_fov=80,
            enable_controls=True,
            show_compass=True,
            judge_mode=False,
        )
    st.divider()
    st.subheader("Place your guess")
    col1, col2 = st.columns([3, 1])
    with col1:
        guess_map = create_map()
        map_data = st_folium(guess_map, width=700, height=500, returned_objects=["last_clicked"])
    with col2:
        st.write("Click on the map to select your guess, then submit.")

        if map_data and map_data.get("last_clicked"):
            clicked_lat = map_data["last_clicked"]["lat"]
            clicked_lon = map_data["last_clicked"]["lng"]
            st.success(f"Selected: {round(clicked_lat, 4)}, {round(clicked_lon, 4)}")
            if st.button("Submit Guess", use_container_width=True):
                st.session_state.guessed_location = (clicked_lat, clicked_lon)
                st.session_state.game_state = 'result'
                st.rerun()
        else:
            st.info("Click anywhere on the map to make your guess.")

elif st.session_state.game_state == 'result':
    score, distance = calculate_score(st.session_state.actual_location, st.session_state.guessed_location)
    st.session_state.total_score += score
    st.subheader("Round Results")
    c1, c2, c3 = st.columns(3)
    c1.metric("Round Score", f"{score:,} pts")
    c2.metric("Distance", f"{distance:,} km")
    c3.metric("Total Score", f"{st.session_state.total_score:,} pts")

    st.divider()
    st.subheader("The AI Panorama (360°)")
    if st.session_state.panorama_image_path:
        display_panorama_viewer(
            image_path=st.session_state.panorama_image_path,
            height=560,
            initial_yaw=120,
            initial_pitch=0,
            initial_fov=80,
            enable_controls=True,
            show_compass=True,
            judge_mode=False,
        )

    st.divider()
    st.subheader("Actual Location vs Your Guess")
    result_map = create_result_map(st.session_state.actual_location, st.session_state.guessed_location, distance)
    st_folium(result_map, width=900, height=500)

    st.info(
        f"Actual: {st.session_state.actual_location} | "
        f"Guess: {st.session_state.guessed_location} | "
        f"Distance: {distance} km"
    )

    col1, col2 = st.columns(2)
    if col1.button("Play Next Round", use_container_width=True):
        st.session_state.game_state = 'generating'
        st.session_state.round_number += 1
        st.rerun()
    if col2.button("End Game", use_container_width=True):
        st.success(
            f"Final Score: {st.session_state.total_score:,} points in {st.session_state.round_number} rounds!"
        )
