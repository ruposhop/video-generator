"""Measures an AI clip so code can sync and align to it (playbook AI-7, AI-8).

    python -m pipeline.clip_probe clip.mp4 --brightness 420 1040 240 240   # max brightness of a region every 0.25 s
    python -m pipeline.clip_probe clip.mp4 --blue 0 500 540 900            # lit blue pixels per frame (lights switching on)
    python -m pipeline.clip_probe clip.mp4 --grid out.png                  # first frame with a labeled coordinate grid

Find event times (a light dying, a flash) from the brightness table, then fit the clip's playback speed so the
event lands on its word. Read line coordinates for a code-to-footage handoff off the grid image: an automatic
colour-threshold line fit on the tunnel picked up floor reflections and gave the wrong line.
"""
import subprocess
import sys

FONT = "fontfile='/System/Library/Fonts/Supplemental/Arial.ttf'"


def brightness(clip: str, x: int, y: int, w: int, h: int, step_s: float = 0.25) -> list[tuple[float, int]]:
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                            "-of", "csv=p=0", clip], check=True, capture_output=True, text=True).stdout.strip()
    num, den = (int(v) for v in probe.split("/"))
    fps = num / den
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-vf", f"crop={w}:{h}:{x}:{y},scale=24:24",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout
    frame_bytes = 24 * 24
    frames = [raw[i:i + frame_bytes] for i in range(0, len(raw), frame_bytes)]
    every = max(1, round(step_s * fps))
    return [(i / fps, max(f)) for i, f in enumerate(frames) if i % every == 0]


def blue_pixels(clip: str, x: int, y: int, w: int, h: int) -> list[tuple[float, int]]:
    """Count of lit brand-blue pixels in a region, every frame. Max brightness missed rack lights switching on
    (floor reflections dominate it); counting saturated blue caught the onset to the frame (L-045)."""
    import numpy as np
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                            "-of", "csv=p=0", clip], check=True, capture_output=True, text=True).stdout.strip()
    num, den = (int(v) for v in probe.split("/"))
    sw, sh = max(1, w // 2), max(1, h // 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-vf", f"crop={w}:{h}:{x}:{y},scale={sw}:{sh}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    n = len(raw) // (sw * sh * 3)
    a = np.frombuffer(raw, np.uint8)[:n * sw * sh * 3].reshape(n, sh, sw, 3).astype(int)
    lit = ((a[..., 2] > 140) & (a[..., 2] - a[..., 0] > 60)).sum(axis=(1, 2))
    return [(i * den / num, int(c)) for i, c in enumerate(lit)]


def grid(clip: str, out: str, step_x: int = 108, step_y: int = 96) -> None:
    labels = ",".join(
        f"drawtext={FONT}:text='{y}':x=4:y={y + 2}:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.5"
        for y in range(0, 1920, step_y * 2))
    labels += "," + ",".join(
        f"drawtext={FONT}:text='{x}':x={x + 2}:y=4:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.5"
        for x in range(0, 1080, step_x * 2))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-frames:v", "1", "-vf",
                    f"drawgrid=w={step_x}:h={step_y}:t=1:c=yellow@0.5,{labels}", out], check=True)


if __name__ == "__main__":
    clip = sys.argv[1]
    if "--grid" in sys.argv:
        grid(clip, sys.argv[sys.argv.index("--grid") + 1])
        print("written", sys.argv[sys.argv.index("--grid") + 1])
    if "--brightness" in sys.argv:
        i = sys.argv.index("--brightness")
        x, y, w, h = (int(v) for v in sys.argv[i + 1:i + 5])
        for t, b in brightness(clip, x, y, w, h):
            print(f"{t:6.2f}s  {b:3d}  " + "#" * (b // 8))
    if "--blue" in sys.argv:
        i = sys.argv.index("--blue")
        x, y, w, h = (int(v) for v in sys.argv[i + 1:i + 5])
        counts = blue_pixels(clip, x, y, w, h)
        base = max(1, counts[0][1])
        for t, c in counts:
            print(f"{t:6.3f}s  {c:6d}  " + "#" * min(60, c * 10 // base))
