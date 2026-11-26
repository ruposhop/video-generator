# QA checklist

Every render goes through two passes before the user sees it. Their checks are independent: run the listen-back, the safe-zone render, `idle_scan`, `text_load` and the fresh-eyes review at the same time. **For multi-act videos, Pass B runs per act:** an act critic reviews each act's own render the moment its builder lands it, and fixes go straight back to that builder while the other acts are still building. The whole cut then gets the mechanical checks and one short whole-cut critic with the cross-act list below (L-077). Pass A is mechanical and mostly scripted. Pass B looks at the video the way the viewer will: small, on a phone. Each item names the lesson that created it; when a new kind of mistake slips through, the retro adds an item here, scripted if possible.

## Pass A: mechanical

| Check | How | Pass when | From |
|---|---|---|---|
| Types | `npx tsc --noEmit` in `studio/` | No errors | |
| Text sizes and units | `.venv/Scripts/python -m pipeline.lint_text --path studio/src/<v>` | "OK: no readable text below 36px" (it also fails on "M US$" / "MM" / "5B$", NUM-2). It only sees literal sizes; `text_load` (next row) reads computed and scaled sizes as rendered | L-010, L-013, L-025, L-040 |
| Word lookups | Every `at()` / `before()` hits the intended word (print the frames, compare with the script) | Each scene shows up in the contact sheet | L-003 |
| Narration | `pipeline.narrate` listen-back output | Only number-as-digits and lexicon-respelling differences; wpm as expected | NAR-6 |
| Voice joins | `pipeline.narrate` prints one line per cut and stops on a bad one | Every cut "ok": below −60 dB, ≥ 30 ms quiet each side, no jump | L-050, NAR-13 |
| Pronunciation | `.venv/Scripts/python -m pipeline.pron lint <acts…>` before recording; `pipeline.pron proof <out.mp3> <acts…>` after | "0 undecided"; the proof clip sent to the user with the first cut that has new words | L-051, NAR-12 |
| Explainers | Count the beats with a moving object vs text-only (the concept sheet, then the build) | Text-only only for re-hooks and the closing line, ≤ 1 in 4, never two in a row; the count is on the review page | L-053, CD-20 |
| B-roll share | Count the b-roll beats and the seconds with a real image or an AI shot on screen | The share is on the review page beside the object count; every name the story turns on has its image (MED-2) | CD-23 |
| Sourced media | `.venv/Scripts/python -m pipeline.media check <video>` | "OK": every file on record with an allowed licence, every `<video>/media/…` path in the code on record; each WARN (size, identifiable person) looked at | MED-3, MED-6 |
| Presenter | `.venv/Scripts/python -m pipeline.avatar check <video>` | "OK" for every segment: the narration inside it unchanged since it was generated, its file present | PRE-4 |
| Length | timeline JSON `duration` | Whole video ≤ 3:00 | NAR-4 |
| Brief copy | `.venv/Scripts/python -m pipeline.lint_brief work/<video>`, before building | No ERROR (NUM-2); FC-3 and LEG-10 warnings looked at | L-074 |
| Contact sheet | `.venv/Scripts/python -m pipeline.sheet <video> <out>.jpg` (2 fps; writes `<out>_01.jpg`, `_02.jpg`…) | Every beat present, in order, on its word | |
| Text load | `.venv/Scripts/python -m pipeline.text_load <Comp>Act<N>` per act, `<Comp>` on the whole cut (`--skip` the end card; ~25 s, no screenshots) | Every "heavy" (14+ items or 34+ words for over 1 s), "meta" (stacked unit / period / source lines), "echo" (a label or date twice, or what the axis says) and "small" (under 36 px as rendered) flag has had the deletion test (CD-24): trimmed, split, or kept for a reason (a table that is the point of its beat). Check each on a phone grab: text under an opaque box still counts | CD-24 |
| Idle stretches | `.venv/Scripts/python -m pipeline.idle_scan <video> [--skip <a>-<b>]`, per act render and on the whole cut | Every "near-empty" (> 2 s) and "still" (> 6 s) stretch is a designed silence or fixed. Shorter ones are fine: the user judged 1.2–1.5 s openings and a 5.2 s hold with meters moving as no problem | L-073, L-078 |
| Safe zones | `npx remotion still src/index.ts <Comp> <out>.png --frame=<n> --props='{"voice":"<voice>","showSafe":true}'`, one frame per act | No text in the shaded areas or the left 64 px | LEG-5 |
| Loudness | `pipeline.master` output | "OK" (−14 LUFS ±0.5, peak ≤ −1 dBFS) | L-008 |
| Final mix intelligible | listen-back on the mastered file | Same as the narration check | AUD-6 |
| Subtitle chunkers agree | `.venv/Scripts/python -m pipeline.caption_parity` after any change to either chunker | "OK" on every timeline | L-124 |
| Subtitle file | `.venv/Scripts/python -m pipeline.srt <act1 timeline> … <actN timeline> <out>.srt` (chunked per act, as on screen) | File exists next to the master; no cue across an act join | L-026, L-089 |
| Music bed | `.venv/Scripts/python -m pipeline.music_level <bed> --profile` as soon as it is generated; level it with `music_level <bed> <out>` | A steady level under the voice; every break (< −52 dB) lands where a designed pause would | L-090 |
| Cover at grid size | `.venv/Scripts/python -m pipeline.cover_grid <cover.png> <out>.png` | Every word reads in the 130 px tile | L-079 |
| Brand guide still honest | If brand rules changed, re-render `StyleFrames` and refresh `brand/guide/assets/` | Guide frames follow the current rules | L-027 |
| Costs | `.venv/Scripts/python -m pipeline.ledger <job>` | Every paid call logged; fal rows reconciled if `FAL_ADMIN` exists | L-017 |

## Pass B: viewer's eye

Grab the hero moments at phone width (`.venv/Scripts/python -m pipeline.sheet <video> <out>.jpg --phone --at …`) and look at each one:

- [ ] Can every label and number be read at this size without zooming? (L-010, L-013)
- [ ] Are the tops of big numbers whole, including round glyphs like 9 and 6? (L-012)
- [ ] Does any label overflow its box or touch another element, including at the extremes of an animation (seesaw ends, zoomed text)? (L-007, L-014, L-016)
- [ ] Do subtitles keep clear of chart labels and values? (L-015)
- [ ] Do zooms and pushes stop at a comfortable size, not inside the glyphs? (L-011)
- [ ] Do count-ups fit the frame at their widest value? (L-005)
- [ ] Does any frame try to say too much: a build-up that keeps every card whole, unit and period lines stacked on one object, the same label or date twice, two hero figures at once? Apply the deletion test to each item (CD-24).
- [ ] **Picture test:** with the sound and subtitles off, does every beat still show what happened? A beat that only types out the narration fails (CD-20, L-053).
- [ ] Does frame one move and say something?
- [ ] Is there any stretch over about 4 s with nothing new on screen? Any frame that is nearly empty (a label alone, an object shrunk to an icon) for more than ~2 s outside a designed silence (L-073, L-078)? Small continuous motion (a meter running, a needle quivering) counts as something on screen.
- [ ] Does every market figure on screen carry its own date, with "hoy" only for that day's data (FC-3, L-069)? Is every series on a board real, not only the hero one (CD-13, L-070)?
- [ ] Does each open loop pay off on its own object at full size (CD-22)? Is the end card up long enough for the legal line (characters ÷ 17 + 0.5 s, CAP-2)?
- [ ] Cover: is it frame 0, inside the 3:4 crop, and does it leave the video's question open (CD-21)? Does every word read at true grid size (`pipeline.cover_grid`; every word ≥ 115 px, L-079)?
- [ ] Does each object's motion match what the words mean, not only when they are said (a tank filling under "pocas", L-084)? Do hypothetical paths stay flagged across act joins (L-083)?
- [ ] Does every transition have a cause (CD-7)?
- [ ] Does each AI shot's event land on its word (AI-7), and does the code-to-footage handoff line up (AI-8)?
- [ ] Is anything on screen claiming more than the script or the facts support (CD-12, CD-13)? Schematic objects with no %, no real index names, and an "ESQUEMA" / "ESCENARIO" flag? Does the picture leave open a question the script leaves to the viewer (L-056)?
- [ ] Does any reveal (x-ray, zoom-out, table) uncover a figure before it is spoken (CD-3, L-056)?
- [ ] Paused mid-animation, does any frame show a figure the data doesn't hold (a split-flap rolling random digits, a count-up past its target, "+0,0%")? Is every claimed crossing visible at 390 px (CD-13, L-160, L-171)?
- [ ] When several builders made the acts: one chart style per persistent object, one "not data" flag, one colour role each (L-057)?
- [ ] Does it still look like Wall Street Easy (navy, one blue, thin→bold, no neon, no generic AI look)?
- [ ] Does each AI shot read as its metaphor in one second (an empty weekend, not a threat; AI-4, L-052)?
- [ ] Real logos and photos (05b): does each appear on its name, not before (MED-2, CD-3)? Is a required credit up for as long as its photo, at 36 px, clear of the subtitles (MED-5)? Does a photo from another moment carry "ARCHIVO" while the words describe an event (MED-4)? Is any real person or brand beside our call to action, our logo or the end card (MED-4)? Is every logo the current one, unstretched and in its own colours (MED-4)? Is any photo soft at 390 px, or a cut-out's crop line floating mid-frame (MED-6)?
- [ ] The presenter (05c): do his lips close on p, b and m, with teeth and eyes steady and blinking? Is he the portrait's face in every segment, with steady framing, no hands (or plausible ones) and a clean hair edge (no green fringe or halo)? Does anything cover his mouth (PRE-6)? Does he carry a number or a mechanism, or share a frame with a real person as if together (PRE-1, PRE-3)? Is the AI-label reminder on the review page (PRE-3)?
- [ ] Is small blue text signal blue, not brand blue (BR-8)? Do red/green figures carry ▲▼ (BR-7)?
- [ ] Does anything flash more than 3 times a second (CAP-2)? Are headlines up long enough to read?

For a fresh pair of eyes, run the **act critic** brief on each act as it lands, then the **whole-cut critic** brief once on the stitched render ([prompt-library/agent-briefs.md](prompt-library/agent-briefs.md)). Critics see the frames, the concept sheet and the fact check, not the code. At most 3 critic rounds per act and 2 on the whole cut; then the user reviews.

**Cross-act list (the whole-cut critic's only job):** each join checked frame by frame (an act that drops the shared state in 3 frames reads as a cut, L-102); one style per persistent object, one "ESQUEMA"/"ESCENARIO"/"ARCHIVO" flag, one colour role each across acts (L-057); one image per real subject and one photo treatment across acts (MED-2); the joins between acts (no fade through an empty frame, a cause for each cut, CD-7); subtitle cues across act boundaries; each open loop's setup in one act and payoff in another (CD-22); total length and the arc; the cover against the video's question (CD-21); music and level continuity; every effect's momentary loudness against the voice (one builder's levels can be twice another's, L-125); the b-roll share in seconds against the concept sheet (CD-23, L-126).

## Before handing over

- **Fix every instance.** For each finding (yours, the critic's or the user's), search the whole codebase for the same pattern and fix every occurrence, not just the one that was spotted (decisions.md, L-025).
- **One or two fresh-eyes passes** over everything done and considered, ideally by an agent that didn't do the work: the deliverable, the rules it should follow, and the user's messages for this video.

- Review page published with the cut, decisions, costs and open questions (phone-size copy embedded).
- Phone-size copy sent with `SendUserFile`.
- The user's phone review is Gate 3. Their notes go straight into the retro.
