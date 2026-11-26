# Multi-project reel studio

Your local video studio for several projects, each with its own look and feel. It runs on your own computer, Mac or Windows (START-HERE.md); there is nothing to deploy, and git is local history unless you add a remote.

## Projects

Each project is a brand: `brands/<slug>/` (brand.json, pronunciation.json, logo/, guide/, decisions.md) plus `studio/src/brands/<slug>/` (fonts.ts, logo-paths.json, StyleFrames.tsx). `brand/` is a symlink to the **active** brand, so every rule below that says `brand/…` means the active project's files.

- `.venv/Scripts/python -m pipeline.brand list | current | use <slug> | new <slug> [--from <slug>]`
- **Before any video work, decide which project it is for** (ask if unclear) and run `pipeline.brand use <slug>`. One brand is active for the whole folder: never switch while a render of another brand runs.
- Video and act ids start with the slug (`<slug>-<video>`), so work/, renders/, studio/src/ and the ledger stay separated per project.
- Per-project decisions (language, fact check, length, CTA, voice, never-show list) live in `brands/<slug>/decisions.md` and win over `playbook/decisions.md` for that project. Craft and process lessons stay shared in the playbook.
- `brands/_template/` is the starting point for new projects: never edit it for a specific project. `brand-setup` adds each new project's row to the table below.

| Slug | Project | Language | Voice | Status |
|---|---|---|---|---|
| _template | (placeholder) | es | faraon | template |

## How it works

Agentic pipeline that turns a finished narration script (in the project's language) into a polished, narrated, subtitled video, by default a 9:16 Instagram reel (any frame size works: each composition passes its own width and height, so 16:9, 4:5 carousels and square are fine too): (optional fact check) → narration with word timings → real logos and photos + AI metaphor shots → Remotion motion graphics → mastering → review. Script research and script optimization are not part of this studio: scripts arrive finished.

**Setup first.** Until `playbook/decisions.md` has a "Setup complete" row, follow [SETUP.md](SETUP.md) from phase 0 (a fresh copy has no such row: tools, keys, the first brand, a test video). **The brand guideline comes before any video of a project:** if the active `brand/brand.json` still says `"name": "YOUR BRAND"` or `brand/decisions.md` has no "Brand approved" row, run the `brand-setup` skill first.

**Start every video from [playbook/README.md](playbook/README.md).** Read [playbook/decisions.md](playbook/decisions.md) (including "Working style") and the newest entries of [playbook/10-lessons-log.md](playbook/10-lessons-log.md) first. The `make-reel` skill walks the whole workflow; `reel-retro` updates the playbook after feedback; `brand-setup` owns the brand.

**The playbook is inherited.** It was written by the studio this kit came from (Wall Street Easy, a Spanish-language finance channel) and its rules hold here. Its finished example videos are not included (`studio/src/EXAMPLES.md`): case tags such as fed28, hsbc or lula in its rules name the video a rule came from. The one shipped example is the template act, CoreWeave Act I (`studio/src/act1/`, `work/act1/`); its brand, language, voices and topic are not this studio's. Where a rule names Spanish, a specific narrator (El Faraon, Alejandro), finance or Wall Street Easy, read it as this studio's equivalent per decisions.md; file names prefixed `wse-` in its commands take this brand's short name instead. Mentions of `optimize-script`, a seed script's optimizer and "the presenter" are history: neither is active here, so the post caption is written in `make-reel`. "The user" in the playbook is the person you work with.

## Non-negotiables

- When the fact check is on (decisions.md), every figure is fact-checked and approved by the person before it is narrated. Always: numbers, charts and text are rendered in code, never by an AI model.
- Real logos and photos of the brands and people a script names come from licensed sources through `pipeline.media` (licence and credit on record, `pipeline.media check` before delivery), never from an AI model; they identify, never endorse (playbook/05b-sourced-media.md). B-roll share and hero-moment count: CD-23.
- **No presenter** until the person casts one and turns him or her on (playbook/05c-presenter.md explains how; posted with Instagram's AI label).
- Visual beats anchor to spoken words (`at('word')`), never to hard-coded seconds. Frame one moves; the logo closes, never opens: every video ends on `components/Ending.tsx`, whose copy comes from `brand.json` (CD-19). Colours come from `brand.json` through `tokens.ts` (`C`, `rgba(C.blue, a)`), never as literals, so a brand change reaches every frame.
- Readable text ≥ 36 px on the 1080×1920 frame (labels 40, data labels 40, card fields 44, body 56; `brand.json` → `legibility`). When a frame can't hold its content at those sizes, split the beat rather than shrink the type (LEG-8). Run `.venv/Scripts/python -m pipeline.lint_text`, then check phone-width grabs (the lint can't see computed or scaled sizes). Check big numbers for clipped tops.
- Safe zones: top 230, bottom 440, right 150, left 64. Videos ≤ 3:00 (budget ~140 script words per minute until the default voice is measured on a real video; NAR-4). The legal notice is shown on the end card, never narrated.
- Default narrator: per project, `brand.json` → `voice.default` (read as `pipeline/voices.py` `DEFAULT_VOICE`, model `eleven_v4`). A video keeps the voice it was recorded with. The model's speed setting has no effect, so pace changes go through `"tempo"` in `gaps.json` (NAR-11). AI video at 1080p with the top scorecard model, one take; compare models only if it fails QA or the person asks.
- Log every paid API call in `costs/ledger.jsonl` (the clients do it); dry-run `pipeline.shot` / `pipeline.audio_assets` first. fal list prices understate 1080p cost (playbook/09-costs.md).
- Master with `.venv/Scripts/python -m pipeline.master … --preview …` (−14 LUFS / −1 dBTP, phone copy ~13 MB) and write the `.srt`.
- When something is wrong in one place, fix every instance. Each act gets its own fresh-eyes critic as soon as it is built; then one short whole-cut pass before reporting done (`pipeline.lint_brief` before building, `pipeline.idle_scan` and `pipeline.text_load` on renders; no frame tries to say too much, CD-24). After each review round, run the retro and **commit** (never push without asking).

## Layout

`brands/<slug>/` each project's tokens, logo, guide, decisions (`brand/` = the active one) · `pipeline/brand.py` the switcher · `pipeline/` Python tools (always `.venv/Scripts/python -m pipeline.<tool>` from this folder) · `studio/` Remotion project (`src/lib/timeline.ts` shared timing; each video in `src/<slug>-<video>/`, importing only `brand/`, `components/`, `lib/`: `src/EXAMPLES.md`) · `work/<act>/` script, gaps, shot/audio specs, brief, review page · `renders/` outputs · `costs/` ledger · `playbook/` rules, lessons, prompts · `.claude/settings.json` the Temp-folder cleanup after renders (`pipeline.clean_temp`).

macOS / Linux: `.venv/Scripts` is a symlink to `.venv/bin` (SETUP.md phase 2); `pipeline/__init__.py` puts Homebrew `ffmpeg-full` (has `drawtext`) first on PATH for every pipeline tool.

Delivering a cut: `SendUserFile` with the phone copy (the person watches it from the Claude mobile app). When that tool isn't available, open the file and give its full path.

Keys are in `.env` as `ELEVEN_LABS`, `FAL_AI` (and optionally `FAL_ADMIN`, `META_PAGE_TOKEN`, `META_PAGE_ID`). Never print them.
