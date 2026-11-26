# Brief template

The house brief for a narrated reel; its quality bar is the original studio's CoreWeave Act I brief (not shipped; the act's spec files are in `work/act1/` and its scenes in `studio/src/act1/`). Write one per video (or per act for long videos) before any code, **after the concept sheet** (CD-20, [explainer-patterns.md](explainer-patterns.md)): the beat table carries each beat's explainer object from it. Be as concrete as the CoreWeave brief: exact copy, exact figures, named anti-patterns, timings.

```text
Create an insanely polished <length> Instagram reel for <your brand> (<your-site>),
narrated in Spanish by <voice>, about <topic>.

THE POINT
In one sentence, what the viewer must be able to repeat afterwards.

NON-NEGOTIABLES (from the playbook)
- Every figure comes from the approved fact check; numbers and text are rendered in code, never by an AI model.
- Real logos and photos are licensed files on record (`pipeline.media`), never generated; they identify, never endorse.
- The presenter (when the video uses him) says only the narration, carries no number or mechanism, and nothing covers his mouth.
- Beats are anchored to spoken words. Frame one moves and is on topic. The logo closes, never opens.
- Readable text ≥ 36 px on a 1080×1920 frame (labels 40, data labels 40, card fields 44, body 56; split a beat rather than shrink it); safe zones top 230 / bottom 440 / right 150 / left 64.
- ≤ 3:00 total. The legal notice (the script's "Aviso Legal", else "Esto no es consejo de inversión.") is shown on the end card, never narrated.

CORE STORY
A chain of states, e.g. NOISE → ONE NUMBER → THE MECHANISM → THE LINE → THE VERDICT.
Build each act around one transformation.

RHYTHM
Declare it before any scene detail, e.g. "slow-slow-FAST-hold-HIT-breathe", and name the one spectacle beat per act.

ACTS AND HERO MOMENTS
Act | words it covers | main object | the transformation | hero moment (yes/no)

BEAT TABLE (per act)
Beat | words | carrier (code / photo / logo / AI shot, + code layer) | explainer: object → the verb that shows the idea | on screen (exact copy in quotes, "/" for line breaks) | what persists into the next beat | why this beat exists
Every beat names its object (from the concept sheet). Text-only beats are marked "re-hook" or "closing line":
at most 1 in 4, never two in a row. Who and where can be b-roll alone; how and how much need an explainer object
(CD-20). Cut any beat whose "why" doesn't serve THE POINT. For a build-up (recap, checklist, board, table), the
"on screen" cell gives the frame at its fullest; give it the deletion test now (CD-24): one unit/period/source line
per object, nothing the axis says, no label twice, one hero figure at a time.

REAL LOGOS AND PHOTOS
For each subject the story turns on (MED-2): the name and the word it lands on, the item in work/<video>/media.json
(source, licence), its treatment (cut-out, photo card, chip, board), its credit if required on screen (MED-5), and
"ARCHIVO" where the photo isn't of the event described (MED-4). The b-roll share of the runtime (CD-23).

PRESENTER (05c)
For each presenter beat: its span (from word → to word, a sentence start to a phrase end), its layout (lower, left,
right, full), what sits above or behind him (an explainer designed for y 230–840 in the band layouts), and where the
subtitles go while he is on (PRE-6). Hook, at most two transitions, the close (PRE-1).

VISUAL CONCEPT
Treatment, recurring motif, how the first frame looks, how the last frame looks.
Name the exact on-screen copy for every big type moment (Spanish, formatted per NUM-1…4).

MOTION DIRECTION
How objects hand off from one to the next (no wipes, no PowerPoint transitions).
Where scale changes happen. Where the camera moves. Where it holds still.

AI SHOTS
For each: what it shows, the word its key event lands on, the start-frame composition
(negative space, brand light line for the handoff), the model from the scorecard.

TYPOGRAPHY
Where thin → bold is used. Which words get the blue box. Moments where words are the whole composition.

ANTI-PATTERNS
No generic dashboard montage, no excessive neon, no cheesy particles, no glassmorphism,
no generic AI look, no stock montage that only decorates, no filling every frame, no frame that tries to say too much
(CD-24). Add any specific to this topic.

PACING
Act-by-act and, for hero moments, second-by-second, with the feeling each section should have.
Where the designed silences go (and how long).

SOUND
The music bed's character and arc. Each sync point (impacts, risers, silences). The final hit.

TECHNICAL
Remotion, 1080×1920, 30 fps, AI shots at 1080p, master at −14 LUFS / −1 dBTP.

ART DIRECTION
You are responsible for the art direction. If this storyboard can be improved, improve it.
Pick the treatment with the variety protocol and say which combination you chose.

SUCCESS TEST
Someone stops scrolling and wonders what made this, and can repeat THE POINT afterwards.
Picture test: with the sound and subtitles off, every beat still shows what happened.
```
