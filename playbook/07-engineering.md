# Engineering

## Layout

```
brand/              brand.json (tokens), logo/ (SVG variants), guide/ (brand guide: template.html → build.py → index.html),
                    presenter/ (portrait.png and presenter.json: the one presenter, versioned, 05c)
pipeline/           Python tools (see the table below)
studio/             Remotion project
  src/brand/        tokens.ts (reads brand.json; progress, mix, esNumber), fonts.ts, Logo.tsx
  src/components/   Background, Caption, Chart (SignalLine, smoothPath), Type (Label, Headline), SafeZone,
                    Media (Photo, Credit, LogoChip: real logos and photos, 05b),
                    Presenter (the keyed presenter, layouts, presenterCaption: 05c)
  src/lib/          timeline.ts: word-anchored timing shared by every video
  src/compositions/ StyleFrames, BrandSting, BrandSampler (brand guide renders)
  src/act1/         the demo act (template): Act1.tsx, timeline.ts (its data), scenes/
  src/data/         <act>.timeline.<voice>.json; <video>.media.json (file, kind, credit, size per item; written by pipeline.media);
                    <video>.presenter.json (each presenter segment's file, act second and lip offset; pipeline.avatar)
  public/<act>/     vo-<voice>.wav (one assembled file per act, NAR-13), music.mp3, sfx/, AI clips
  public/<video>/media/  real logos, photos, stock clips and cut-outs (pipeline.media)
  public/<video>/presenter/  keyed presenter segments, VP9 WebM with alpha (pipeline.avatar)
work/<act>/         <act>.script.txt, gaps.json, shots.json, audio.json, brief.md, vo/, shots/, review/
work/<video>/       concepts.md, media.json (each real file's source, author, licence, credit), media/candidates/,
                    presenter.json (the presenter's segments), presenter/ (audio slices and raw clips)
renders/            rendered and mastered videos, .srt files
costs/ledger.jsonl  every paid API call
playbook/           this playbook
requirements.txt    pinned Python packages for .venv
.gitignore          media, renders, .env, .venv and node_modules stay out of git
```

| Tool | Does |
|---|---|
| `narrate` | Records an act, word timings, listen-back check, timeline JSON |
| `audition` | One voice on an act's audition paragraph beside the other takes; adds a Voice Library voice to My Voices (dry-run shows cost) |
| `pron` | Pronunciation lint before recording; proof clip of flagged words after (`--all` adds the as-is words) |
| `shot` | AI start frames + image-to-video from `shots.json` (dry-run shows cost) |
| `audio_assets` | Music bed + effects from `audio.json` (dry-run shows cost) |
| `clip_probe` | Event timing (brightness over time) and a coordinate grid for an AI clip |
| `media` | Real logos, photos and stock clips with their licence on record: Commons search, fetch, add, cut-outs (fal, logged), check, post-caption credits ([05b](05b-sourced-media.md)) |
| `avatar` | The presenter: candidate portraits, the pick, lip-synced segments from the act's own narration (fal, logged), the colour-difference key, `check`, model trials with a side-by-side grid ([05c](05c-presenter.md)) |
| `master` | Loudness to −14 LUFS / −1 dBTP; phone copy sized to ~13 MB |
| `srt` | Subtitle file with the same chunking as the burned-in captions |
| `sheet` | Contact sheets and phone-width frame grabs |
| `lint_text` | Flags literal text sizes under the brand floor (36 px; `--path` for one video's code) |
| `lint_brief` | Checks the copy a concept sheet and brief prescribe (NUM-2 errors, FC-3 and LEG-10 warnings) |
| `idle_scan` | Near-empty and still stretches in a render |
| `text_load` | Frames that ask the viewer to read too much (heavy, stacked meta lines, echoes) and text under 36 px as rendered, from a census of the DOM (`studio/tools/text-census.mjs`, `components/Census.tsx`; CD-24) |
| `caption_parity` | The burned-in subtitle chunks (`Caption.tsx`, via `studio/tools/caption-chunks.mjs`) against `srt.py` on every timeline (CAP-1) |
| `music_level` | Profiles a generated music bed and levels its long-term curve, keeping its breaks (L-090) |
| `cover_grid` | A cover's 3:4 crop at true profile-grid size (L-079) |
| `ledger` | Cost summary per job |
| `fal`, `eleven` | API clients that log every call (`fal reconcile` with an admin key) |
| `script`, `timeline`, `qa_audio`, `voices`, `env` | Markup parser, gaps and timeline builder, transcription check, voice registry, keys |

Python always runs from the project root as `.venv/Scripts/python -m pipeline.<tool>`; system Python lacks the packages. Recreate the environment with `python -m venv .venv` and `.venv/Scripts/python -m pip install -r requirements.txt`. Keys are in `.env` as `ELEVEN_LABS`, `FAL_AI` and optionally `FAL_ADMIN`; never print them.

## New video in the studio

1. Create `studio/src/<act>/` with `<Act>.tsx`, `timeline.ts` and `scenes/`. Copy the shape of `act1/`, not its scenes.
2. In `<act>/timeline.ts`, import `../data/<act>.timeline.<voice>.json` for each voice and re-export `makeTimeline`, `TimelineProvider`, `useTL` from `../lib/timeline` (see `act1/timeline.ts`).
3. Register the composition in `src/Root.tsx` with `calculateMetadata` returning the chosen voice's `durationInFrames`, and `defaultProps` `{showSafe: false, voice: '<the video's voice>'}` (`'faraon'` by default, NAR-1).
4. Reference assets as `staticFile('<act>/…')`. Set the act's `MUSIC_SECONDS` to the real length of its bed.
5. Reuse `components/`, `brand/` and `lib/`; promote anything a second video needs into `components/`. Real logos and photos go through `components/Media.tsx` with the items of `../data/<video>.media.json` (`media.trump`); never type a media path or a credit by hand (MED-5). Remotion's `<Img>` takes SVG logos as they are; a cut-out is a transparent PNG (`Photo fit="contain"`, and `fade` when its crop line stays in frame). The presenter goes through `components/Presenter.tsx` with the segments of `../data/<video>.presenter.json` (`presenter.hook`), placed before `<Narration>`, whose `<Caption>` takes `presenterCaption(…)`'s `y` and `grow` (PRE-6; Claude wires this into the video's kit before builders start); `<OffthreadVideo transparent>` renders his alpha (slower than opaque video, about a minute for an 11 s lab render).
6. For several acts in one video, see "Build protocol" under "Parallel by default" in [00-workflow.md](00-workflow.md): a parent composition plays the acts in a `<Series>`. The pattern (from the original studio's five-act Black Saturday reel, whose source is not shipped), all inside `studio/src/<video>/`: `timeline.ts` (one timeline per act, `ACT_TIMELINES`, the ending length); `act1.tsx` … `act<N>.tsx` (one file per act, plus `act<N>-*.tsx` parts, so several builders can work at once; `acts.tsx` lists them; beats are `<Beat from to>` local-clock sequences started on words, and objects that persist across beats are one component with in-beat reveals keyed to word frames); `objects.tsx` (what more than one act draws, and the conventions); per-act compositions `<Video>Act1`… for fast renders; `kit.tsx` (`Beat`; `Narration`, which plays the act's one assembled WAV from frame 0 with the subtitles; `Sfx`; `Footage` for graded AI clips; beat layouts), built once per video or promoted into `components/` when a second video needs it; and the parent composition (the `<Series>`, the ending, one music bed on the global clock).

**Model worlds (isometric boards).** Chips drew its story as a circuit board through one projector in its objects file (`boardProjector`, `Cam` with `tilt` and `rot`, a board drawn from one state object, `Block`, `Trace`, `Silk`), so blocks, traces, chart data printed on a block's top and label anchors stay registered at any camera. Three things to check before builders start: a true 45° isometric turn widens a tall layout to about (w + h) × 0.7 and ran off a 9:16 frame, so whole-board views tilt the board square to the frame (35° elevation) and only close-ups turn (L-097); render the lab at every camera preset the video will use and look for occlusion (a 140-unit block hid a whole trace behind it, so traces that run behind blocks draw over them when tilted: `over`) and for labels that land on the wrong object or share a row with the flag (L-098); lay out repeated objects in rows that stay apart when tilted. A turned view lowers whatever stands further right (Oracle: at a 24° turn the INVIERTE prism stood ~60 px lower, so a stack of equal height on its left looked taller): compare heights with a dashed level line across, and use a small turn (~15°) for side-by-side comparisons (L-152).

**Code-drawn maps.** `studio/tools/project-map.mjs` projects Natural Earth 1:10m country shapes (world-atlas 2.0.2, d3-geo, topojson-client, installed in a scratch folder, not the studio) into a JSON of SVG paths in world pixels; a video's objects file draws them with a camera transform (`project`, `toScreen`; first used on Brent). Use the countries, never the `land` layer: its clipped polygon inverts under d3 (L-081). Check every route waypoint lies in open water (the tool prints any on land).

**Pushes inside a layered frame** `trial` (midterms act 4, L-188): a push into one row of a board scales only the board, clipped to the canvas (y 340–1230), while the fixed layers (headers, footnotes, subtitles) stay put; the other rows fade in the push's first ~4 frames and come back on the pull-back, so nothing slides through a fixed layer. A shared object's count-up is checked in the lab at its first frames, not only settled (L-187).

**Camera zooms between two framings** run about the one point that sits at the same screen spot in both (the similarity's fixed point), with the scale moving geometrically: a blend about the screen centre slid gigantes' push from Intel's tile to Amazon's (its `mixMapCam` helper; L-161).

**Code-drawn heatmaps.** The original studio's gigantes reel (its script and component are not shipped) turned one Yahoo snapshot of the S&P 500 (Wikipedia's constituent list with GICS sector and sub-industry; the crumb'd `v7/finance/quote` for market value and change) into a squarified treemap (sector → sub-industry → member, area = market value) and a one-cell-per-member breadth grid, with the day's stats (breadth, cap-weighted change, a block's share of the fall). A `Heatmap` component drew it with a camera, a treemap ↔ grid morph, sign colours for the count, highlight sets, the giants' logos and pins. Colour saturates at ±3% (the finviz convention). Labels: both lines at one size ≥ 36 px, wholly inside the safe area, a giant's tile shows logo + move (L-170). Rebuild it this way for any index-day story.

**Joined shapes keep their outline (L-243).** When shapes overlap to make one object (fingers on a palm, a thumb), never hide the seam with a paper-coloured patch: it erases the contour too. Draw them as one SVG silhouette: every shape stroked first at twice the line width, then every shape filled on top, so only the union's outline shows. Check closed shapes (a gauge, a card) for a missing side, and text against the edge of a rotated card.

## Timing

**ENG-1** `core` Scenes read absolute frames from the word timeline through `useTL()` (`at`, `endOf`, `before`, `word`). The act's root wraps each scene in `Span`, which renders it only inside its frame range. No scene hard-codes seconds. `progress()` (brand/tokens.ts) eases with `ease.out` by default: when you wrap it in another easing, pass `(t) => t` as its fourth argument, or the curve eases twice (semana2's day turn reached 70% by its second frame and popped).

**ENG-2** `core` Watch for word collisions. Lookups ignore case, accents and punctuation, except that `%` and inner commas are kept: write `at('15%')` or `at('9,6%')` ("15" won't match). "¿Y" became "y" and matched "Y hoy" seven seconds into the act, so the whole bond section silently never rendered. For short or common words, use `before(anchor, n)` (n words before a distinctive word) or the word's `nth` occurrence, and check that every lookup hits the word you meant. A short script repeats its common words too: in a 105-word reel "La" and "¿Más" hit "la mano" and "más largo" (L-226); print the word list and pick `nth` before writing anchors. *Origin: L-003, L-226.*

**ENG-3** `core` One timeline JSON per voice; `calculateMetadata` sets the composition length from it. Never hard-code a duration.

## Rendering and checking

**ENG-4** `core` To check frames, render the video once (about a minute) and grab frames with `pipeline.sheet`. `remotion still` re-bundles on every call and is far slower. *Origin: L-021.*

**ENG-5** `core` Fonts load through `@remotion/google-fonts`, so renders need network access. Only the weights listed in `studio/src/brand/fonts.ts` exist (Hanken Grotesk 300/400/500/800/900 plus italic 300/800; IBM Plex Mono 400/500/600). Any other weight silently falls back to a substitute face: add it to `fonts.ts` first.

**ENG-5b** `core` Versions are pinned exactly: Remotion 4.0.536, React 19.2.0, TypeScript 5.6.3, Node 20.10. Installed Remotion packages: `remotion`, `@remotion/cli`, `google-fonts`, `paths`, `shapes`, `transitions`, `noise`. Anything else the art-direction menu mentions (`@remotion/three`, `layout-utils`, `motion-blur`, `media-utils`, d3) must be installed at exactly 4.0.536 (or a pinned version for non-Remotion packages) before use. `remotion.config.ts` sets JPEG frames at quality 95 and the ANGLE OpenGL renderer (needed for WebGL/Three.js on Windows). In 4.0.536 `<Audio>`/`<OffthreadVideo>` take `trimBefore` and `durationInFrames`; `startFrom` / `endAt` are deprecated, and agents trained on older Remotion tend to write them.

**ENG-5c** `core` Brand compositions live in `studio/src/compositions/` (shared) and `studio/src/brands/<slug>/` (per project): `StyleFrames.tsx` (six style frames on the brand guide), `BrandSting.tsx` (3 s logo sting), `BrandSampler.tsx` (all of them back to back). Whenever brand rules change: re-render them, refresh `brand/guide/assets/`, edit `brand/guide/template.html` (never `index.html`), run `.venv/Scripts/python brand/guide/build.py`, and republish `brand/guide/index.html` to the same URL with `root` set to the project folder. The guide must never show a rule being broken (L-027).

**ENG-6** `core` Gradient-filled text must extend its painted box past the line box:

```tsx
WebkitBackgroundClip: 'text',
color: 'transparent',
display: 'inline-block',
padding: '0.16em 0.04em 0.08em',
margin: '-0.16em -0.04em -0.08em',
```

*Origin: L-012.*

**ENG-7** `core` *(confirmed on Black Saturday, HSBC, Brent and Chips, 2026-10-23)* Compute the extents of anything that moves (seesaw ends, zoomed elements) and keep them inside the safe area at their extreme position, not just at rest. *Origin: L-007, L-016.*

**ENG-10** `trial` Ease by role: entrances `ease.out`, exits `ease.in`, moves between positions `ease.inOut`, numbers landing `ease.settle` or the `heavy` spring. Entrances run longer than exits. At most two animations per scene share an ease.

**ENG-11** `core` Every frame is a pure function of the frame number: no CSS transitions or animations, no timers, Remotion's seeded `random()`. Clamp every `interpolate()` (`progress()` in `tokens.ts` already does).

## Platform and tooling specifics

**ENG-8** `core`
- `ffmpeg drawtext` needs an explicit `fontfile` (`/System/Library/Fonts/Supplemental/Arial.ttf` on macOS) and an ffmpeg built with libfreetype (Homebrew `ffmpeg-full`; the plain `ffmpeg` formula has no drawtext).
- faster-whisper's bundled PyAV rejected an argument on the macOS machine this was tested on; `qa_audio.py` decodes with ffmpeg instead. `requirements.txt` pins `av` and `ctranslate2`.
- `cd` inside a Bash call changes the working directory for later calls; prefer absolute paths.
- Quick HTML screenshots: Remotion's headless Chrome (`studio/node_modules/.remotion/chrome-headless-shell/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell`) with `--screenshot=<path> --window-size=1080,1920 <file url>`.
- A Bash heredoc that holds Python or text with mixed quotes and "…" can fail to parse as a whole ("unexpected EOF while looking for matching"), so nothing in the command runs. Write such scripts and long edits with the Write tool and run the file (twice on the Brent reel).
- Installing Homebrew `ffmpeg-full` upgraded x265 and broke the plain `ffmpeg`/`ffprobe` ("Library not loaded: libx265"); `brew reinstall ffmpeg` fixed it. After any Homebrew install, run `ffprobe -version`.
- Everything runs natively on macOS (Apple Silicon). `.venv/Scripts` is a symlink to `.venv/bin`, so the `.venv/Scripts/python` commands work unchanged.
- A background Bash command does not keep a `cd` from the same line reliably: `npx remotion render` once ran from the project root and failed with "could not determine executable to run" (L-046). Wrap background renders as `bash -c 'cd <PROJECT_ROOT>/studio && npx remotion render …'` (the project's absolute path). Stopping that background task does not stop the render: node, chrome-headless-shell and ffmpeg keep running and keep writing the output file. Find them with `pgrep -fl remotion` and end them with `pkill -f remotion` (L-048).
- The macOS console is UTF-8 already; `pipeline/env.py` still forces UTF-8 stdout/stderr (L-042, from the Windows original).
- Escapes can get lost when code passes through tool calls: a Unicode-escape regex range for combining accents was written as the literal characters, and a doubled backslash in a heredoc arrived single. After writing code (or docs) with escape sequences, grep the file for them; in Python build backslashes with `chr(92)`.
- The listen-back check uses faster-whisper `medium` on CPU (int8), about a minute per act. Without a CUDA GPU (any Mac), CPU int8 is the setting.

## Delivery limits

**ENG-9** `core` Artifact files must be under 15 MB each and phone delivery failed for a 29 MB file. `pipeline.master --preview` sizes the phone copy to about 13 MB for any length (dropping to 720×1280 for long videos). Artifact publishing resolves `files` paths against the working directory (or `root`); pass `root` set to the project folder. Publishing sometimes fails with a transient network error ("Socket is closed", ECONNRESET); after three failures the tool refuses further retries in that turn, so record the republish as pending and tell the user.

## Known debt

- Scenes are bespoke per video by design.
- Act I's `Wall` number wall predates CAP-2's flash rule (fixed to ≤ 3 Hz on 2026-10-17) and BR-7's ▲▼ glyphs (not added). Fix BR-7 before reusing its pieces.
- Resolved 2026-10-18: CoreWeave Act I and the brand-guide style frames were brought up to the 36 px floor and LEG-9, re-rendered with the safe overlay, and the guide republished (version 4). Act I's delivered masters predate this; re-render them before reusing (L-049).

**ENG-14** `trial` **Overlays on a recorded video** (L-221, L-223). When the person brings a filmed video (a talking head) and wants graphics on it: transcribe the source with word timings into `studio/src/data/<video>.timeline.json` (the `makeTimeline` format), anchor every overlay to her or his words with `at()` (check each anchor isn't said earlier, L-222), keep overlays in the free side of the frame, build one composition per overlay at the source's size and fps, and deliver (1) each overlay as ProRes 4444 with alpha (`--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png`), named with its entry timecode, (2) the composite over `<OffthreadVideo>` with the source audio, limited to ≤ −1 dBTP, and (3) `LEEME-editor.txt` with the timecodes. Render from one `remotion bundle` so stills and clips don't re-copy the source video each time.
