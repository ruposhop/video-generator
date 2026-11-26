"""Show a post cover the way the Instagram profile grid does (CD-21).

    python -m pipeline.cover_grid renders/<v>/wse-<v>-cover.png <out>.png [--compare renders/<old>/cover.png …]

The grid shows the 3:4 centre of a 9:16 cover (y 240–1680) about 130 px wide on a phone, so the 1080 px frame
reads at ~0.12×: a 115 px word comes out ~14 px, a 40 px label ~5 px. Writes the crop at true grid size (130 px)
and at 2× for a sharp look, side by side with any covers given to --compare. Every word on the cover must still
read in the 130 px tile (a note on the Brent reel's cover, L-079).
"""

from __future__ import annotations

import subprocess
import sys

from . import env  # noqa: F401  (UTF-8 console)


def grid(covers: list[str], out: str) -> None:
    inputs: list[str] = []
    for c in covers:
        inputs += ["-i", c]
    n = len(covers)
    crops = ";".join(f"[{i}]crop=1080:1440:0:240,scale=130:-1:flags=area[a{i}];[{i}]crop=1080:1440:0:240,scale=260:-1:flags=lanczos[b{i}]" for i in range(n))
    small = "".join(f"[a{i}]" for i in range(n)) + (f"hstack={n}[s]" if n > 1 else "copy[s]")
    big = "".join(f"[b{i}]" for i in range(n)) + (f"hstack={n}[l]" if n > 1 else "copy[l]")
    # the true-size row is padded to the 2x row's width so both stack into one image
    fc = f"{crops};{small};{big};[s]pad={260 * n}:ih:0:0:color=black[sp];[sp][l]vstack=2"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", fc, out], check=True)
    print(f"written {out}: top row at true grid size (130 px per tile), bottom row 2×")


if __name__ == "__main__":
    args = sys.argv[1:]
    comp = args[args.index("--compare") + 1:] if "--compare" in args else []
    main = [a for a in args[: args.index("--compare")] if a] if "--compare" in args else args
    grid([main[0], *comp], main[1])
