# Brand and legibility

Values live in [`brand/brand.json`](../brand/brand.json); the human-readable guide is the brand guide page, `brand/guide/index.html` (built by `pipeline.brand_guide` during `brand-setup`). This chapter is the rules for using them.

## Brand

**BR-1** `core` Night-navy ground (`navy #0A1430`, edges `night #050A18`), white type, one brand color: blue `#1E56E7` (boxes, logo, key word) and signal blue `#5B8CFF` on dark (lines, numbers). Red `#FF4D5E` and green `#2BD67B` mean prices going down and up, and nothing else. Caution `#F5B83D` for "ojo" moments, failures and limits (an outage, capacity at its limit, the fear end of a sentiment gauge), with navy text on caution fills (L-057).

**BR-2** `core` Type: Hanken Grotesk (the site's own face) for everything read; IBM Plex Mono for labels, tickers and data. Loaded through `@remotion/google-fonts`.

**BR-3** `core` Thin sets it up, bold lands it: a light-weight context line followed by a heavy, often all-caps payoff, with a brand-blue box behind the word that matters. Taken from the logo's WALLSTREET (thin) / EASY (bold).

**BR-4** `core` The existing logo is kept as is, rebuilt as vectors in `brand/logo/` (white, blue, ink, icon-only). It closes a video, never opens one. Clear space equals the height of the fist; minimum 260 px wide on a 1080 px frame.

**BR-5** `core` Background: radial navy gradient, faint dot grid masked toward the focal point, film grain re-seeded every 2 frames (`components/Background.tsx`).

**BR-6** `trial` Act labels at the top of a scene: mono, upper case, a small colored status dot (red for warnings, blue for neutral, caution for "hoy"). Use sparingly: research lists status dots and "label · value" rows among tells of AI-made design ([prompt-library/motion-prompt-patterns.md](prompt-library/motion-prompt-patterns.md)). Revisit at the next retro.

**BR-7** `core` *(confirmed on Black Saturday, HSBC and Brent, 2026-10-22)* Every red or green figure also carries ▲ or ▼, so color-blind viewers get the direction too. *Origin: art-direction research (Bloomberg Terminal accessibility), 2026-10-17. Act I predates this rule.*

**BR-8** `core` Contrast: brand blue `#1E56E7` as text on navy is only 3.06:1, so use it for boxes, the logo and large display type (≥ 48 px bold) only. Small blue text uses signal blue `#5B8CFF` (5.75:1). White on navy 18:1, mist 8.7:1, down red 5.6:1, up green 9.5:1, caution 10.2:1, white on brand blue 5.9:1, white on down-deep 6.6:1. *Origin: contrast check, 2026-10-17.*

## Legibility on a phone

The user reviews every draft on a phone. A 1080 px frame shows at roughly a third of its size there.

**LEG-1** `core` Text sizes on the 1080 px frame, by tier (`brand.json` → `legibility`). A phone shows the frame at about 0.35×, so 36 px reads as ~12.6 px. Anything smaller than the floor is texture only.

| Tier | Size | Examples |
|---|---|---|
| Body, quotes, sublines | 56 px | Quote cards, "lunes negros recuperaron…" |
| Card field, table row, note | 44 px | Table dates and values, fine-print descriptions, year rulers |
| Label, dateline, scene label | 40 px | "SÁB 17 OCT · 17:20 ET", "CEO DE ASML", chart time labels |
| Data label | 40 px | Axis values, "S&P 500 −0.4%" |
| Floor: source lines, footnotes | 36 px | "Hyperliquid · velas de 1 min · hora NY", "† después marcó nuevos mínimos" |

Raised on 2026-10-18 from 34 / 30 / 28 / 26 px after the user found type too small in every Black Saturday still at those sizes (L-040). `.venv/Scripts/python -m pipeline.lint_text` flags literal sizes below the floor (`--path studio/src/<v>` for one video; mark deliberate texture with `// texture`). It cannot see computed sizes (`size * 0.56`, ternaries, `B.type.*`) or text shrunk with `scale()`; `pipeline.text_load` reads every size as rendered and flags anything under 36 px for half a second or more; an exit that shrinks a label below the floor shows up too, and the reviewer decides. Pass B still looks at every frame at 390 px wide, the way the user sees it. *Origin: L-010, L-013, L-025, L-040.*

**LEG-2** `core` A value that carries information next to a chart is set large (56 px display weight), with its date or label above it in mono. *Origin: L-013.*

**LEG-3** `core` Check every big number for clipped tops. Gradient-filled text (`background-clip: text`) only paints inside its box, and a tight line height makes the box shorter than the glyphs. Extend the painted box with padding and matching negative margin (see ENG-6). Accented capitals ("SÁBADO.") rise above cap height: a boxed line needs extra top padding, which `Headline` now adds by itself. *Origin: L-012, L-043.*

**LEG-4** `core` Budget width before choosing a size. Mono labels at 0.18 em tracking take about 0.78 × font size per character: at 40 px that is ~31 px, so **about 28 characters fit across the safe width** (866 px). Mono without tracking is ~0.6 em; Hanken Grotesk text ~0.5 em, black caps ~0.6 em. When a label doesn't fit its box, shorten the copy rather than shrinking the type ("Quien lo vende recibe" became "Al venderlo"). *Origin: L-014, L-040.*

**LEG-5** `core` Safe zones on 1080×1920: keep content out of the top 230 px, the bottom 440 px, the right 150 px (Instagram's interface) and the left 64 px (our margin). Subtitles sit centered at y = 1310; keep at least 40 px between them and any other text. Exception: while the presenter is on screen in a band layout, they move above his head (y 1000, growing upward; PRE-6). Boxes behind words count as content: they start at x ≥ 64 (`Headline` no longer pulls its box into the margin; boxed text is indented by the padding instead), and full-width effects (scan bands, glows) stay inside 64–930. Render the `showSafe` overlay once per act. *Origin: brand kit; L-015, L-043.*

**LEG-6** `core` Decimals are wider than integers. Size a count-up for its widest state ("14,7%") and punch up to full size when it lands on the whole number. *Origin: L-005.*

**LEG-7** `core` Camera pushes stop when the target is about frame-wide. Don't dive into glyphs. *Origin: L-011 (14× zoom became 4.6×).*

**LEG-9** `core` *(confirmed on Black Saturday, HSBC and Brent, 2026-10-22)* Heavy numbers with a decimal point or comma use `NUM_TRACKING` (−0.012 em) from `tokens.ts`, not display tracking: at −0.04 em and tighter, "−6.5%" and "$1.20" crushed the separator until they read as "65" and "120" on a phone. Check every big decimal on a 390 px grab. *Origin: L-043.* `trial` In display weights spell out "número" instead of "n.º": Outfit 800 draws º small and high, so "n.º 1" read as "n.°1" (L-230); boxed one-liners carry `whiteSpace: nowrap` so a short tail ("1") never wraps alone.

**LEG-8** `core` *(confirmed on Black Saturday, HSBC and Brent, 2026-10-22)* Split, don't shrink. When a frame can't hold its content at the LEG-1 sizes, split it into two beats anchored to the narration (one idea per frame) or drop the least important element; never go below a tier to make it fit. Black Saturday's cold open became "the drop" (chart) and "the Saturday" (week strip over the AI shot); the Black Monday frame became the table, then the "7 DE 9" tally; the CEO quotes went from a stacked list to one quote at a time with a running index of names. Annotations get their extents computed at the new size (ENG-7): three labels collided with axes or the safe margin after the size change. *Origin: L-040; the user left the choice between enlarging and splitting to Claude.*

## Subtitles

**LEG-10** `core` *(confirmed on HSBC and Brent, 2026-10-22)* Budget label widths before placing them: mono `Label` text runs about **0.78 em per character** with its 0.18 em tracking (40 px ≈ 31 px a character; "COREWEAVE (CRWV) · CIERRES DIARIOS" is ~1,050 px, wider than the column). Proportional type is ~0.5 em. Every HSBC Gate 2 still overflowed or collided on the first render from underestimating this. *L-067.* A mono label centred in a box sits ~0,09 em left of centre (its 0,18 em tracking trails the last letter): pad it left by the tracking (`paddingLeft: '0.18em'`), and give tick labels a box wider than their ink (patron's month ruler: 3 letters ≈ 84 px in a 96 px box) (L-214).

**LEG-11** `trial` **Type on paper meets the same contrast as type on navy** (≥ 4,5:1, WCAG 1.4.3). Collage stamps, tape labels and paper plates are text: amber is 1,7:1 on paper, so caution printed on paper uses a dark ink (`INK.cautionInk` #935600, 5,4:1) or a solid caution fill with navy type; a stamp that carries a line the subtitles leave out (CD-14) is filled, never an outline; a real seal or logo stamped on paper keeps its own black at full strength (multiply and speckle filters wash it to grey). Check stamps at 390 px in the lab before builders start, not at a glance. *Origin: fed28 act critics, 2026-10-28 (L-143).*

**LEG-12** `trial` **Draw the glyphs the brand fonts lack.** Hanken Grotesk and IBM Plex Mono load the Google Fonts latin and latin-ext subsets, which have no "≥" "≤" (U+2264/2265) or "≈" (U+2248); the browser falls back to a thin system glyph that reads as ">" / "<" at 390 px. Write "≥" and "≤" with `Geq` / `Leq` from `components/Glyphs.tsx` (inline SVG in the figure's colour and size), and check any other symbol outside those subsets (≈, ▲▼, arrows) on a phone grab. *Origin: Oracle, act 4's builder (L-153); earlier reels used "≈" the same way and were left as posted.*

**LEG-13** `trial` **Subtitles over a photo or AI shot sit on a plate** (the paper or navy at ~85 %, the caption band only) when the picture behind them is light or busy: grey unspoken words vanish on cream clay and props cross them. Check every b-roll beat at 390 px with its caption on. *Origin: an act critic on a reel with clay AI shots (L-227).*

**CAP-1** `core` Hanken Grotesk 800 at 68 px, white, at most 4 words and 2 lines per chunk, breaking after punctuation. The spoken word sits in a blue box that pops; numbers are signal blue; negative numbers get a deep-red box. A lone non-number word joins a neighbour so nothing flashes by alone: the sentence it ends if it ends one, otherwise the chunk it starts; a lone number stays alone as a punch. A name is never split ("Wall | Street Easy"), a trailing run of articles, prepositions and conjunctions moves to the next chunk ("caída de 36%… | en" was the old break), and words are counted as shown ("100.000 millones de dólares" is 4). The same chunking, kept identical in `components/Caption.tsx` and `pipeline/srt.py`, writes the `.srt`; on HSBC it took dangling chunks from 29 to 3. The name list covers Washington Post,pero el | New York Times, Casa Blanca, Estados Unidos, inteligencia artificial and the runs "Reserva Estratégica de Petróleo" and "centros de datos" (which glue only as a whole); "no", "ni", "hasta", "hacia", "cerca", "todo" and "toda" are carried like articles ("antes" was tried and left out: it broke "antes del 3 de noviembre", L-095); a lone sentence end behind a full chunk takes that chunk's tail ("después, uno | de los otros dos."); a sentence-final word never joins the next sentence; the `.srt` is chunked per act, as the screen is. Small spelled numbers ("dos"–"cinco") ride with their noun ("mirar | tres cosas"); a word ending in ":" or ";" stays with its clause and is never pushed into the next cue; a carry never splits a name (L-124). A join never makes a fifth word: a lone word that can't join a neighbour within 4 takes the previous chunk's tail when it ends a clause (comma included: "Para entender | cómo piensa pagarlos,") and, as a last resort, rides with the next chunk as a fifth word rather than flash alone or cross a clause end ("equipos y centros de datos,"); a lone word never joins a chunk ending in ":" or ";" (L-132). Add new names to both files and run `pipeline.caption_parity` (the same chunks from both on every timeline; 824 cues on 2026-10-26). Gluing a three-word phrase can backfire ("demanda de crédito" left "y la" alone): check the cues it produces. *L-030, L-064, L-088, L-089.* Subtitles show the script's display text, so typos in the script show on screen (NAR-3). When a sentence's lone last word takes the previous chunk's tail and that would leave one word behind, the whole chunk takes the last word as a fifth ("y de todo el año.", "a las grandes empresas estadounidenses."); a time's "p. m." / "a. m." counts with it ("A las 2:00 p. m.," is 3 words); "sala de trading", "buena fama" glued, "otro"/"otra" carried (L-141). A figure glues to its unit (días, años, meses, semanas, veces, puntos: "de 200 días", "a 10 años"); "doce" is carried; "el año que viene", "dar frutos", "riesgo de seguridad", "fabricantes de chips" glued (L-167). A glued run never wraps inside a cue's two lines: `Caption.tsx` renders it as one no-wrap item ("Estados / Unidos", semana2); "casi" rides with the figure after it ("desplomó | casi 30%.\| casi 30%."); possessives ("nuestro…") ride with their noun like demonstratives; "pero" as a carried word was tried and dropped (it broke "pero el \| New York Times"). Parity on 1.436 cues, 2026-10-31 (L-180). midterms glues: "la bolsa", "diez elecciones", "medio término", "Cámara de Representantes", "salió muy mal", "dejar de subir", "volvió a subir", "ronda el 70"; "ya" carried; parity on 1.563 cues (L-190).

**CAP-2** `core` *(confirmed on Black Saturday, HSBC and Brent, 2026-10-22)* On-screen headlines and quotes stay up long enough to read: at most 17 characters per second and 42 characters per line (Netflix's Spanish timed-text guide), plus about 0.5 s. Nothing flashes more than 3 times per second (WCAG 2.3.1), including red sell-off boards.

## Spanish numbers on screen

**NUM-1** `core` Decimal comma and thousands point: 9,6% · 36.600 millones · 1.000 puntos. In code use `esNumber()` from `studio/src/brand/tokens.ts`: plain `toLocaleString('es-ES')` leaves 4-digit numbers ungrouped ("1000"). Follow the script author's convention if a script uses the decimal point (LatAm style), for every decimal in that video: Black Saturday writes "$1.20", so its screens use "1.20" and "−6.5%" (confirmed by the user, 2026-10-17). CoreWeave used the comma. *L-033.*

**NUM-2** `core` Write "millones" and "billones" in full on screen; never M, MM or B. `pipeline.lint_text` flags "M US$", "MM" and "5B$" in the code (L-074: an HSBC brief wrote "M US$" and five figures shipped to review with it).

**NUM-3** `core` 1 billón = 10¹² (long scale): 8,5 billones is 8.5 trillion in English.

**NUM-4** `core` Negatives use a real minus sign (−15%) and are red. Green only for things that went up.
