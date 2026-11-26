# Art-direction menu

A research-backed menu of treatments, transitions, data forms, type techniques, sound patterns and retention devices, plus the variety protocol a director uses to pick a fresh combination per video. Compiled 2026-10-17 by a research agent; sources at the end.

## House notes (read first)

These reconcile the research with our own rules. Where they conflict, the playbook chapters win until a retro changes them.

- **Red/green with ▲▼.** Adopted as BR-7 (`trial`): every red or green figure also carries ▲ or ▼, for colour-blind viewers.
- **Contrast.** Brand blue `#1E56E7` as text on navy is only 3.06:1. Use it for boxes, the logo and big display type; small text in blue uses signal blue `#5B8CFF` (5.75:1). See BR-8.
- **Safe zones.** The 14% top / 35% bottom / 6% sides figures below come from Meta's guidance for Reels *ads*. Our LEG-5 values (230 / 440 / 150 px) are tuned for organic Reels; use the larger margins for anything that might be boosted as an ad.
- **Spanish number style.** Follow the script author's convention. Wall Street Easy scripts so far use the decimal comma (NUM-1).
- **Reading pace.** Netflix's ≤ 17 characters per second for Spanish is adopted as CAP-2 (`trial`).
- **"AI tells".** The companion research ([motion-prompt-patterns.md](motion-prompt-patterns.md)) lists status dots, "label · value" rows and gradient text as tells of AI-made design. Our act labels (BR-6) and the hero number's subtle gradient use them deliberately; keep them sparing and revisit at the next retro.
- **Length.** The retention data favors 45–90 s; length remains the user's call per video (decisions.md).
- **Particles and glass.** Treatments 13 (glass UI) and 14 (particle field) sit close to the anti-patterns in 01-creative-direction ("no cheesy particles, no glassmorphism everywhere") and the ban list in motion-prompt-patterns. Use them only as the literal "noise to signal" device or a single product-UI moment, never as decoration.
- **Line color.** Where a treatment says "hero series in brand blue", lines and small marks on navy use signal blue `#5B8CFF` (BR-8); brand blue is for fills, boxes and large type.
- **Motion principles.** The protocol's "each motion principle mapped to a named moment" refers to the six in [01-creative-direction.md](../01-creative-direction.md).
- **Real photos and logos** (2026-10-26). Any treatment can carry real images of the people and companies named (CD-23, [05b](../05b-sourced-media.md)); pick the photo treatment (cut-out, photo card, full-bleed, logo chip or board, two sides) with the rest of the combination. Treatment 3 (editorial collage) now has its sourcing path: `pipeline.media` and its cut-outs. Its duotone is allowed only as one treatment for every photo in the video, on public-domain, CC0 or CC BY photos (a CC BY-SA photo stays unmodified), and its torn-paper and stepped-motion effects never distort a face (MED-1, MED-3, MED-4).

---

## 1. Visual treatments

**1. Data-journalism desk (FT, Bloomberg, Economist)**
- *Look:* hairline grid, flush-left headline, one hero series over muted context, leader-line annotations, small source line.
- *Fits:* CPI, rates, earnings, jobs; any "what the data says" beat.
- *Brand:* context series in blue at 30% opacity, hero series in brand blue, annotations white.
- *Code:* SVG paths with d3-scale/d3-shape; draw the hero line with `evolvePath()`; annotations spring in after the line lands.
- *Ref:* [FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md)

**2. 3D data terrain (NYT Upshot)**
- *Look:* the chart extruded into a surface; the camera glides across history, then settles on a flat 2D slice.
- *Fits:* yield-curve history, inflation by category, volatility surfaces.
- *Brand:* elevation ramp navy → blue → white, navy fog, red only for inversion zones.
- *Code:* `@remotion/three`, a PlaneGeometry displaced by the data, 3–4 locked camera stops, end on an orthographic slice.
- *Ref:* [FlowingData on the NYT 3-D yield curve](https://flowingdata.com/2015/03/19/3-d-chart-for-economys-future/)

**3. Editorial collage (Vox lineage)**
- *Look:* cut-out photos, halftone, torn paper, tape, clippings, stepped motion at about 12 fps.
- *Fits:* finance history (1929, 1994, 2008), personalities, hype cycles.
- *Brand:* duotone every photo to navy/blue; paper texture at 10–20%; type stays white.
- *Code:* jagged SVG clipPaths plus `feTurbulence`/`feDisplacementMap`, a halftone shader, stepped time with `Math.floor(frame/2)*2`.
- *Ref:* [Vox](https://www.youtube.com/@Vox)

**4. Swiss kinetic type**
- *Look:* strict grid, oversized grotesk numerals, type as the image, blocks that snap along grid lines.
- *Fits:* definitions ("¿Qué es un ETF?"), single-stat stories, lists.
- *Brand:* native fit; thin/bold is already our type system. Blue is the single accent block.
- *Code:* 12-column grid constants, `fitText()` from `@remotion/layout-utils`, high-damping springs, clip-path line reveals.
- *Ref:* [Creative Review: Eurovision 2025](https://www.creativereview.co.uk/eurovision-2025-brand-identity-swiss-design/)

**5. Isometric model world**
- *Look:* an orthographic mini-economy of banks, ports and factories with tokens flowing along paths.
- *Fits:* money creation, payment rails, tariffs and supply chains, index rebalancing.
- *Brand:* navy-tint buildings with blue edges, white tokens; one red or green token shows the outcome.
- *Code:* Three.js OrthographicCamera with low-poly boxes, or SVG with an isometric matrix; tokens on CatmullRom curves.
- *Ref:* [Advids × Visa isometric case study](https://advids.co/case-studies/case-study-visa-and-advids-isometric-brand-story-video-for-visualizing-advanced-payment-processing)

**6. Macro product lens (Apple-style)**
- *Look:* extreme close-ups, shallow depth of field, slow dollies over a coin's edge, a card chip, banknote fibres.
- *Fits:* cold opens; gold, cash, cards, credit.
- *Brand:* navy studio, blue rim light, white key light.
- *Code:* Three.js PBR with an HDRI and a depth-of-field pass, or AI B-roll graded to navy.
- *Ref:* [ManvsMachine, iMac Pro](https://mvsm.com/project/imac-pro)

**7. Blueprint / technical drawing**
- *Look:* thin lines, dimension arrows, exploded views; construction lines before solids.
- *Fits:* anatomy of a bond, an order's route to the exchange, ETF creation, a mortgage payment.
- *Brand:* navy is the blueprint; the thin construction line sets up, the bold fill lands.
- *Code:* SVG stroke draw-on with `evolvePath`, a dashed construction layer, then the fill.
- *Ref:* [Animagraffs](https://animagraffs.com)

**8. Terminal / ticker tape**
- *Look:* monospace rows, a cursor, a scrolling ticker, a dense table where one cell lights up.
- *Fits:* market wraps, earnings day, sell-offs, crypto.
- *Brand:* white/blue mono on navy instead of Bloomberg amber; color only in the change column, always with ▲▼.
- *Code:* frame-based substring typing, modulo `translateX` ticker, split-flap digits.
- *Ref:* [Bloomberg Terminal design](https://www.bloomberg.com/company/stories/bloombergs-customer-centric-design-ethos)

**9. Paper & ink: banknote engraving**
- *Look:* guilloché rosettes, intaglio hatching, microtext borders, moving moiré.
- *Fits:* inflation, devaluation, central banks, dollar dominance.
- *Brand:* blue line-work on navy with white highlights. Never reproduce a real note.
- *Code:* parametric guilloché curves (radius modulated by summed sines) in SVG or a shader; animate the phase for moiré.
- *Ref:* [Wolfram: Guilloché Patterns](https://demonstrations.wolfram.com/GuillochePatterns/)

**10. Light table / x-ray**
- *Look:* a solid object (a company, a house, a fund); a scan band reveals what's inside (assets, debt, fees).
- *Fits:* balance sheets, "what's inside this ETF", hidden fees, leverage.
- *Brand:* blue Fresnel glow for the x-ray layer, white for findings, red only for the problem.
- *Code:* two scenes rendered to textures, composited through an animated mask with a noisy edge.
- *Ref:* [Codrops: dual-scene x-ray reveal](https://tympanus.net/codrops/2026/03/23/building-a-dual-scene-fluid-x-ray-reveal-effect-in-three-js/)

**11. Map-led storytelling (Johnny Harris, Wendover)**
- *Look:* globe-to-port push, routes drawing on, pins and archive photos on the map.
- *Fits:* trade, oil, tariffs, sanctions, remittances, LatAm currencies.
- *Brand:* navy-tint map with white labels; routes are the brand line that leads.
- *Code:* [Remotion maps guide](https://www.remotion.dev/docs/maps) (MapLibre/Mapbox, frame-driven camera, Turf.js) or d3-geo in SVG.
- *Ref:* [How Johnny Harris makes maps](https://aescripts.com/learn/how-johnny-harris-makes-maps/)

**12. Flat vector world (lighter Kurzgesagt)**
- *Look:* rounded shapes, simple characters, layered parallax.
- *Fits:* compounding, budgeting, behavioral finance.
- *Brand:* navy tints, blue and white, characters as silhouettes. Use sparingly; it is the most imitated explainer look.
- *Code:* prop-driven SVG components, multi-layer parallax, `@remotion/shapes`.
- *Ref:* [Kurzgesagt: our video process](https://kurzgesagt.org/youtube/)

**13. Glass & gradient product UI (Stripe, Linear)**
- *Look:* mesh-gradient light behind frosted cards, UI fragments, precise micro-interactions.
- *Fits:* fintech how-tos, order tickets, dashboards.
- *Brand:* gradient limited to navy → blue with a white bloom; cards with a 1 px white border at 15%.
- *Code:* noise-displaced WebGL plane under blurred cards; springs for UI motion.
- *Ref:* [Codrops: Stripe's gradient](https://tympanus.net/codrops/2022/09/26/how-to-recreate-stripes-lava-lamp-gradient-with-three-js); [Linear: Liquid Glass](https://linear.app/blog/linear-liquid-glass)

**14. Particle field: noise to signal**
- *Look:* thousands of drifting points snap into a line, a number or the logo.
- *Fits:* openings, volatility vs. trend, diversification.
- *Brand:* our "from noise to signal" principle made literal, signal in brand blue.
- *Code:* instanced points in `@remotion/three`, interpolated from `noise3D()` positions to points sampled on the target path; seed everything.
- *Ref:* [Codrops: interactive particles](https://tympanus.net/codrops/2019/01/17/interactive-particles-with-three-js/)

---

## 2. Transition taxonomy

| Transition | Use when | Implementation hint |
|---|---|---|
| Match cut | Two ideas share a shape (coin → pie, ring → dial) | Align centroid and scale of both shapes on the cut frame |
| Morph | One thing becomes another (curve today → curve 2007) | `interpolatePath()` from `@remotion/paths` |
| **Line lead** (house signature) | A line leaves and becomes the next axis or route | One persistent path in shared coordinates across scenes |
| Mask reveal | Adding a layer of meaning (solid → x-ray) | SVG `<mask>` or shader mask driven by `interpolate(frame)` |
| Typographic wipe | Chapter change; definition → example | The bold word scales to fill the frame and becomes the next background |
| Zoom-through | Going inside (a 0, a building, a candle) | Scale into a counter or hole; swap scenes once it covers the frame (mind LEG-7) |
| Data-to-object | A number becomes tangible (bar → stack of bills) | Match bounding boxes, carry one color through |
| Object handoff | Narrative continuity | The object keeps its screen position and velocity across the cut |
| Whip pan | Contrast ("mientras tanto…") | 6–8 frame translate with `@remotion/motion-blur`, landing on a hit |
| Split-flap | Prices, rankings, dates changing | Two-half flaps, staggered `rotateX` per character, a tick per flap |
| Noise dissolve | Leaving chaos for clarity | Particles scatter, then re-form the next scene |
| Grid snap | Swiss scenes, lists | Panels slide exactly one column on critically damped springs |
| Camera continuity | Whole reel in one 3D world | No cuts; the camera travels between stations |
| Hard cut after silence | Delivering the point | 6–12 frames held still, then cut on the hit |
| Paper tear | Collage, history | Jagged clipPath sweep on 2-frame stepped timing |

Use one signature family per video plus plain cuts. The presets in `@remotion/transitions` (slide, flip, clockWipe) are utilities, not signatures.

---

## 3. Finance data in motion

Principles from the research:
- **One point per chart.** The Economist found about 20% of its print charts take up to a minute to read; social versions carry a single message.
- **Stage the change** (Heer & Robertson): axes first, then marks.
- **Animation presents; it doesn't analyse** (Robertson et al.): animated playback is enjoyable but error-prone. For comparisons on phones, 2–3 stacked small multiples beat animation (Brehmer et al., 2019).
- **On phones, linear layouts read faster than radial ones** (Brehmer et al.).

| Data | Animates well on a phone | Avoid |
|---|---|---|
| Yield curve | 4–6 maturities, curve morphing between dates; fill the 2y–10y gap red when inverted; terrain with locked camera stops | 11-maturity surface with free rotation; tiny tenor labels |
| Spreads | Two lines with the gap filled, then a staged collapse into one spread line | Dual y-axes |
| Price vs. yield | Seesaw or linked slider (price ▼, yield ▲); a dot sliding along one convex curve | Two separate charts to compare |
| Balance sheet | Two stacked columns that must stay level; a transaction moves blocks; x-ray reveal | Tables of numbers |
| Market-cap comparison | Nested proportional squares; a camera zoom-out reveals scale | Circles scaled by radius; pies with more than 3 slices |
| Flows | Sankey with ≤ 5 nodes; particles along map or isometric routes | Dense Sankeys, chord diagrams |
| Sell-off board | 9–12 tiles with ▲▼ and split-flap percentages; a full treemap only as texture before zooming into one tile | Full S&P 500 treemap as information |
| Options put/call | Payoff hockey sticks drawn on; a price marker slides while P&L fills; put/call ratio as one line against a threshold | Option chains, Greeks surfaces |
| Price history | ≤ 3 lines labeled at their ends; ≤ 30 candles | Legends; 200 candles plus indicators |
| Rankings | Bar race with ≤ 8 bars | Races where precise values matter |

---

## 4. Kinetic typography

Techniques:
- Weight morph: thin for the setup, bold for the landing.
- Baseline line reveals under a clip mask.
- Odometer counters for hero numbers; scrambled digits that settle (noise to signal).
- Karaoke word highlight synced to narration tokens.
- Scale punch on the key word only.
- Strike-through correction ("no es 5%… es 7%").
- Type running along the chart line.

Legibility on phones:
- **Reading pace:** ≤ 17 characters per second, ≤ 42 characters per line, ≤ 2 lines (Netflix Spanish timed-text guide). Hold a headline at least (characters ÷ 17) s plus about 0.5 s.
- **Caption groups of 2–4 words**, not single flashing words; one-word-at-a-time reading hurts comprehension (Schotter et al., 2014).
- **Contrast ≥ 4.5:1** for normal text (WCAG 1.4.3).
- **Nothing flashes more than 3 times per second** (WCAG 2.3.1); watch red sell-off strobes.
- Unverified house heuristics from the research: hero numerals ≥ 25% of frame width; one moving text element at a time.

---

## 5. Sound design that reads as expensive

- **Sync hierarchy:** hit the landing beats; let secondary motion ride the music. A sound on every movement ("mickey-mousing") reads cheap.
- **Layered impacts:** sub/kick + whoosh + short reverb tail as one hit; tune risers and hits to the track's key.
- **Riser → silence → hit:** cut everything 6–12 frames before the landing, then hit on the bold word.
- **Ducking** under key narration with `<Audio volume={f => …}>`.
- **Foley palette per treatment:** paper and tape (collage), pen scratch (blueprint), relay clicks (split-flap), key ticks (terminal), glass tones (product UI). Rate-limit counter ticks.
- **Sonic logo:** 2–4 s, tension then release, identical in every video.
- **Tempo:** TikTok reports higher view-through for tracks above ~120 BPM in ads; use slower beds for serious topics.
- **Phone mix:** narration first, essentials in the mids, check on a phone speaker; every beat must also work with the sound off (69% of surveyed viewers watch muted in public).

---

## 6. Short-form retention

Numbers the research could verify:
- **Ranking signals (Instagram, Jan 2025):** watch time, likes per reach, sends per reach; sends weigh more for non-followers. Build one frame worth sending.
- **First seconds:** over 63% of TikTok's highest-CTR ads show the key message within 3 s. Meta: 9:16, sound-on, safe-zone-compliant Reels with a hook and text or narration got 30% more 3-second plays and 93% higher ThruPlay.
- **Length (Socialinsider, 6M brand Reels, H1 2026):** 45–60 s best engagement (0.35%); 120–180 s 0.33%; over 180 s 0.15% (not recommended to non-followers).
- **Captions:** 80% of surveyed viewers are more likely to finish a captioned video.
- **Loops count:** Instagram Views include repeats; YouTube Shorts counts replays since 31 March 2025.

Patterns:
- **Hook (0–1 s):** motion on frame one; open on the number or the consequence; no logo, no greeting. Rotate hook types: number-first, myth-bust, question, consequence ("pierdes X al año"), visual cold open.
- **Re-hook every 15–30 s** (practitioner heuristic): a new question, a treatment shift, a chapter card, a sound change.
- **Open loops:** promise the specific number, then pay it off (information-gap theory).
- **Chapter devices:** "1/3" cards, a thin progress line drawn as the brand line, a recurring stinger.
- **Loopable endings:** the last frame matches frame one; the last line flows into the first.

---

## 7. Variety protocol

**Input:** the topic brief plus the last 5 videos' combinations (from `work/*/case-study.md`).

1. **Classify the archetype** and take its shortlist:

   | Archetype | Treatment shortlist |
   |---|---|
   | Mechanism | Blueprint, Isometric, X-ray, Flat vector |
   | Market move | Terminal, Data desk, Particle field, Map |
   | History | Collage, Map, Engraving |
   | Magnitude / comparison | Swiss type, Macro lens, 3D terrain, Data desk |
   | Money itself (inflation, FX) | Engraving, Macro lens, Map |
   | Product / how-to | Glass UI, Swiss type |

2. **Primary treatment** from the shortlist, excluding anything used in the last 3 videos. A second treatment only as a mid-video re-hook; never more than 2.
3. **Signature transition family** native to the treatment (e.g. Blueprint → line lead or mask; Terminal → split-flap or hard cut; Map → zoom-through or camera continuity), used ≤ 3 times, plain cuts elsewhere.
4. **Data forms:** 1–2 from section 3, never from its "Avoid" column.
5. **Sound motif:** the treatment's foley palette, a tempo band (serious < 100 BPM, energetic ≥ 120), and the constant sonic logo.
6. **Hook type** different from the last two videos.
7. **Brand check:** palette lock, ▲▼ on every red/green, thin→bold on key lines, each of the six motion principles mapped to a named moment.
8. **Write and score** `Treatment × Transition × Data form × Sound motif × Hook`. Score 1–5 on fit, freshness and render feasibility; regenerate if any score is below 3.

**Combinations to avoid:**
- Tactile with glossy in one scene (collage or engraving with glass UI).
- Terminal or data desk with cartoon characters.
- Particle field + 3D terrain + macro depth of field in one reel.
- Stacked kinetic devices (whip, split-flap, punches and shakes) within 10 s.
- Red or green as decoration, backgrounds or borders; flashing red boards.
- Free-rotating 3D data, dual axes, pies with more than 3 slices, circles scaled by radius.
- Preset flips, cubes or clock wipes as signature moves.
- Hit + riser + whoosh on every cut.
- Flat-vector or collage looks in back-to-back videos.
- Realistic AI faces of real people; faithful reproductions of real banknotes.

---

## Evidence quality

- Primary or near-primary: TikTok's own blog, Meta data published on Adobe's blog, Mosseri's statements (via Social Media Today), the cited papers (Heer & Robertson, Robertson et al., Brehmer et al., Schotter et al.), Netflix's Spanish guide.
- Vendor or second-hand: Socialinsider's length study; the ads safe-zone margins; the Ipsos sonic-branding and Verizon/Publicis caption findings.
- Unverified heuristics: re-hook cadence, BPM bands, some size rules.

## Sources

https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md · https://flowingdata.com/2015/03/19/3-d-chart-for-economys-future/ · https://policyviz.com/2022/12/09/updating-the-new-york-times-yield-curve-graphic/ · https://algo.tv/bloombergfutures · https://digiday.com/media/economist-using-12-person-data-journalism-team-drive-subscriptions/ · https://blog.videobolt.net/post/top-motion-graphics-trends-2026 · https://www.creativereview.co.uk/eurovision-2025-brand-identity-swiss-design/ · https://mvsm.com/project/imac-pro · https://animagraffs.com · https://www.techatbloomberg.com/blog/designing-the-terminal-for-color-accessibility/ · https://demonstrations.wolfram.com/GuillochePatterns/ · https://tympanus.net/codrops/2026/03/23/building-a-dual-scene-fluid-x-ray-reveal-effect-in-three-js/ · https://aescripts.com/learn/how-johnny-harris-makes-maps/ · https://www.remotion.dev/docs/maps · https://kurzgesagt.org/youtube/ · https://linear.app/blog/linear-liquid-glass · https://www.remotion.dev/docs/transitions · https://www.remotion.dev/docs/paths/evolve-path · https://www.remotion.dev/docs/paths/interpolate-paths · https://www.remotion.dev/docs/captions/displaying · https://idl.uw.edu/papers/animated-transitions · https://faculty.cc.gatech.edu/~stasko/papers/infovis08-anim.pdf · https://arxiv.org/abs/1907.03919 · https://www.microsoft.com/en-us/research/publication/visualizing-ranges-over-time-on-mobile-phones-a-task-based-crowdsourced-evaluation/ · https://houseofmarketers.com/guide-to-safe-zones-tiktok-facebook-instagram-stories-reels/ · https://partnerhelp.netflixstudios.com/hc/en-us/articles/217349997-Castilian-Latin-American-Spanish-Timed-Text-Style-Guide · https://journals.sagepub.com/doi/abs/10.1177/0956797614531148 · https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html · https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html · https://www.schoolofmotion.com/blog/sono-sanctus-podcast-podcast · https://www.20k.org/episodes/netflix · https://ads.tiktok.com/business/en-US/blog/9-creative-tips-to-drive-auction-ad-performance · https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/ · https://blog.adobe.com/en/publish/2024/11/04/unlock-potential-reels-best-practices-for-creative-success-using-adobe-creative-cloud · https://socialinsider.io/blog/instagram-reels-length/ · https://www.tubefilter.com/2025/03/26/youtube-shorts-views-counting-stats/ · https://doi.org/10.1037/0033-2909.116.1.75
