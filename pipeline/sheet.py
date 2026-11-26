"""Contact sheets and phone-scale frame grabs for visual QA.

    python -m pipeline.sheet video.mp4 out.jpg                  # 2 fps, timestamped, 15 per row
    python -m pipeline.sheet video.mp4 out.jpg --at 4.6 9 22.5  # specific moments, side by side
    python -m pipeline.sheet video.mp4 out.jpg --phone --at 9   # 360 px wide: roughly what a phone shows

Render the video once and grab frames from it: `remotion still` re-bundles on every call and is far slower.
"""
import subprocess
import sys

FONT = "fontfile='/System/Library/Fonts/Supplemental/Arial.ttf'"  # ffmpeg drawtext has no default font on this machine


def sheet(video: str, out: str, fps: float = 2, width: int = 180, per_row: int = 15) -> None:
    vf = (f"fps={fps},scale={width}:-2,drawtext={FONT}:text='%{{pts\\:hms}}':x=4:y=4:fontsize=13:fontcolor=yellow:"
          f"box=1:boxcolor=black@0.6,tile={per_row}x4:padding=3:color=gray")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", vf, out.replace(".jpg", "_%02d.jpg")], check=True)


def moments(video: str, out: str, times: list[float], width: int) -> None:
    args: list[str] = ["ffmpeg", "-v", "error", "-y"]
    for t in times:
        args += ["-ss", str(t), "-i", video]
    chains = "".join(f"[{k}:v]trim=end_frame=1,scale={width}:-2[v{k}];" for k in range(len(times)))
    stack = "".join(f"[v{k}]" for k in range(len(times))) + (f"hstack=inputs={len(times)}" if len(times) > 1 else "null")
    subprocess.run(args + ["-filter_complex", chains + stack, "-frames:v", "1", out], check=True)


if __name__ == "__main__":
    video, out = sys.argv[1], sys.argv[2]
    width = 360 if "--phone" in sys.argv else 450
    if "--at" in sys.argv:
        i = sys.argv.index("--at") + 1
        times = []
        while i < len(sys.argv) and not sys.argv[i].startswith("--"):
            times.append(float(sys.argv[i]))
            i += 1
        moments(video, out, times, width)
        print("written", out)
    else:
        sheet(video, out)
        import glob
        print("written", ", ".join(sorted(glob.glob(out.replace(".jpg", "_*.jpg")))))
