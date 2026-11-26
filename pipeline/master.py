"""Masters a rendered video for Instagram: one measured linear gain to -14 LUFS, peaks limited under -1 dBTP, video copied.

    python -m pipeline.master renders/x-raw.mp4 renders/x.mp4 [--preview work/x/review/assets/x.mp4]

--preview also writes a phone-size copy of about 13 MB whatever the length (artifact files must be under
15 MB and a 29 MB file failed to reach the phone). Long videos drop to 720x1280 to keep quality per pixel.
"""
import json
import re
import subprocess
import sys

TARGET_I, TARGET_TP, TARGET_LRA = -14.0, -1.0, 11.0
# loudnorm limits before the AAC encode, and the encode overshoots by ~0.3 dB (Black Saturday v1 came out at
# -0.7 dBFS from a -1.0 limit, L-055), so the limiter works 0.5 dB below the target.
AAC_HEADROOM = 0.5


def _run(args: list[str]) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr


def measure(path: str) -> dict:
    out = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                f"loudnorm=I={TARGET_I}:TP={TARGET_TP - AAC_HEADROOM}:LRA={TARGET_LRA}:print_format=json", "-f", "null", "-"])
    return json.loads(out[out.rindex("{"):out.rindex("}") + 1])


def loudness(path: str) -> tuple[float, float]:
    out = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])
    return i, peak


def master(src: str, dst: str) -> tuple[float, float]:
    """One linear gain to the target, with a peak limiter only when that gain would push the peaks past the ceiling.

    loudnorm's own `linear=true` silently falls back to dynamic mode when the measured range or peaks don't allow a
    linear pass, and then rides the gain: the Lula v1 master lifted the end card +9.8 dB against +5.1 dB for the body
    (whole-cut critic). A fixed gain keeps the mix as rendered; the limiter only shaves the few peaks above it.
    """
    m = measure(src)
    gain = TARGET_I - float(m["input_i"])
    ceiling_db = TARGET_TP - AAC_HEADROOM - 0.3  # alimiter is a sample-peak limiter: keep it under the true-peak target
    over = float(m["input_tp"]) + gain - ceiling_db
    chain = [f"volume={gain:.2f}dB"]
    if over > 0:
        chain.append(f"alimiter=limit={10 ** (ceiling_db / 20):.4f}:attack=5:release=60:level=false")
    chain.append("aresample=48000")
    print(f"gain {gain:+.1f} dB (input {float(m['input_i']):.1f} LUFS, true peak {float(m['input_tp']):.1f} dBTP); "
          + (f"limiter shaves up to {over:.1f} dB of peaks" if over > 0 else "no limiting"))
    _run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "copy", "-af", ",".join(chain), "-c:a", "aac", "-b:a", "320k",
          "-movflags", "+faststart", dst])
    return loudness(dst)


PREVIEW_TARGET_MB = 13
AUDIO_KBPS = 128


def duration_s(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         check=True, capture_output=True, text=True).stdout
    return float(out.strip())


def preview(src: str, dst: str) -> None:
    """Bitrate sized from the duration so any length lands near PREVIEW_TARGET_MB."""
    total_kbps = PREVIEW_TARGET_MB * 8 * 1000 / duration_s(src)
    video_kbps = int(min(2600, total_kbps - AUDIO_KBPS))
    scale = [] if video_kbps >= 1400 else ["-vf", "scale=720:1280"]
    _run(["ffmpeg", "-v", "error", "-y", "-i", src, *scale, "-c:v", "libx264", "-preset", "slow",
          "-b:v", f"{video_kbps}k", "-maxrate", f"{int(video_kbps * 1.3)}k", "-bufsize", f"{video_kbps * 2}k",
          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", f"{AUDIO_KBPS}k", "-movflags", "+faststart", dst])


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    i, peak = master(src, dst)
    ok = abs(i - TARGET_I) <= 0.5 and peak <= TARGET_TP + 0.05
    print(f"{dst}: {i} LUFS, peak {peak} dBFS {'OK' if ok else 'CHECK'}")
    if "--preview" in sys.argv:
        out = sys.argv[sys.argv.index("--preview") + 1]
        preview(dst, out)
        print(f"preview: {out}")
