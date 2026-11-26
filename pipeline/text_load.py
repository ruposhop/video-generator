"""Finds the frames that ask the viewer to read too much, so reviews look at those few frames (CD-24).

    python -m pipeline.text_load Anthropic                    # census at 3 fps (~25 s for 3 minutes), then the report
    python -m pipeline.text_load AnthropicAct6 --skip 20-27   # one act; skip the end card or a designed table
    python -m pipeline.text_load Anthropic --at 162.5         # the text items of one moment, as the tool sees them
    python -m pipeline.text_load Anthropic --reuse            # reuse the last census of that composition

studio/tools/text-census.mjs renders the composition without screenshots and logs every visible text run (its box,
its effective size after every scale, the opacity of its whole chain); subtitles and licence credits are tagged in
the DOM and left out. Runs at least half visible are merged into items: one line of type, and a chart's tick row
(4 or more short runs at one size on one row) counts as one item and no words. It reports stretches of 1 s or more:
- heavy: 14 or more items, or 34 or more words, on screen at once. Calibrated on the user's note on Anthropic
  (2026-10-27): the act 6 recap they flagged measured 15 items / 40 words. On the nine reels to date it finds 0–8
  stretches a reel (Lula part 2 the most), and by eye those are the dense frames: a five-card recap, a bond table, a
  four-line text block over footage. A median frame carries 6–16 words in 5–8 items.
- meta: two or more small lines (under 56 px) of units, periods and sources stacked on one object ("1T 2025 → 2T
  2026" over "EN MILLONES DE DÓLARES" on Anthropic's closing columns, which the user said could go).
- echo: the same phrase twice on screen, or a period the chart's own axis already shows ("2T 2026" under a figure
  whose column is labelled 2T 2026).
- small: readable text under 36 px, as rendered (computed and scaled sizes, which pipeline.lint_text can't see).
Flags, not failures: it prints CHECK or OK and never fails a build. For each flag, apply the deletion test (CD-24):
what does the viewer lose if this item goes? A table that is the point of its beat can stay heavy.
Blind spot: text covered by an opaque box drawn over it still counts (Anthropic's cash chip paints over its own
"MILLONES DE DÓLARES" line, which shows up as a 25 px "small" and an "echo"), so confirm every flag on a phone grab.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from pipeline import env  # noqa: F401  (UTF-8 console)

ROOT = Path(__file__).resolve().parent.parent
STUDIO = ROOT / "studio"
CACHE = STUDIO / "node_modules/.cache"
EVERY = 10  # frames between samples: 3 fps at 30 fps

HEAVY_ITEMS, HEAVY_WORDS, SMALL_PX, META_PX, META_WORDS = 14, 34, 35.5, 56, 6
WORD = re.compile(r"[0-9A-Za-zÁÉÍÓÚÑÜáéíóúñü]")
UNIT = re.compile(r"^(MILLONES|MILES|BILLONES|MILLÓN|DÓLARES|DÓLAR|US\$|USD|EUROS|REALES|PESOS|PUNTOS|%)$")
PERIOD = re.compile(r"^(\d[TS]|\d{4}|\d{4}[–-]\d{4}|\d{1,2}|ENE|FEB|MAR|ABR|MAY|JUN|JUL|AGO|SEP|OCT|NOV|DIC|HOY)$")
SOURCE = re.compile(r"^(S-1|SEC|FUENTE:?|NOTA|10-K|10-Q|BLOOMBERG|REUTERS|LSEG|FACTSET)$")
GLUE = re.compile(r"^(EN|DE|DEL|A|AL|Y|VS|·|→|–|-|:|,)$")
PERIOD_RUN = re.compile(r"\b\d[TS] \d{4}\b|\b(?:ENE|FEB|MAR|ABR|MAY|JUN|JUL|AGO|SEP|OCT|NOV|DIC) \d{4}\b")


def census(comp: str, reuse: bool) -> dict:
    out = CACHE / f"census-{comp}.json"
    if not (reuse and out.exists()):
        CACHE.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["node", "tools/text-census.mjs", comp, str(out), "--every", str(EVERY)], cwd=STUDIO,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            sys.exit(r.stderr.strip()[-2000:])
    return json.loads(out.read_text(encoding="utf-8"))


def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return min(a1, b1) - max(a0, b0)


def items(runs: list) -> list[dict]:
    """Merges a frame's runs into items: lines of type, and tick rows counted once."""
    rs = sorted((r for r in runs if r[7] not in ("caption", "credit") and r[6] >= 0.5), key=lambda r: (r[2], r[1]))
    rows: list[list] = []
    for r in rs:
        row = next((w for w in rows if _overlap(w[0][2], w[0][2] + w[0][4], r[2], r[2] + r[4]) > 0.5 * min(r[4], w[0][4])), None)
        row.append(r) if row else rows.append([r])
    out = []
    for row in rows:
        row.sort(key=lambda r: r[1])
        sizes = [r[5] for r in row]
        if len(row) >= 4 and all(len(r[0]) <= 8 for r in row) and max(sizes) <= 1.15 * min(sizes):
            out.append({"kind": "ticks", "text": " ".join(r[0] for r in row), "runs": row, "px": max(sizes),
                        "x0": row[0][1], "x1": row[-1][1] + row[-1][3], "y0": min(r[2] for r in row), "y1": max(r[2] + r[4] for r in row)})
            continue
        line = None
        for r in row:
            if line and r[1] - line["x1"] < 1.5 * max(r[5], line["px"]):
                line["text"] += " " + r[0]
                line["x1"], line["px"] = r[1] + r[3], max(line["px"], r[5])
                line["y0"], line["y1"] = min(line["y0"], r[2]), max(line["y1"], r[2] + r[4])
                line["min_px"] = min(line["min_px"], r[5])
            else:
                line = {"kind": "text", "text": r[0], "px": r[5], "min_px": r[5], "x0": r[1], "x1": r[1] + r[3], "y0": r[2], "y1": r[2] + r[4]}
                out.append(line)
    return out


def words(it: dict) -> list[str]:
    return [] if it["kind"] == "ticks" else [t for t in it["text"].split() if WORD.search(t)]


def meta_kinds(it: dict) -> set[str]:
    """The kinds of meta a small line is made of (unit, period, source), or nothing if it says anything else."""
    if it["kind"] != "text" or it["px"] >= META_PX:
        return set()
    kinds = set()
    for t in it["text"].upper().replace("→", " → ").replace("·", " · ").split():
        parts = re.split(r"(?<=\d)[–-](?=\d)", t) if re.search(r"\d[–-]\d", t) else [t]
        for p in parts:
            p = p.strip(".,:")
            if UNIT.match(p):
                kinds.add("unit")
            elif PERIOD.match(p):
                kinds.add("period")
            elif SOURCE.match(p):
                kinds.add("source")
            elif not GLUE.match(p) and p:
                return set()
    return kinds


def meta_stacks(its: list[dict]) -> list[list[dict]]:
    """Two or more meta lines stacked on one object (same left edge, little space between), mixing kinds, 6 words or
    more: a figure's own unit and date ("DÓLARES" over "2T 2026", LEG-2) stays under it."""
    metas = sorted((i for i in its if meta_kinds(i)), key=lambda i: i["y0"])
    stacks, cur = [], []
    for m in metas:
        if cur and abs(m["x0"] - cur[-1]["x0"]) < 40 and m["y0"] - cur[-1]["y1"] < 1.2 * m["px"]:
            cur.append(m)
        else:
            cur = [m]
            stacks.append(cur)
    return [s for s in stacks if len(s) >= 2 and len(set().union(*(meta_kinds(m) for m in s))) >= 2
            and sum(len(words(m)) for m in s) >= META_WORDS]


def axis_labels(its: list[dict]) -> set[str]:
    """Labels a chart's axis spells out, joining stacked tick rows by column ("1T" over "2025" → "1T 2025")."""
    ticks = [i for i in its if i["kind"] == "ticks"]
    labels = {r[0].upper() for t in ticks for r in t["runs"]}
    for a in ticks:
        for b in ticks:
            if 0 < b["y0"] - a["y0"] < 2 * a["px"]:
                for ra in a["runs"]:
                    rb = next((r for r in b["runs"] if _overlap(r[1], r[1] + r[3], ra[1], ra[1] + ra[3]) > 0), None)
                    if rb:
                        labels.add(f"{ra[0]} {rb[0]}".upper())
    return labels


def echoes(its: list[dict]) -> list[str]:
    out = []
    axis = axis_labels(its)
    texts = [i for i in its if i["kind"] == "text"]
    for i in texts:
        for run in PERIOD_RUN.findall(i["text"].upper()):
            if run in axis:
                out.append(f"\"{i['text']}\" repeats the axis label {run}")
                break
    # the same line twice, if it says something (parallel fragments like "DE LOS" or two "US$" badges don't count)
    seen: dict[str, str] = {}
    for i in texts:
        ws = [w.strip(".,:·").upper() for w in words(i)]
        key = " ".join(ws)
        says = len(set(ws)) >= 2 and any(re.search(r"\d|[A-ZÁÉÍÓÚÑÜ]{4}", w) for w in ws)
        if says and key in seen and f"\"{i['text']}\" twice on screen" not in out:
            out.append(f"\"{i['text']}\" twice on screen")
        seen.setdefault(key, i["text"])
    # a run of three tokens with a figure in two different lines ("USD/BRL 4,993 → 5,403" over a chart and under it)
    grams: dict[tuple, str] = {}
    flagged = set()
    for i in texts:
        ts = i["text"].upper().replace("→", " → ").split()
        for g in {tuple(ts[k:k + 3]) for k in range(len(ts) - 2)}:
            if sum(bool(re.search(r"\d", t)) for t in g) >= 2:
                other = grams.setdefault(g, i["text"])
                if other != i["text"] and i["text"] not in flagged:
                    flagged.add(i["text"])
                    out.append(f"\"{i['text']}\" repeats \"{other}\"")
    return out


def frame_flags(its: list[dict]) -> dict[str, str]:
    n_items, n_words = len(its), sum(len(words(i)) for i in its)
    flags = {}
    if n_items >= HEAVY_ITEMS or n_words >= HEAVY_WORDS:
        flags["heavy"] = f"{n_items} items, {n_words} words"
    for s in meta_stacks(its):
        flags["meta"] = " / ".join(m["text"] for m in s)
    if e := echoes(its):
        flags["echo"] = "; ".join(e)
    small = [i for i in its if i["kind"] == "text" and i["min_px"] < SMALL_PX]
    if small:
        flags["small"] = "; ".join(f"\"{i['text'][:40]}\" {i['min_px']:.0f} px" for i in small)
    return flags


def report(d: dict, skip: list[tuple[float, float]]) -> int:
    fps = d["fps"]
    frames = sorted((int(f) / fps, items(t)) for f, t in d["frames"].items())
    frames = [(t, its) for t, its in frames if not any(a <= t <= b for a, b in skip)]
    step = EVERY / fps
    found = 0
    for kind, min_s in (("heavy", 1.0), ("meta", 1.0), ("echo", 1.0), ("small", 0.5)):
        run: list = []
        for t, its in frames + [(None, [])]:
            f = frame_flags(its).get(kind) if t is not None else None
            if f and (not run or t - run[-1][0] <= step * 1.5):
                run.append((t, f, its))
                continue
            if run and run[-1][0] - run[0][0] + step >= min_s:
                found += 1
                peak = max(run, key=lambda r: len(r[2]))
                print(f"{kind:6s} {run[0][0]:7.1f}–{run[-1][0] + step:6.1f} s  {peak[1]}")
                if kind == "heavy":
                    print("         " + " | ".join(i["text"][:28] for i in peak[2]))
            run = [(t, f, its)] if f else []
    print("CHECK: apply the deletion test to each flag (CD-24)" if found else "OK: no heavy, meta, echo or small text")
    return 0


def show(d: dict, at: float) -> None:
    f = min(d["frames"], key=lambda k: abs(int(k) / d["fps"] - at))
    its = items(d["frames"][f])
    print(f"{int(f) / d['fps']:.2f} s: {len(its)} items, {sum(len(words(i)) for i in its)} words")
    for i in its:
        tag = i["kind"] if i["kind"] == "ticks" else ("meta " + "+".join(sorted(meta_kinds(i))) if meta_kinds(i) else "")
        print(f"  y {i['y0']:5.0f}  {i['px']:5.1f} px  {tag:16s} {i['text']}")
    for k, v in frame_flags(its).items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    data = census(a[0], "--reuse" in a or "--at" in a and (CACHE / f"census-{a[0]}.json").exists())
    if "--at" in a:
        for t in a[a.index("--at") + 1:]:
            if t.startswith("--"):
                break
            show(data, float(t))
    else:
        spans = [tuple(map(float, a[i + 1].split("-"))) for i, x in enumerate(a) if x == "--skip"]
        sys.exit(report(data, spans))
