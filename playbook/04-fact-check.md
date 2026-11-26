# Fact check

Wall Street Easy's credibility depends on the numbers. A wrong figure in a polished video does more harm than a plain one.

**FC-1** `core` Every factual claim and every number is verified before narration is recorded. Run the fact-checker brief from [prompt-library/agent-briefs.md](prompt-library/agent-briefs.md) as a background agent while other work proceeds. Output: a table (claim, verdict, correct value, date of the data, sources), suggested Spanish rewrites that keep the script's voice, and a list of ways the script could mislead. *Origin: CoreWeave (the original studio's report is not shipped).*

**FC-2** `core` The user approves each rewrite (Gate 1). Never change a figure silently.

**FC-3** `core` Be precise about what a number measures, and when:
- coupon vs. yield (CoreWeave still pays 9,625%; the ~15% is what a buyer earns at ~80);
- intraday peak vs. close ("llegó a 15%" was an intraday peak);
- bond spread vs. CDS spread;
- a balance-sheet date vs. a market-cap date ("debe lo que vale" mixed June debt with an October market value).
A quarter's cash flow beside an annual goal, or one quarter standing for "is spending more than it makes", shows the last 12 months instead (the sum of the four latest quarters, labelled with its end month): Oracle's quarter showed a gap a fifth of the yearly one, half its cash flow customer prepayments (L-149). Pin a date to every market figure; "hoy" in a script means a specific day. On screen too: a label says "hoy" only for that day's data, otherwise it carries the figure's own date ("BONO 2032 RINDE ≈ 15% · 14 oct", not "MERCADO HOY ≈ 15%", L-069).

**FC-4** `core` When a figure can't be traced to any source, mark it unverifiable and propose a sourced replacement. Don't keep it because it sounds right. A field the filing itself leaves blank (an S-1 before its amendment: the total commitments, the payment schedule) is said to be blank on screen, never rebuilt from its parts (Anthropic, L-129). *Origin: the 36.600 / 37.600 millones pair.*

**FC-5** `core` Quote people exactly, with the venue (an internal memo is not a press statement) and date.

**FC-6** `core` Every video ends with the legal notice on screen (the script's "Aviso Legal: …" text, or "Esto no es consejo de inversión." if the script has none). It is shown, never narrated. *Origin: user decision, 2026-10-17 (decisions.md).*

**FC-7** `core` Visuals must not add claims the script doesn't make: see CD-12 and CD-13.

**FC-9** `core` *(confirmed on Black Saturday and Chips, 2026-10-23)* Historical or statistical claims ("históricamente suele…", "after extreme fear the market rises") get a stated definition (sample, threshold, metric, period) and a recompute from raw data (e.g. index closes from Yahoo's chart API) before a verdict. When the verdict depends on the definition, show the user both readings with the sample, and show the sample on screen if the line stays, with its window in the copy ("en las 10 sesiones siguientes", L-060). Don't pass an agent's verdict through on such claims without re-running it. *Origin: L-037 (Black Monday recoveries: 2 of 9 by one definition, 7 of 9 by another).*

**FC-10** `core` *(confirmed on HSBC and Brent, 2026-10-22)* Figures that go on screen are read from the data file (`studio/src/<video>/data/*.json`), and the fact-check table is cross-checked against that file before Gate 1 closes: a hand-typed table said SK Hynix −6.3% where the data and the screen said −6.5% (L-059). A figure recalled from an earlier reel is recomputed from final data for the new reel's data file, never copied from that reel's fact check. `trial` **Round once.** The data file stores figures at full precision (4 decimals) and the screen rounds them, once; `data.py` asserts the values the screen will show. patron stored 2 decimals and the screen rounded again: the mean 16,547 → 16,55 → "+16,6%" and the Nasdaq −9,749 → −9,75 → "−9,8%" (act 2 critic, L-208).

**FC-11** `trial` **A script about a session still open is decided at the close, and the close is verified before it's used.** When a script about "hoy" arrives while the market is open (gigantes: 2 p. m.), record it at once for length (narration costs cents), build every on-screen figure from data files the code reads (FC-10) and word anchors that survive a rewrite. After the close:
- **Check each figure's time.** Every market figure carries the time of its price (the chart's `meta.regularMarketTime` and last bar, each heatmap member's quote time) in the data file, and a "close" figure is used only if that time is at or after 4:00 p. m. ET. Count the members whose price isn't the final print; a single stale member is a reason to re-fetch.
- **Read a second source for every index and ETF figure** the reel narrates or shows: Nasdaq's official history (nasdaq.com, read in the browser pane: SOX, NDX, ETFs and stocks), and the S&P 500, Dow and Nasdaq from a Reuters or CNBC close wrap. Any gap over 0,05 pt blocks the figure until it's resolved. A moving-average claim is recomputed from the second source's closes too.
- **Take the final read no earlier than ~5:00 p. m. ET**, then re-run the fact check's market claims against it, rewrite only what the close made wrong (keeping intent and reach, decisions.md 2026-10-23), re-record those acts and tell the builders which anchor words moved.
- **Re-check before posting and the next morning.** Just before posting, re-fetch and compare. The next morning, compare once more with the final daily bars. If anything aired differs, write a close audit (`work/<video>/close-audit.md`) and propose a pinned correction in Spanish with no engagement bait, plus a caption edit, to the user.

Four lines that were true at midday were wrong at the gigantes close: breadth, a record, a sector's drop and Bitcoin's "con fuerza" (L-159). A superlative ("su peor día") is checked against its record holder's figure, with the source's range when sources disagree.

**FC-8** `core` *(confirmed on Black Saturday, HSBC and Chips, 2026-10-23; Brent skipped the fact check)* Primary sources first: company filings (10-Q, 8-K), the publisher's own release (e.g. Gartner's newsroom), then Reuters, Bloomberg, CNBC, Barron's. Paywalled facts can be confirmed through syndication (Reuters via MarketScreener).

**FC-12** `trial` **A ranking or badge from a platform is checked in its public view before it goes on screen.** An owner's dashboard can show a rank with no scope ("#1" in a platform's discovery panel); the claim says only what a logged-out viewer can reproduce, with its scope in the words ("#1 when you search «<keyword>» on <platform>", not "#1 in <category>"), and a date label on screen. Re-check before reusing it in a later video (L-232).
