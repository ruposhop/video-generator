"""Generates AI shots from a spec file: start frame (image model) → image-to-video, logged to the cost ledger.

    python -m pipeline.shot work/act1/shots.json --dry-run      # show what would run and the estimated cost
    python -m pipeline.shot work/act1/shots.json --only desk    # run one shot
    python -m pipeline.shot work/act1/shots.json --force        # regenerate even if outputs exist
    python -m pipeline.shot work/act1/shots.json --image-only   # start frames only (Gate 2 style stills)

Spec (see work/act1/shots.json for the demo act's example shot):

    {"job": "act1",
     "shots": [{"id": "tunnel",
                "image": {"endpoint": "...text-to-image", "prompt": "...", "params": {...}},
                "video": {"endpoint": "...image-to-video", "image_key": "image_url", "seconds": 8,
                          "prompt": "...", "params": {"aspect_ratio": "9:16", "resolution": "1080p", "duration": 8}}}]}

Outputs: start frame → work/<job>/shots/<id>-start.png; clip → studio/public/<job>/<id>.mp4.
An existing start frame is reused unless --force, so a video retake doesn't pay for a new image.
Several shots in one spec generate at the same time (3 at a time); each shot's start frame → clip stays in order.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import fal
from .env import ROOT


SHOT_CONCURRENCY = 3  # independent shots generate at the same time; each shot's image → video stays in order


def _shot(shot: dict, job: str, dry_run: bool, force: bool, image_only: bool) -> tuple[float, list[str]]:
    """One shot: start frame then clip. Returns its estimated cost and its log lines (printed together)."""
    out, total = [], 0.0
    start = ROOT / "work" / job / "shots" / f"{shot['id']}-start.png"
    clip = ROOT / "studio" / "public" / job / f"{shot['id']}.mp4"
    img, vid = shot.get("image"), shot["video"]
    steps = []
    if img and (force or not start.exists()):
        steps.append(("image", img, None))
    if not image_only and (force or not clip.exists()):
        steps.append(("video", vid, vid.get("seconds") or vid["params"].get("duration")))
    for kind, s, secs in steps:
        cost, units, unit, how = fal.estimate(s["endpoint"], s.get("params", {}), secs)
        total += cost
        out.append(f"[{shot['id']}] {kind}: {s['endpoint']} ≈ ${cost:.2f} ({how})")
        if dry_run:
            continue
        if kind == "image":
            r = fal.run(s["endpoint"], {"prompt": s["prompt"], **s.get("params", {})}, job=job, asset=f"{shot['id']}-start")
            fal.download(r["images"][0]["url"], start)
            out.append(f"   start frame → {start.relative_to(ROOT)} ({r['_elapsed_s']} s)")
        else:
            if not start.exists():
                raise SystemExit(f"[{shot['id']}] no start frame at {start}")
            payload = {vid.get("image_key", "image_url"): fal.data_uri(start), "prompt": s["prompt"], **s.get("params", {})}
            r = fal.run(s["endpoint"], payload, job=job, asset=f"{shot['id']}-video", billed_units=secs)
            video = r.get("video") or (r.get("videos") or [{}])[0]
            fal.download(video["url"], clip)
            out.append(f"   clip → {clip.relative_to(ROOT)} ({r['_elapsed_s']} s)")
    if not steps:
        out.append(f"[{shot['id']}] outputs exist; use --force to regenerate")
    return total, out


def run(spec_path: str, only: str | None = None, dry_run: bool = False, force: bool = False,
        image_only: bool = False) -> None:
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    job = spec["job"]
    shots = [s for s in spec["shots"] if not only or s["id"] == only]
    total = 0.0

    def report(cost: float, lines: list[str]) -> None:
        nonlocal total
        total += cost
        for line in lines:
            print(line, flush=True)

    if dry_run or len(shots) < 2:
        for s in shots:
            report(*_shot(s, job, dry_run, force, image_only))
    else:
        # Lossless: each shot sends the same requests it would send alone; only the waiting overlaps.
        with ThreadPoolExecutor(SHOT_CONCURRENCY) as ex:
            for f in as_completed([ex.submit(_shot, s, job, dry_run, force, image_only) for s in shots]):
                report(*f.result())
    print(f"{'estimated' if dry_run else 'logged'} total ≈ ${total:.2f}")


if __name__ == "__main__":
    args = sys.argv[1:]
    only = args[args.index("--only") + 1] if "--only" in args else None
    run(args[0], only=only, dry_run="--dry-run" in args, force="--force" in args, image_only="--image-only" in args)
