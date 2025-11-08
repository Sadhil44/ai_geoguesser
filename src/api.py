from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from src.backend.game import new_round, submit_guess


app = FastAPI(title="Geo Guesser AI (NOVA)")


class NewRoundReq(BaseModel):
    game_id: str
    seed: str | None = None


@app.post("/api/round/new")
def api_round_new(req: NewRoundReq):
    payload = new_round(req.game_id, seed=req.seed)
    # For security, image is not returned as URL here in MVP; client can call Streamlit to render base64
    return {k: v for k, v in payload.items() if k != "pano_b64"}


class GuessReq(BaseModel):
    round_id: str
    guess_lat: float
    guess_lng: float
    streak_count: int = 0


@app.post("/api/guess")
def api_guess(req: GuessReq):
    return submit_guess(req.round_id, req.guess_lat, req.guess_lng, streak_count=req.streak_count)

