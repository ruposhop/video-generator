"""Records one voice reading an act's audition paragraph, beside the takes already there, and listens back to all.

    python -m pipeline.audition act1 faraon --dry-run   # what would be sent, what it should cost, library status
    python -m pipeline.audition act1 faraon             # add to My Voices if needed, record, listen back

Reads `work/<act>/auditions/expected.txt` (spoken text, no markup) and writes `<voice>.mp3` with the voice's
settings from `voices.py` and the house seed (NAR-1). Every take in the folder is then transcribed (NAR-6) so the
user hears them with duration, pace and transcript match side by side; which voice wins is the user's ear.
"""
import json
import sys

from . import eleven, qa_audio
from .env import ROOT
from .voices import MODEL, VOICES

SEED = 1234


def billed_rate(model: str) -> float | None:
    """Credits per character ElevenLabs has actually billed on this model (the header), from the ledger."""
    credits = chars = 0
    for line in (ROOT / "costs" / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        extra = r.get("extra", {})
        if r.get("operation") == "tts" and r.get("model") == model and extra.get("credits_from_header"):
            credits += r["units"]
            chars += extra["chars"]
    return credits / chars if chars else None


def main(act: str, voice: str, dry_run: bool) -> None:
    v = VOICES[voice]
    folder = ROOT / "work" / act / "auditions"
    text = (folder / "expected.txt").read_text(encoding="utf-8").strip()
    usd = eleven.PLAN_USD_PER_CREDIT
    listed = len(text) * eleven.model_multiplier(MODEL)
    rate = billed_rate(MODEL)
    print(f"{v['label']} ({v['id']}) · {MODEL} · {v['settings']} · seed {SEED}")
    print(f"{len(text)} characters -> {folder.relative_to(ROOT) / f'{voice}.mp3'}")
    print(f"cost: {listed:.0f} credits at list (${listed * usd:.3f})"
          + (f"; ~{len(text) * rate:.0f} at the {rate:.2f} credits/char billed so far (${len(text) * rate * usd:.3f})"
             if rate else ""))
    in_lib = eleven.in_library(v["id"])
    print("My Voices: present" if in_lib else "My Voices: not added yet; the run adds it (free, one voice slot)")
    if dry_run:
        return
    if not in_lib:
        eleven.add_library_voice(v["id"], v["label"].split(" · ")[0])
        print("added to My Voices")
    res = eleven.tts(text, v["id"], folder / f"{voice}.mp3", model_id=MODEL, job=act, asset=f"audition-{voice}",
                     voice_settings=v["settings"], seed=SEED)
    print(f"billed {res['credits']:.0f} credits (${res['credits'] * usd:.3f}), logged to costs/ledger.jsonl")
    for mp3 in sorted(folder.glob("*.mp3")):
        r = qa_audio.check(mp3, text)
        print(f"\n== {r['audio']}  {r['duration_s']}s  {r['words_per_min']} wpm  match={r['match']}")
        for i in r["issues"]:
            print("   ", i)
        print("    pauses:", r["longest_pauses"])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0], args[1], "--dry-run" in sys.argv)
