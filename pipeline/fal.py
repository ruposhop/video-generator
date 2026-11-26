"""fal.ai client: queue a request, wait, download outputs, log the cost.

The API key cannot read fal's billing feed (that needs an ADMIN-scope key), so a
call is logged as an estimate, in this order of preference:
  1. a per-second rate measured from fal's own bill for that model and resolution
     (CALIBRATED_USD_PER_SECOND / CALIBRATED_USD_PER_CALL);
  2. presenter models billed per second of audio (PER_SECOND_LIST): list price x seconds, which may run low at 1080p
     until a bill calibrates them (their historical average per call reflects other users' clip lengths);
  3. otherwise the larger of list price x units and fal's historical average per call.
fal's list price is the base-resolution rate: on 17 Oct 2026, 1080p and 2K video
billed 2.6-5x the list price, which is why (3) never trusts it alone.
With `FAL_ADMIN` in .env, `python -m pipeline.fal reconcile` swaps estimates for billed amounts.
"""
import base64
import json
import mimetypes
import sys
import time
from pathlib import Path

import requests

from . import ledger
from .env import FAL_ADMIN, FAL_KEY

AUTH = {"Authorization": f"Key {FAL_KEY}"}
QUEUE = "https://queue.fal.run"
PLATFORM = "https://api.fal.ai/v1"

# Measured from fal's usage dashboard (17 Oct 2026): billed USD / seconds requested.
CALIBRATED_USD_PER_SECOND = {
    ("google/gemini-omni-flash/v1.1/image-to-video", "1080p"): 1.21 / 8,
    ("alibaba/wan-3.0/image-to-video", "1080p"): 1.60 / 8,
    ("minimax/h3/image-to-video", "2K"): 0.78 / 6,
}
CALIBRATED_USD_PER_CALL = {
    "openai/gpt-image-2.5/sunburst/text-to-image": 0.03,
    "google/nano-banana-2.1": 0.07,
}
# Billed per second of the audio sent (presenter models, pipeline.avatar): fal's historical average per call reflects
# other users' clip lengths, so these use list price x seconds until a bill calibrates them (COST-3).
PER_SECOND_LIST = {
    "fal-ai/heygen/avatar4/image-to-video", "bytedance/omnihuman/v2", "minimax/h3-max/lip-sync/image-to-video",
    "fal-ai/kling-video/ai-avatar/v2/pro", "fal-ai/kling-video/ai-avatar/v2/standard", "veed/fabric-1.0",
    "fal-ai/sync-lipsync/v3/image-to-video", "bria/video/background-removal/v3",
}


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def upload(path: Path) -> str:
    """Puts a local file on fal's CDN and returns its URL. Partner endpoints (HeyGen, MiniMax) want a URL, not a data URI."""
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    r = requests.post("https://rest.alpha.fal.ai/storage/upload/initiate", params={"storage_type": "fal-cdn-v3"},
                      headers=AUTH, json={"content_type": mime, "file_name": path.name}, timeout=60)
    r.raise_for_status()
    j = r.json()
    requests.put(j["upload_url"], data=path.read_bytes(), headers={"Content-Type": mime}, timeout=300).raise_for_status()
    return j["file_url"]


def unit_price(endpoint: str) -> tuple[float, str]:
    r = requests.get(f"{PLATFORM}/models/pricing", params={"endpoint_id": endpoint}, headers=AUTH, timeout=30)
    r.raise_for_status()
    p = r.json()["prices"][0]
    return float(p["unit_price"]), p["unit"]


def historical_call_price(endpoint: str) -> float:
    r = requests.post(f"{PLATFORM}/models/pricing/estimate", headers=AUTH, timeout=30,
                      json={"estimate_type": "historical_api_price", "endpoints": {endpoint: {"call_quantity": 1}}})
    r.raise_for_status()
    return float(r.json()["total_cost"])


def run(endpoint: str, payload: dict, *, job: str, asset: str, billed_units: float | None = None,
        poll_s: float = 4.0, timeout_s: float = 1200) -> dict:
    """Runs a queued request and returns the result JSON (with `_request_id`, `_elapsed_s`)."""
    t0 = time.time()
    sub = requests.post(f"{QUEUE}/{endpoint}", headers=AUTH, json=payload, timeout=120)
    if not sub.ok:
        raise RuntimeError(f"fal submit {sub.status_code}: {sub.text[:500]}")
    s = sub.json()
    rid, status_url, response_url = s["request_id"], s["status_url"], s["response_url"]
    while True:
        st = requests.get(status_url, headers=AUTH, timeout=60).json()
        if st.get("status") == "COMPLETED":
            break
        if st.get("status") in ("FAILED", "ERROR") or time.time() - t0 > timeout_s:
            raise RuntimeError(f"fal {endpoint} {rid}: {st}")
        time.sleep(poll_s)
    res = requests.get(response_url, headers=AUTH, timeout=120)
    if not res.ok:
        raise RuntimeError(f"fal result {res.status_code}: {res.text[:500]}")
    out = res.json()
    elapsed = round(time.time() - t0, 1)

    cost, units, unit_label, basis_note = estimate(endpoint, payload, billed_units)
    ledger.record(provider="fal", operation="generate", model=endpoint, units=units, unit=unit_label,
                  cost_usd=cost, cost_basis="estimate", job=job, asset=asset, request_id=rid,
                  extra={"price": basis_note, "elapsed_s": elapsed, "resolution": payload.get("resolution")})
    out["_request_id"], out["_elapsed_s"] = rid, elapsed
    return out


def estimate(endpoint: str, payload: dict, billed_units: float | None) -> tuple[float, float, str, str]:
    """Best available pre-bill cost: (usd, units, unit label, how it was worked out)."""
    seconds = billed_units if billed_units is not None else payload.get("duration")
    rate = CALIBRATED_USD_PER_SECOND.get((endpoint, payload.get("resolution")))
    if rate is not None and seconds:
        return rate * float(seconds), float(seconds), "seconds", f"calibrated {rate:.3f} USD/s from fal bill"
    if endpoint in CALIBRATED_USD_PER_CALL:
        return CALIBRATED_USD_PER_CALL[endpoint], 1, "calls", "calibrated per call from fal bill"
    price, unit = unit_price(endpoint)
    if endpoint in PER_SECOND_LIST and billed_units is not None:
        units = float(billed_units) / (60 if unit == "minutes" else 1)
        return price * units, units, unit, f"list {price} USD/{unit}; check the bill (COST-3)"
    historical = historical_call_price(endpoint)
    if unit == "units":  # pass-through billing: only the historical average is meaningful
        return historical, 1, "calls", "fal historical avg per call"
    units = float(billed_units if billed_units is not None else 1)
    if unit == "minutes" and billed_units is not None:  # callers pass seconds (sync-3 lists $/minute)
        units = units / 60
    listed = price * units
    if historical > listed:
        return historical, units, unit, f"fal historical avg per call ({listed:.3f} at list {price} USD/{unit})"
    return listed, units, unit, f"list {price} USD/{unit}"


def reconcile(job: str | None = None) -> int:
    """With an ADMIN-scope key, replace logged estimates with fal's billed amounts. Returns rows updated."""
    if not FAL_ADMIN:
        raise SystemExit("Add an ADMIN-scope fal key to .env as FAL_ADMIN to read billing events.")
    rows = ledger.entries()
    pending = [r for r in rows if r["provider"] == "fal" and r["cost_basis"] == "estimate"
               and r.get("request_id") and (job is None or r["job"] == job)]
    if not pending:
        return 0
    billed: dict[str, float] = {}
    for i in range(0, len(pending), 50):
        ids = ",".join(r["request_id"] for r in pending[i:i + 50])
        resp = requests.get(f"{PLATFORM}/models/billing-events", headers={"Authorization": f"Key {FAL_ADMIN}"},
                            params={"request_id": ids, "start": "2026-01-01", "limit": 100}, timeout=60)
        resp.raise_for_status()
        for ev in resp.json().get("billing_events", resp.json().get("items", [])):
            billed[ev["request_id"]] = billed.get(ev["request_id"], 0.0) + float(ev.get("cost_total", 0))
    updated = 0
    for r in rows:
        if r.get("request_id") in billed and r["cost_basis"] == "estimate":
            r.setdefault("extra", {})["estimate_was"] = r["cost_usd"]
            r["cost_usd"], r["cost_basis"] = round(billed[r["request_id"]], 5), "billed"
            updated += 1
    ledger.LEDGER.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return updated


def download(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        with dest.open("wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)
    return dest


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "reconcile":
        print(f"{reconcile(sys.argv[2] if len(sys.argv) > 2 else None)} ledger rows now show billed amounts")
