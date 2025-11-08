import os
import uuid
from typing import Dict, List, Optional

import streamlit as st
from dotenv import load_dotenv

from src.backend.game import start_game, new_round, submit_guess, submit_leaderboard, top_leaderboard
from src.components.panorama import render_panorama


load_dotenv()

st.set_page_config(page_title="Geo Guesser AI (NOVA)", layout="wide")


def init_session():
    if "game_id" not in st.session_state:
        st.session_state.game_id = None
    if "rounds" not in st.session_state:
        st.session_state.rounds = []  # list of dicts with round payloads
    if "current" not in st.session_state:
        st.session_state.current = 0
    if "score_total" not in st.session_state:
        st.session_state.score_total = 0
    if "streak" not in st.session_state:
        st.session_state.streak = 0


def page_home():
    st.title("Geo Guesser AI — NOVA")
    st.markdown("Single-player synthetic 360° geolocation game (MVP).")
    difficulty = st.selectbox("Difficulty", ["normal", "hard"], index=0)
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("""
        - 5 rounds per game
        - 360° equirectangular panorama (1024×512)
        - Guess location on the map and score by distance
        - Agentic pipeline with caching and QA
        """)
    with col2:
        st.markdown("Costs and security")
        st.code("OPENROUTER_API_KEY set? %s" % (bool(os.getenv("OPENROUTER_API_KEY")),))
    if st.button("Play ▶"): 
        st.session_state.game_id = start_game(difficulty)
        st.session_state.rounds = []
        st.session_state.current = 0
        st.session_state.score_total = 0
        st.session_state.streak = 0
        st.switch_page("src/app.py")


def ensure_round_loaded():
    # Load next round if needed
    if st.session_state.current >= len(st.session_state.rounds):
        payload = new_round(st.session_state.game_id)
        st.session_state.rounds.append(payload)


def page_play():
    st.header(f"Round {st.session_state.current + 1} / 5")
    ensure_round_loaded()
    r = st.session_state.rounds[st.session_state.current]
    render_panorama(r["pano_b64"], fov=75.0, quality_tag=r.get("qualityTag", "direct"))
    st.caption("Drag to look around. Zoom with mouse wheel.")
    st.subheader("Make your guess")
    col1, col2 = st.columns([2, 1])
    with col1:
        lat = st.number_input("Latitude", value=0.0, min_value=-85.0, max_value=85.0, step=0.1)
        lng = st.number_input("Longitude", value=0.0, min_value=-179.9, max_value=179.9, step=0.1)
    with col2:
        if st.button("Submit Guess"):
            res = submit_guess(r["round_id"], lat, lng, streak_count=st.session_state.streak)
            st.session_state.score_total += res["points"]
            # streak under 200 km
            if res["distance_km"] <= 200:
                st.session_state.streak += 1
            else:
                st.session_state.streak = 0
            st.session_state.rounds[st.session_state.current]["result"] = res
            st.switch_page("src/app.py")


def page_result():
    st.header("Round Result")
    r = st.session_state.rounds[st.session_state.current]
    res = r.get("result")
    if not res:
        st.info("No result yet.")
        return
    st.metric("Distance (km)", f"{res['distance_km']:.1f}")
    st.metric("Points", f"{res['points']}")
    st.caption("Actual location hidden until end of game for fairness (MVP)")
    if st.button("Next Round ▶"):
        st.session_state.current += 1
        if st.session_state.current >= 5:
            st.switch_page("src/app.py")
        else:
            st.switch_page("src/app.py")


def page_summary():
    st.header("Game Summary")
    st.metric("Total Score", st.session_state.score_total)
    alias = st.text_input("Enter alias for leaderboard", max_chars=20)
    if st.button("Submit to Leaderboard") and alias:
        submit_leaderboard(alias, st.session_state.game_id)
        st.success("Submitted!")
    st.subheader("Leaderboard (Top 10)")
    rows = top_leaderboard(10)
    if rows:
        for i, (name, score) in enumerate(rows, start=1):
            st.write(f"{i}. {name} — {score}")
    else:
        st.caption("No scores yet.")
    if st.button("Play Again"):
        st.session_state.game_id = None
        st.session_state.rounds = []
        st.session_state.current = 0
        st.session_state.score_total = 0
        st.session_state.streak = 0
        st.switch_page("src/app.py")


def page_judge():
    st.header("Judge Mode — Agents & Security")
    st.write("This MVP logs prompt composition and QA scores per round in the DB. Integrate MCP tools and Airia for full judging.")
    st.code("Agent steps: planner → orchestrator → fairness → judge; safety: negatives+QA")


def router():
    init_session()
    with st.sidebar:
        st.markdown("**Judge Mode**")
        page_judge()
    # Simple in-file router for MVP page flow
    if st.session_state.game_id is None:
        page_home()
    else:
        # Determine which subpage: either play, result, or summary
        if st.session_state.current >= 5:
            page_summary()
        else:
            r = st.session_state.rounds
            if len(r) > 0 and st.session_state.current < len(r) and r[st.session_state.current].get("result"):
                page_result()
            else:
                page_play()


if __name__ == "__main__":
    router()
