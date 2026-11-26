# Standing decisions

Decisions that hold for every video until the person changes them. Add new ones at the bottom of "Your decisions" with the date and their words; never delete, mark superseded instead. When two decisions conflict, the later one wins (2026-10-23 below).

## Inherited defaults

These came with the kit: the original studio's owner made them while producing their reels, and the rest of the playbook cites them by date. They hold here until the person overrides one in "Your decisions" below. "The user" here and in the playbook is the person you work with.

| Date | Decision | Notes |
|---|---|---|
| 2026-10-16 | Output: narration, burned-in subtitles, 9:16 1080×1920 Instagram Reels. | `brand/brand.json` also holds `square` and `landscape` formats. The language is set at setup ("Your decisions"). |
| 2026-10-16 | Length follows the script, up to 3:00. | Instagram stops recommending Reels to non-followers past 3:00. |
| 2026-10-16 | Narration uses stock ElevenLabs voices, not a cloned voice. | |
| 2026-10-16 | Use the best hosted models (top of the Artificial Analysis leaderboards) over local models unless there is a concrete reason. | Images: GPT Image 2.5 or Nano Banana. |
| 2026-10-16 | Measure the cost of every API call. | See [09-costs.md](09-costs.md). |
| 2026-10-16 | Show one portion before building a full video. | The first video of a new studio is one act (SETUP.md phase 7). |
| 2026-10-16 | The project never lives in a synced folder (OneDrive, Dropbox, iCloud, Google Drive): node_modules and render caches would sync nonstop. | Copying finished masters to a synced folder is fine. |
| 2026-10-17 | Readable text must be legible on a phone (minimum sizes in [02](02-brand-and-legibility.md)). | From a phone review of the first act. |
| 2026-10-17 | AI video shots render at **1080p**: quality over cost. | |
| 2026-10-17 | Comparing several AI video models per shot is for testing only. Production defaults to the top model in the scorecard ([05](05-ai-shots.md)) for any shot, one take; compare models only when that take fails QA or the user asks. | |
| 2026-10-17 | The project is a git repository. **Commit after every review round** (and when a video is finished) without asking; never push unless the user asks. Media, renders, `.env` and `.venv` are not versioned (`.gitignore`). | |
| 2026-10-17 | The **legal notice is never narrated**. It is shown on screen at the end of every video (end card), in the wording the brand guideline or the script provides. Leave it out of the narration markup and the length budget. | Supersedes the "narration also says the disclaimer" part of FC-6 / CD-19. |
| 2026-10-18 | When narration runs past 3:00, **speed it up in post to land at ~2:59** rather than cutting the script. Ask again if it would need more than ~5% (NAR-11). | |
| 2026-10-18 | **Text-size floor 36 px**; labels 40, fields 44, body 56 (LEG-1). | From the user's review of the Black Saturday stills (L-040). |
| 2026-10-18 | *Partly superseded 2026-10-26: who and where can be b-roll alone (a real photo or logo, an AI shot); how and how much still get an explainer object.* **Every idea gets an explainer object**, a diagram or object that shows the concept, not text that writes it out; illustrative, not heavily animated. | CD-20, L-053. |
| 2026-10-18 | **Parallel by default, quality first:** run the process in parallel wherever the output stays the same (narration of all acts at once, AI shots and effects together, act builders in parallel with conventions first, QA checks together); keep single what would lose quality (the concept sheet and brief, the full render on one machine, the final consistency review). | 00-workflow "Parallel by default". |
| 2026-10-20 | **No cost estimate or spend approval before generating or rendering.** Dry-runs stay as an internal check; report the real cost once, after the final render of the last version. | |
| 2026-10-20 | **Per-act reviews by default:** a fresh-eyes critic per act the moment its builder lands it, fixes straight back to that builder, then one short whole-cut pass for what only the stitched video shows. Plus a brief lint before building and an automatic empty-frame scan. | 00-workflow, 08, agent-briefs, make-reel; L-077. |
| 2026-10-22 | **Covers: every word large enough to read in the profile grid** (≥ 115 px on the 1080 frame, three lines at most, no small labels; checked with `pipeline.cover_grid`). | CD-21, L-079. |
| 2026-10-22 | **A script the user says is fact-checked skips the fact-check stage.** Data for on-screen figures is still fetched, and figures that appear only on screen are approved at Gate 2. | L-080. Whether the fact check runs at all is a setup decision below. |
| 2026-10-23 | **The latest correction wins.** When two rules, decisions or instructions conflict, the one that landed later is in force, whatever its status; mark the older one superseded (decisions) or retire it to the lessons log (rules). | |
| 2026-10-26 | **More b-roll, a bit less animation.** Real logos and real photos of the brands, companies and people the script names, plus AI metaphor shots, carry a larger share of each video; Remotion explainers keep the mechanisms and every number. Real media are sourced from licensed files with their licence on record (`pipeline.media`), never generated. | CD-1, CD-6 (3–4 hero moments), CD-20 (b-roll beats), CD-23 (starting dials), AI-1, [05b-sourced-media.md](05b-sourced-media.md). |
| 2026-10-27 | **No frame tries to say too much, and that is not a blanket "lighter frames" rule.** Most frames are fine; the few that carry too much get trimmed to what the viewer needs at that moment (CD-24). | |
| 2026-10-28 | **Covers are extra attractive.** Before the final cut, the cover gets its own pass: a real scene, face or AI shot with colour behind the cover type, never a plain background alone; CD-21's size, crop and honesty rules still hold. | CD-21. |
| 2026-10-28 | **No presenter.** Concept sheets plan no presenter beats; the hook and close go to b-roll, explainers or type (CD-6, CD-20). The rules in [05c-presenter.md](05c-presenter.md), `pipeline.avatar` and `components/Presenter.tsx` stay for when the person casts one (a designed character, never a real person; Instagram's AI label on). | The original studio paused its presenter; this kit ships without one (no portrait). |
| 2026-10-31 | **The opening is one unit, and the cover gets the same effort as the spoken hook.** The cover and first frame, the spoken hook and the caption's first line are judged together: one stops the scroll, one says what the reel is about, none confuses. An agent who knows all our production tools designs the cover to stop a viewer by itself (CD-25, make-reel step 5, the Opening designer brief). | L-183. |
| 2026-11-03 | **Everything shown is non-partisan.** Data, cards, photos, captions and covers take no side: no party's win or loss framed as good or bad, no mocking or flattering of a politician, no party colours as a value judgement. | Inherited from a news and finance channel; the person keeps or drops it at setup. |
| 2026-11-17 | **Words Instagram penalises are never used, in any project:** not in the narration, on screen (end card and legal line included), in the caption or the cover. Out: "+18" / "18+" / "adultos", "medicina", "médico", "salud", "diagnóstico", "tratamiento", "enfermedad", "curar", and any other sensitive term (sex, drugs, weapons, violence, money promises, politics). When a legal or honesty line is needed, use a neutral wording ("Solo por diversión", "Es un juego"). Check the script, the brief, `brand.json` copy and `caption.txt` against this list before recording and before delivery. | Made in the multi-brand studio this kit was exported from, after Instagram cut a reel's reach. The word list is Spanish: translate it for the project's language. |
| 2026-11-25 | **Captions never carry a web address (no ".com"), in any project.** The call to action says "Entra en <Marca>" (or its equivalent in the project's language); the address stays on the end card and in the narration when the script has it. Check `caption.txt` for ".com", "www", "http" before delivery. | Made in the multi-brand studio this kit was exported from. |

## Working style

| Date | How to work | Origin |
|---|---|---|
| 2026-10-17 | When the user points at one instance of a problem (a small label, a clipped number), find and fix **every** instance in the codebase, not just the one shown. | L-025 |
| 2026-10-17 | Before reporting a deliverable done, do **one or two extra review passes** over everything that was done and considered, ideally with fresh eyes (an agent that didn't do the work). | |
| 2026-10-17 | Keep the playbook learning: after every review round, record what was corrected and update the rules (the retro), so future videos inherit the history. | |
| 2026-10-17 | The house brief format (`playbook/prompt-library/brief-template.md`) is the seed and quality bar for every brief: as concrete as the CoreWeave Act I brief it was drawn from, in its format. | In the original studio this row kept a reference film's prompt whole as the seed; neither that prompt nor the CoreWeave brief is shipped, so the template carries the format. |
| 2026-10-17 | Voice and music choices are the user's ear; Claude reports the measurable evidence (transcript diff, pace, loudness) and recommends. | NAR-6 |
| 2026-10-18 | Layout and legibility fixes are Claude's call: enlarge and re-organize, split a frame in two, or another option, whichever works best. Decide, don't ask. | The user's call: these are Claude's to decide. |
| 2026-10-18 | When a remark points at a gap in the process (a step that never existed, a rule that produced the problem), fix the system as well as the video, and explain where the process went wrong. | |
| 2026-10-23 | When the user is away and has asked Claude not to stop for questions, and decisions below allow it, Claude decides every gate itself: fact-check corrections only for real errors, keeping the script's intent and reach; optional changes to the script or hook only when certain they improve reach without changing the content; each call recorded with how to undo it. Nothing is published or posted. | 00-workflow "Unattended runs", L-094. |
| 2026-10-28 | **Another AI's notes come second.** When a script arrives with another AI's storyboard or design notes, make the concept sheet first as if they didn't exist, then judge them item by item in `work/<video>/recommendations-vs-ours.md` (same / adopt / keep ours / reject, with the reason) and fold the adopted ones into the sheet. House rules and the facts win. | L-148. |
| 2026-10-28 | **Send the video as soon as it exists.** The moment a mastered cut (or any watchable render the user is waiting for) is ready, send the phone copy with `SendUserFile`; the review page, the cost, the retro and the commit follow it and never hold it back. | |

## Your decisions

Studio-wide decisions only: what holds for one project (its brand approval, language, default voice, fact check, length, never-show list) goes in that project's `brands/<slug>/decisions.md`. Setup (SETUP.md phases 6–8) adds the first rows here: unattended runs, posting, the Remotion licence, and "Setup complete" (until that row exists, CLAUDE.md sends every session to SETUP.md).

| Date | Decision | Notes |
|---|---|---|
