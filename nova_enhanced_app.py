"""
NOVA GeoGuesser - Enhanced Streamlit Application
Integrates agentic AI, 360° panorama viewer, database, and judge mode
"""

import os
import uuid
import json
import time
import math
from datetime import datetime
from typing import Dict, Optional
from dotenv import load_dotenv

import streamlit as st
import folium
from streamlit_folium import st_folium

# Import our custom modules
from database import get_db
from agents import (
    create_agent,
    ScenePlannerAgent,
    SynthesisOrchestratorAgent,
    FairnessGameDesignerAgent,
    JudgeScoringAgent
)
from image_generator import get_image_generator
from panorama_viewer import display_panorama_viewer
from utils import get_random_location

# Load environment
load_dotenv()

# ============================================
# Page Configuration
# ============================================

st.set_page_config(
    page_title="NOVA · AI GeoGuesser",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================
# Custom Styling
# ============================================

CUSTOM_CSS = """
<style>
/* Hide Streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Top status bar */
.nova-status-bar {
    position: fixed;
    top: 0;
    right: 0;
    left: 0;
    z-index: 999;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 12px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.nova-status-chip {
    background: rgba(255,255,255,0.2);
    padding: 6px 14px;
    border-radius: 20px;
    font-weight: 600;
    font-size: 14px;
}

/* Card styling */
.nova-card {
    background: white;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.08);
    border: 1px solid rgba(0,0,0,0.06);
    margin: 16px 0;
}

/* Agent logs */
.agent-log {
    font-family: 'Courier New', monospace;
    font-size: 13px;
    background: #f8f9fa;
    padding: 12px;
    border-radius: 8px;
    border-left: 4px solid #667eea;
    margin: 8px 0;
}

/* Judge mode tabs */
.judge-tab {
    background: #667eea;
    color: white;
    padding: 10px 20px;
    border-radius: 8px 8px 0 0;
    cursor: pointer;
    display: inline-block;
    margin-right: 4px;
}

.judge-tab:hover {
    background: #5568d3;
}

/* Score display */
.score-mega {
    font-size: 48px;
    font-weight: 800;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin: 20px 0;
}

/* Buttons */
.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ============================================
# Initialize Database
# ============================================

db = get_db()
img_gen = get_image_generator()

# ============================================
# Session State Initialization
# ============================================

def init_session_state():
    """Initialize all session state variables"""
    if 'game_id' not in st.session_state:
        st.session_state.game_id = None

    if 'round_number' not in st.session_state:
        st.session_state.round_number = 0

    if 'total_score' not in st.session_state:
        st.session_state.total_score = 0

    if 'current_round' not in st.session_state:
        st.session_state.current_round = None

    if 'game_state' not in st.session_state:
        st.session_state.game_state = 'menu'  # menu, playing, result, summary

    if 'agent_logs' not in st.session_state:
        st.session_state.agent_logs = []

    if 'previous_distance' not in st.session_state:
        st.session_state.previous_distance = None

    if 'rounds_history' not in st.session_state:
        st.session_state.rounds_history = []

init_session_state()

# ============================================
# Top Status Bar
# ============================================

def render_status_bar():
    """Render top status bar"""
    round_display = f"{st.session_state.round_number}/{int(os.getenv('ROUNDS_PER_GAME', 5))}"
    score_display = f"{st.session_state.total_score:,}"

    st.markdown(f"""
    <div class="nova-status-bar">
        <div style="display: flex; gap: 12px;">
            <span class="nova-status-chip">🧭 NOVA GeoGuesser</span>
            <span class="nova-status-chip">Round {round_display}</span>
        </div>
        <div>
            <span class="nova-status-chip">Score: {score_display}</span>
        </div>
    </div>
    <div style="height: 60px;"></div>
    """, unsafe_allow_html=True)

render_status_bar()

# ============================================
# Helper Functions
# ============================================

def start_new_game():
    """Start a new game"""
    game_id = str(uuid.uuid4())
    st.session_state.game_id = game_id
    st.session_state.round_number = 0
    st.session_state.total_score = 0
    st.session_state.rounds_history = []
    st.session_state.previous_distance = None

    # Create game in database
    db.create_game(game_id, difficulty="medium")

    # Log analytics
    db.log_event("game_started", game_id=game_id)

    st.session_state.game_state = 'playing'
    start_new_round()


def start_new_round():
    """Generate a new round"""
    if st.session_state.round_number >= int(os.getenv('ROUNDS_PER_GAME', 5)):
        st.session_state.game_state = 'summary'
        return

    st.session_state.round_number += 1
    round_id = f"{st.session_state.game_id}_r{st.session_state.round_number}"

    with st.spinner("🤖 Agents are planning your round..."):
        # Step 1: Get random location
        lat, lng = get_random_location()

        # Step 2: Scene Planner Agent
        planner = create_agent("scene_planner")
        planner_result = planner.execute({"lat": lat, "lng": lng})

        if not planner_result['success']:
            st.error(f"Scene planning failed: {planner_result.get('error')}")
            return

        prompt_spec = planner_result['prompt_spec']
        agent_logs = [planner_result['agent_logs']]

        # Step 3: Synthesis Orchestrator Agent
        with st.spinner("🎨 Generating 360° panorama..."):
            orchestrator = create_agent("synthesis_orchestrator")

            # Build prompt from spec
            full_prompt = _build_prompt_from_spec(prompt_spec)

            # Generate image
            gen_result = img_gen.generate_panorama(
                prompt=full_prompt,
                use_cache=True
            )

            if not gen_result['success']:
                st.error(f"Image generation failed: {gen_result.get('error')}")
                return

            image_path = gen_result['image_path']
            cost = gen_result.get('cost', 0.0)
            cached = gen_result.get('cached', False)

        # Step 4: Fairness/Game Designer Agent
        fairness = create_agent("fairness_game_designer")
        fairness_result = fairness.execute({
            "image_path": image_path,
            "prompt_spec": prompt_spec,
            "difficulty": "medium"
        })

        agent_logs.append(fairness_result['agent_logs'])

        # Save round to database
        round_data = {
            'id': round_id,
            'game_id': st.session_state.game_id,
            'round_number': st.session_state.round_number,
            'true_lat': lat,
            'true_lng': lng,
            'region_bin': prompt_spec.get('settlement_density'),
            'biome_bin': prompt_spec.get('biome'),
            'road_class': prompt_spec.get('road_class'),
            'prompt': full_prompt,
            'image_path': image_path,
            'generation_method': 'agent_orchestrated',
            'generation_time_ms': gen_result.get('generation_time_ms', 0),
            'generation_cost': cost,
            'agent_logs': agent_logs
        }

        db.create_round(round_data)

        # Update session state
        st.session_state.current_round = {
            'round_id': round_id,
            'lat': lat,
            'lng': lng,
            'image_path': image_path,
            'prompt_spec': prompt_spec,
            'cached': cached,
            'cost': cost,
            'agent_logs': agent_logs
        }

        st.session_state.agent_logs = agent_logs

        # Log analytics
        db.log_event("round_generated", game_id=st.session_state.game_id,
                    round_id=round_id, data={
                        "cached": cached,
                        "cost": cost,
                        "generation_time_ms": gen_result.get('generation_time_ms')
                    })


def submit_guess(guess_lat: float, guess_lng: float):
    """Submit and score a guess"""
    round_data = st.session_state.current_round

    # Use Judge/Scoring Agent
    judge = create_agent("judge_scoring")
    judge_result = judge.execute({
        "actual_lat": round_data['lat'],
        "actual_lng": round_data['lng'],
        "guess_lat": guess_lat,
        "guess_lng": guess_lng,
        "previous_distance": st.session_state.previous_distance,
        "time_taken": 30  # TODO: actual timing
    })

    if not judge_result['success']:
        st.error(f"Scoring failed: {judge_result.get('error')}")
        return

    distance_km = judge_result['distance_km']
    points = judge_result['points']
    streak_bonus = judge_result.get('streak_bonus', 0)

    # Save guess to database
    guess_id = str(uuid.uuid4())
    guess_data = {
        'id': guess_id,
        'round_id': round_data['round_id'],
        'guess_lat': guess_lat,
        'guess_lng': guess_lng,
        'distance_km': distance_km,
        'points': points,
        'streak_bonus': streak_bonus
    }

    db.create_guess(guess_data)

    # Update game score
    st.session_state.total_score += points
    db.update_game_score(
        st.session_state.game_id,
        st.session_state.total_score,
        st.session_state.round_number
    )

    # Update history
    st.session_state.rounds_history.append({
        'round_number': st.session_state.round_number,
        'distance_km': distance_km,
        'points': points,
        'guess': (guess_lat, guess_lng),
        'actual': (round_data['lat'], round_data['lng']),
        'judge_logs': judge_result.get('agent_logs')
    })

    st.session_state.previous_distance = distance_km

    # Log analytics
    db.log_event("guess_submitted", game_id=st.session_state.game_id,
                round_id=round_data['round_id'], data={
                    "distance_km": distance_km,
                    "points": points
                })

    st.session_state.game_state = 'result'


def _build_prompt_from_spec(spec: Dict) -> str:
    """Build full prompt from prompt spec"""
    biome = spec.get("biome", "temperate")
    vegetation = spec.get("vegetation", "mixed")
    road_class = spec.get("road_class", "residential")
    road_surface = spec.get("road_surface", "asphalt")
    settlement = spec.get("settlement_density", "suburban")
    architecture = spec.get("architecture_style", "modern")
    sky = spec.get("sky_condition", "clear")
    lighting = spec.get("lighting", "natural daylight")

    prompt = f"""Photorealistic equirectangular 360-degree street-level panorama photograph, 2:1 aspect ratio.

Scene: {road_class} street in a {settlement} {biome} area with {vegetation}. {architecture} architecture. {road_surface} surface. {sky} sky with {lighting}.

Technical requirements:
- Equirectangular projection (latitude-longitude)
- Seamless wrap at left/right edges
- Horizon centered
- Street-level perspective
- Photorealistic quality

Strict negatives: no readable text, no brand logos, no license plates, no faces, no flags, no country/city names."""

    return prompt


# ============================================
# Main UI Routing
# ============================================

if st.session_state.game_state == 'menu':
    # ===== MENU SCREEN =====
    st.markdown("<h1 style='text-align: center; margin-top: 40px;'>🧭 NOVA GeoGuesser</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 18px; color: #666;'>AI-powered 360° panorama guessing game with agentic orchestration</p>", unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown("<div class='nova-card'>", unsafe_allow_html=True)

        st.markdown("### 🎮 How to Play")
        st.markdown("""
        1. **Explore** the AI-generated 360° panorama
        2. **Guess** the location by clicking on the world map
        3. **Score** points based on accuracy (closer = more points!)
        4. **Complete** 5 rounds to finish the game
        5. **Compete** on the leaderboard!
        """)

        st.markdown("### 🤖 Powered By")
        st.markdown("""
        - **Agentic AI**: Scene Planner, Synthesis Orchestrator, Fairness Designer, Judge/Scoring
        - **OpenRouter**: Image generation API
        - **three.js**: True 360° panorama viewer
        - **SQLite**: Persistent game state and analytics
        """)

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("🚀 Start New Game", use_container_width=True, type="primary"):
            start_new_game()
            st.rerun()

        if st.button("🏆 View Leaderboard", use_container_width=True):
            st.session_state.game_state = 'leaderboard'
            st.rerun()

        if st.button("⚙️ Judge Mode", use_container_width=True):
            st.session_state.game_state = 'judge'
            st.rerun()

elif st.session_state.game_state == 'playing':
    # ===== PLAYING SCREEN =====

    if st.session_state.current_round is None:
        start_new_round()
        st.rerun()

    round_data = st.session_state.current_round

    st.markdown(f"### Round {st.session_state.round_number} of {os.getenv('ROUNDS_PER_GAME', 5)}")

    # Show generation info
    if round_data.get('cached'):
        st.info(f"✓ Loaded from cache (cost: $0.00)")
    else:
        st.info(f"✨ Generated new panorama (cost: ${round_data.get('cost', 0):.3f})")

    # Display 360° panorama viewer
    st.markdown("#### 🌐 360° Panorama Viewer")
    st.markdown("<small>Drag to look around • Scroll to zoom</small>", unsafe_allow_html=True)

    display_panorama_viewer(
        image_path=round_data['image_path'],
        height=500,
        show_compass=True,
        judge_mode=False
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Guessing interface
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("#### 📍 Make Your Guess")

        # Interactive map
        m = folium.Map(location=[20, 0], zoom_start=2)

        map_data = st_folium(m, width=700, height=400, returned_objects=["last_clicked"])

        if map_data and map_data.get("last_clicked"):
            guess_lat = map_data["last_clicked"]["lat"]
            guess_lng = map_data["last_clicked"]["lng"]

            st.success(f"📌 Selected: {guess_lat:.4f}, {guess_lng:.4f}")

            if st.button("✅ Submit Guess", use_container_width=True, type="primary"):
                submit_guess(guess_lat, guess_lng)
                st.rerun()
        else:
            st.info("👆 Click on the map to make your guess")

    with col2:
        st.markdown("#### 💡 Hints")
        st.markdown("<div class='nova-card'>", unsafe_allow_html=True)

        spec = round_data.get('prompt_spec', {})
        st.write(f"**Biome:** {spec.get('biome', 'unknown')}")
        st.write(f"**Road Type:** {spec.get('road_class', 'unknown')}")
        st.write(f"**Setting:** {spec.get('settlement_density', 'unknown')}")

        st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.game_state == 'result':
    # ===== RESULT SCREEN =====

    latest_round = st.session_state.rounds_history[-1]

    st.markdown(f"### Round {latest_round['round_number']} Results")

    # Score display
    st.markdown(f"<div class='score-mega'>+{latest_round['points']:,} points</div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Distance", f"{latest_round['distance_km']:,.0f} km")
    with col2:
        st.metric("Round Score", f"{latest_round['points']:,}")
    with col3:
        st.metric("Total Score", f"{st.session_state.total_score:,}")

    # Show map with result
    st.markdown("#### 🗺️ Your Guess vs Actual Location")

    center_lat = (latest_round['actual'][0] + latest_round['guess'][0]) / 2
    center_lng = (latest_round['actual'][1] + latest_round['guess'][1]) / 2

    m = folium.Map(location=[center_lat, center_lng], zoom_start=4)

    # Actual location (green)
    folium.Marker(
        latest_round['actual'],
        popup="Actual Location",
        icon=folium.Icon(color="green", icon="flag")
    ).add_to(m)

    # Guess (red)
    folium.Marker(
        latest_round['guess'],
        popup="Your Guess",
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(m)

    # Line connecting them
    folium.PolyLine(
        [latest_round['actual'], latest_round['guess']],
        color="blue",
        weight=3,
        opacity=0.7
    ).add_to(m)

    st_folium(m, width=900, height=500)

    # Continue button
    st.markdown("<br>", unsafe_allow_html=True)

    if st.session_state.round_number < int(os.getenv('ROUNDS_PER_GAME', 5)):
        if st.button("➡️ Next Round", use_container_width=True, type="primary"):
            st.session_state.game_state = 'playing'
            start_new_round()
            st.rerun()
    else:
        if st.button("🏁 View Final Results", use_container_width=True, type="primary"):
            db.complete_game(st.session_state.game_id)
            st.session_state.game_state = 'summary'
            st.rerun()

elif st.session_state.game_state == 'summary':
    # ===== SUMMARY SCREEN =====

    st.markdown("### 🎉 Game Complete!")

    st.markdown(f"<div class='score-mega'>Final Score: {st.session_state.total_score:,}</div>", unsafe_allow_html=True)

    # Statistics
    col1, col2, col3 = st.columns(3)

    with col1:
        avg_distance = sum(r['distance_km'] for r in st.session_state.rounds_history) / len(st.session_state.rounds_history)
        st.metric("Avg Distance", f"{avg_distance:,.0f} km")

    with col2:
        avg_points = st.session_state.total_score / len(st.session_state.rounds_history)
        st.metric("Avg Points/Round", f"{avg_points:,.0f}")

    with col3:
        perfect_guesses = sum(1 for r in st.session_state.rounds_history if r['distance_km'] < 10)
        st.metric("Perfect Guesses", perfect_guesses)

    # Leaderboard submission
    st.markdown("#### 🏆 Submit to Leaderboard")

    alias = st.text_input("Enter your name (optional)", max_chars=30, placeholder="Anonymous")

    if st.button("📝 Submit Score", use_container_width=True, type="primary"):
        entry_id = str(uuid.uuid4())
        entry_data = {
            'id': entry_id,
            'alias': alias or "Anonymous",
            'score_total': st.session_state.total_score,
            'rounds_played': len(st.session_state.rounds_history),
            'avg_distance_km': avg_distance,
            'perfect_guesses': perfect_guesses,
            'game_id': st.session_state.game_id
        }

        db.add_leaderboard_entry(entry_data)
        st.success("✅ Score submitted to leaderboard!")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Play Again", use_container_width=True):
            start_new_game()
            st.rerun()

    with col2:
        if st.button("🏆 View Leaderboard", use_container_width=True):
            st.session_state.game_state = 'leaderboard'
            st.rerun()

elif st.session_state.game_state == 'leaderboard':
    # ===== LEADERBOARD SCREEN =====

    st.markdown("### 🏆 Leaderboard")

    tab1, tab2 = st.tabs(["All-Time", "Today"])

    with tab1:
        leaderboard = db.get_leaderboard(limit=20, scope="all")
        if leaderboard:
            for idx, entry in enumerate(leaderboard, 1):
                col1, col2, col3 = st.columns([1, 3, 2])
                with col1:
                    medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(idx, f"{idx}.")
                    st.markdown(f"### {medal}")
                with col2:
                    st.markdown(f"**{entry['alias']}**")
                with col3:
                    st.markdown(f"{entry['score_total']:,} points")
        else:
            st.info("No entries yet. Be the first!")

    with tab2:
        leaderboard = db.get_leaderboard(limit=20, scope="daily")
        if leaderboard:
            for idx, entry in enumerate(leaderboard, 1):
                st.markdown(f"{idx}. **{entry['alias']}** — {entry['score_total']:,} points")
        else:
            st.info("No entries today yet!")

    if st.button("⬅️ Back to Menu", use_container_width=True):
        st.session_state.game_state = 'menu'
        st.rerun()

elif st.session_state.game_state == 'judge':
    # ===== JUDGE MODE =====

    st.markdown("### ⚙️ Judge Mode - System Insights")

    tab1, tab2, tab3 = st.tabs(["🤖 Agents View", "🔒 Security View", "📊 Analytics View"])

    with tab1:
        st.markdown("#### Agent Execution Logs")

        if st.session_state.agent_logs:
            for log in st.session_state.agent_logs:
                with st.expander(f"🤖 {log.get('agent_name', 'Unknown Agent')}"):
                    st.json(log)
        else:
            st.info("No agent logs yet. Play a round to see agent execution details.")

    with tab2:
        st.markdown("#### Security & Policy Checks")
        st.info("Airia security integration coming soon...")

    with tab3:
        st.markdown("#### Analytics & Metrics")

        analytics = db.get_analytics(limit=100)
        if analytics:
            st.write(f"Total events: {len(analytics)}")

            # Group by event type
            event_counts = {}
            for event in analytics:
                event_type = event['event_type']
                event_counts[event_type] = event_counts.get(event_type, 0) + 1

            st.write("Event breakdown:")
            for event_type, count in event_counts.items():
                st.write(f"- {event_type}: {count}")
        else:
            st.info("No analytics data yet.")

        # Cache stats
        cache_stats = db.get_cache_stats()
        st.write("Cache statistics:")
        st.json(cache_stats)

    if st.button("⬅️ Back to Menu", use_container_width=True):
        st.session_state.game_state = 'menu'
        st.rerun()
