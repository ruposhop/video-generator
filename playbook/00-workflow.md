# Workflow

One video moves through eleven phases. Up to four end in a **gate**, where the user approves before work continues. Mechanical steps are scripts; judgment steps are agents or Claude itself. **Work runs in parallel by default wherever the output stays the same** (decisions.md, 2026-10-18); see "Parallel by default" below for what overlaps, what never does, and the build protocol.

Placeholders: `<v>` video id (e.g. `coreweave`), `<act>` section id that includes the video (e.g. `nvda-act1`; the demo act uses plain `act1`), `<Comp>` the Remotion composition id, `<voice>` a key in `pipeline/voices.py`. Python tools always run from the project root with `.venv/Scripts/python -m pipeline.<tool>` (system Python lacks the packages).

## Phases

| # | Phase | Output | Who |
|---|---|---|---|
| 0 | **Intake.** Get the script, confirm length (≤ 3:00, NAR-4 budget), format, voice (default El Faraon; a video keeps the voice it was recorded with), anything the user specified. Save the script verbatim. | `work/<v>/script-original.md` | Claude |
| 1 | **Fact check.** Verify every figure with the fact-checker brief ([prompt-library/agent-briefs.md](prompt-library/agent-briefs.md)) as a background agent; meanwhile do work that doesn't depend on the figures. A script about a session still open: record now for length, decide the market lines at the close from a verified close: each figure's time at or after 4:00 p. m., a second source for every index and ETF figure, the final read after ~5:00 p. m. ET, a re-check before posting and the next morning (FC-11). | Verdict table + Spanish rewrites | Agent |
| — | **Gate 1:** the user approves or rejects each rewrite. | | User |
| 2 | **Script markup.** Fix typos, mark every number `{display\|spoken}`, split paragraphs, check the length budget; write pauses in `gaps.json`; `pron lint` and decide every flagged word in `brand/pronunciation.json` (NAR-12). Tag pass: audio tags only where the script changes register, kept and left-out with reasons (NAR-14, trial). | `work/<act>/<act>.script.txt`, `work/<act>/gaps.json` | Claude ([03](03-script-and-narration.md)) |
| 3 | **Creative direction.** First the **concept sheet**: a carrier, an explainer object and a verb for every idea the narration states (CD-20, [prompt-library/explainer-patterns.md](prompt-library/explainer-patterns.md)), with the b-roll share of CD-23: a real logo or photo on every name the story turns on (MED-2) and its count of AI shots, and the presenter's beats (the hook, at most two transitions, the close: span, layout and what sits above him, PRE-1, PRE-6). Source those images while writing it, so Gate 2 shows the real ones: `pipeline.media search` / `fetch` / `add` ([05b](05b-sourced-media.md)). Then the brief in the house format (the CoreWeave Act I brief is the bar); treatment via the variety protocol; acts, hero moments, AI shots with prompts; render 3–4 style stills of the hero moments. Before any build, `pipeline.lint_brief work/<video>` checks the copy the documents prescribe (NUM-2 errors; FC-3 and LEG-10 warnings): a convention written into the brief is copied into every act (L-074). | `work/<video>/concepts.md`, `work/<act>/brief.md`, stills | Claude or director agent ([01](01-creative-direction.md)) |
| — | `core` *(fed28, Oracle: 6 blockers in the sheet as written, none left for the act critics, L-151)* **Concept-sheet critic** (L-142): before the builders start, a fresh-eyes agent reads the concept sheet beat by beat for what each beat's object, verb and end position *claim* (CD-12, CD-13, CD-22, CD-24; brief in [prompt-library/agent-briefs.md](prompt-library/agent-briefs.md)). It runs while narration, shots and audio generate, so it costs no wall-clock time; on fed28 four of the ten act-critic blockers were in the concept sheet as written. Its fixes go into the sheet before the build. `trial` When it runs long (midterms: ~25 minutes), the builders may start on their reading and their hardest beat, and its fixes reach them by message in their first minutes (all 9 landed, no act rebuilt, L-186). | Agent |
| — | **Gate 2:** show the concept sheet (with the count of object beats and b-roll beats) and the style stills: the ideas and the look, plus every real logo and photo with its licence and credit (the user approves who appears, and in which photo; MED-2, MED-3), plus the presenter plan with a still of each layout he uses (made from his portrait; [05c](05c-presenter.md)), plus the cover when the user wants one (CD-21) and the pronunciation samples, plus the audio-tag proposal when there is one (NAR-14). Every video gets a fresh treatment (CD-16), so this gate is standard; it costs a few local renders. No spend estimate or approval here: dry-runs are an internal check, and the real cost is reported once after the final render (decisions.md, 2026-10-20). | | User |
| 4 | **Narration.** `narrate --all <voice> <acts in story order>` records every act at once (each with its neighbours' text as context), writes word timings, runs the listen-back check, assembles one WAV per act with checked joins (NAR-13) and writes the timeline. `pron proof` makes the clip of flagged words for the user's ear. | `studio/src/data/<act>.timeline.<voice>.json`, `studio/public/<act>/vo-<voice>.wav` | Script ([03](03-script-and-narration.md)) |
| 5 | **AI shots and cut-outs.** Write `work/<act>/shots.json`; dry-run for cost; generate (the shots of a spec run at the same time). Start frame GPT Image 2.5, top scorecard model at 1080p, one take unless QA fails. Cut-outs of the approved photos with `pipeline.media cutout` (dry-run first). Runs alongside phases 4 and 6. Presenter segments come later, after Gate 2b and before the build (the animatic shows his still portrait): `pipeline.avatar make <video>` from `work/<video>/presenter.json`, dry-run first (PRE-4). | `studio/public/<act>/<shot>.mp4`, `studio/public/<video>/media/<name>-cut.png`, `studio/public/<video>/presenter/<id>.webm` | Script + Claude ([05](05-ai-shots.md), [05b](05b-sourced-media.md), [05c](05c-presenter.md)) |
| 6 | **Audio.** Write `work/<act>/audio.json` (bed ≥ longest voice version + 2 s; effects only on landings); dry-run; generate (3 at a time). | `studio/public/<act>/music.mp3`, `sfx/*.mp3` | Script ([06](06-audio.md)) |
| 7 | **Animatic** (videos over ~60 s). Render the whole video with real narration, subtitles and **rough versions of the real explainer objects** at the real timings, never text placeholders (L-053). | Animatic MP4 | Claude |
| — | **Gate 2b:** the user approves the pacing before the polished build. `core`: for a same-day news reel whose concept sheet and stills are approved, skip the animatic and send the first full cut to Gate 3 (HSBC, Brent: both approved at Gate 3; beats are word-anchored, so pacing changes stay cheap). | | User |
| 8 | **Build.** Remotion scenes keyed to words; hardest beat first ([07](07-engineering.md), "New video in the studio"). For more than one act: conventions first, then builder agents in parallel. **Each act gets its own fresh-eyes act critic the moment its builder lands it** (on the builder's act render, while the other acts are still building); its findings go straight back to that builder ("Parallel by default"). | `studio/src/<v>/act<N>*.tsx` | Claude + builder agents |
| 9 | **Render, master, QA.** One full render, then the mechanical checks of [08](08-qa-checklist.md) Pass A (listen-back on the mix, safe zones, `idle_scan`, `text_load`, lint, `media check`, `avatar check`) and **one short whole-cut critic** for what only the stitched video shows (cross-act drift, act joins, subtitles across act boundaries, setup → payoff across acts, the cover against the video's question), all at the same time; fix every instance of every finding; then the review page and phone copy. | Masters, `.srt`, review artifact | Claude |
| — | **Gate 3:** the user reviews on a phone. Fix, re-render, repeat. | | User |
| 10 | **Retro.** Lessons log, rules, scorecards, cost calibrations, case study ([11](11-retro.md)). | Playbook edits | Claude |

## Commands

```bash
# narration for every act at once (story order; neighbours become continuity context) + timings + listen-back + timelines
.venv/Scripts/python -m pipeline.narrate --all faraon <act1> <act2> … [--reuse]
# one act alone (a re-record, in the voice the video was recorded with)
.venv/Scripts/python -m pipeline.narrate <act> <voice> [--prev <act-before>] [--next <act-after>]
# rebuild the timeline from existing audio (after editing work/<act>/gaps.json)
.venv/Scripts/python -m pipeline.narrate <act> <voice> --reuse
# audition a voice on work/<act>/auditions/expected.txt beside the other takes (NAR-1)
.venv/Scripts/python -m pipeline.audition <act> <voice> [--dry-run]
# pronunciation: undecided words before recording; one clip of every flagged word after (NAR-12)
.venv/Scripts/python -m pipeline.pron lint <act> [<act>…]
.venv/Scripts/python -m pipeline.pron proof work/<video>/review/assets/pron-proof.mp3 <act> [<act>…] [--all]   # --all on a voice's first video

# AI shots and audio from their spec files (see work/act1/shots.json and audio.json); always dry-run first
.venv/Scripts/python -m pipeline.shot work/<act>/shots.json --dry-run
.venv/Scripts/python -m pipeline.shot work/<act>/shots.json [--only <shot>] [--force]
.venv/Scripts/python -m pipeline.shot work/<act>/shots.json --image-only   # start frames only, for Gate 2 stills (~$0.03 each)
# pace change without re-recording: "tempo": 1.036 in work/<act>/gaps.json, then narrate … --reuse (NAR-11)
.venv/Scripts/python -m pipeline.audio_assets work/<act>/audio.json --dry-run
.venv/Scripts/python -m pipeline.audio_assets work/<act>/audio.json [--force]
# real logos and photos with their licence on record (05b); cut-outs are paid and logged
.venv/Scripts/python -m pipeline.media search <video> "<query>" [--logo] [--n 8]
.venv/Scripts/python -m pipeline.media fetch <video> <name> "File:<Commons title>"
.venv/Scripts/python -m pipeline.media add <video> <name> <url-or-path> --kind logo|photo|clip --license <licence> --source <page>
.venv/Scripts/python -m pipeline.media cutout <video> <name> [--dry-run]
.venv/Scripts/python -m pipeline.media check <video>      # Pass A
.venv/Scripts/python -m pipeline.media credits <video>    # the post-caption block
# the presenter (05c): segments from work/<video>/presenter.json once tails and tempo are final; paid and logged
.venv/Scripts/python -m pipeline.avatar make <video> --dry-run
.venv/Scripts/python -m pipeline.avatar make <video> [--only <id>] [--force]
.venv/Scripts/python -m pipeline.avatar check <video>     # Pass A
# measure an AI clip: event timing (brightness) and coordinates for a code handoff (grid)
.venv/Scripts/python -m pipeline.clip_probe studio/public/<act>/<shot>.mp4 --brightness <x> <y> <w> <h> --grid <scratch>/grid.png

# typecheck, lint, render (inside studio/)
npx tsc --noEmit
npx remotion render src/index.ts <Comp> ../renders/<act>/<act>-<voice>-raw.mp4 --props='{"voice":"<voice>","showSafe":false}' --codec=h264 --crf=16 --audio-bitrate=320k
# safe-zone check frame
npx remotion still src/index.ts <Comp> ../renders/<act>/safe-<frame>.png --frame=<frame> --props='{"voice":"<voice>","showSafe":true}'

# back in the project root
.venv/Scripts/python -m pipeline.lint_text
.venv/Scripts/python -m pipeline.lint_brief work/<video>                 # before building: the copy the brief and concept sheet prescribe
.venv/Scripts/python -m pipeline.caption_parity [<timeline prefix>]      # after changing a subtitle chunker: both must agree (CAP-1)
.venv/Scripts/python -m pipeline.idle_scan renders/<v>/<file>.mp4 [--skip <start>-<end>]   # near-empty and still stretches
.venv/Scripts/python -m pipeline.text_load <Comp>[Act<N>] [--skip <start>-<end>]           # frames that say too much, text under 36 px as rendered (CD-24)
.venv/Scripts/python -m pipeline.master renders/<act>/<act>-<voice>-raw.mp4 renders/<act>/wse-<v>-<act>-<voice>.mp4 --preview work/<act>/review/assets/<act>-<voice>.mp4
.venv/Scripts/python -m pipeline.srt studio/src/data/<act>.timeline.<voice>.json renders/<act>/wse-<v>-<act>-<voice>.srt
.venv/Scripts/python -m pipeline.sheet renders/<act>/<file>.mp4 <scratch>/sheet.jpg
.venv/Scripts/python -m pipeline.sheet renders/<act>/<file>.mp4 <scratch>/moments.jpg --phone --at 4.6 9 22.5
.venv/Scripts/python -m pipeline.ledger <act>
.venv/Scripts/python -m pipeline.fal reconcile <act>   # needs FAL_ADMIN in .env
```

A 45-second act renders in about a minute on this laptop.

## Parallel by default

The user's standing instruction (decisions.md, 2026-10-18): run work in parallel wherever it gives **the same output in less time**; quality comes first, so a step that would lose quality stays single. Black Saturday is the worked example: three builders in parallel took ~40 minutes where one after another would have taken ~1 h 50, and the fix round took ~6 minutes instead of ~20.

**What depends on what.** Every beat is anchored to a spoken word, so the chain is fixed: approved script (Gate 1) → narration → build → full render → final QA → the user's review. Parallelism happens *inside* each link, never across a gate.

| Step | How it runs | Same output? |
|---|---|---|
| Fact check | Background agent while intake and markup continue | Yes |
| Narration | `narrate --all <voice> <acts…>`: every take requested at once (3 at a time), then listened back and assembled in order | Identical: each act sends exactly the request it would send alone (its neighbours' *text* is the context) |
| Sourcing real logos and photos | `pipeline.media search` / `fetch` / `add` while the concept sheet is written; cut-outs after Gate 2, alongside the AI shots | Yes: files and licences don't depend on the narration |
| Presenter segments | `pipeline.avatar make` runs 3 segments at a time, after Gate 2b and before the build | Identical: each segment sends the slice it would send alone |
| AI shots, music, effects | `pipeline.shot` runs a spec's shots together (each shot's start frame → clip in order); `audio_assets` runs 3 at a time; both alongside narration | Identical |
| Concept sheet, brief, treatment | **Single.** One director writes them for the whole video | Splitting would break the objects that carry across acts |
| Build | Builder agents in parallel, one per act group (protocol below) | Same quality only with conventions first and one consistency review |
| Per-act review | **Default:** as each builder finishes, an act critic (fresh agent, [agent-briefs](prompt-library/agent-briefs.md) "Act critic") reviews that act's own render with Pass B, the concept-sheet rows and the fact check, while the other acts keep building; Claude also looks at it at phone width | Yes, and earlier: on HSBC about 4 in 5 findings sat inside one act, and three acts landed 4–18 min before the last (L-077) |
| Full render | **Single** render of the parent composition | It already uses every core; splitting by act on one machine is not faster and adds joins. Only cloud rendering would change this |
| QA checks | Listen-back on the mix, safe-zone render, `idle_scan`, `text_load`, the whole-cut critic, at the same time | Yes |
| Fix round | The same builders, resumed with their context (`SendMessage`), in parallel | Yes |
| Final consistency review | **Single, short:** one whole-cut critic with the cross-act list only ("Whole-cut critic" brief); the act critics already did Pass B per act | Splitting it would miss cross-act drift (L-057); narrowing it keeps it fast |

**Build protocol (more than one act).**
1. **Structure:** one file per act (`studio/src/<v>/act<N>.tsx` plus `act<N>-*.tsx` parts), a list of acts, a parent composition with a `<Series>`, and one composition per act for fast renders (`<Video>Act1`…`<Video>Act5`; the pattern of the original studio's five-act Black Saturday reel). The parent composition is the "stitch": it plays the acts back to back in one render, so there are no cuts to join.
2. **Conventions first,** in the shared objects file (`objects.tsx`): the persistent objects (the line, gauge or calendar that appears in several acts) with their chart chrome, the "ESQUEMA" / "ESCENARIO" / "ARCHIVO" flag, colour roles (BR-1), the canvas box, the dateline, and the media conventions: the photo treatment, where credits sit, the logo chip style, each subject's one image ([05b](05b-sourced-media.md)), the presenter's layout per beat and what sits above him, with the kit's `<Narration>` wired to `presenterCaption` ([05c](05c-presenter.md)), and the effect volumes (AUD-3, L-125). Render the shared objects in a lab at every size the acts will use and measure each of their labels against its box and the safe zone (LEG-10): three of Anthropic's shared objects had labels crossing a seam, a figure or the margin, found only by builders (L-133). Builders import, never redefine (L-057). When Claude changes a shared object while builders render, act renders made before the change no longer match their neighbours at the joins: re-render the neighbours, or tell the act critics which renders predate it, before judging a join (L-118).
3. **Group acts that share an object** under the same builder (Black Saturday: acts 1+3 shared the calendar and the Micron line; 4+5 the gauge and the slab). Aim for groups of similar length; 2–4 builders.
4. **Brief each builder** with the builder brief in [prompt-library/agent-briefs.md](prompt-library/agent-briefs.md): strict file ownership, the concept-sheet beats, the rules, and the checks it must run itself (tsc, lint, a phone-width render of its acts).
5. **Review each act as it lands:** spawn an act critic on the builder's own act render (no full render needed yet) and look at it at phone width yourself; send the findings straight back to the builder that made it, while the other builders keep working. An act is done when its critic's findings are fixed.
6. **Then one full render** with the mechanical checks and **one short whole-cut critic** (cross-act list); fixes go back to the builders in parallel; Claude owns shared files throughout. A second whole-cut critic only if the first round changed a lot.

`core` *(Chips, Lula, Lula part 2: the shared map end state `MAP_END(n)` joined acts 1–5)* **Joins are designed, not just matched.** A shared end state (Chips: `ACT1_END`, `ACT2_END`, `ACT5_END`, `FIN_TRACE_SCREEN`) makes the last frame of one act equal the first of the next, but an act can still drop that state in 3 frames. The next act leaves it with a cause over ≥ 10 frames (a push that carries objects out of frame, a build-up around a line), and an open loop set on the end state is answered on screen later (Chips' "$ ?" came back in act 3 and resolved when the lenders connected, L-102). Every act, shared end state or not: **frame 0 is a full frame** (never a fade-in from navy) and **the act leaves by motion over ≥ 12 frames**, never a cross-dissolve into the next act's picture (Lula: acts 5 and 6 opened empty, act 2's labels left in 3 frames, act 4 double-exposed into act 5, L-113). An exit that uncovers the next act finishes ≥ 3 frames before the act ends and reveals the next act's frame 0 underneath: the next act exports it (`Act4Open`, content only, no ground) and both import it (Oracle: act 3 ended mid-push over act 4's navy, L-157). An exit that uncovers nothing (the next act opens on its own type) ends on the act's last frame: patron's act 5 finished 3 frames early and left three empty navy frames before act 6's "AHORA," (whole-cut critic, L-217). `trial` A shared object that moves is designed from its end states: compute the extreme pose (a fallen domino, a tipped beam) and its labels at full size in the lab before builders start (ENG-7); patron's domino chain changed geometry three times mid-build (the last tile lay off-frame, the names collided, a pose passed through a tile, L-209).

`core` *(Chips, Lula, Lula part 2)* **Unattended runs.** When the user is away and says to decide (Chips, L-094), Claude takes the gates itself: corrections only for real errors, optional reach changes only when certain they don't change the content, every call recorded on the review page and in the fact check with how to undo it and what that costs. Every review (act critics, whole-cut critics) still runs; nothing is published or posted.

Keep to a few agents at a time; each costs tokens and needs a precise brief. For Gate 2 alternatives (two directors proposing different treatments) the outputs differ by design: that is a choice for the user, not a speed-up.

## Posting through the API

`trial` *(nasdaq, 2026-11-02)* When the user asks for it, `pipeline.publish` posts the master and the caption to Instagram (Reels) and the Facebook Page through Meta's Graph API. Only on the user's go-ahead for that reel, after `check` (which Page and Instagram account the token reaches) and `--dry-run`; results go to `work/<video>/posted.json`. Instagram: a REELS container with a resumable upload of the local file, frame 0 as the cover (`thumb_offset` 0, CD-21), `share_to_feed` on. Facebook: the Page Reels endpoint takes 3–90 s, so through the API a longer reel goes up as a Page video, not a reel; Business Suite posts it as a reel. Instagram: the API refused Reels past ~40 s when tested (patron: a 142,8 s upload failed with ProcessingFailedError, a 30 s cut of the same file finished at once), so `post` stops before a long Instagram upload unless `--try-long`. Longer reels go out from Business Suite or the Instagram app; the API suits short cuts. `--ai-label` sets Meta's AI disclosure (`is_ai_generated`) on both; the user decides per reel. The token (`META_PAGE_TOKEN` or `META_ACCESS_TOKEN`, never printed) needs `instagram_basic` and `instagram_content_publish` for Instagram and `pages_manage_posts`, `pages_read_engagement`, `pages_show_list` for the Page; a token keeps the scopes it was generated with, so a missing scope means a new token. The unattended rule "nothing is published or posted" holds unless the user's request for that reel says to post.

## Delivering drafts

- **Review page** (artifact). Use `work/act1/review/index.html` as the template: the cut (phone copy embedded), the beat sheet, decisions with alternatives (voices, AI takes), a per-call cost table with how each cost was measured, the fact check, and open questions. Page text is in English with English number formatting; Spanish quotes stay exactly as narrated.
- **Post-caption credits:** the block from `pipeline.media credits <video>` on the review page, ready to paste under the post (MED-5).
- **AI label:** when the presenter appears, the review page reminds the poster to switch on Instagram's AI label (PRE-3).
- **Phone copy first** with `SendUserFile`, the moment a master exists (decisions.md 2026-10-28; about 11–13 MB whatever the length; `pipeline.master --preview` sizes it). The review page, the cost, the retro and the commit follow it.
- Say where the full master and `.srt` are on disk.
- When a video is final, the masters can also be copied to a synced folder (OneDrive, Dropbox…); the project itself never lives in one (decisions.md 2026-10-16).

## Brand switch

*(L-254, L-259)* Before `pipeline.brand use`, list renders with `pgrep -fl "remotion (still|render)"` and check each one's age and CPU (`ps -o etime,%cpu -p <pid>`). A process days old at 0 % CPU is a frozen leftover, not a render: switch, and switch back to the brand that was active when you finish. A live render of another brand blocks the switch. When another session has uncommitted work, commit only this video's files (stage shared files such as `Root.tsx` and `costs/ledger.jsonl` from HEAD plus this video's lines).

