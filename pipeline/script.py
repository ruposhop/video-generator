"""Script markup → spoken text for TTS, and TTS character timings → on-screen word timings.

Markup: `{display|spoken}` writes `display` on screen and sends `spoken` to the voice,
e.g. `{9,6%|nueve coma seis por ciento}`. Punctuation right after the braces belongs
to the token on both sides. Paragraphs are separated by blank lines.

Plain tokens go through the house pronunciation lexicon (`brand/pronunciation.json`, NAR-12):
"CEO" is shown as written and spoken as its respelling.

`[audio tag]` (NAR-14) is a direction for the voice, e.g. `[grave]`, `[lowering voice, confiding]`: it is sent
to the voice but is never a word, so it never reaches the screen, the subtitles or the word timings.
"""
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

# "…" belongs to the token too: "{36%|…}…" made the ellipsis a word of its own (a stray "…" subtitle, HSBC act 1).
# Groups: 1-3 {display|spoken} and its punctuation, 4 a plain token, 5 an [audio tag].
TOKEN = re.compile(r"\{([^|}]+)\|([^}]+)\}([.,;:!?»”)…]*)|(?!\[)(\S+)|(\[[^\]]+\])")
# A plain token = opening marks + core + closing punctuation.
CORE = re.compile(r"^([¿¡“«(\"']*)(.*?)([.,;:!?»”)\"'…]*)$")
LEXICON_PATH = Path(__file__).resolve().parent.parent / "brand" / "pronunciation.json"


@lru_cache(maxsize=1)
def lexicon() -> dict[str, dict]:
    return json.loads(LEXICON_PATH.read_text(encoding="utf-8"))["terms"] if LEXICON_PATH.exists() else {}


def lexicon_entry(core: str) -> dict | None:
    """Exact match first; words (not acronyms) also match regardless of case ("Tokens" → "tokens")."""
    lex = lexicon()
    if core in lex:
        return lex[core]
    return next((e for k, e in lex.items() if not k.isupper() and k.lower() == core.lower()), None)


def spoken_for(token: str) -> str:
    """The voice's version of a plain token: its lexicon respelling, punctuation kept."""
    pre, core, post = CORE.match(token).groups()
    entry = lexicon_entry(core)
    # "as-is" entries (spoken == written) leave the token untouched, case included ("Tokens" stays "Tokens").
    if not entry or entry["spoken"].lower() == core.lower():
        return token
    return f"{pre}{entry['spoken']}{post}"


@dataclass
class Word:
    display: str
    spoken: str
    paragraph: int
    span: tuple[int, int]  # char span inside the spoken text


def parse(markup: str, tags: bool = True) -> tuple[str, list[Word]]:
    """Spoken text and its words. `tags=False` leaves the audio tags out (transcript checks, neighbour context)."""
    words: list[Word] = []
    parts: list[str] = []
    pos = 0
    paragraphs = [p.strip() for p in markup.strip().split("\n\n") if p.strip()]
    for p_idx, para in enumerate(paragraphs):
        first = True
        for m in TOKEN.finditer(para):
            if m.group(5) and not tags:
                continue
            if m.group(5):
                spoken = m.group(5)
            elif m.group(4):
                display, spoken = m.group(4), spoken_for(m.group(4))
            else:
                display, spoken = m.group(1) + m.group(3), m.group(2) + m.group(3)
            sep = ("\n\n" if p_idx else "") if first else " "
            first = False
            parts.append(sep)
            pos += len(sep)
            if not m.group(5):
                words.append(Word(display, spoken, p_idx, (pos, pos + len(spoken))))
            parts.append(spoken)
            pos += len(spoken)
    return "".join(parts), words


def spoken_text(markup: str, tags: bool = True) -> str:
    return parse(markup, tags)[0]


def word_timings(markup: str, alignment: dict) -> list[dict]:
    al = alignment["alignment"]
    chars, starts, ends = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # eleven_v4's alignment carries the audio tags' characters (Brent act 4 probe, L-093); the fallback covers a
    # model that drops them. Either way the words' spans follow the text the alignment has.
    for tags in (True, False):
        spoken, words = parse(markup, tags)
        if "".join(chars) == spoken:
            break
    else:
        raise ValueError("alignment text does not match the spoken text")
    out = []
    for i, w in enumerate(words):
        a, b = w.span
        letters = [k for k in range(a, b) if chars[k].isalnum()] or list(range(a, b))
        out.append({"i": i, "text": w.display, "spoken": w.spoken, "paragraph": w.paragraph,
                    "start": round(starts[letters[0]], 3), "end": round(ends[letters[-1]], 3)})
    return out


if __name__ == "__main__":
    import sys
    src = Path(sys.argv[1]).read_text(encoding="utf-8")
    text, words = parse(src)
    print(text)
    print(json.dumps([w.display for w in words], ensure_ascii=False))
