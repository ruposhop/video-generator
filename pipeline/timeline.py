"""The designed pauses of an act's narration. `narrate` uses them to assemble one WAV per act and the
word timings on the final clock (`vo_assemble`, NAR-12); Remotion reads the JSON it writes.

Pauses come from `work/<act>/gaps.json` (all keys optional):

    {"lead_in": 0.3, "tail": 1.8, "between_paragraphs": 0.45,
     "after": [{"word": "túnel.", "nth": 0, "seconds": 1.1, "why": "the light dies here"},
               {"paragraph_end": 1, "seconds": 0.45}]}

`word` matches the on-screen token exactly (punctuation included). Without the file, every
paragraph break gets 0.45 s. An optional `"tempo": 1.035` speeds the take up in post (pitch kept,
`narrate` applies it and scales the word timings; NAR-11); designed pauses are not stretched.
"""
import json

from .env import ROOT

DEFAULT_GAPS = {"lead_in": 0.3, "tail": 1.8, "between_paragraphs": 0.45, "after": []}


def load_gaps(act: str) -> dict:
    path = ROOT / "work" / act / "gaps.json"
    cfg = dict(DEFAULT_GAPS)
    if path.exists():
        cfg.update(json.loads(path.read_text(encoding="utf-8")))
    return cfg


def gaps_for(words: list[dict], cfg: dict) -> dict[int, float]:
    """Word index → seconds of silence after it. The last word never gets one (the tail covers it)."""
    gaps: dict[int, float] = {}
    last = len(words) - 1
    paragraph_ends = sorted({max(w["i"] for w in words if w["paragraph"] == p) for p in {w["paragraph"] for w in words}})
    for end in paragraph_ends:
        if end != last and cfg.get("between_paragraphs"):
            gaps[end] = float(cfg["between_paragraphs"])
    for g in cfg.get("after", []):
        if "word" in g:
            hits = [w["i"] for w in words if w["text"] == g["word"]]
            nth = g.get("nth", 0)
            if nth >= len(hits):
                raise ValueError(f"gaps.json: word {g['word']!r} (occurrence {nth}) is not in the script")
            idx = hits[nth]
        elif "paragraph_end" in g:
            idx = paragraph_ends[g["paragraph_end"]]
        else:
            raise ValueError(f"gaps.json: entry needs 'word' or 'paragraph_end': {g}")
        if idx != last:
            gaps[idx] = float(g["seconds"])  # an explicit entry replaces the paragraph default
    return gaps
