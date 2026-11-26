"""Generates an act's music bed and sound effects from a spec file, logged to the cost ledger.

    python -m pipeline.audio_assets work/act1/audio.json --dry-run
    python -m pipeline.audio_assets work/act1/audio.json            # skips files that already exist
    python -m pipeline.audio_assets work/act1/audio.json --force

Spec (see work/act1/audio.json for the demo act's example spec):

    {"job": "act1",
     "music": {"prompt": "...", "seconds": 46},
     "sfx": {"impact": {"prompt": "...", "seconds": 2.0}, ...}}

Outputs: studio/public/<job>/music.mp3 and studio/public/<job>/sfx/<name>.mp3.
Make the bed at least 2 s longer than the longest voice version of the act (AUD-1).
"""
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import eleven
from .env import ROOT


# House effects measure about −20 to −40 dB mean (volumedetect). The chips reel's "current" hum came out at −4 dB mean,
# 25 dB above the rest, and was the loudest sound in the mix under any sane volume (whole-cut critic): flag it at once.
LOUD_MEAN_DB = -15.0


def mean_db(path: Path) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"mean_volume: (-?[0-9.]+) dB", err)
    return float(m.group(1)) if m else float("nan")


def run(spec_path: str, dry_run: bool = False, force: bool = False) -> None:
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    job = spec["job"]
    public = ROOT / "studio" / "public" / job
    tasks = []
    # "music" is the bed; "music_extra" holds other takes by file name (an A/B of models or prompts for the user's ear).
    # Optional keys: "model" (music_v1 | music_v2 | music_v2_5), "force_instrumental", "composition_plan" (its
    # sections' duration_ms sum to the length; v2 and later always hold them).
    beds = {"music": spec["music"]} if "music" in spec else {}
    beds.update(spec.get("music_extra", {}))
    for fname, m in beds.items():
        out = public / f"{fname}.mp3"
        if force or not out.exists():
            tasks.append(("music", out, m, 900 * m["seconds"] / 60))
    for name, s in spec.get("sfx", {}).items():
        out = public / "sfx" / f"{name}.mp3"
        if force or not out.exists():
            tasks.append((name, out, s, 40 * s["seconds"]))  # upper bound; billed sfx have been far cheaper
    # ElevenLabs sound generation accepts 0.5–30 s; a 0.4 s "tick" failed mid-run (L-044), so the dry run checks it.
    bad = [f"{name} ({s['seconds']} s)" for name, _, s, _ in tasks if name != "music" and not 0.5 <= s["seconds"] <= 30]
    if bad:
        raise SystemExit("sound effects must be 0.5–30 s long: " + ", ".join(bad))
    est = sum(t[3] for t in tasks) * eleven.PLAN_USD_PER_CREDIT
    for name, out, s, credits in tasks:
        label = f"{name} {s.get('model', 'music_v1')}" if name == "music" else name
        print(f"{label:<12} {s['seconds']:>5}s  ≤{credits:>6.0f} credits  → {out.relative_to(ROOT)}")
    print(f"{len(tasks)} to generate, ≤ ${est:.2f} estimated")
    if dry_run or not tasks:
        return

    def make(t):
        name, out, s, _ = t
        if name == "music":
            eleven.music(s.get("prompt", ""), out, seconds=s["seconds"], job=job, asset=out.stem,
                         model_id=s.get("model", "music_v1"), composition_plan=s.get("composition_plan"),
                         force_instrumental=s.get("force_instrumental", False))
        else:
            eleven.sound_effect(s["prompt"], out, seconds=s["seconds"], job=job, asset=f"sfx-{name}")
        return name

    with ThreadPoolExecutor(3) as ex:  # ElevenLabs allows 3 concurrent requests on this plan
        for name in ex.map(make, tasks):
            if name == "music":
                print("ok music  (profile each bed: python -m pipeline.music_level <bed> --profile, AUD-1)")
                continue
            db = mean_db(public / "sfx" / f"{name}.mp3")
            warn = f"  LOUD: bring it down ~{db + 28:.0f} dB (ffmpeg -af volume=-{db + 28:.0f}dB) before placing it" if db > LOUD_MEAN_DB else ""
            print(f"ok {name}  mean {db:.1f} dB{warn}")


if __name__ == "__main__":
    run(sys.argv[1], dry_run="--dry-run" in sys.argv, force="--force" in sys.argv)
