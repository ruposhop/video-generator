# Motion prompt patterns

What people published in 2026 about prompting coding agents to make code-rendered video (Remotion with its agent skills, HeyGen HyperFrames, single-file HTML captured with Playwright, Anthropic's Claude Motion). Compiled 2026-10-17 by a research agent; sources at the end. Use it to enrich briefs (see [brief-template.md](brief-template.md)) and to sharpen our QA.

## House notes (read first)

- **Adopted now:**
  - a rhythm declaration in every brief;
  - a beat table (Frame / Beat / On screen / Why);
  - quoted exact copy;
  - a "what persists" line per beat boundary;
  - a critic that sees only renders (agent-briefs.md);
  - move-and-hold camera (CD-17, `trial`);
  - ease by role (ENG-10, `trial`).
- **Already ours:** timing tied to narration word indexes (CD-3); contact sheets; safe-zone overlay; in-feed type minimums (ours are stricter: LEG-1); real figures only.
- **Tension with our brand:** directives 49–53 call status dots, "label · value" rows and gradient text AI tells. We use act labels with a dot and a subtle gradient on hero numbers on purpose (BR-6). Keep them sparing; the next retro decides.
- **Directive 16** ("start the first animation 0.1–0.3 s in") fits CD-4: frame one already shows moving content (ambient motion), and the first entrance lands a beat later.

---

## 1. Prompt anatomy

| Section | Why it matters |
|---|---|
| Skill route ("use remotion-best-practices") | Loads determinism rules agents otherwise break (CSS transitions, wall-clock timers) |
| Spec header (duration, resolution, fps, aspect) | A wrong fps makes every later timing drift |
| Audience, venue, one message | The value claim should land by beat 2 |
| Concept / world (2–3 sentences of metaphor and feeling per beat) | "Experience, not pixels" beats a list of hex codes |
| Rhythm declaration (e.g. fast-fast-SLOW-fast-HIT-hold, plus the peak) | Prevents uniform pacing; write it before scene detail |
| Timed beats: element / motion / layout / style / timing | Any blank slot, the agent designs |
| Exact copy in quotes, "/" for line breaks | Unquoted copy gets paraphrased |
| Persistence and tail | Say what stays on screen and what fills the last seconds |
| Motion direction (verb per element, named eases, duration bands, transition type + duration + ease) | Stops every element getting the same default |
| Typography and color (fonts with weights that exist, hex palette, one accent) | Prevents defaulting to Inter on black |
| Camera and depth | Layers, parallax, move-and-hold instead of a flat slide |
| Sound (VO / music, BPM, downbeat offset, hit frames, loudness) | "No narration" doesn't mean silent |
| Sources and assets (real logos, data) | "Use only figures from the attached sheet" |
| Technique pins (named components) | Wherever the default tends to fail |
| Banned list | Anything unspecified falls back to known AI defaults |
| Checkpoints (beat map + 3–4 stills before the full build) | A storyboard change costs seconds; after the build, minutes |
| Verification and success criterion | The builder should not be the judge |

## 2. Directive bank

### Story and structure
1. Hook with what the viewer gains; a number only if it carries stakes.
2. Land the value claim by beat 2; everything after is evidence.
3. One idea per film, one hero per frame.
4. Every beat boundary names what survives into the next beat.
5. Every prop traces to the source; if it could appear unchanged in another brand's video, replace it.
6. Present the storyboard as a proposal table (Frame / Beat / On screen / Why); cut any frame whose "Why" doesn't serve the message.

### Motion and transitions
7. Give every element a verb from the concept (slams, draws, counts up, breathes, locks in).
8. Entrances ease out, exits ease in, moves between positions ease in-out; entrances run longer than exits (~0.4 s in, ~0.25 s out).
9. At most two tweens per scene share an ease; the slowest scene runs ~3× slower than the fastest.
10. Vary entrance direction instead of always a 30 px rise with a fade.
11. Arrive by transform, not opacity; decelerate in from oversize or the frame edge; nothing grows from zero.
12. Median move ~10 frames at 30 fps; overshoot rare and only on transforms.
13. Stagger by importance, not code order; keep a whole stagger under ~500 ms.
14. Hard-cut on motion by default; save hero transitions for 1–2 moments per reel.
15. Velocity-match transitions: outgoing accelerates out with a blur ramp, incoming decelerates in, peaks meet at the cut.
16. Start the first entrance 0.1–0.3 s in.

### Typography
17. In-feed minimums at 1080 wide: body ≥ 32 px, headlines ≥ 90 px, labels ≥ 24 px (ours: LEG-1, stricter).
18. Hero text spans 60–80% of the frame width.
19. Extreme weight contrast (~300 vs 900), tight display tracking (−0.03 to −0.05 em).
20. Name the register and a physical object the font evokes before choosing it.
21. Pair across categories (sans with mono); give fonts different jobs (statements, data, attribution).
22. Text shown for 3 s must be readable in 2: budget ~⅓ s per word; no letter-by-letter typing with a caret for headlines.

### Data and numbers
23. For a count-up, specify only the end value and its format.
24. Clamp interpolations (one unclamped stat landed at 30.793 instead of 12.400).
25. `tabular-nums` for ticking or stacked figures.
26. Give every number a physical presence (fill bar, ring, shape, background shift).
27. No pie charts, multi-axis charts, legends or 6-panel dashboards; build charts in SVG rather than chart libraries.
28. Keep related stats in the same visual space so only the number changes.

### Camera and depth
29. Three depth layers (background treatment, message, accents) with parallax.
30. Move and hold: move between beats, hold still while text is read (constant drift makes text shimmer).
31. Push in slowly, 4–8% over a beat; lead the subject to where the next element lands.
32. Never stack conflicting transforms on one element: entrance on the parent, zoom on the child.
33. In Three.js, drive everything from the frame number (`useCurrentFrame`), not `useFrame`.

### Texture and finish
34. No pure black or white; tint neutrals toward the accent; one palette across scenes.
35. 2–5 persistent decorative elements per scene (grain, ghost type, hairline rules) with slow ambient motion.
36. Avoid full-screen linear gradients on dark grounds; they band under H.264.
37. No dead frames; end on an ambient idle (1–2% breathing), not a freeze.
38. End hold ~0.6–1.4 s.
39. Motion blur from subframes (e.g. 4 subframes blended with ffmpeg `tmix`); render at exact scales only.

### Sound sync
40. Give BPM and first-downbeat offset; check for half- or double-time readings.
41. Place each SFX by its measured peak on the target frame.
42. Back-time the music so its ending lands on the end card; cut on its beats.
43. SFX only on key moments; −14 LUFS mix; bed ~−18 dB under narration.

### Pacing and retention
44. Change something every 2–4 s, with varied intervals (shot lengths differing by ≥ 4×).
45. Hook in the first second: a striking visual plus one line the viewer recognizes themselves in.
46. Within a scene: build (0–30%), breathe (30–70%), resolve (70–100%); resolve faster than you build.
47. One named "spectacle beat" per piece; everything else restrained.
48. Describe every second; uncovered runtime gets invented.

### Anti-patterns (ban list)
49. Page chrome: "02 / 05" counters, timecodes, corner brackets, progress bars, a brand name in the corner.
50. Slide-deck layouts (headline left, card right), identical card grids, everything centered.
51. "Vibe-coded" UI cards: status dots, "label · value" rows, zinc grey.
52. Purple-to-blue gradients, neon or cyan on dark, bloom, sparkles, particles, gradient text, turntable spins, an empty dark void.
53. Crossfades and blur-ins everywhere, 3D flips, holds over 1 s, a different flat color per scene.

## 3. Failure modes and counters

| Failure | Counter |
|---|---|
| Agent never sees its output | Stills from settled and mid-move frames; contact sheets with frame numbers; one frame per beat before the full render |
| Motion freezes or skips in the render | Every frame a pure function of time: no CSS animation, no timers, seeded random |
| Beats land late | Lock fps first; derive scene lengths from measured narration; tie cues to word indexes; check SFX peaks |
| Overlapping graphics | Gap simultaneous events; "no two graphics overlap in time"; safe-zone overlay; `hyperframes check`-style lint |
| Text too small | In-feed minimums; review at phone size; a "proof text readable" gate |
| Generic look | Banned-defaults list, brand capture, real assets, a brief file as truth, several directions before picking |
| Stiff, samey easing | Ease by role, duration bands, ≤ 2 shared eases per scene |
| Feels like a slideshow | Carry an object across every boundary; score continuity |
| Revisions rewrite too much | Name the scene and exact value; add "change nothing else" |
| Copy paraphrased or dropped | Quote copy exactly; say what persists |
| Tweens fighting | One tween per property; split parent/child |
| Fonts silently fall back | Bundle fonts; request weights that exist |
| Text shimmer | Move-and-hold, exact render scales |
| A defect hidden by changing duration | Forbid it; one repair pass, then rerun the gate |
| The builder approves its own work | A separate critic that sees only renders; a human taste gate |
| The preview isn't what ships | ffprobe the delivered file: duration, streams, loudness, one frame per scene |

## 4. Workflow patterns

- **Gated pipeline:** brief → expanded prompt (rhythm, global rules, per-scene beats, motifs, negatives) → storyboard proposal → beat map + 3–4 stills → hardest beat first → stills and contact sheets → lint → human preview → render on approval → verify the delivered file.
- **Several directions, blind pick:** N idea-level directions, N full builds, a selector who doesn't know which is which, then polish.
- **Builder and critic kept apart:** the critic sees only the rendered film; findings go into a ledger and are verified one by one.
- **Planner / designer / builder subagents**, with snapshots at proof times: the opening, the signature move, the final hold.
- **Persistent playbook** updated only when a rule is proven (this playbook).
- **Timing as data:** narration per scene, measured; changing a line re-times the video.
- **Break down a reference into numbers:** pull frames from a clip you admire and measure stillness, cuts and easing (the original studio did this with a reference launch film).
- **Scripts as gates:** flat-frame counter, end-hold length, slop-tell lint, frame diffs for one-frame pops, SFX hit check, continuity score, contrast report.

## 5. Notable prompts and projects

1. **HyperFrames verified prompts and prompt anatomy:** 18 example prompts sharing a preamble (one focal element, three depth layers, overlapping staggers, ambient idle at the end, one bolded spectacle beat). [examples](https://hyperframes.heygen.com/prompting/examples), [anatomy](https://hyperframes.heygen.com/prompting/anatomy)
2. **Apple-keynote launch film template (@twoclipping):** beat map and four stills before any code; hard ban list; time-computed styles, closed-form springs, real SFX at measured peaks, −14 LUFS, 4-subframe motion blur. [motion-graphics.org](https://motion-graphics.org/)
3. **motionmaxxing:** an autopsy of rejected AI films and gates G0–G5 (renders and moves, readable proof text, ≤ 3 flat frames in a row, end hold ≤ 1.4 s, one hero per frame, no slop tells). [github](https://github.com/Tejashmakwana/motionmaxxing)
4. **onetake:** one continuous take where something survives every beat boundary; `probe.py` scores continuity and flags uniform shot lengths. Closest to our "chain of transformations". Noncommercial license. [github](https://github.com/feitangyuan/onetake)
5. **remotion-director:** commission → N directions → N builds → blind pick → critic loop on renders only. [github](https://github.com/Zane-0x5a/remotion-director)
6. **The Agent Architect, Remotion in production:** playbook file, timing from ElevenLabs durations, move-and-hold, contact sheets, verify the downloaded artifact. [substack](https://theagentarchitect.substack.com/p/claude-code-remotion-video-rendering)
7. **"Claude Pop" music video and the pdoom kit:** a ~9,500-character brief; 12 hours autonomous, mixing AI video with papery JS animation; storyboard-only prompt → shot-by-shot build → contact sheets after each shot → reviewer subagent. [pdoomvideo.com](https://pdoomvideo.com/)
8. **9:16 talking-head prompt (Freshstack):** animation in the top half, timing on transcript word indexes, cuts only in silence, 40–60 stills as contact sheets, overlap and safe-zone checks. [freshstack](https://www.freshstack.ai/resources/animate-videos-with-claude-code)

## Reliability

Many sources are vendor blogs, aggregators or early repos; their numbers are self-reported. The HyperFrames skill references and the official Remotion and Claude Motion pages are the most authoritative. X and Reddit could not be opened directly.

## Sources

https://hyperframes.heygen.com/guides/prompting · https://hyperframes.heygen.com/prompting/examples · https://hyperframes.heygen.com/prompting/anatomy · https://hyperframes.heygen.com/prompting/vocabulary · https://github.com/heygen-com/hyperframes · https://raw.githubusercontent.com/heygen-com/hyperframes/main/skills/hyperframes-creative/references/motion-principles.md · https://raw.githubusercontent.com/heygen-com/hyperframes/main/skills/hyperframes-creative/references/beat-direction.md · https://raw.githubusercontent.com/heygen-com/hyperframes/main/skills/hyperframes-creative/references/typography.md · https://raw.githubusercontent.com/heygen-com/hyperframes/main/skills/hyperframes-creative/references/data-in-motion.md · https://raw.githubusercontent.com/heygen-com/hyperframes/main/skills/motion-graphics/SKILL.md · https://www.remotion.dev/docs/ai/claude-code · https://github.com/remotion-dev/skills · https://www.remotion.dev/prompts · https://www.remotion.dev/elements/overlays/social-safe-zones · https://www.rescroll.ai/blog/claude-code-remotion-motion-graphics-2026 · https://www.wireflow.ai/blog/claude-motion-graphics · https://theagentarchitect.substack.com/p/claude-code-remotion-video-rendering · https://github.com/Tejashmakwana/motionmaxxing · https://github.com/Zane-0x5a/remotion-director · https://github.com/feitangyuan/onetake · https://github.com/calesthio/OpenMontage · https://motion-graphics.org/ · https://claudevideo.org/ · https://pdoomvideo.com/ · https://www.freshstack.ai/resources/animate-videos-with-claude-code · https://support.claude.com/en/articles/17454997-get-started-with-claude-motion
