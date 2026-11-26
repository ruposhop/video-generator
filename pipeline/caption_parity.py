"""Checks that the two subtitle chunkers agree (CAP-1): the burned-in captions (studio/src/components/Caption.tsx,
run through studio/tools/caption-chunks.mjs) and the .srt writer (pipeline/srt.py) must give the same cues on every
timeline in studio/src/data. Run it after changing either chunker (names, carried words, clause rules).

    python -m pipeline.caption_parity            # OK, or the first differing cue per timeline; exits 1 on a difference
    python -m pipeline.caption_parity lula2      # also prints the cues of the timelines whose name starts with this
"""
import json
import subprocess
import sys
from pathlib import Path

from pipeline import env  # noqa: F401  (UTF-8 console)
from pipeline import srt

ROOT = Path(__file__).resolve().parent.parent
STUDIO = ROOT / "studio"


def main(show: str | None = None) -> int:
    out = subprocess.run(["node", "tools/caption-chunks.mjs"], cwd=STUDIO, capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        print(out.stderr.strip())
        return 2
    ts = json.loads(out.stdout)
    cues = differ = 0
    for name, ts_cues in sorted(ts.items()):
        timeline = json.loads((STUDIO / "src/data" / name).read_text(encoding="utf-8"))
        py_cues = [" ".join(w["text"] for w in c) for c in srt.chunks(timeline["words"])]
        cues += len(py_cues)
        if py_cues != ts_cues:
            differ += 1
            first = next((i for i, (a, b) in enumerate(zip(py_cues, ts_cues)) if a != b), min(len(py_cues), len(ts_cues)))
            print(f"DIFF {name} cue {first + 1}: srt.py {py_cues[first:first + 1]} · Caption.tsx {ts_cues[first:first + 1]}")
        if show and name.startswith(show):
            print(f"{name}: " + " | ".join(ts_cues))
    print(f"{len(ts)} timelines, {cues} cues: " + ("OK" if not differ else f"{differ} differ"))
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
