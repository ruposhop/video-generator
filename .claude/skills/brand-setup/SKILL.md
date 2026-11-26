---
name: brand-setup
description: Create a new project's brand, or change an existing project's brand guideline — logo, colour roles, fonts, type scale, subtitles, end card, motion, narrator voice and music mood — so every reel comes out with the same look and feel. Writes brand/brand.json, the logo files, the studio's brand code, the style frames, the logo sting and the brand guide page, then records the approval. Use at setup (it is the first step, before any video), or when the user asks to change the brand, logo, colours, fonts, subtitles, end card or narrator voice.
---

# Brand setup

**This studio is multi-brand.** Each project the person runs has its own brand: `brands/<slug>/` (brand.json, pronunciation.json, logo/, guide/, decisions.md) and `studio/src/brands/<slug>/` (fonts.ts, logo-paths.json, StyleFrames.tsx). `brand/` is a symlink to the active brand, so every path below (`brand/brand.json`, `brand/logo/`, `brand/guide/`) means the active brand's files.

- **New project:** pick a short slug with the person (lowercase, hyphens), then `.venv/Scripts/python -m pipeline.brand new <slug>` (copies `_template` and activates it; `--from <other-slug>` starts from an existing brand instead).
- **Change an existing project:** `.venv/Scripts/python -m pipeline.brand use <slug>` first. Check `pipeline.brand current` before writing anything.
- Never edit `brands/_template/` or another project's files while working on this one. Shared code (`studio/src/components/`, `studio/src/compositions/BrandSting.tsx`, `pipeline/`) serves every brand: a change there must keep the other brands rendering. Logo parts are named `icon` and `word` (extra parts allowed), because the shared sting and end card animate those names.
- The narrator for this brand goes in `brand.json` → `voice.default` (a key of `pipeline/voices.py` `VOICES`, which is shared), and the music mood in `voice.musicMood`. Per-project house decisions (language, fact check, length, CTA, never-show list) go in `brands/<slug>/decisions.md`, not in `playbook/decisions.md`.

Every video inherits one brand guideline, so it comes before the first video and nothing is produced until the person approves it. `brand/brand.json` is the single source of truth: the studio (`studio/src/brand/tokens.ts`) and the pipeline read it, so a change there reaches every component. The kit ships the original studio's tokens with placeholder name, logo and copy: navy ground, one blue accent, Hanken Grotesk + IBM Plex Mono.

Read first: `playbook/02-brand-and-legibility.md` (BR, LEG, CAP, NUM rules), `playbook/07-engineering.md` ENG-5, ENG-5c and ENG-6, and `brand/brand.json`.

**What is the person's taste and what is fixed.** Colours, fonts, logo, tone, copy, voice and music are theirs. The legibility floors (36 px floor; labels 40, data labels 40, card fields 44, body 56), the caption limits (≤ 4 words, ≤ 2 lines), the safe zones and the contrast minimums are phone-legibility rules learned from real reviews: keep them whatever the brand, and say so if a choice would break one.

## 1. Interview

One message, questions grouped, each with the default you'll use if they say "you decide":

- **Identity:** brand name; website or handle (it goes on the end card, and `pipeline.media` sends it to Wikimedia in its User-Agent); what the channel is about and for whom; the tone (sober, warm, playful, urgent).
- **Language and locale:** the narration's language; how numbers are written on screen (decimal comma or point; thousands separator).
- **Existing assets:** logo files (SVG best; otherwise the highest-resolution PNG or a PDF), brand colours (hex), fonts, a brand book, two or three reels or accounts whose look they like.
- **Copy:** tagline (optional), the end card's call to action, and the **legal notice or disclaimer** if they need one (shown on the end card, never narrated).
- **Sound:** narrator: gender, accent, age, register (news anchor, documentary, friendly explainer); music mood.
- **Never:** anything never to show or say (competitors, colours, imagery, words).

Right after the answers, write `brand.json` → `locale` (e.g. `es`, `en-US`, `pt-BR`): the listen-back transcription reads it, and the voice auditions in step 7 depend on it. For a language other than Spanish, also tell the person that SETUP.md phase 6 will port the subtitle and number rules.

## 2. Logo

- Put the vector files in `brand/logo/` with these names (replacing the placeholders): `logo-white.svg`, `logo-color.svg`, `icon-white.svg`, `icon-color.svg` (add `logo-ink.svg` for light grounds if useful). Keep the logo exactly as it is: never redraw, recolour or "improve" it (BR-4).
- Only a raster logo: ask for a vector file first. If none exists, trace it faithfully, never with an image model: `vtracer` (`.venv/Scripts/python -m pip install vtracer`; colour mode for multi-colour logos) or potrace, then compare the paths with the raster at 2× zoom, side by side, for the person's approval. A PDF logo: extract its vector paths (`pip install pymupdf`, `page.get_drawings()`, or open it in Inkscape if they have it).
- **No logo at all:** propose a type-only wordmark set in the brand's display font (and optionally a simple geometric mark). Turn the letters into SVG paths with `fonttools` (`pip install fonttools`; the font file comes from Google Fonts) so the logo never depends on a font loading. The person approves it like any logo.
- Convert the logo into `studio/src/brands/<slug>/logo-paths.json` in the format `studio/src/brand/Logo.tsx` documents: `viewBox` and `iconViewBox` as `[x, y, w, h]`, then `parts` drawn in order at `(x, y)`, each a list of `{d, transform?, fill?}` paths. Keep each path's own `fill` for a multi-colour logo: `<Logo>` without a `color` draws the original colours, `<Logo color={C.white}>` the one-colour version for the dark ground (use the brand's own white or one-colour variant; never invent one). Keep the mark as the part named `icon`; split the wordmark into parts that make sense to animate (one per word). Remove the placeholder's `text` part. Sort each part's paths left to right by bounding box (the shared stings stagger by path index; an SVG's own order once made a ® float in first, L-262). `LOGO_ASPECT` follows the viewBox, so the sting, the end card and `Ending.tsx` re-lay themselves out; render `BrandSting` and `Ending` and compare the logo with the SVG at the same size.
- Update `brand.json` → `logo` (file paths, clear space, minimum width) and the styler part names in `studio/src/compositions/BrandSting.tsx`, `studio/src/brands/<slug>/StyleFrames.tsx` (`FrameEndCard`'s `logoIn`) and `components/Ending.tsx` to the new part names.

## 3. Colour

`brand.json` → `color` keeps its **key names**, because every component reads them, but the keys are roles, not hues:

| Key | Role |
|---|---|
| `navy` | Main ground (the background of every frame) |
| `night` | Ground edges and vignette (darker than `navy`) |
| `navyRaised` | Raised panels and cards on the ground |
| `ink` | Text on light (`paper`) panels |
| `blue` | The brand accent: the box behind the word that matters, the active subtitle word, the logo |
| `blueDeep` | Pressed or shadow version of the accent |
| `blueBright` | The accent on the dark ground for lines and numbers (must read as text on `navy`) |
| `white` | Main text |
| `paper` | Light panels, logo plates |
| `mist` | Muted text (labels, sources) |
| `slate` | Disabled or grid lines |
| `line` | Hairlines (rgba) |
| `down` / `downDeep` | Negative values, warnings |
| `up` | Positive values |
| `caution` | Caution states |

The kit's components take every colour from these tokens (`C.blue`, `rgba(C.blue, 0.3)` from `tokens.ts`), so the glow, the subtitle box shadow and the credit plates follow the new palette. Code written for this studio does the same: never a hex or `rgba(…)` literal for a brand colour. Older example code (such as the template act in `studio/src/act1/`) may still carry literals: never copy them.

The kit assumes a **dark ground**. A light-ground brand is possible but touches more code (Background, Caption shadow, Media plates): budget for it and check every component in the style frames.

Check contrast with a script (WCAG relative luminance): `white` and `mist` on `navy` ≥ 4.5:1 (7:1 for body copy), `blueBright` on `navy` ≥ 4.5:1, white on the `blue` box ≥ 4.5:1, `ink` on `paper` ≥ 4.5:1 (BR-8, LEG-11). `up` and `down` must differ in lightness as well as hue; every red or green figure also carries ▲ or ▼ (BR-7). Update `colorRoles` if a role moves.

## 4. Type

- Two families from Google Fonts that `@remotion/google-fonts` ships (check `studio/node_modules/@remotion/google-fonts/` for the exact module name): a display face for everything read, and a mono or secondary face for labels and data (BR-2). Both need the narration language's glyphs (subsets `latin` and `latin-ext` cover most Latin-script languages; add others as needed) and tabular figures for data.
- Update `studio/src/brands/<slug>/fonts.ts` (imports, weights, subsets; only the weights listed there exist, ENG-5) and `brand.json` → `font` and `type` (the type scale). Keep the system: thin sets it up, bold lands it (BR-3). Keep the `legibility` block as it is.
- Some faces lack glyphs (▲▼, −, special quotes): draw the missing ones (LEG-12, `components/Glyphs.tsx`).

## 5. Subtitles, motion, formats

- `brand.json` → `captions`: font, size (≥ 64), weight, the active-word box colour (usually `blue`), number colours, shadow, `centerY`. Limits stay: ≤ 4 words, ≤ 2 lines (CAP-1).
- `motion` (easing curves, springs, durations): keep the defaults unless the tone asks for something softer or snappier; change the curves, not the role rules (ENG-10).
- `formats` and safe zones stay as they are (Instagram's interface).
- `numberFormat` and `locale`: the person's number style. For a language other than Spanish, SETUP.md phase 6 lists the code to port.

## 6. Copy

`brand.json` → `name`, `url`, `tagline`, `disclaimer`, and `endCard`: the call to action in the thin→bold system (`setup`, a thin line; `payoff`, the heavy words in the brand box, ≤ 14 characters a line at 104 px; `close`, an optional bold line), and `line`, an optional brand line above the URL (a product, a community, a schedule). `components/Ending.tsx` draws them; every video ends on it (CD-19). Then rewrite the sample copy of the six style frames in `studio/src/brands/<slug>/StyleFrames.tsx` (hook, statement, chart, board, quote, end card) in the brand's language and about its subject: they are the brand guide's showcase and the first thing the person judges. Make Frame06's end card match `Ending.tsx`. `BrandSting.tsx` shows the tagline from `brand.json`.

## 7. Narrator voice

1. Find 3–4 candidates in the ElevenLabs Voice Library that match the brief: `GET https://api.elevenlabs.io/v1/shared-voices` with filters such as `language`, `accent`, `gender`, `age`, `use_cases` (header `xi-api-key` from `.env`; never print it). Prefer voices marked high quality, with no per-use fee (COST-6).
2. Add each to `pipeline/voices.py` (`VOICES`: key, id, label, settings `{"stability": 0.5, "similarity_boost": 0.8, "speed": 1.0}`). Keep the existing entries: `work/act1` and other projects use them.
3. Write one audition paragraph in the brand's language and register, 40–60 words, with a number and a name in it, to `work/brand-voice/auditions/expected.txt` (plain spoken text, no markup).
4. `.venv/Scripts/python -m pipeline.audition brand-voice <key> --dry-run`, then without `--dry-run`, for each candidate (about $0.01–0.03 each; each adds the voice to "My Voices", one voice slot). The tool transcribes every take and prints duration, pace and transcript match side by side.
5. Send the takes to the person (`SendUserFile`) with the measured evidence; the choice is their ear (NAR-6). Set `brand.json` → `voice.default` to their pick (`voices.py` reads it as `DEFAULT_VOICE`) and add the brand name's pronunciation to `brand/pronunciation.json` if the voice gets it wrong.

## 8. Music mood

Note the mood, tempo range and instruments to avoid in the guide; `audio.json` music prompts start from it (`playbook/06-audio.md`). Optional: one 30 s sample bed with `pipeline.audio_assets` for the person's ear.

## 9. Render and build the guide

1. `npx tsc --noEmit` in `studio/`, then `.venv/Scripts/python -m pipeline.lint_text`.
2. Render into `brand/guide/assets/`, with names that match `brand/guide/template.html`'s references (ENG-5c): the six style frames as JPEG stills at their last frame (`frame01-hook.jpg` … `frame06-endcard.jpg`, plus `frame03-chart-safe.jpg` with `--props='{"showSafe":true}'`), `BrandSting` and `BrandSampler` as MP4 (rename the inherited `wse-brand-*.mp4` references to `brand-sting.mp4` and `brand-sampler.mp4`), their posters `sting-poster.jpg` and `sampler-poster.jpg` (a still of a settled frame of each), and an `Ending` still for the end-card section.
3. Look at every frame at phone width (`pipeline.sheet brand/guide/assets/brand-sampler.mp4 <scratch>/sheet.jpg --phone`): sizes, contrast, clipped tops, the safe zones. The guide must never show a rule being broken (L-027).
4. Rewrite `brand/guide/template.html` for this brand: its sections (logo and clear space, colour roles with hex and contrast, type scale, legibility floors, subtitles, safe zones, motion curves, the six frames, the sting, the end card, the voice and the music mood) stay; its copy, names and examples become this brand's. Edit the template, never `index.html`; then `.venv/Scripts/python -m pipeline.brand_guide` writes `brand/guide/index.html`.
5. Show the guide: publish `brand/guide/index.html` as an Artifact with its `assets/` files when that tool is available, otherwise open the local file for the person.

## 10. Approve and record

**STOP** until the person approves the brand. Then:

- add a "Brand approved" row to `brands/<slug>/decisions.md` with the date, a one-line summary (name, ground and accent colours, fonts, voice) and the person's words;
- **sweep the playbook and briefs for the old brand,** so no rule or agent brief keeps steering toward it. Grep `playbook/`, `.claude/skills/` and `CLAUDE.md` for `Wall Street Easy`, `wallstreeteasy`, `WSE`, the old hexes (`#0A1430`, `#050A18`, `#1E56E7`, `#5B8CFF`), `Hanken Grotesk`, `IBM Plex Mono`, `faraon` / `El Faraon` and `Alejandro`. Then:
  - in `playbook/02-brand-and-legibility.md`, supersede BR-1, BR-2, BR-4, BR-8's contrast figures, LEG-12's glyph notes and CAP-1's face with this brand's values (keep the rule IDs and every size and limit);
  - in `playbook/03-script-and-narration.md` NAR-1, `07-engineering.md` ("`'faraon'` by default", ENG-5's font weights) and `00-workflow.md` (`narrate --all faraon`), put the new default voice and fonts;
  - in `playbook/08-qa-checklist.md`, "Does it still look like Wall Street Easy" becomes this brand;
  - in `playbook/prompt-library/agent-briefs.md` and `brief-template.md`, the identity lines ("a Spanish-language finance video by Wall Street Easy", "a Wall Street Easy reel", and the template's "<your brand> (<your-site>)") become this studio's language, subject and brand: those briefs are handed to the builder, critic and opening agents nearly verbatim;
  - case studies, examples and the lessons log stay as history;
- add the project to the "Projects" table in `CLAUDE.md` (slug, name, language, voice);
- commit: "Brand guideline: <slug>".

A later brand change runs the affected steps again, re-renders the guide and adds a decisions row; videos already delivered keep their look.
