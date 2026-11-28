from __future__ import annotations

import json
import os
import re

import httpx

_ACTION = re.compile(
    r"\b(will|should|need|must|action|todo|follow up|next step|assign|deadline)\b",
    re.IGNORECASE,
)


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _llm(transcript: str) -> dict | None:
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return None
    try:
        with httpx.Client(timeout=40) as c:
            r = c.post(
                os.getenv("OPENROUTER_BASE", "https://openrouter.ai/api/v1")
                + "/chat/completions",
                headers={
                    "authorization": f"Bearer {key}",
                    "content-type": "application/json",
                },
                json={
                    "model": os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat"),
                    "messages": [
                        {
                            "role": "system",
                            "content": 'Return JSON only: {"summary": string, "action_items": string[]}.',
                        },
                        {"role": "user", "content": f"Transcript:\n{transcript}"},
                    ],
                    "temperature": 0.2,
                    "max_tokens": 300,
                },
            )
            r.raise_for_status()
            raw = r.json()["choices"][0]["message"]["content"]
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            data = json.loads(m.group(0)) if m else {}
            if "summary" in data:
                return {
                    "summary": data.get("summary", ""),
                    "action_items": data.get("action_items", []),
                }
    except Exception:  # noqa: BLE001
        return None
    return None


def summarize(transcript: str) -> dict:
    data = _llm(transcript)
    if data:
        return {**data, "mode": "llm"}

    sents = _sentences(transcript)
    summary = " ".join(sents[:2]) if sents else "No content."
    actions = [s for s in sents if _ACTION.search(s)]
    return {"summary": summary, "action_items": actions[:6], "mode": "fallback"}
