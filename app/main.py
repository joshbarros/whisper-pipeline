from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.pipeline import summarize

app = FastAPI(title="Whisper Pipeline", version="0.1.0")


class Transcript(BaseModel):
    transcript: str


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "whisper-pipeline"}


@app.post("/summarize")
def summarize_endpoint(t: Transcript) -> dict:
    return summarize(t.transcript)
