"""Pronunciation review (NAR-12): find the words a Spanish voice may say wrong, before and after recording.

    python -m pipeline.pron lint bsat-act1 bsat-act2 …     # risky words not yet in brand/pronunciation.json
    python -m pipeline.pron proof <out.mp3> bsat-act4 …   # every acronym / English / lexicon word, cut from the
                                                          # assembled takes into one short clip for the user's ear
        [--all]            also the words marked as-is (a new voice: they were judged on another one)
        [--voice <voice>]  when an act has takes in several voices (otherwise read from its timeline file)

The listen-back transcript can't hear these mistakes: Whisper writes "CEO" whether the voice says "ce-e-o"
or "si-i-óu" (L-051). The proof clip lets the user check them all in under a minute.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from . import script, vo_assemble
from .env import ROOT
from .voices import DEFAULT_VOICE

# Spanish words rarely contain these, or end in these consonants; acronyms are short all-caps tokens.
ENGLISH = re.compile(r"[kwKW]|sh|th|ck|ph|oo|ou(?!n)|[^aeiouáéíóú]y$|y[^aeiouáéíóú]", re.I)
FOREIGN_END = re.compile(r"[bcfghkmpqtvwx]$", re.I)
# A word that opens on two consonants Spanish never starts with ("Nvidia"); "neocloud" is caught by "ou" above.
SPANISH_ONSETS = {"bl", "br", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "pl", "pr", "tr", "ch", "ll", "rr", "ps", "gn", "tl"}
CONSONANT = re.compile(r"[^aeiouáéíóúü]", re.I)


def risky(core: str) -> str | None:
    letters = re.sub(r"[^A-Za-zÁÉÍÓÚÑáéíóúñü]", "", core)
    if len(letters) < 2 or any(c.isdigit() for c in core):
        return None
    if letters.isupper() and len(letters) <= 5:
        return "acronym"
    # A capital after the first letter: plural acronyms and brand names ("GPUs", "OpenAI"); HSBC's lint missed them.
    if not letters.isupper() and any(c.isupper() for c in letters[1:]):
        return "mixed case"
    if ENGLISH.search(letters) or FOREIGN_END.search(letters):
        return "foreign spelling"
    if all(CONSONANT.match(c) for c in letters[:2]) and letters[:2].lower() not in SPANISH_ONSETS:
        return "foreign spelling"
    return None


def scan(act: str) -> list[tuple[str, str, str]]:
    """(core, reason, lexicon status or '') for every plain token worth a pronunciation decision."""
    markup = (ROOT / "work" / act / f"{act}.script.txt").read_text(encoding="utf-8")
    out, seen = [], set()
    for para in markup.strip().split("\n\n"):
        prev = ""
        for m in script.TOKEN.finditer(para):
            if m.group(5):
                continue  # [audio tag]: a direction for the voice, not a word it says (NAR-14)
            sentence_start = not prev or re.search(r"[.?!:…]$", prev) is not None
            prev = m.group(0)
            if not m.group(4):
                # {display|spoken}: the spoken half was written on purpose, but a respelled name or acronym inside it
                # ("{S&P 500|ese and pi quinientos}") is still a pronunciation decision for the user's ear: it reached
                # them first in the cut, read two ways (fed28 reel)
                cores = [script.CORE.match(w).group(2) for w in m.group(1).split()]
                names = [c for c in cores if risky(c)]
                if names:
                    entry = next((script.lexicon_entry(c) for c in names if script.lexicon_entry(c)), None)
                    core = script.CORE.match(m.group(1)).group(2)
                    if core not in seen:
                        seen.add(core)
                        out.append((core, "respelled", entry["status"] if entry else ""))
                continue
            core = script.CORE.match(m.group(4)).group(2)
            entry = script.lexicon_entry(core)
            why = "lexicon" if entry else risky(core)
            # A capital mid-sentence is a name: decide it once ("Fed" and "Times" passed the spelling checks, Brent
            # reel). Accented names ("Irán", "Petróleo") read as Spanish and are left alone.
            if not why and not sentence_start and core[:1].isupper() and not re.search(r"[áéíóúñÁÉÍÓÚÑ]", core):
                why = "name"
            if why and core not in seen:
                seen.add(core)
                out.append((core, why, entry["status"] if entry else ""))
    return out


def lint(acts: list[str]) -> int:
    missing = 0
    for act in acts:
        for core, why, status in scan(act):
            if not status:
                missing += 1
                print(f"   {act}: {core!r} ({why}) is not in brand/pronunciation.json: decide how the voice says it")
            elif status == "proposed":
                # a braced respelling ("Nasdaq 100") takes its status from the name inside it, which has the entry
                entry = script.lexicon_entry(core)
                said = repr(entry["spoken"]) if entry else "its braced spelling"
                print(f"   {act}: {core!r} → {said} is proposed, not yet approved by ear")
    print(f"{missing} undecided word(s)")
    return missing


def _voice_of(act: str) -> str:
    """The voice an act was recorded in, from its timeline file (a video keeps its voice, NAR-1)."""
    found = [p.name.split(".")[2] for p in (ROOT / "studio" / "src" / "data").glob(f"{act}.timeline.*.json")]
    if len(found) == 1:
        return found[0]
    if DEFAULT_VOICE in found:
        return DEFAULT_VOICE
    raise SystemExit(f"{act}: timelines for {found or 'no voice'}; pass --voice <voice>")


def proof(out: Path, acts: list[str], voice: str | None = None, include_as_is: bool = False,
          pad: float = 0.45, gap: float = 0.7) -> None:
    """One clip: each flagged word with a little context, in script order, from the assembled act WAVs."""
    import json
    sr = vo_assemble.SR
    pieces, listing = [], []
    for act in acts:
        flagged = {core for core, _, status in scan(act) if include_as_is or status != "as-is"}
        tl = json.loads((ROOT / "studio" / "src" / "data" / f"{act}.timeline.{voice or _voice_of(act)}.json")
                        .read_text(encoding="utf-8"))
        wav = ROOT / "studio" / "public" / tl["vo"][0]["src"]
        x = vo_assemble.decode(wav)
        for w in tl["words"]:
            core = script.CORE.match(w["text"]).group(2)
            if core in flagged:
                a, b = int(max(0, w["start"] - pad) * sr), int((w["end"] + pad) * sr)
                pieces += [x[a:b], np.zeros(int(gap * sr), np.float32)]
                listing.append(f"{act} {w['start']:6.2f} s  {w['text']}")
    if not pieces:
        print("nothing to proof")
        return
    tmp = out.with_suffix(".wav")
    vo_assemble.write_wav(tmp, np.concatenate(pieces))
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp), "-b:a", "128k", str(out)], check=True)
    tmp.unlink()
    print(f"{out} ({len(listing)} words):")
    for i, line in enumerate(listing, 1):
        print(f"  {i:2d}. {line}")


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "lint":
        sys.exit(1 if lint(args) else 0)
    elif cmd == "proof":
        voice = args[args.index("--voice") + 1] if "--voice" in args else None
        rest = [a for a in args if not a.startswith("--") and a != voice]
        proof(Path(rest[0]), rest[1:], voice=voice, include_as_is="--all" in args)
    else:
        raise SystemExit(__doc__)
