# Presenter: our on-screen host

> **Paused 2026-10-28** (decisions.md): no video uses the presenter until the user re-enables him (they are polishing him in another session). Concept sheets plan no presenter beats; the rules below stay for his return.

A presenter is one designed character who appears on screen part of the time and says our own narration in El Faraon's voice. He is cut out of a green backdrop so the b-roll and explainers sit behind him, the green-screen look of creator reels. An avatar model animates our fixed portrait from the narration audio we already record, so he says exactly the approved script, on its timing, and every beat stays anchored to a word. *Origin: the user, 2026-10-26, choosing two proposals from the avatar brainstorm: a presenter on screen only part of the time (hook, transitions, close) with b-roll in between, and one designed character reused every video. First trial 2026-10-27 (L-127).*

## What and when

**PRE-1** `trial` **Part-time.** He presents the hook (from frame 1; frame 0 stays the cover, CD-21), at most two transitions or re-hooks, and the close. B-roll and explainers carry everything in between. That comes to about 20–40 s per 3 minutes, roughly 10–20% of the runtime, mostly from beats that would otherwise be type-only (re-hooks, the closing line: CD-6, CD-20). He never carries a mechanism or a number. Explainers sit above or beside him, a figure never sits over his face, and when a mechanism needs the whole frame he leaves first (CD-1, CD-2). On the concept sheet the carrier column says "presenter", with his span (from word → to word), his layout (PRE-6) and what sits above him. His own seconds are not b-roll: CD-23's share counts the photo or footage above him like any other, never him.

**PRE-2** `core` **One character, reused.** The presenter is candidate e from the casting trial (late forties, side-parted dark hair, clean-shaven, navy jacket over a light grey shirt; the user's pick, 2026-10-27): `brand/presenter/portrait.png`, with `brand/presenter/presenter.json` holding his name, look, prompt, model, seed and the date he was picked. Both files are versioned, and his portrait is the only image in git. Every video uses that same portrait, so he is the same person every time. Never regenerate, retouch or vary him per video. A new look, a second presenter or a different voice is the user's decision (decisions.md).
- **Not a real person.** His look prompt names no one and asks for no resemblance to anyone.
- **Wardrobe.** No green, because the key turns green see-through (PRE-5), and no logos.
- **Voice.** He speaks only with the narrator he was picked for (El Faraon). A video recorded with another voice has no presenter.

**PRE-3** `trial` **Honest about what he is.** He is a virtual presenter made with AI.
- **Instagram's AI label.** Turn on the AI label for every reel he appears in: Meta asks for a label on realistic AI-made video of people. The review page reminds the poster. Any wording about him in the caption or bio is the user's call.
- **No credentials.** He never claims to be a person, an analyst or an adviser. No name tag with a title, and nothing beyond the script, which stays our editorial voice. The legal notice stays on the end card (FC-6).
- **Real people stay real.** Real people are never animated (MED-1); the avatar models only ever get our portrait. He never appears in a frame with a real person's photo as if they were together, and never reacts to one (MED-4: composites stay graphic). He never appears next to our call to action together with a real person or brand.

## Generation

**PRE-4** `trial` **One take per segment, from the final narration.**
- **Model and tool.** HeyGen Avatar IV, the scorecard's top row (the user's pick, 2026-10-27; `DEFAULT_MODEL` in `pipeline.avatar`). Generate with `pipeline.avatar make <video>` from `work/<video>/presenter.json`, dry-run first, one take; generate again only when QA fails.
- **When.** Segments are generated once the narration and pacing are final: after Gate 2b (the animatic shows his still portrait in his place), before the build, when tails, tempo and re-records are done. A re-record or tempo change inside a segment means generating it again. A pause changed anywhere, even right next to the segment, only moves it: the record hashes his words alone and keeps the clip's lead, so `make` re-places it at no cost, and `check` says which case applies. A new portrait or model means new takes.
- **Where to cut.** A segment starts at the start of a sentence or phrase and ends at the end of one. The tool keeps up to 0.3 s of quiet before the first word and 0.4 s after the last, never cutting into a neighbouring word. His entrance and exit play over that quiet.
- **Short segments.** Models with a minimum length (MiniMax 5 s, OmniHuman 4 s) get silence padded on, and the clip is trimmed back.

| Model (key in `pipeline.avatar`) | fal endpoint | Output | List $/s | Trial, 2026-10-27 (10.55 s hook line, El Faraon, candidate a) |
|---|---|---|---|---|
| HeyGen Avatar IV (`heygen`) | `fal-ai/heygen/avatar4/image-to-video` (9:16, 1080p, `expressive`) | 1080×1920, 25 fps | 0.10 | Closest to the portrait; framing steady; hands stay out of frame; lips close on most p/b/m; 109 s. On face e (the pick, same line): the face held, 118 s; the portrait's warm resting smile carries into serious words ("castiga") |
| HeyGen Avatar IV, `stable` (`heygen-stable`) | same, `talking_style: stable` | 1080×1920, 25 fps | 0.10 | Face e: frames nearly identical to `expressive` at the same moments; the style setting doesn't change his expression. HeyGen's only expression option is `happy` |
| Kling AI Avatar v2 Pro (`kling-pro`) | `fal-ai/kling-video/ai-avatar/v2/pro` | 1072×1920, 30 fps | 0.115 | Most reliable lip closures; natural but large hand gestures in the lower frame; face rounder than the portrait; pads 1.7 s at the end; 342 s |
| OmniHuman v2 (`omnihuman`) | `bytedance/omnihuman/v2` | 716×1284, 24 fps | 0.105 | Good closures; some hand gestures; looks a little older than the portrait; 720p; 175 s |
| MiniMax H3 Max lip sync (`minimax`) | `minimax/h3-max/lip-sync/image-to-video` (1080P) | 1080×1920, 24 fps | 0.05 | Cheapest; zooms in during the shot (his size changes under the graphics); a red mark appears at the hairline; 56 s |
| Kling AI Avatar v2 Standard (`kling`) | `fal-ai/kling-video/ai-avatar/v2/standard` | 720×1280, 30 fps | 0.056 | Like Pro at 720p; hands in frame; 250 s |
| VEED Fabric 1.0 (`fabric`) | `veed/fabric-1.0` (720p) | 736×1312, 25 fps | 0.08 (480p list; 720p bills more) | Head moves around the frame; face drifts younger; 81 s |
| sync-3 (`sync`) | `fal-ai/sync-lipsync/v3/image-to-video` | input size (1536×2752), 25 fps | 0.133 | Mouth open on b and m; face thinner; 268 s |

Lip timing was measured, not judged by eye. Each model returns our audio muxed with its clip, and cross-correlating it with the slice we sent put all seven within 0–23 ms (under one frame). HeyGen's 23 ms is about the AAC encoder's priming (1024 samples at 48 kHz), not late lips. `make` keeps the measurement as `offset_measured` and records `offset` only from 40 ms up, which `<Presenter>` then trims. Whether the lips look natural in motion is the user's eye, like voice and music (decisions.md, "Working style"). Add a row whenever a model is tried.

**PRE-5** `core` *(measured on the trial)* **The key.** `pipeline.avatar key` builds a colour-difference matte: how far green exceeds the larger of red and blue, with thresholds set from the backdrop's own colour. The same expression clamps green to that larger value, which removes the spill. ffmpeg's `chromakey` works on chroma alone and made the light-blue shirt half see-through. The colour-difference matte keeps blues, greys and skin solid and leaves a clean hair edge on both dark and light grounds. It is local and free: about 25 s for a 10 s clip, written as VP9 WebM with alpha for `<OffthreadVideo transparent>`. `--bria` uses fal's video background removal ($0.05/s) only for a clip whose backdrop isn't a clean green; the tool refuses to key one locally.

## On screen

**PRE-6** `trial` **Layouts** (`studio/src/components/Presenter.tsx`, judged on phone-width stills of Lula part 2's hook):

| Layout | Where he is | What sits above him | Subtitles |
|---|---|---|---|
| `lower` | Centred, head top ≈ y 1070, chin ≈ y 1430, body running off the bottom and fading into the ground | The b-roll or explainer, designed for y 230–840, x 64–930 (LEG-5: 40 px clear of a two-line subtitle, which starts at y 886) | Above his head: centred on y 1000, `grow="up"` (one line y 962–1038; a second line goes above, never onto his hair) |
| `left` / `right` | The same band, off to one side | As `lower`, and the other side beside him (y 1080–1440) | As `lower` |
| `full` | A talking head filling the frame (the hook, the close) | Ambient b-roll or the brand ground behind him | y 1310, on his chest |

- **Nothing covers his mouth.** At LEG-5's y 1310, subtitles crossed his mouth in the band layouts; this table is LEG-5's exception. `presenterCaption(frame, fps, spans, fallback)` gives the act's `<Narration>` the subtitle height and growth per frame. It switches on his first word and back on the next word after his last, so the move lands on a subtitle chunk boundary, never under a chunk still held on screen. Type and figures keep clear of his face.
- **Layer order:** the b-roll or explainer, then the navy ground fade (`ground`), then the presenter, then the subtitles. Place `<Presenter>` before `<Narration>`.
- **Explainers above him** are designed for the band at full legibility sizes (LEG-1). An explainer that needs the whole frame waits until he leaves (LEG-8: split the beat rather than shrink the type).
- **Motion.** He rises in over the quiet before his first word and sinks out over the quiet after his last, his opacity following the eased move (a ×3 fade-in and a squared fade-out popped in one or two frames on every entrance and exit of his first video, L-130). On a warning line his resting smile after the last word reads against it: `sinkFrom` starts the sink mid-word. An act that opens on him right after a join takes `enter="cut"`, so its first frames are not an empty page. While he rises, `presenterRising()` hides the subtitle held from before him (the act's `<Narration>` uses it). Two presenter beats back to back in the same layout become one segment rather than an exit and an entrance.
- **Same frame across beats.** Same layout and size for the same kind of beat in a video; only `full` → `lower` changes size, and only across a cut with a cause.

**PRE-7** `trial` **QA.**
- **Pass A:** `pipeline.avatar check <video>` passes: every segment still matches the narration it was made from, and its file exists.
- **Pass B** (and the act critic):
  - his lips close on p, b and m, and his teeth and tongue hold steady;
  - his eyes blink with no fixed stare;
  - he looks like the portrait in every segment;
  - his framing holds steady (no zoom during a segment);
  - no hands, or plausible ones;
  - the hair edge is clean on the real background, with no green fringe and no halo;
  - nothing covers his mouth;
  - his expression doesn't fight the line (his resting smile on a loss or a warning: a cut to b-roll or the `lower` layout makes it smaller);
  - the AI-label reminder is on the review page.

## Workflow

1. **Concept sheet** (phase 3): the presenter beats with span, layout and what sits above him (PRE-1, PRE-6).
2. **Gate 2:** the presenter plan, with a still of each layout he uses, made from the portrait. No video is generated before the narration exists.
3. **Narration** (phase 4), then the spec `work/<video>/presenter.json` from the concept sheet.
4. **Generate** after Gate 2b, before the build (the animatic shows his still portrait): `make --dry-run`, then `make` (3 segments at a time; each finished segment is recorded at once, so a failure never loses one already paid for).
5. **Build:** import the record (`import presenter from '../data/<video>.presenter.json'`). In the act, place `<Presenter seg={presenter.hook} layout="lower" />` before `<Narration />`. Before builders start, Claude wires the video's kit: its `<Narration>` takes the presenter spans and passes `presenterCaption(…)`'s `y` and `grow` to `<Caption>`, and the shared objects file fixes each presenter beat's layout and what sits above him (builders don't edit the kit).
6. **QA:** PRE-7.
7. **Deliver:** the review page carries the AI-label reminder (PRE-3).

```bash
# the character (done once; the user picks)
.venv/Scripts/python -m pipeline.avatar portrait work/presenter/looks.json [--only <tag>] [--dry-run]   # Nano Banana 2.1, 2K, ~$0.07 each
.venv/Scripts/python -m pipeline.avatar pick work/presenter/candidates/<tag>.png --name "<name>"
# a video's segments, from work/<video>/presenter.json
.venv/Scripts/python -m pipeline.avatar make <video> --dry-run
.venv/Scripts/python -m pipeline.avatar make <video> [--only <id>] [--force]
.venv/Scripts/python -m pipeline.avatar check <video>                  # Pass A
# testing only (AI-5): one line through several models, keyed, side by side in work/presenter/<tag>/grid.mp4
.venv/Scripts/python -m pipeline.avatar trial <act> "<from word>" "<to word>" --models heygen,kling-pro,omnihuman --portrait <png> [--tag <t>]
.venv/Scripts/python -m pipeline.avatar key <clip.mp4> <out.webm> [--bria]
```

Spec:

```json
{"video": "nvda", "model": "heygen",
 "segments": [{"id": "hook", "act": "nvda-act1", "from": "En", "to": "otras?", "why": "the hook's question"},
              {"id": "close", "act": "nvda-act6", "from": "El", "to": "expuesto.", "nth": 2, "why": "the closing line"}]}
```

## Costs

Generation is billed per second of audio sent, and the key is free. At HeyGen's list price ($0.10/s), 30 s of presenter costs about $3 a video. The ledger prices these models at list × seconds until a bill calibrates them (COST-3). The trial cost $7.31: seven takes of 10.55 s ($6.75) plus eight candidate portraits ($0.56); a 6 s HeyGen segment through `make` (the production path) cost $0.60 and took 173 s; face e's two HeyGen takes (expressive and stable) $2.11. First production video (Anthropic, 2026-10-27): four HeyGen segments, 30.8 s of audio, $3.08 at list, 86–101 s each (3 at a time), lip offsets 23 ms (AAC priming, not trimmed); on screen ≈ 30 s, 17% of the runtime; the act critics passed his face, framing, hands and hair edge in every segment and noted his lips staying open through two p's (the user's eye). Presenter work to date: $13.10.
