# nova_streamlit_app.py
# -------------------------------------------------------------
# Nova: GeoGuesser‑style AI panorama game (single‑file MVP)
# UI: Streamlit (beautiful, responsive), 360° viewer via Pannellum
# Backend: Python; image generation via OpenRouter/OpenAI-compatible Images API
# -------------------------------------------------------------
# SECURITY NOTE: Do NOT hardcode API keys. Set env var OPENROUTER_API_KEY.
# If you previously shared a key, rotate it immediately.
# -------------------------------------------------------------

import os
import io
import math
import json
import base64
import random
import textwrap
from typing import Dict, Tuple

import requests
import streamlit as st
from PIL import Image

# Optional map picker (comment out if you don't want folium dependency)
try:
    from streamlit_folium import st_folium
    import folium
    HAS_MAP = True
except Exception:
    HAS_MAP = False

# ---------------------------
# Config & Theming
# ---------------------------
st.set_page_config(
    page_title="Nova · AI GeoGuesser",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
/***** Layout polish *****/
header {visibility: hidden;} /* hide default Streamlit header */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Top-right control dock */
.nova-topbar {
  position: fixed; right: 24px; top: 20px; z-index: 9999;
  display: flex; gap: 12px; align-items: center;
}
.nova-chip {
  background: rgba(255,255,255,0.7);
  backdrop-filter: blur(6px);
  border: 1px solid rgba(0,0,0,0.08);
  border-radius: 999px; padding: 6px 12px; font-weight: 600;
  box-shadow: 0 6px 20px rgba(0,0,0,0.08);
}

/* Card aesthetics */
.block-container {padding-top: 2.2rem;}
.nova-card { border-radius: 18px; padding: 16px 18px; background: #ffffff;
  border: 1px solid rgba(0,0,0,0.06); box-shadow: 0 10px 30px rgba(0,0,0,0.06);
}

/* Center the 360 viewer */
#pano-wrap { width: 100%; height: 72vh; border-radius: 16px; overflow: hidden; }

/* Buttons */
button[kind="secondary"] { border-radius: 999px; }

/* Title style */
.nova-title { font-size: 34px; font-weight: 800; letter-spacing: 0.2px; }
.nova-subtitle { opacity: 0.7; }

/* Guess feedback */
.nova-score { font-size: 22px; font-weight: 700; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------
# Utilities
# ---------------------------

def to_data_uri(img_bytes: bytes, mime: str = "image/jpeg") -> str:
    b64 = base64.b64encode(img_bytes).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# ---------------------------
# World list (MVP): curated iconic spots -> better prompts & scoring
# In a future iteration, replace with real random lat/lon + reverse geocode.
# ---------------------------
LOCATIONS = [
    {
        "name": "Shibuya Crossing, Tokyo, Japan",
        "lat": 35.659, "lon": 139.700,
        "prompt": (
            "Ultra-detailed equirectangular 360° street-level panorama of Shibuya Crossing in Tokyo,"
            " neon billboards, dense crowds, crosswalks, modern glass buildings, rainy reflections,"
            " cinematic, photorealistic, 8k, high dynamic range"
        )
    },
    {
        "name": "Plaza de Cibeles, Madrid, Spain",
        "lat": 40.419, "lon": -3.693,
        "prompt": (
            "Equirectangular 360° panorama at street level in central Madrid near Plaza de Cibeles,"
            " ornate white palaces, Spanish flags, classic architecture, traffic circle, blue skies,"
            " photorealistic"
        )
    },
    {
        "name": "Times Square, New York, USA",
        "lat": 40.758, "lon": -73.985,
        "prompt": (
            "Equirectangular 360 degree panorama of Times Square at street level, towering LED screens,"
            " bustling pedestrians, yellow taxis, reflections on glass, vivid colors, photoreal 8k"
        )
    },
    {
        "name": "Sydney Opera House, Sydney, Australia",
        "lat": -33.857, "lon": 151.215,
        "prompt": (
            "Equirectangular 360° waterfront panorama by the Sydney Opera House, unique white sails,"
            " harbor, promenade, bright skies, photorealistic"
        )
    },
    {
        "name": "Piazza del Duomo, Florence, Italy",
        "lat": 43.773, "lon": 11.255,
        "prompt": (
            "Ultra-detailed equirectangular 360 panorama at the Florence Cathedral (Duomo),"
            " striped marble facade, red-tiled dome, cobblestone square, tourists, photoreal"
        )
    },
]

# ---------------------------
# Image Generation via OpenRouter (OpenAI-compatible Images API)
# ---------------------------

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE = "https://openrouter.ai/api/v1"
IMAGE_MODEL = os.getenv("NOVA_IMAGE_MODEL", "gpt-image-1")  # make it configurable


def generate_panorama_image(prompt: str, size: str = "2048x1024") -> bytes:
    """
    Calls an OpenAI-compatible Images API through OpenRouter to generate
    an equirectangular 360° panorama. Returns raw image bytes (PNG/JPEG).

    NOTE: You must set OPENROUTER_API_KEY in your environment.
    """
    if not OPENROUTER_API_KEY:
        # Provide a graceful fallback image (solid color) so UI still loads.
        img = Image.new("RGB", (2048, 1024), color=(220, 230, 240))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        return buf.getvalue()

    url = f"{OPENROUTER_BASE}/images"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "https://nova.local",  # optional but recommended by OpenRouter
        "X-Title": "Nova GeoGuesser MVP",
        "Content-Type": "application/json",
    }
    payload = {
        "model": IMAGE_MODEL,  # e.g., "gpt-image-1" or another provider's image model
        "prompt": (
            "Photorealistic, equirectangular 360-degree street-level panorama. " + prompt +
            ". Render as a seamless sphere map, no borders, 8k fidelity, natural lighting."
        ),
        "size": size,
        # Some providers accept additional params like: "quality", "style", etc.
    }

    resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=120)
    if resp.status_code != 200:
        st.warning(f"Image API error: {resp.status_code} — {resp.text[:200]}")
        # Fallback blank image
        img = Image.new("RGB", (2048, 1024), color=(240, 240, 240))
        buf = io.BytesIO(); img.save(buf, format="JPEG")
        return buf.getvalue()

    data = resp.json()
    # OpenRouter /images typically returns { data: [ { b64_json: "..." } ] }
    try:
        b64 = data["data"][0].get("b64_json")
        if b64:
            return base64.b64decode(b64)
    except Exception as e:
        st.warning("Unexpected image response shape; using fallback.")

    # Fallback
    img = Image.new("RGB", (2048, 1024), color=(240, 240, 240))
    buf = io.BytesIO(); img.save(buf, format="JPEG")
    return buf.getvalue()

# ---------------------------
# 360° Viewer (Pannellum via CDN)
# ---------------------------

PANNELLUM_HTML = """
<div id="pano-wrap">
  <div id="panorama" style="width:100%;height:100%;"></div>
</div>
<link rel="stylesheet" href="https://unpkg.com/pannellum@2.5.6/build/pannellum.css"/>
<script src="https://unpkg.com/pannellum@2.5.6/build/pannellum.js"></script>
<script>
  const IMG_SRC = "__DATA_URI__";
  const viewer = pannellum.viewer('panorama', {
    type: 'equirectangular',
    autoLoad: true,
    panorama: IMG_SRC,
    showZoomCtrl: false,
    compass: true,
    pitch: 2,
    yaw: 120,
    hfov: 95,
  });
</script>
"""

# ---------------------------
# Game State
# ---------------------------
if "round" not in st.session_state:
    st.session_state.round = 1
if "score" not in st.session_state:
    st.session_state.score = 0
if "target" not in st.session_state:
    st.session_state.target = None
if "panorama_bytes" not in st.session_state:
    st.session_state.panorama_bytes = None

# ---------------------------
# Top Bar (right corner) & Title
# ---------------------------
st.markdown(
    """
    <div class="nova-topbar">
      <div class="nova-chip">Round <span id="r">%d</span></div>
      <div class="nova-chip">Score <span id="s">%d</span></div>
    </div>
    """ % (st.session_state.round, st.session_state.score),
    unsafe_allow_html=True,
)

col_title, col_meta = st.columns([0.72, 0.28])
with col_title:
    st.markdown("<div class='nova-title'>Nova</div>", unsafe_allow_html=True)
    st.markdown("<div class='nova-subtitle'>Guess the place from an AI‑generated 360° street view.</div>", unsafe_allow_html=True)
with col_meta:
    with st.container():
        st.write("**How to play**")
        st.write("1) Look around the 360° view. 2) Place your guess on the map. 3) Submit to score.")
        st.caption("Tip: signage, vehicles, and architecture are great clues.")

st.divider()

# ---------------------------
# New Round Generator
# ---------------------------

def new_round():
    st.session_state.round += (1 if st.session_state.target else 0)
    st.session_state.target = random.choice(LOCATIONS)
    prompt = st.session_state.target["prompt"]
    st.session_state.panorama_bytes = generate_panorama_image(prompt)

if st.session_state.target is None:
    new_round()

# ---------------------------
# Viewer
# ---------------------------
img_uri = to_data_uri(st.session_state.panorama_bytes)
html = PANNELLUM_HTML.replace("__DATA_URI__", img_uri)
st.components.v1.html(html, height=560, scrolling=False)

# ---------------------------
# Guess UI: map picker (preferred) or manual lat/lon
# ---------------------------
with st.container():
    left, right = st.columns([0.55, 0.45])

    with left:
        st.subheader("Place your guess")
        if HAS_MAP:
            default_center = [20, 0]
            m = folium.Map(location=default_center, zoom_start=2, control_scale=True)
            draw = folium.LatLngPopup()
            m.add_child(draw)
            st_map = st_folium(m, height=380, returned_objects=[])
            guess = None
            if st_map and st_map.get("last_clicked"):
                guess = (st_map["last_clicked"]["lat"], st_map["last_clicked"]["lng"])
                st.caption(f"Selected: {guess[0]:.3f}, {guess[1]:.3f}")
        else:
            st.info("Install optional dependency for map guessing: `pip install streamlit-folium folium`.")
            lat = st.number_input("Latitude", value=0.0, step=0.1, format="%.5f")
            lon = st.number_input("Longitude", value=0.0, step=0.1, format="%.5f")
            guess = (lat, lon)

        submitted = st.button("Submit Guess", use_container_width=True)

    with right:
        st.subheader("Round hints")
        with st.container():
            st.markdown("<div class='nova-card'>", unsafe_allow_html=True)
            t = st.session_state.target
            # Lightweight, non-spoiling hints
            name_for_hint = t["name"].split(", ")
            region_hint = name_for_hint[-1]  # country
            city_hint = name_for_hint[0].split(" ")[0]  # first word as soft hint
            st.write(f"**Language cues:** look for text typical of this region.")
            st.write(f"**Region hint:** {region_hint}")
            st.write(f"**City vibe:** shares traits with *{city_hint}*.")
            st.caption("(You can tune hint difficulty or add timers in later builds.)")
            st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# Scoring
# ---------------------------
if submitted and guess:
    target = st.session_state.target
    dist = haversine_km(guess[0], guess[1], target["lat"], target["lon"])

    # Scoring curve: within 25 km ~ 5000 pts; then decays
    points = max(0, int(5000 * math.exp(-dist / 500)))
    st.session_state.score += points

    st.success(
        f"You were **{dist:,.0f} km** away. +**{points}** points!\n\n"
        f"Answer: **{target['name']}**"
    )

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Round points", points)
    with c2:
        st.metric("Total score", st.session_state.score)

    st.button("Next Round", on_click=new_round, type="primary")

# ---------------------------
# Sidebar: Settings
# ---------------------------
with st.sidebar:
    st.header("Settings")
    st.caption("Model & generation settings")
    st.text_input("Image model", value=IMAGE_MODEL, help="Set NOVA_IMAGE_MODEL env var to change at runtime.")
    st.write("Image size")
    size_choice = st.selectbox("Size", ["2048x1024", "1024x512", "4096x2048"], index=0)
    if size_choice:
        pass  # wired in generate call above if you want to expose; kept simple for MVP

    st.divider()
    st.caption("About Nova")
    st.write(
        "Nova generates an AI 360° panorama for a hidden location and you guess on the map."
        " Future roadmap: real random lat/lon, reverse geocoding, stitching multi-view shots,"
        " multiplayer rooms, timers, streaks, and leaderboards."
    )

# ---------------------------
# Quickstart (README inline)
# ---------------------------
with st.expander("📦 Quickstart"):
    st.markdown(
        """
        **Run locally**
        1. `pip install streamlit requests pillow streamlit-folium folium`
        2. Set your key: mac/linux `export OPENROUTER_API_KEY=...` · windows `set OPENROUTER_API_KEY=...`
        3. `streamlit run nova_streamlit_app.py`

        **Notes**
        - Rotate any previously exposed API keys immediately.
        - For best results, use an image model that supports 360°/equirectangular prompts.
        - The viewer uses Pannellum (embedded) to provide mouse‑drag street‑level exploration.
        - The world list is a curated set (MVP). Swap with a real randomizer + reverse geocode later.
        """
    )
