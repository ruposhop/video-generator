"""Level a generated music bed so it sits under the voice at a steady loudness (AUD-1).

    python -m pipeline.music_level studio/public/<job>/music.mp3 studio/public/<job>/music-level.mp3 [--from -27] [--to -23]
    python -m pipeline.music_level studio/public/<job>/music.mp3 --profile          # print the loudness profile only

ElevenLabs Music does not hold a level: the Brent reel's 182 s bed rose 24 dB from the cold open to act 5, so the
hook played dry and the last acts were loud under the same fixed volume. This keeps the bed's own dynamics within a
few seconds, replaces the long-term curve with a gentle build (`--from` → `--to` dB RMS), and leaves its breaks
(stretches below -52 dB) as breaks. Peaks are kept under -0.4 dBFS. Print the profile first: a break that lands on
the wrong word is a reason to cut or regenerate, not to level.
"""

from __future__ import annotations

import subprocess
import sys

import numpy as np

from . import env  # noqa: F401  (UTF-8 console)

SR = 44100
HOP_S = 0.25


def _decode(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def _levels(mono: np.ndarray) -> np.ndarray:
    hop = int(HOP_S * SR)
    n = len(mono) // hop
    return np.array([20 * np.log10(np.sqrt(np.mean(mono[i * hop:(i + 1) * hop] ** 2)) + 1e-9) for i in range(n)])


def profile(path: str) -> None:
    db = _levels(_decode(path).mean(axis=1))
    step = int(3 / HOP_S)
    print(f"{path}: {len(db) * HOP_S:.1f} s, RMS dB every 3 s")
    print(" ".join(f"{int(i * HOP_S)}:{db[i]:.0f}" for i in range(0, len(db), step)))
    breaks = np.where(db < -52)[0]
    if len(breaks):
        runs = np.split(breaks, np.where(np.diff(breaks) > 1)[0] + 1)
        print("breaks (< -52 dB):", ", ".join(f"{r[0] * HOP_S:.1f}–{(r[-1] + 1) * HOP_S:.1f} s" for r in runs))


def level(src: str, out: str, start_db: float = -27.0, end_db: float = -23.0) -> None:
    x = _decode(src)
    mono = x.mean(axis=1)
    db = _levels(mono)
    n = len(db)
    t = (np.arange(n) + 0.5) * HOP_S
    content = np.where(db > -52, db, np.nan)
    w = int(6 / HOP_S)  # long-term loudness over ~6 s, breaks excluded
    sm = np.array([np.nanmedian(content[max(0, i - w // 2):i + w // 2 + 1]) if np.any(~np.isnan(content[max(0, i - w // 2):i + w // 2 + 1])) else np.nan for i in range(n)])
    ok = ~np.isnan(sm)
    sm = np.interp(np.arange(n), np.arange(n)[ok], sm[ok])
    target = np.interp(t, [0, t[-1]], [start_db, end_db])
    gain = np.clip(target - sm, -8, 24)
    k = int(2 / HOP_S)  # the gain itself moves over ~4 s, so it never pumps
    gain = np.convolve(np.pad(gain, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    y = x * (10 ** (np.interp(np.arange(len(mono)) / SR, t, gain) / 20))[:, None]
    peak = float(np.abs(y).max())
    if peak > 0.95:
        y *= 0.95 / peak
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame", "-b:a", "256k", out],
                   input=y.astype(np.float32).tobytes(), check=True)
    print(f"gain {gain.min():.1f} … {gain.max():.1f} dB, peak {min(peak, 0.95):.2f} → {out}")
    profile(out)


def _flag(name: str, default: float) -> float:
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--profile" in sys.argv:
        profile(args[0])
    else:
        level(args[0], args[1], _flag("--from", -27.0), _flag("--to", -23.0))
