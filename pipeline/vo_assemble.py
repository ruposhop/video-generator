"""Assembles an act's narration into ONE sample-accurate WAV with the designed pauses, and checks every splice.

Why (L-050): eleven_v4's character alignment smears a phrase's last word across the pause after it; the real
silence starts 200–340 ms before the aligned `end` and the next word starts 30–150 ms before its aligned
`start`. Cutting at the midpoint of the aligned gap landed inside the next word's onset on 12 of Black
Saturday's 20 cuts, and the hard, frame-rounded cut clicked. So:

* each cut is found by energy: the longest run quieter than −60 dBFS (10 ms RMS, 1 ms hop) inside the gap,
  cut at its centre; an inhale is louder than that, so it stays whole with the phrase it belongs to;
* 8 ms raised-cosine fades at every edge; pauses are inserted as digital silence;
* the file is exactly `durationInFrames / fps` long, so Remotion plays one <Audio> per act with no trim;
* word timings are snapped to the measured audio around each cut (phrase starts were 50–150 ms late);
* `check` fails if a splice sits in audio louder than −60 dBFS, has < 30 ms of quiet on either side,
  or leaves a sample jump.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
QUIET_DB = -60.0      # a splice must sit in audio quieter than this (10 ms RMS)
MIN_QUIET = 0.060     # the quiet run around a cut: >= 30 ms on each side
FADE = 0.008          # raised-cosine fade at every edge
SPEECH_DB = -35.0     # first 10 ms window above this = the next phrase is speaking
WIN, HOP = 0.010, 0.001


def decode(path: Path, tempo: float = 1.0, sr: int = SR) -> np.ndarray:
    """Mono float32 at `sr`, with the tempo change (pitch kept) applied in float: no second MP3 encode."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path)]
    if abs(tempo - 1.0) > 1e-6:
        cmd += ["-filter:a", f"atempo={tempo}"]
    cmd += ["-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, dtype=np.float32).copy()


def _db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def _rms_db(x: np.ndarray, sr: int, t0: float, t1: float) -> tuple[np.ndarray, np.ndarray]:
    """10 ms RMS in dB at a 1 ms hop over [t0, t1]; returns (window centre times, dB)."""
    n, h = int(WIN * sr), int(HOP * sr)
    a = max(0, int(t0 * sr))
    b = min(len(x), int(t1 * sr) + n)
    if b - a < n:
        return np.array([t0]), np.array([-200.0])
    frames = np.lib.stride_tricks.sliding_window_view(x[a:b], n)[::h]
    times = (a + np.arange(len(frames)) * h + n / 2) / sr
    return times, _db(np.sqrt(np.mean(frames.astype(np.float64) ** 2, axis=1)))


def _longest_quiet(t: np.ndarray, d: np.ndarray, thr: float) -> tuple[float, float] | None:
    best, i, q = None, 0, d < thr
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]:
                j += 1
            if best is None or t[j - 1] - t[i] > best[1] - best[0]:
                best = (float(t[i]), float(t[j - 1]))
            i = j
        else:
            i += 1
    return best


def find_cut(x: np.ndarray, sr: int, w_end: float, w_start: float, floor_db: float) -> dict:
    """Splice point between two phrases (seconds in `x`), from the audio, not the alignment midpoint."""
    thr = min(QUIET_DB, floor_db + 20)
    t, d = _rms_db(x, sr, w_end - 0.6, w_start + 0.08)  # the alignment runs late: search mostly before it
    run = _longest_quiet(t, d, thr)
    if run is None:
        k = int(np.argmin(d))
        return {"cut": float(t[k]), "ok": False, "why": f"no quiet run (quietest {d[k]:.1f} dB)"}
    a, b = run
    t2, d2 = _rms_db(x, sr, b, b + 0.4)
    loud = np.where(d2 > SPEECH_DB)[0]
    onset = float(t2[loud[0]]) - WIN / 2 if len(loud) else b
    ok = b - a >= MIN_QUIET
    return {"cut": (a + b) / 2, "quiet": (a, b), "onset": max(b, onset), "ok": ok,
            "why": "" if ok else f"quiet run only {(b - a) * 1000:.0f} ms"}


def _fade(n: int, out: bool) -> np.ndarray:
    w = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))).astype(np.float32)
    return w[::-1] if out else w


def _unsmear(words: list[dict], idx: int) -> None:
    """A phrase-final word whose aligned start is smeared past its snapped end (Lula part 2 act 4: "ticker." started
    at 4.36 s and ended at 4.346 s) gets a start estimated back from its end: ~70 ms a letter, at least 0.2 s, never
    before the previous word ends."""
    w = words[idx]
    if w["start"] <= w["end"] - 0.12:
        return
    letters = sum(ch.isalpha() for ch in w["text"])
    prev_end = words[idx - 1]["end"] if idx > 0 else 0.0
    w["start"] = round(max(prev_end + 0.02, w["end"] - max(0.2, 0.07 * letters)), 3)


def assemble(x: np.ndarray, words: list[dict], gaps_after: dict[int, float], *, lead_in: float, tail: float,
             fps: int = 30, sr: int = SR) -> tuple[np.ndarray, list[dict], dict, list[dict]]:
    """Returns (audio, words on the final clock, {duration, durationInFrames}, cut report)."""
    floor_db = float(np.percentile(_rms_db(x, sr, 0, len(x) / sr)[1], 5))
    words = [dict(w) for w in words]
    cuts = []
    for idx in sorted(gaps_after):
        c = find_cut(x, sr, words[idx]["end"], words[idx + 1]["start"], floor_db)
        c.update({"i": idx, "after": words[idx]["text"], "before": words[idx + 1]["text"], "pause": gaps_after[idx],
                  "old_mid": (words[idx]["end"] + words[idx + 1]["start"]) / 2})
        if "quiet" in c:
            # Snap the phrase edges to the audio: the aligned end/start run late around pauses.
            words[idx]["end"] = round(min(words[idx]["end"], c["quiet"][0]), 3)
            words[idx + 1]["start"] = round(min(words[idx + 1]["start"], c["onset"]), 3)
            _unsmear(words, idx)
        cuts.append(c)

    # The take's last word is smeared to the end of the file too (0.33–0.40 s of silence on four of Black
    # Saturday's five acts), so the designed `tail` is measured from where the speech really stops.
    t_end, d_end = _rms_db(x, sr, max(0.0, words[-1]["start"]), len(x) / sr)
    voiced = np.where(d_end > SPEECH_DB - 15)[0]
    if len(voiced):
        words[-1]["end"] = round(min(words[-1]["end"], float(t_end[voiced[-1]]) + WIN / 2 + 0.04), 3)
        _unsmear(words, len(words) - 1)

    nf = int(FADE * sr)
    bounds = [0] + [int(round(c["cut"] * sr)) for c in cuts] + [len(x)]
    pieces = [np.zeros(int(round(lead_in * sr)), np.float32)]
    shifted, offset, first, splices = [], lead_in, 0, []
    for si in range(len(bounds) - 1):
        seg = x[bounds[si]:bounds[si + 1]].copy()
        if si > 0:
            seg[:nf] *= _fade(nf, out=False)
        if si < len(bounds) - 2:
            seg[-nf:] *= _fade(nf, out=True)
        splices.append(sum(len(p) for p in pieces))
        pieces.append(seg)
        last = cuts[si]["i"] if si < len(cuts) else len(words) - 1
        # Segment si starts at source time bounds[si]/sr and lands at `offset` + that time.
        shifted += [{**w, "start": round(w["start"] + offset, 3), "end": round(w["end"] + offset, 3)} for w in words[first:last + 1]]
        if si < len(cuts):
            pieces.append(np.zeros(int(round(cuts[si]["pause"] * sr)), np.float32))
            # Keep the clock exact in samples: the silence is rounded to whole samples.
            offset += int(round(cuts[si]["pause"] * sr)) / sr
        first = last + 1
    duration = shifted[-1]["end"] + tail
    frames = int(round(duration * fps))
    total = int(round(frames / fps * sr))
    y = np.concatenate(pieces)
    y = np.pad(y, (0, max(0, total - len(y))))[:total]
    y[-nf:] *= _fade(nf, out=True)  # the act ends on silence, never on a cut sample

    report = []
    for c, pos in zip(cuts, splices[1:]):
        src = int(round(c["cut"] * sr))
        lvl = float(_db(np.sqrt(np.mean(x[max(0, src - sr // 100):src + sr // 100].astype(np.float64) ** 2))))
        jump = float(_db(np.abs(np.diff(y[max(0, pos - sr // 1000):pos + sr // 1000])).max()))
        ok = c["ok"] and lvl < QUIET_DB and jump < QUIET_DB
        report.append({"after": c["after"], "before": c["before"], "cut": round(c["cut"], 3),
                       "moved_ms": round((c["cut"] - c["old_mid"]) * 1000), "level_db": round(lvl, 1),
                       "quiet_ms": round((c["quiet"][1] - c["quiet"][0]) * 1000) if "quiet" in c else 0,
                       "jump_db": round(jump, 1), "ok": ok, "why": c["why"] or ("" if ok else "loud splice")})
    return y, shifted, {"duration": round(duration, 3), "durationInFrames": frames}, report


def write_wav(path: Path, y: np.ndarray, sr: int = SR) -> None:
    pcm = np.clip(np.round(y * 32767), -32768, 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def print_report(report: list[dict]) -> bool:
    for c in report:
        print(f"   {'ok  ' if c['ok'] else 'FAIL'} {c['after']} | {c['before']}: cut {c['cut']:.3f} s "
              f"({c['moved_ms']:+d} ms vs midpoint), {c['level_db']} dB, quiet {c['quiet_ms']} ms, jump {c['jump_db']} dB {c['why']}")
    return all(c["ok"] for c in report)
