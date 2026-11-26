"""Checks a video's brief and concept sheet before any building starts, so a wrong convention can't be copied into
every act (L-074: the HSBC brief prescribed "M US$" and three builders inherited it).

    python -m pipeline.lint_brief work/<video>              # every .md in the folder
    python -m pipeline.lint_brief work/<video>/concepts.md  # one file

Looks at the on-screen copy the documents prescribe: every quoted string ("…", “…”, «…»).
- error, NUM-2: millions or billions abbreviated ("M US$", "MM", "5B$");
- warning, FC-3: "hoy" beside a figure (on screen a market figure carries its own date; "hoy" only for that day's data);
- warning, LEG-10: an all-caps label longer than 27 characters (mono at 40 px runs ~31 px a character, so it passes
  ~840 px: plan two lines or proportional type).
Prints one line per finding, then OK or CHECK; exits 1 on errors.
"""
import re
import sys
from pathlib import Path

from .env import ROOT
from .lint_text import ABBREVIATED

QUOTED = re.compile(r'"([^"\n]{2,})"|“([^”\n]{2,})”|«([^»\n]{2,})»')
HOY_FIGURE = re.compile(r"\bhoy\b", re.I)
LONG_CAPS = 27


def quoted(line: str) -> list[str]:
    return [next(g for g in m.groups() if g) for m in QUOTED.finditer(line)]


def check(path: Path) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for copy in quoted(line):
            for m in ABBREVIATED.finditer(copy):
                errors.append(f"{rel}:{n}: {m.group(0)!r} in \"{copy}\" (NUM-2: write 'millones' in full)")
            if HOY_FIGURE.search(copy) and re.search(r"\d", copy):
                warnings.append(f"{rel}:{n}: \"{copy}\" says 'hoy' beside a figure: is it that day's data? (FC-3)")
            # " / " marks a line break in the brief's copy; "**" is markdown bold.
            for part in copy.replace("*", "").split(" / "):
                part = part.strip()
                letters = re.sub(r"[^A-Za-zÁÉÍÓÚÑÜáéíóúñü]", "", part)
                if len(part) > LONG_CAPS and letters and letters.isupper():
                    warnings.append(f"{rel}:{n}: \"{part}\" is {len(part)} characters of caps: ~{len(part) * 31} px as a "
                                    f"40 px mono label; plan two lines or proportional type (LEG-10)")
    return errors, warnings


def run(target: str) -> int:
    p = Path(target)
    p = p if p.is_absolute() else ROOT / p
    files = sorted(p.glob("*.md")) if p.is_dir() else [p]
    errors, warnings = [], []
    for f in files:
        e, w = check(f)
        errors += e
        warnings += w
    for line in errors:
        print("ERROR  ", line)
    for line in warnings:
        print("warning", line)
    print("CHECK" if errors else f"OK ({len(warnings)} warning(s) to look at)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "."))
