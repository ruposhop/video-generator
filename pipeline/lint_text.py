"""Flags text set below the phone-legibility minimum (LEG-1) in the Remotion source.

    python -m pipeline.lint_text                          # scans studio/src at the brand floor (36 px)
    python -m pipeline.lint_text --path studio/src/bsat   # one video's code only
    python -m pipeline.lint_text --min 40                 # stricter threshold

Catches `<Label size={N}>`, `fontSize: N` and SVG `fontSize={N}` below the minimum. Text that is
deliberately texture (e.g. the number wall) can be allowed with a trailing `// texture` comment.
Computed sizes and text shrunk with scale() are invisible to it: check those in the phone-width grabs.
Also flags abbreviated millions on screen ("M US$", "MM", "5B"), which NUM-2 forbids (L-074), and control
characters in code and docs, the symptom of escapes mangled by tool calls (L-034).
"""
import json
import re
import sys

from .env import ROOT

FLOOR = json.loads((ROOT / "brand" / "brand.json").read_text(encoding="utf-8"))["legibility"]["floor"]

PATTERNS = [
    re.compile(r"<Label[^>]*\bsize=\{(\d+)\}"),
    re.compile(r"\bfontSize:\s*(\d+)\b"),
    re.compile(r"\bfontSize=\{(\d+)\}"),
]


def lint(min_px: int = FLOOR, base: str = "studio/src") -> list[str]:
    problems = []
    for path in sorted((ROOT / base).rglob("*.tsx")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "// texture" in line:
                continue
            for pat in PATTERNS:
                for m in pat.finditer(line):
                    if int(m.group(1)) < min_px:
                        problems.append(f"{path.relative_to(ROOT)}:{n}: {m.group(0)} (< {min_px}px)")
    return problems


# NUM-2: "millones" / "billones" in full on screen. Comment lines are skipped (code may say "px per 1.000 M US$").
ABBREVIATED = re.compile(r"\bM\s?(?:US\$|USD)|\bMM\b|\d\s?(?:M|B)\s?(?:US\$|USD|\$)")
SVG_PATH = re.compile(r"\bd=\{`[^`]*`\}|\bd=\"[^\"]*\"")


def abbreviations(base: str = "studio/src") -> list[str]:
    problems = []
    for path in sorted((ROOT / base).rglob("*.tsx")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith(("//", "*", "/*")):
                continue
            # SVG path data is drawing commands, not copy: "… 772 M ${x(2)} …" read as "2 M $" (Oracle reel)
            code = SVG_PATH.sub("", line.split("//")[0])
            for m in ABBREVIATED.finditer(code):
                problems.append(f"{path.relative_to(ROOT)}:{n}: {m.group(0)!r} (NUM-2: write 'millones' in full)")
    return problems


def stray_characters() -> list[str]:
    """Control characters in source or docs: escapes mangled on the way through a tool call (L-034)."""
    problems = []
    for base in ("studio/src", "pipeline", "playbook", ".claude"):
        for path in sorted((ROOT / base).rglob("*")):
            if path.suffix not in (".md", ".ts", ".tsx", ".py", ".json"):
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if any(ord(c) < 32 and c != "\t" for c in line):
                    problems.append(f"{path.relative_to(ROOT)}:{n}: control character (a mangled escape?)")
    return problems


if __name__ == "__main__":
    floor = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else FLOOR
    base = sys.argv[sys.argv.index("--path") + 1] if "--path" in sys.argv else "studio/src"
    found = lint(floor, base) + abbreviations(base) + stray_characters()
    print("\n".join(found) if found else f"OK: no readable text below {floor}px")
    sys.exit(1 if found else 0)
