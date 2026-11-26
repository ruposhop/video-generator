"""Finds near-empty and still stretches in a render, so the per-act and whole-cut reviews don't have to (L-073).

    python -m pipeline.idle_scan renders/<video>/build-act2.mp4
    python -m pipeline.idle_scan renders/<video>/<video>-v3.mp4 --skip 159.5-164.1     # the end card holds on purpose

Samples the explainer canvas (y 300–1230 on the 1080×1920 frame: the dateline row and the subtitle band are left out,
since subtitles change all the time) at 4 fps and reports:
- near-empty: less than 1.8% of the canvas lit (pixels brighter than 50/255 at half resolution) for more than 2 s. On
  HSBC v1 the known empty moments measured 0.9–1.5% (a lone label, an object shrunk to an icon); the fixed versions
  6.8%; construction-line openings 2–4%. A thin text-only re-hook can read ~1.6%: the reviewer decides.
- still: the canvas changes by less than 1.0 (mean absolute difference over 0.5 s, 0–255 scale) for more than 6 s,
  i.e. nothing new on screen (Pass B). HSBC v1's flagged stretch measured 0.03–0.7 for 6.5 s.
Calibrated by the user's eye (L-078): on HSBC v3 they judged 1.2–1.5 s near-empty act openings and a 5.2 s hold with
only meters moving as fine, so those durations sit under the defaults.
Thresholds are flags (--empty, --still, --empty-s, --still-s). It prints CHECK or OK; it never fails a build, the
reviewer decides whether a stretch is a designed silence.
"""
import subprocess
import sys

import numpy as np

W, H, FPS = 540, 960, 4
TOP, BOTTOM = 150, 615  # canvas rows on the 960-row frame (y 300 and 1230 on 1920)
LIT = 50  # brightness that counts as ink; half resolution keeps thin construction lines and light type above it


def _arg(name: str, default: float) -> float:
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def _frames(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)[:, TOP:BOTTOM, :].astype(np.int16)


def _runs(mask: np.ndarray, min_s: float, skip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        elif not m and start is not None:
            a, b = start / FPS, i / FPS
            if b - a > min_s and not any(s <= a and b <= e for s, e in skip):
                out.append((a, b))
            start = None
    return out


def scan(path: str, empty: float = 1.8, still: float = 1.0, empty_s: float = 2.0, still_s: float = 6.0,
         skip: list[tuple[float, float]] | None = None) -> tuple[list, list]:
    f = _frames(path)
    content = (f > LIT).mean(axis=(1, 2)) * 100
    change = np.r_[np.full(2, 99.0), np.abs(f[2:] - f[:-2]).mean(axis=(1, 2))]
    return _runs(content < empty, empty_s, skip or []), _runs(change < still, still_s, skip or [])


if __name__ == "__main__":
    skip = []
    for i, a in enumerate(sys.argv):
        if a == "--skip":
            s, e = sys.argv[i + 1].split("-")
            skip.append((float(s), float(e)))
    empty_runs, still_runs = scan(sys.argv[1], _arg("--empty", 1.8), _arg("--still", 1.0),
                                  _arg("--empty-s", 2.0), _arg("--still-s", 6.0), skip)
    for a, b in empty_runs:
        print(f"near-empty  {a:7.2f}–{b:7.2f} s  ({b - a:.1f} s): a lone label or a shrunk object? (L-073, L-078)")
    for a, b in still_runs:
        print(f"still       {a:7.2f}–{b:7.2f} s  ({b - a:.1f} s): nothing new on screen (Pass B)")
    print("CHECK" if empty_runs or still_runs else "OK: no near-empty or still stretches")
