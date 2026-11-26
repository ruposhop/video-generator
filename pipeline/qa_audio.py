"""Listens back to generated narration: transcribes it locally and diffs it against the script."""
import difflib
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

# Whisper's language: the narration's, from brand.json `locale` ("es", "en-US" → "en").
LANGUAGE = json.loads((Path(__file__).resolve().parents[1] / "brand" / "brand.json").read_text(encoding="utf-8"))["locale"].split("-")[0]


def _norm(text: str) -> list[str]:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", text)


@lru_cache(maxsize=1)
def _model():
    from faster_whisper import WhisperModel
    return WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=12)


def _pcm16k(audio: Path):
    """Decode with ffmpeg (sidesteps PyAV version drift) to 16 kHz mono float32."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def check(audio: Path, expected: str) -> dict:
    segments, info = _model().transcribe(_pcm16k(audio), language=LANGUAGE, word_timestamps=True, vad_filter=False)
    words = [w for s in segments for w in s.words]
    heard = " ".join(w.word.strip() for w in words)
    exp, got = _norm(expected), _norm(heard)
    sm = difflib.SequenceMatcher(a=exp, b=got)
    issues = [f"{op}: '{' '.join(exp[i1:i2])}' -> '{' '.join(got[j1:j2])}'"
              for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    gaps = [(round(b.start - a.end, 2), a.word.strip(), b.word.strip()) for a, b in zip(words, words[1:])]
    longest = sorted(gaps, reverse=True)[:3]
    dur = info.duration
    return {
        "audio": audio.name,
        "duration_s": round(dur, 2),
        "words_per_min": round(len(exp) / dur * 60, 1),
        "match": round(sm.ratio(), 3),
        "issues": issues,
        "longest_pauses": longest,
        "heard": heard,
    }


if __name__ == "__main__":
    expected = Path(sys.argv[1]).read_text(encoding="utf-8")
    for a in sys.argv[2:]:
        r = check(Path(a), expected)
        print(f"\n== {r['audio']}  {r['duration_s']}s  {r['words_per_min']} wpm  match={r['match']}")
        for i in r["issues"]:
            print("   ", i)
        print("    pauses:", r["longest_pauses"])
