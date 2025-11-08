Geo Guesser AI (NOVA) — MVP Scaffold

This repo contains a playable single‑player MVP for a synthetic 360° geolocation game built with Streamlit (frontend) and Python backend logic. It follows the PRD: agentic planning → prompt building → image generation (OpenRouter or local placeholder) → QA → 360° viewer → guess and scoring → summary + leaderboard.

Quick start

- Python 3.11 recommended.
- Create and activate a virtualenv, then install requirements.
- Launch the Streamlit app.

Commands

```bash
pip install -r requirements.txt
streamlit run src/app.py
```

Environment

- Copy `.env.example` to `.env` and fill values as needed.
- If `OPENROUTER_API_KEY` is not set or network unavailable, the app generates a local placeholder panorama that still exercises the full flow.

Structure

- `src/app.py` — Streamlit app with pages and game loop
- `src/backend/db.py` — SQLite init and helpers (schema per PRD)
- `src/backend/game.py` — round lifecycle, scoring, caching
- `src/backend/agents/` — planner, orchestrator, fairness, judge (stubs wired to tools)
- `src/backend/image_gen/openrouter.py` — OpenRouter wrapper + local fallback
- `src/utils/` — geo (haversine), qa, cache, security stubs
- `src/components/panorama.py` — three.js 360° viewer embedded in Streamlit via HTML
- `src/api.py` — FastAPI app exposing endpoints (optional to run separately)

API (optional)

Run the API separately if desired:

```bash
uvicorn src.api:app --reload --port 8000
```

Notes

- Images are stored under `generated/` (local cache). Streamlit feeds the viewer via data URLs to avoid serving files during MVP. FastAPI endpoint can sign URLs later.
- MCP/server tooling hooks are stubbed with functions and ready to be wrapped by MCP servers if needed.

Security & Compliance

- No true coordinates are sent to the client before a guess is locked. The viewer only receives the panorama and metadata needed for controls.
- Prompts include hard negatives to avoid readable text/logos/faces. A basic OCR/NSFW/face stub is included for demo; integrate a proper service for production.

Limitations (MVP)

- Land‑mask and OSM lookups are heuristic stubs; replace with proper data sources/services to improve realism.
- The 360° viewer is implemented via CDN three.js inside Streamlit rather than a compiled React component to keep setup simple for the hackathon.
