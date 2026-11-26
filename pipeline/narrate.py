"""Records an act's narration in one voice and builds the timeline Remotion renders from.

    python -m pipeline.narrate --all faraon nvda-act1 nvda-act2 nvda-act3   # every act of a video at once (default)
    python -m pipeline.narrate --all faraon nvda-act1 nvda-act2 --reuse     # rebuild all timelines, no TTS
    python -m pipeline.narrate act1 faraon                       # one act: TTS + timings + listen-back check
    python -m pipeline.narrate act2 faraon --prev act1 --next act3   # keep delivery continuous across acts
    python -m pipeline.narrate act1 faraon --reuse               # rebuild the timeline (e.g. after editing gaps.json)

A video keeps the voice it was recorded with (NAR-1): re-records of Alejandro videos pass `alejandro`.

`--all` takes the acts in story order: each act gets its neighbours as continuity context, the takes are
requested concurrently (3 at a time, the ElevenLabs plan's limit), then each act is listened back and
assembled in order. Each act's request is exactly what the one-act command would send (continuity context is
the neighbours' text, not their audio), so the takes are the same; only the waiting overlaps (NAR-5).

Reads `work/<act>/<act>.script.txt` (markup per playbook NAR-2) and optional `work/<act>/gaps.json`.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from . import eleven, qa_audio, script, timeline, vo_assemble
from .env import ROOT
from .voices import MODEL, VOICES

TTS_CONCURRENCY = 3  # ElevenLabs allows 3 concurrent requests on this plan


def _neighbor_text(act: str | None, last: bool) -> str | None:
    """Spoken text of the adjacent act's last (or first) paragraph, for ElevenLabs continuity context."""
    if not act:
        return None
    path = ROOT / "work" / act / f"{act}.script.txt"
    if not path.exists():
        return None
    # Without audio tags: a neighbour's direction must not colour this act (a tag carries forward, NAR-14).
    paragraphs = script.spoken_text(path.read_text(encoding="utf-8"), tags=False).split("\n\n")
    return paragraphs[-1] if last else paragraphs[0]


def _paths(act: str, voice: str):
    work = ROOT / "work" / act / "vo"
    work.mkdir(parents=True, exist_ok=True)
    markup = (ROOT / "work" / act / f"{act}.script.txt").read_text(encoding="utf-8")
    return markup, work / f"{act}-{voice}.mp3", work / f"{act}-{voice}.words.json"


def record(act: str, voice: str, prev: str | None = None, nxt: str | None = None) -> None:
    """The paid step: one take for the act, its character alignment and the on-screen word timings."""
    v = VOICES[voice]
    markup, mp3, words_path = _paths(act, voice)
    # A take that slips on a word is re-taken with another seed, recorded in gaps.json ("seed", with a "_seed_why").
    seed = int(timeline.load_gaps(act).get("seed", 1234))
    res = eleven.tts(script.spoken_text(markup), v["id"], mp3, model_id=MODEL, job=act, asset=f"vo-{act}-{voice}",
                     voice_settings=v["settings"], seed=seed,
                     previous_text=_neighbor_text(prev, last=True), next_text=_neighbor_text(nxt, last=False))
    words = script.word_timings(markup, res["alignment"])
    words_path.write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")


def listen(act: str, voice: str) -> dict:
    """Listen-back check of the take (NAR-6): transcript diff and pace."""
    markup, mp3, words_path = _paths(act, voice)
    words = json.loads(words_path.read_text(encoding="utf-8"))
    # Tags are not said: a tag in the transcript ("insert: 'grave'") means the voice read it aloud (NAR-14).
    check = qa_audio.check(mp3, script.spoken_text(markup, tags=False))
    script_wpm = round(len(words) / check["duration_s"] * 60, 1)
    print(f"{voice}: {check['duration_s']} s · {script_wpm} script words/min "
          f"({check['words_per_min']} spoken) · match {check['match']}")
    for issue in check["issues"]:
        print("   ", issue)
    return check


def build(act: str, voice: str) -> dict:
    """Tempo, one assembled WAV with checked joins (NAR-13) and the timeline JSON Remotion reads."""
    _, mp3, words_path = _paths(act, voice)
    words = json.loads(words_path.read_text(encoding="utf-8"))
    public = ROOT / "studio" / "public" / act
    cfg = timeline.load_gaps(act)
    tempo = float(cfg.get("tempo", 1.0))
    if abs(tempo - 1.0) > 1e-6:
        # NAR-11: eleven_v4 ignores voice_settings.speed, so pace is changed in post (pitch kept).
        # Up to ×1.15 since fondos (the user's pace test, 2026-11-02); re-run the listen-back on every stretched take.
        if not 0.9 <= tempo <= 1.15:
            raise SystemExit(f"gaps.json tempo {tempo} is outside 0.9–1.15; re-record or trim instead")
        words = [{**w, "start": round(w["start"] / tempo, 3), "end": round(w["end"] / tempo, 3)} for w in words]
        print(f"tempo ×{tempo:g} applied in float (pitch kept)")
    # NAR-13: one sample-accurate WAV per act, cut in measured silence, with fades (L-050).
    x = vo_assemble.decode(mp3, tempo)
    y, shifted, meta, report = vo_assemble.assemble(x, words, timeline.gaps_for(words, cfg),
                                                     lead_in=float(cfg["lead_in"]), tail=float(cfg["tail"]))
    wav = public / f"vo-{voice}.wav"
    vo_assemble.write_wav(wav, y)
    tl = {"fps": 30, **meta, "vo": [{"src": f"{act}/vo-{voice}.wav", "at": 0, "from": 0, "to": round(meta["durationInFrames"] / 30, 3)}],
          "words": shifted}
    out = ROOT / "studio" / "src" / "data" / f"{act}.timeline.{voice}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"timeline {out.name}: {tl['duration']} s, {tl['durationInFrames']} frames · {wav.name}")
    if not vo_assemble.print_report(report):
        raise SystemExit(f"{act}: a splice failed the check (see above); adjust gaps.json or re-record")
    return tl


def narrate(act: str, voice: str, reuse: bool = False, prev: str | None = None, nxt: str | None = None) -> dict:
    if not reuse:
        record(act, voice, prev, nxt)
        listen(act, voice)
    return build(act, voice)


def narrate_all(acts: list[str], voice: str, reuse: bool = False) -> list[dict]:
    """Every act of a video, in story order: takes requested concurrently, then listened back and built in order."""
    if not reuse:
        jobs = [(a, acts[i - 1] if i else None, acts[i + 1] if i + 1 < len(acts) else None) for i, a in enumerate(acts)]
        with ThreadPoolExecutor(TTS_CONCURRENCY) as ex:
            for f in [ex.submit(record, a, voice, p, n) for a, p, n in jobs]:
                f.result()
    tls, failed = [], []
    for a in acts:
        print(f"\n== {a}")
        if not reuse:
            listen(a, voice)
        try:
            tls.append(build(a, voice))
        except SystemExit as e:
            print(e)
            failed.append(a)
    total = sum(t["durationInFrames"] for t in tls)
    print(f"\n{len(tls)} acts, {total} frames = {total / 30:.2f} s of narration (before any ending card)")
    if failed:
        raise SystemExit(f"joins failed in: {', '.join(failed)}")
    return tls


def _flag(name: str) -> str | None:
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if __name__ == "__main__":
    reuse = "--reuse" in sys.argv
    if len([a for a in sys.argv[1:] if a != "--reuse"]) < 2:
        raise SystemExit(__doc__)
    if "--all" in sys.argv:
        rest = [a for a in sys.argv[sys.argv.index("--all") + 1:] if a != "--reuse"]
        narrate_all(rest[1:], rest[0], reuse=reuse)
    else:
        narrate(sys.argv[1], sys.argv[2], reuse=reuse, prev=_flag("--prev"), nxt=_flag("--next"))
