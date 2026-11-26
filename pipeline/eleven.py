"""ElevenLabs client: speech with word timings, sound effects and music, all cost-logged.

Credits are computed the way ElevenLabs bills them (characters x the model's
character_cost_multiplier). USD uses PLAN_USD_PER_CREDIT until the API key is
allowed to read the subscription, at which point credits can be reconciled.
"""
import base64
import json
from pathlib import Path

import requests

from . import ledger
from .env import ELEVEN_KEY

BASE = "https://api.elevenlabs.io"
HEADERS = {"xi-api-key": ELEVEN_KEY}

# Creator plan list price ($22 / 100k credits). Replace once the plan is known.
PLAN_USD_PER_CREDIT = 22 / 100_000

_model_rates: dict[str, float] = {}


def model_multiplier(model_id: str) -> float:
    if not _model_rates:
        for m in requests.get(f"{BASE}/v1/models", headers=HEADERS, timeout=30).json():
            _model_rates[m["model_id"]] = m.get("model_rates", {}).get("character_cost_multiplier", 1.0)
    return _model_rates.get(model_id, 1.0)


def _check(r: requests.Response) -> requests.Response:
    if not r.ok:
        raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:500]}")
    return r


def in_library(voice_id: str) -> bool:
    """Whether the voice is in My Voices, which the API needs before it can speak with a Voice Library voice."""
    r = requests.get(f"{BASE}/v1/voices/{voice_id}", headers=HEADERS, timeout=30)
    if not r.ok and "voice_not_found" in r.text:
        return False
    _check(r)
    return True


def add_library_voice(voice_id: str, name: str) -> None:
    """Adds a Voice Library voice to My Voices (free, uses one voice slot); it keeps its voice id."""
    shared = _check(requests.get(f"{BASE}/v1/shared-voices", headers=HEADERS, timeout=30,
                                 params={"search": voice_id, "page_size": 10})).json()["voices"]
    owner = next(v["public_owner_id"] for v in shared if v["voice_id"] == voice_id)
    added = _check(requests.post(f"{BASE}/v1/voices/add/{owner}/{voice_id}", headers=HEADERS, timeout=30,
                                 json={"new_name": name})).json()
    if added.get("voice_id") != voice_id:
        raise RuntimeError(f"ElevenLabs added {name} as {added.get('voice_id')}, not {voice_id}")


def _header_credits(r: requests.Response) -> float | None:
    for name in ("character-cost", "x-character-count", "x-credits-used"):
        if name in r.headers:
            try:
                return float(r.headers[name])
            except ValueError:
                pass
    return None


def tts(text: str, voice_id: str, out_mp3: Path, *, model_id: str, job: str, asset: str,
        voice_settings: dict | None = None, previous_text: str | None = None,
        next_text: str | None = None, seed: int | None = None,
        output_format: str = "mp3_44100_192") -> dict:
    """Speech + character timings. Writes <out>.mp3 and <out>.alignment.json."""
    body = {"text": text, "model_id": model_id}
    if voice_settings:
        body["voice_settings"] = voice_settings
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    if seed is not None:
        body["seed"] = seed
    r = requests.post(f"{BASE}/v1/text-to-speech/{voice_id}/with-timestamps",
                      params={"output_format": output_format}, headers=HEADERS, json=body, timeout=300)
    if r.status_code in (400, 403) and output_format != "mp3_44100_128" and "output_format" in r.text:
        return tts(text, voice_id, out_mp3, model_id=model_id, job=job, asset=asset, voice_settings=voice_settings,
                   previous_text=previous_text, next_text=next_text, seed=seed, output_format="mp3_44100_128")
    _check(r)
    data = r.json()
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_mp3.write_bytes(base64.b64decode(data["audio_base64"]))
    alignment = {"text": text, "alignment": data.get("alignment"), "normalized_alignment": data.get("normalized_alignment")}
    out_mp3.with_suffix(".alignment.json").write_text(json.dumps(alignment, ensure_ascii=False), encoding="utf-8")

    header = _header_credits(r)
    credits = header if header is not None else len(text) * model_multiplier(model_id)
    ledger.record(provider="elevenlabs", operation="tts", model=model_id, units=credits, unit="credits",
                  cost_usd=credits * PLAN_USD_PER_CREDIT, cost_basis="credits", job=job, asset=asset,
                  request_id=r.headers.get("request-id"),
                  extra={"voice_id": voice_id, "chars": len(text), "credits_from_header": header is not None,
                         "output_format": output_format})
    return {"audio": out_mp3, "alignment": alignment, "headers": dict(r.headers), "credits": credits}


def sound_effect(prompt: str, out_mp3: Path, *, seconds: float, job: str, asset: str,
                 prompt_influence: float = 0.5, model_id: str = "eleven_text_to_sound_v2") -> Path:
    r = _check(requests.post(f"{BASE}/v1/sound-generation", headers=HEADERS, timeout=300,
                             json={"text": prompt, "duration_seconds": seconds,
                                   "prompt_influence": prompt_influence, "model_id": model_id}))
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_mp3.write_bytes(r.content)
    header = _header_credits(r)
    # Sound effects bill 40 credits per second when the duration is set (ElevenLabs pricing page).
    credits = header if header is not None else 40 * seconds
    ledger.record(provider="elevenlabs", operation="sfx", model=model_id, units=credits, unit="credits",
                  cost_usd=credits * PLAN_USD_PER_CREDIT, cost_basis="credits", job=job, asset=asset,
                  request_id=r.headers.get("request-id"),
                  extra={"prompt": prompt, "seconds": seconds, "credits_from_header": header is not None})
    return out_mp3


def music(prompt: str, out_mp3: Path, *, seconds: float, job: str, asset: str,
          model_id: str = "music_v1", composition_plan: dict | None = None,
          force_instrumental: bool = False) -> Path:
    """Compose a bed. Models: music_v1, music_v2, music_v2_5 (v2 and later always hold a composition plan's section
    durations). `force_instrumental` (prompt only) guarantees no vocals."""
    body: dict = {"model_id": model_id}
    if composition_plan:
        body["composition_plan"] = composition_plan
    else:
        body["prompt"] = prompt
        body["music_length_ms"] = int(seconds * 1000)
        if force_instrumental:
            body["force_instrumental"] = True
    r = _check(requests.post(f"{BASE}/v1/music", headers=HEADERS, json=body, timeout=600,
                             params={"output_format": "mp3_44100_192"}))
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_mp3.write_bytes(r.content)
    header = _header_credits(r)
    # The music endpoint returns no cost header; fall back to the published 900 credits per minute.
    credits = header if header is not None else 900 * seconds / 60
    ledger.record(provider="elevenlabs", operation="music", model=model_id, units=credits, unit="credits",
                  cost_usd=credits * PLAN_USD_PER_CREDIT, cost_basis="credits" if header is not None else "estimate",
                  job=job, asset=asset, request_id=r.headers.get("request-id"),
                  extra={"prompt": prompt, "seconds": seconds, "composition_plan": composition_plan is not None})
    return out_mp3
