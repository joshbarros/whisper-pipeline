# whisper-pipeline

Turn a meeting **transcript** into a summary and a list of **action items**.

![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![CI](https://github.com/joshbarros/whisper-pipeline/actions/workflows/ci.yml/badge.svg)

## Pipeline

`audio → (transcribe) → transcript → summarize → { summary, action_items }`

Transcription is the only external step: plug in Whisper (or any STT API) to produce the transcript.
From there, this service does the useful part — a concise summary and the commitments people made.

- **LLM path** — OpenRouter returns structured JSON `{summary, action_items}`.
- **Fallback** — first two sentences as the summary, plus every sentence containing
  *will / should / need / must / follow up / deadline* as an action item. No key needed.

## API

```
POST /summarize { "transcript": "..." }
→ { summary, action_items, mode }
```

## Run

```bash
cp .env.example .env   # optional OPENROUTER_API_KEY
uv run uvicorn app.main:app --reload --port 8000
```
