"""Presenter (playbook/05c-presenter.md): one designed character who says our own narration on screen, part of the time
(the hook, a transition or two, the close), keyed so b-roll and code sit behind him.

    python -m pipeline.avatar portrait <looks.json> [--only <tag>] [--dry-run]   # candidates → work/presenter/candidates/
    python -m pipeline.avatar pick <candidate.png> [--name "<name>"]            # the character → brand/presenter/
    python -m pipeline.avatar make <video> [--only <id>] [--dry-run] [--force]  # segments in work/<video>/presenter.json
    python -m pipeline.avatar key <clip.mp4> <out.webm> [--bria]               # green → alpha (local; --bria: fal, paid)
    python -m pipeline.avatar check <video>                                    # each segment still matches its narration
    python -m pipeline.avatar trial <act> "<from>" "<to>" --models <a,b,…> [--portrait <png>] [--tag <t>] [--dry-run]
    python -m pipeline.avatar grid <tag> --models <a,b,…> [--portrait <png>]    # a trial's takes side by side again

Spec (work/<video>/presenter.json):

    {"video": "lula3", "model": "heygen",
     "segments": [{"id": "hook", "act": "lula3-act1", "from": "En", "to": "otras?", "why": "the hook's question"}]}

`from` and `to` are words of the act's timeline, matched like `at()` (`"nth"` / `"nth_to"` pick a later occurrence).
A segment cuts the act's own narration WAV between those words, with up to PRE / POST seconds of the quiet around them
(never into a neighbouring word), sends it with the portrait to the model, keys the green out and writes:
  work/<video>/presenter/<id>.wav, <id>.mp4       the audio slice and the model's clip (not versioned)
  studio/public/<video>/presenter/<id>.webm       VP9 with alpha, for <Presenter>
  studio/src/data/<video>.presenter.json           {id: {act, file, start, dur, from, to, audio, offset}}: `start` is
                                                   the act second the slice was cut from; `offset`, how late the
                                                   model's lips run against it (measured; <Presenter> trims it)
A segment is generated from the final narration: re-recording, re-timing or a tempo change inside it means generating it
again (`check` says which). Pauses changed elsewhere in the act only move it, and `make` re-places it for free.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from . import fal
from .env import ROOT

PRESENTER = ROOT / "brand" / "presenter"
PORTRAIT_ENDPOINT = "google/nano-banana-2.1"
PORTRAIT_PARAMS = {"aspect_ratio": "9:16", "resolution": "2K", "output_format": "png", "num_images": 1}
# One frame for every candidate, so they differ only in the person (looks.json supplies {look}).
FRAME = ("Photorealistic studio portrait for a vertical 9:16 video: a medium close-up from mid-chest up, the person "
         "centred, the top of the head about 12% below the top edge, eyes on the camera. {look}. Relaxed, warm, "
         "confident expression, lips gently closed. Arms relaxed and both hands fully out of frame. A large soft key "
         "light from the front-left, a soft fill and a subtle white rim light on the hair and shoulders. Background: a "
         "perfectly flat, evenly lit chroma-key green wall (#00B140) with no texture, gradient, shadow or vignette, and "
         "no green reflected on the skin, hair or clothes. Natural skin texture, sharp focus on the eyes, 85 mm lens "
         "look, true-to-life colour. No text, no logos, no jewellery, no microphone, no props.")
# Scene direction for the models that take a prompt: the presenter's manner, never what he says.
MANNER = ("A finance presenter speaks straight to the camera with calm, natural head movement, small nods and subtle "
          "expressions. Locked-off camera, no zoom. His hands stay out of frame. The flat green background stays "
          "unchanged.")
# Presenter models on fal (list prices 2026-10-27). min_s: shortest audio the endpoint accepts (shorter slices are
# padded with silence and the clip trimmed back).
MODELS = {
    "heygen": {"endpoint": "fal-ai/heygen/avatar4/image-to-video", "min_s": 1,
               "params": {"aspect_ratio": "9:16", "resolution": "1080p", "talking_style": "expressive"}},
    "heygen-stable": {"endpoint": "fal-ai/heygen/avatar4/image-to-video", "min_s": 1,
                      "params": {"aspect_ratio": "9:16", "resolution": "1080p", "talking_style": "stable"}},
    "omnihuman": {"endpoint": "bytedance/omnihuman/v2", "min_s": 4, "params": {"prompt": MANNER}},
    "minimax": {"endpoint": "minimax/h3-max/lip-sync/image-to-video", "min_s": 5,
                "params": {"resolution": "1080P", "enable_transcription": True}},
    "kling-pro": {"endpoint": "fal-ai/kling-video/ai-avatar/v2/pro", "min_s": 2, "params": {"prompt": MANNER}},
    "kling": {"endpoint": "fal-ai/kling-video/ai-avatar/v2/standard", "min_s": 2, "params": {"prompt": MANNER}},
    "fabric": {"endpoint": "veed/fabric-1.0", "min_s": 1, "params": {"resolution": "720p"}},
    "sync": {"endpoint": "fal-ai/sync-lipsync/v3/image-to-video", "min_s": 1, "params": {}},
}
DEFAULT_MODEL = "heygen"  # PRE-4 scorecard top row
BRIA_VIDEO = "bria/video/background-removal/v3"
PRE, POST = 0.30, 0.40  # quiet kept before the first word and after the last: the entrance and exit play over it
CONCURRENCY = 3


# ---------- narration slices ----------

def _norm(s: str) -> str:
    """Same loose match as `at()` in studio/src/lib/timeline.ts."""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r",$", "", re.sub(r"[^a-z0-9%,]", "", s))


def _timeline(act: str, voice: str | None) -> dict:
    data = ROOT / "studio" / "src" / "data"
    hits = sorted(data.glob(f"{act}.timeline.{voice or '*'}.json"))
    if len(hits) != 1:
        raise SystemExit(f"{act}: {len(hits)} timelines match {[h.name for h in hits]}; set \"voice\" in the spec")
    return json.loads(hits[0].read_text(encoding="utf-8"))


def _find(words: list[dict], text: str, nth: int) -> int:
    hits = [w["i"] for w in words if _norm(w["text"]) == _norm(text)]
    if nth >= len(hits):
        raise SystemExit(f"word {text!r} (occurrence {nth}) is not in the timeline")
    return hits[nth]


def _words_sha(path: Path, a: float, b: float) -> str:
    """Hash of the narration from the first word's start to the last word's end, read from the act's own WAV at absolute
    positions: the quiet around the words follows the neighbouring pauses, and a moved pause must not look like new words."""
    with wave.open(str(path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        i, j = max(0, round(a * sr)), min(n, round(b * sr))
        w.setpos(i)
        return hashlib.sha256(w.readframes(j - i)).hexdigest()[:16]


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def slice_audio(act: str, frm: str, to: str, dest: Path, nth: int = 0, nth_to: int = 0,
                voice: str | None = None) -> dict:
    """Cuts the act's narration between two words (and the quiet around them) into `dest`. Returns where it sits:
    `start`/`dur` of the slice, `lead` (slice start → first word), `speech` (first word start, last word end), `until`
    (the next word's start, where his last subtitle stops holding) and `audio`, the hash of the words alone."""
    tl = _timeline(act, voice)
    words = tl["words"]
    i0, i1 = _find(words, frm, nth), _find(words, to, nth_to)
    if i1 < i0:
        raise SystemExit(f"{act}: {to!r} comes before {frm!r}")
    if len(tl["vo"]) != 1 or tl["vo"][0]["at"] != 0 or tl["vo"][0].get("from", 0) != 0:
        raise SystemExit(f"{act}: expected one narration file playing from 0 (NAR-13)")
    prev_end = words[i0 - 1]["end"] if i0 > 0 else 0.0
    next_start = words[i1 + 1]["start"] if i1 + 1 < len(words) else tl["duration"]
    start = round(max(words[i0]["start"] - PRE, min(prev_end + 0.03, words[i0]["start"]), 0.0), 3)
    end = round(min(words[i1]["end"] + POST, max(next_start - 0.03, words[i1]["end"]), tl["duration"]), 3)
    src = ROOT / "studio" / "public" / tl["vo"][0]["src"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(src),
                    "-c:a", "pcm_s16le", str(dest)], check=True)
    return {"act": act, "from": words[i0]["text"], "to": words[i1]["text"], "start": start,
            "dur": round(end - start, 3), "lead": round(words[i0]["start"] - start, 3),
            "speech": [words[i0]["start"], words[i1]["end"]], "until": round(next_start, 3),
            "audio": _words_sha(src, words[i0]["start"], words[i1]["end"])}


def _padded(wav: Path, dur: float, min_s: float) -> tuple[Path, float]:
    """The slice as sent: silence added at the end up to the model's minimum (the clip is trimmed back)."""
    if dur >= min_s:
        return wav, dur
    out = wav.with_name(f"{wav.stem}-pad{min_s:g}.wav")  # per minimum: trial pads one slice for several models at once
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-af", f"apad=whole_dur={min_s}", str(out)], check=True)
    return out, min_s


# ---------- generation and keying ----------

_URLS: dict[Path, str] = {}


def _url(path: Path) -> str:
    if path not in _URLS:
        _URLS[path] = fal.upload(path)
    return _URLS[path]


def generate(model: str, portrait: Path, wav: Path, dur: float, dest: Path, *, job: str, asset: str) -> dict:
    m = MODELS[model]
    sent, secs = _padded(wav, dur, m["min_s"])
    payload = {"image_url": _url(portrait), "audio_url": fal.upload(sent), **m["params"]}
    r = fal.run(m["endpoint"], payload, job=job, asset=asset, billed_units=secs)
    video = r.get("video") or (r.get("videos") or [{}])[0]
    raw = dest.with_name(dest.stem + "-raw.mp4") if secs > dur else dest
    fal.download(video["url"], raw)
    if raw != dest:  # trim the padding back off
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-t", f"{dur:.3f}", "-c:v", "libx264",
                        "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", str(dest)], check=True)
    return {"elapsed_s": r["_elapsed_s"], "request_id": r["_request_id"]}


def _probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"width": s["width"], "height": s["height"], "fps": round(int(num) / int(den), 3),
            "duration": round(float(j["format"]["duration"]), 3)}


def _pcm(path: Path, sr: int = 16000):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def offset(clip: Path, wav: Path) -> float:
    """Seconds the clip's own sound runs late against the slice we sent (cross-correlation). The models return the
    audio muxed in sync with the lips, so this is how late the lips are; `make` records it and <Presenter> trims it."""
    import numpy as np
    x, ref = _pcm(clip), _pcm(wav)
    n = 1 << int(np.ceil(np.log2(len(ref) + len(x))))
    c = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(ref, n)), n)
    lag = int(np.argmax(c))
    return round((lag - n if lag > n // 2 else lag) / 16000, 3)


def backdrop(clip: Path) -> tuple[int, int, int]:
    """The backdrop's colour, averaged from the first frame's top corners (the model may shift the green)."""
    px = []
    for x in (0.03, 0.91):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vframes", "1", "-vf",
                              f"crop=iw*0.06:ih*0.04:iw*{x}:ih*0.02,scale=1:1:flags=area", "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        px.append(raw[:3])
    r, g, b = (sum(p[i] for p in px) // len(px) for i in range(3))
    return r, g, b


def _pads(clip: Path, bg: tuple[int, int, int]) -> tuple[int, int, int]:
    """Letterbox strips (left, right, top) to crop before keying: HeyGen pads its frame with 4 px of white at the
    sides, which no green key removes. A strip is a uniform line beside the backdrop that isn't the backdrop."""
    import numpy as np
    p = _probe(clip)
    w, h = p["width"], p["height"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(clip), "-vframes", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(float)
    ref = np.array(bg, float)

    def strip(lines) -> int:
        n = 0
        for line in lines:  # each: the pixels of one edge column or row, in the backdrop-only top third
            if n >= 40 or np.abs(line - ref).sum(axis=1).mean() < 60 or line.std(axis=0).max() > 12:
                break
            n += 1
        return n + (n % 2)  # even, for 4:2:0 chroma

    band = slice(0, h // 3)
    return (strip(a[band, x] for x in range(w)), strip(a[band, w - 1 - x] for x in range(w)),
            strip(a[y, w // 4: 3 * w // 4] for y in range(h)))


def key(clip: Path, dest: Path, bria: bool = False, *, job: str = "presenter", asset: str = "key") -> Path:
    """Green → alpha as VP9 WebM (Remotion's <OffthreadVideo transparent>). Local chromakey by default; --bria uses
    fal's video background removal (paid per second) for clips whose backdrop isn't a clean green."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if bria:
        secs = _probe(clip)["duration"]
        left, right, top = _pads(clip, backdrop(clip))
        if left + right + top:  # letterbox strips aren't background to a matting model either
            cropped = clip.with_name(clip.stem + "-crop.mp4")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vf",
                            f"crop=iw-{left + right}:ih-{top}:{left}:{top}", "-c:v", "libx264", "-crf", "14",
                            "-pix_fmt", "yuv420p", "-an", str(cropped)], check=True)
            clip = cropped
        r = fal.run(BRIA_VIDEO, {"video_url": fal.upload(clip), "background_color": "Transparent",
                                 "output_container_and_codec": "webm_vp9", "preserve_audio": False},
                    job=job, asset=asset, billed_units=secs)
        fal.download(r["video"]["url"], dest)
        return dest
    # Colour-difference matte: how much green outweighs the larger of red and blue. ffmpeg's chromakey works on chroma
    # alone and turned the light-blue shirt half see-through; this keeps blues, greys and skin solid. The same
    # expression limits green to max(red, blue) everywhere (despill), so nothing green may be worn.
    r, g, b = backdrop(clip)
    d = g - max(r, b)
    if d < 30:
        raise SystemExit(f"{clip.name}: the backdrop reads #{r:02x}{g:02x}{b:02x}, not a clean green: use --bria")
    lo, hi = round(d * 0.3), round(d * 0.8)
    diff = "(g(X,Y)-max(r(X,Y),b(X,Y)))"
    left, right, top = _pads(clip, (r, g, b))
    trim = f"crop=iw-{left + right}:ih-{top}:{left}:{top}," if left + right + top else ""
    vf = (f"{trim}format=gbrap,geq=r='r(X,Y)':g='min(g(X,Y),max(r(X,Y),b(X,Y)))':b='b(X,Y)':"
          f"a='clip(255*({hi}-{diff})/{hi - lo},0,255)',format=yuva420p")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vf", vf, "-c:v", "libvpx-vp9", "-pix_fmt",
                    "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1", "-deadline", "good", "-cpu-used", "2",
                    "-auto-alt-ref", "0", "-an", str(dest)], check=True)
    return dest


# ---------- the character ----------

def portrait(looks_path: str, only: str | None = None, dry_run: bool = False) -> None:
    """Candidate portraits, one per look: work/presenter/candidates/<tag>.png (+ <tag>.json with the prompt)."""
    looks = json.loads(Path(looks_path).read_text(encoding="utf-8"))["looks"]
    looks = {t: l for t, l in looks.items() if not only or t == only}
    out_dir = ROOT / "work" / "presenter" / "candidates"
    cost, how = fal.estimate(PORTRAIT_ENDPOINT, PORTRAIT_PARAMS, None)[0::3]
    print(f"{len(looks)} portraits × ≈ ${cost:.2f} ({how})")
    if dry_run:
        return

    def one(tag: str, look: str) -> str:
        prompt = FRAME.format(look=look)
        r = fal.run(PORTRAIT_ENDPOINT, {"prompt": prompt, **PORTRAIT_PARAMS}, job="presenter", asset=f"portrait-{tag}")
        dest = fal.download(r["images"][0]["url"], out_dir / f"{tag}.png")
        (out_dir / f"{tag}.json").write_text(json.dumps({"look": look, "prompt": prompt, "endpoint": PORTRAIT_ENDPOINT,
                                                         "params": PORTRAIT_PARAMS, "seed": r.get("seed"),
                                                         "request_id": r["_request_id"]}, indent=2), encoding="utf-8")
        return f"[{tag}] → {dest.relative_to(ROOT)} ({r['_elapsed_s']} s)"

    with ThreadPoolExecutor(CONCURRENCY) as ex:
        for f in as_completed([ex.submit(one, t, l) for t, l in looks.items()]):
            print(f.result(), flush=True)


def pick(candidate: str, name: str | None = None) -> None:
    """Makes a candidate the presenter: brand/presenter/portrait.png and presenter.json (both versioned)."""
    src = Path(candidate)
    meta = src.with_suffix(".json")
    PRESENTER.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, PRESENTER / "portrait.png")
    sheet = {"name": name, "picked": date.today().isoformat(), "candidate": src.name, "voice": "faraon",
             **(json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {})}
    (PRESENTER / "presenter.json").write_text(json.dumps(sheet, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{name or 'the presenter (no name yet)'}: brand/presenter/portrait.png ({src.name})")


# ---------- a video's segments ----------

def _record_path(video: str) -> Path:
    return ROOT / "studio" / "src" / "data" / f"{video}.presenter.json"


def _load_record(video: str) -> dict:
    p = _record_path(video)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def make(video: str, only: str | None = None, dry_run: bool = False, force: bool = False) -> None:
    spec = json.loads((ROOT / "work" / video / "presenter.json").read_text(encoding="utf-8"))
    model = spec.get("model", DEFAULT_MODEL)
    portrait_png = ROOT / spec.get("portrait", "brand/presenter/portrait.png")
    if not portrait_png.exists():
        raise SystemExit(f"no portrait at {portrait_png.relative_to(ROOT)}: pick the presenter first")
    face = _file_sha(portrait_png)
    record = _load_record(video)
    work = ROOT / "work" / video / "presenter"
    todo = []
    for seg in spec["segments"]:
        if only and seg["id"] != only:
            continue
        s = slice_audio(seg["act"], seg["from"], seg["to"], work / f"{seg['id']}.wav", seg.get("nth", 0),
                        seg.get("nth_to", 0), spec.get("voice"))
        webm = ROOT / "studio" / "public" / video / "presenter" / f"{seg['id']}.webm"
        old = record.get(seg["id"], {})
        same = old.get("audio") == s["audio"] and old.get("model") == model and old.get("portrait") == face
        if not force and same and webm.exists():
            # Same words, face and model: keep the clip and its lead; only its place on the act's clock may move.
            placed = {**s, "start": round(s["speech"][0] - old["lead"], 3), "dur": old["dur"], "lead": old["lead"]}
            if placed["start"] != old.get("start"):
                print(f"[{seg['id']}] same words, moved {old.get('start')} → {placed['start']} s: re-placed, no new clip")
            else:
                print(f"[{seg['id']}] up to date (--force to generate again)")
            record[seg["id"]] = {**old, **placed}
            continue
        secs = max(s["dur"], MODELS[model]["min_s"])
        cost, how = fal.estimate(MODELS[model]["endpoint"], MODELS[model]["params"], secs)[0::3]
        print(f"[{seg['id']}] {s['act']} {s['from']} → {s['to']}: {s['dur']} s at {s['start']} s, {model} ≈ ${cost:.2f} ({how})")
        todo.append((seg, s, webm))
    if dry_run:
        return
    save = lambda: _record_path(video).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    save()  # re-placed segments

    def one(seg: dict, s: dict, webm: Path) -> tuple[str, dict, list[str]]:
        clip = work / f"{seg['id']}.mp4"
        info = generate(model, portrait_png, work / f"{seg['id']}.wav", s["dur"], clip, job=video,
                        asset=f"presenter-{seg['id']}")
        key(clip, webm, spec.get("key") == "bria", job=video, asset=f"presenter-{seg['id']}-key")
        p, k, late = _probe(clip), _probe(webm), offset(clip, work / f"{seg['id']}.wav")
        # Under 40 ms is the AAC encoder's priming (1024 samples at 48 kHz = 21 ms), not late lips: nothing to trim.
        entry = {**s, "file": f"{video}/presenter/{seg['id']}.webm", "model": model, "portrait": face,
                 "width": k["width"], "height": k["height"], "fps": p["fps"],  # the keyed size: letterbox strips cropped
                 "offset": late if abs(late) >= 0.04 else 0.0, "offset_measured": late}
        warn = f"  ! lips {late * 1000:+.0f} ms off the narration (recorded; <Presenter> corrects it)" if abs(late) >= 0.04 else ""
        return seg["id"], entry, [f"[{seg['id']}] {p['width']}x{p['height']} {p['fps']} fps, {info['elapsed_s']} s → "
                                  f"{webm.relative_to(ROOT)}{warn}"]

    failed = []
    with ThreadPoolExecutor(CONCURRENCY) as ex:
        futures = {ex.submit(one, *t): t[0]["id"] for t in todo}
        for f in as_completed(futures):
            try:
                sid, entry, lines = f.result()
            except (Exception, SystemExit) as e:  # one failure must not lose the segments already paid for
                failed.append(futures[f])
                print(f"[{futures[f]}] FAILED: {str(e)[:300]}", flush=True)
                continue
            record[sid] = entry
            save()  # after each segment, so a later failure keeps what was paid for
            print("\n".join(lines), flush=True)
    if failed:
        raise SystemExit(f"{len(failed)} segment(s) failed: {', '.join(failed)}; `make --only <id>` retries one")


def check(video: str) -> int:
    """OK when every segment's words still match the narration it was generated from, it sits where those words are now
    and its file exists."""
    spec = json.loads((ROOT / "work" / video / "presenter.json").read_text(encoding="utf-8"))
    record, errors = _load_record(video), 0
    tmp = ROOT / "work" / video / "presenter" / "_check.wav"
    for seg in spec["segments"]:
        r = record.get(seg["id"])
        s = slice_audio(seg["act"], seg["from"], seg["to"], tmp, seg.get("nth", 0), seg.get("nth_to", 0),
                        spec.get("voice"))
        at = round(s["speech"][0] - r.get("lead", s["lead"]), 3) if r else None
        problem = ("not generated" if not r else
                   "narration changed inside it: generate again (make --only)" if r["audio"] != s["audio"] else
                   f"moved {r['start']} → {at} s: run make to re-place (no cost)" if r["start"] != at else
                   "file missing" if not (ROOT / "studio" / "public" / r["file"]).exists() else None)
        errors += bool(problem)
        print(f"{'CHECK' if problem else 'OK':<6}{seg['id']}: {problem or r['file']}")
    tmp.unlink(missing_ok=True)
    return 1 if errors else 0


def trial(act: str, frm: str, to: str, models: list[str], portrait_png: Path, dry_run: bool = False,
          tag: str = "trial") -> None:
    """Testing only (AI-5): one narration slice through several presenter models, each keyed, side by side."""
    out = ROOT / "work" / "presenter" / tag
    s = slice_audio(act, frm, to, out / "line.wav")
    print(f"{act} {s['from']} → {s['to']}: {s['dur']} s")
    total = 0.0
    for m in models:
        cost, how = fal.estimate(MODELS[m]["endpoint"], MODELS[m]["params"], max(s["dur"], MODELS[m]["min_s"]))[0::3]
        total += cost
        print(f"   {m:<10} {MODELS[m]['endpoint']:<44} ≈ ${cost:.2f} ({how})")
    print(f"   total ≈ ${total:.2f}")
    if dry_run:
        return

    def one(m: str) -> str:
        clip = out / f"{m}.mp4"
        try:
            info = generate(m, portrait_png, out / "line.wav", s["dur"], clip, job="presenter", asset=f"{tag}-{m}")
            key(clip, out / f"{m}.webm")
        except Exception as e:  # one model failing shouldn't stop the others
            return f"[{m}] FAILED: {str(e)[:300]}"
        p = _probe(clip)
        return (f"[{m}] {p['width']}x{p['height']} {p['fps']} fps {p['duration']} s, lips "
                f"{offset(clip, out / 'line.wav') * 1000:+.0f} ms, {info['elapsed_s']} s")

    with ThreadPoolExecutor(CONCURRENCY) as ex:
        for f in as_completed([ex.submit(one, m) for m in models]):
            print(f.result(), flush=True)
    grid(tag, [m for m in models if (out / f"{m}.mp4").exists()], portrait_png)


GRID_FONT = "fontfile='/System/Library/Fonts/Supplemental/Arial.ttf'"  # ffmpeg drawtext has no default font on this machine (sheet.py)


def grid(tag: str, models: list[str], portrait_png: Path | None = None) -> Path:
    """The takes side by side (4 across, 360×640 each) with the line's audio: work/presenter/<tag>/grid.mp4."""
    out = ROOT / "work" / "presenter" / tag
    dur = _probe_audio(out / "line.wav")
    cells, inputs = [], []
    for i, m in enumerate(models):
        p = _probe(out / f"{m}.mp4")
        inputs += ["-i", str(out / f"{m}.mp4")]
        cells.append((f"{m} {p['width']}x{p['height']}", i))
    if portrait_png and len(models) % 4:
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(portrait_png)]
        cells.append(("portrait (still)", len(models)))
    while len(cells) % 4:
        cells.append((None, None))
    inputs += ["-i", str(out / "line.wav")]
    audio = len([c for c in cells if c[1] is not None])
    parts, labels = [], []
    for k, (label, i) in enumerate(cells):
        if i is None:
            parts.append(f"color=c=0x0A1430:s=360x640:d={dur:.3f},fps=30[c{k}]")
        else:
            parts.append(f"[{i}:v]scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2:"
                         f"color=0x0A1430,fps=30,tpad=stop_mode=clone:stop_duration=2,trim=duration={dur:.3f},"
                         f"setpts=PTS-STARTPTS,drawtext={GRID_FONT}:text='{label}':x=10:y=10:fontsize=22:"
                         f"fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6[c{k}]")
        labels.append(f"[c{k}]")
    rows = len(cells) // 4
    layout = "|".join(f"{(k % 4) * 360}_{(k // 4) * 640}" for k in range(len(cells)))
    parts.append(f"{''.join(labels)}xstack=inputs={len(cells)}:layout={layout}[v]")
    dest = out / "grid.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(parts), "-map", "[v]",
                    "-map", f"{audio}:a", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", str(dest)], check=True)
    print(f"grid → {dest.relative_to(ROOT)} ({rows} rows)")
    return dest


def _probe_audio(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return round(float(out), 3)


VALUE_FLAGS = {"--only", "--name", "--models", "--portrait", "--tag"}


def _opt(args: list[str], flag: str, default=None):
    return args[args.index(flag) + 1] if flag in args else default


def _positional(args: list[str]) -> list[str]:
    out, skip = [], False
    for x in args:
        if skip:
            skip = False
        elif x in VALUE_FLAGS:
            skip = True
        elif not x.startswith("--"):
            out.append(x)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {"portrait": 1, "pick": 1, "make": 1, "key": 2, "check": 1, "trial": 3, "grid": 1}
    if not a or a[0] not in cmds:
        raise SystemExit(__doc__)
    cmd, pos = a[0], _positional(a[1:])
    if len(pos) < cmds[cmd]:
        raise SystemExit(__doc__)
    if cmd == "portrait":
        portrait(pos[0], _opt(a, "--only"), "--dry-run" in a)
    elif cmd == "pick":
        pick(pos[0], _opt(a, "--name"))
    elif cmd == "make":
        make(pos[0], _opt(a, "--only"), "--dry-run" in a, "--force" in a)
    elif cmd == "key":
        key(Path(pos[0]), Path(pos[1]), "--bria" in a)
    elif cmd == "check":
        sys.exit(check(pos[0]))
    elif cmd == "grid":
        if not _opt(a, "--models"):
            raise SystemExit(f"grid needs --models (the trial's takes, any of {', '.join(MODELS)})")
        grid(pos[0], _opt(a, "--models").split(","), Path(_opt(a, "--portrait")) if _opt(a, "--portrait") else None)
    else:
        if not _opt(a, "--models"):
            raise SystemExit(f"trial needs --models (any of {', '.join(MODELS)})")
        trial(pos[0], pos[1], pos[2], _opt(a, "--models").split(","),
              Path(_opt(a, "--portrait", str(PRESENTER / "portrait.png"))), "--dry-run" in a, _opt(a, "--tag", "trial"))
