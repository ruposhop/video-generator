# Costs

**COST-1** `core` Every paid API call is written to `costs/ledger.jsonl` with provider, model, units, USD, request id, job and asset. `cost_basis` says how the number was obtained:

| Basis | Meaning |
|---|---|
| `billed` | The provider's own bill (fal dashboard or billing feed) |
| `credits` | Credits the provider reported as billed, converted at the plan's price per credit |
| `estimate` | Calculated before the bill; replace when the bill is known |

Summary: `.venv/Scripts/python -m pipeline.ledger <job>`.

## What we know about prices

**COST-2** `core` ElevenLabs reports billed credits in the `character-cost` response header for speech and sound effects; the music endpoint doesn't, so music uses the published 900 credits per minute. Dollars use the Creator price ($22 per 100k credits) because the API key can't read the plan. The key also can't read `/v1/user/subscription`; giving it that permission would let the ledger use the real plan price.

**COST-3** `core` fal's pricing API lists the base-resolution rate. At 1080p and 2K the bill was 2.6–5× higher (L-017). `pipeline/fal.py` now prices from rates measured on the bill, and for models without a measured rate it uses the larger of list price and fal's historical average per call; presenter models (`PER_SECOND_LIST`) use list × seconds, because their historical average reflects other users' clip lengths, so their 1080p estimates may run low until a bill calibrates them. Measured rates so far:

| Endpoint | Setting | Billed rate |
|---|---|---|
| Gemini Omni Flash 1.1 image-to-video | 1080p | ≈ $0.151 / s |
| Wan 3.0 image-to-video | 1080p | ≈ $0.200 / s |
| MiniMax H3 image-to-video | 2K | ≈ $0.130 / s |
| GPT Image 2.5 Sunburst | high, portrait 16:9 | $0.03 / image |
| Nano Banana 2.1 | 2K | $0.07 / image |
| Bria background removal (`pipeline.media cutout`) | one photo | $0.018 / image (list; not yet checked against the bill) |
| Presenter models (`pipeline.avatar`, PRE-4) | per second of audio sent | list only so far: HeyGen Avatar IV $0.10, Kling AI Avatar v2 Pro $0.115, OmniHuman v2 $0.105, MiniMax H3 Max lip sync $0.05, Kling v2 Standard $0.056, VEED Fabric $0.08 (480p; 720p more), sync-3 $0.133 (as $8/minute); priced at list × seconds until a bill calibrates them |

**COST-4** `core` After each video, compare the ledger with fal's usage dashboard (or run `.venv/Scripts/python -m pipeline.fal reconcile <job>` once an admin-scope key is in `.env` as `FAL_ADMIN`) and update the table above.

**COST-5** Claude's work runs on the user's Max plan; no extra-usage charge so far. Rendering is local and free.

**COST-6** `core` For ElevenLabs speech the price follows the model, not the voice. Alejandro and El Faraon are both Voice Library "high quality" voices with rate 1.0 and no per-use fee (`/v1/shared-voices`). `/v1/models` lists `eleven_v4`, `eleven_v3` and `eleven_multilingual_v2` at 1 credit per character and the Turbo/Flash models (`eleven_v4_turbo`, `eleven_flash_v2_5`…) at 0.5, but every `eleven_v4` take so far was billed **0.40 credits per character** (header, 52 takes to 2026-10-23); the cause isn't visible to the key. `pipeline.audition --dry-run` prints both figures. *Origin: L-092.*

## What videos cost

A 45 s act with one AI shot, all-in: **$4.10**, of which one final cut used **$1.51**:

| Item | USD |
|---|---|
| Narration (one voice) | 0.06 |
| Music bed | 0.15 |
| 14 sound effects | 0.06 |
| Start frame (GPT Image 2.5) | 0.03 |
| AI video (Gemini Omni Flash, 8 s, 1080p) | 1.21 |
| Exploration: 4 voice takes, alternate start frame, 2 alternate video takes | 2.59 |

HSBC (2:44, five acts, two AI shots), all-in: **$3.50**: two AI clips $2.42 (calibrated rate; no admin key to read the bill), music bed (168 s) $0.55, narration with four acts re-recorded for pronunciation $0.39, 15 pronunciation samples $0.07, two start frames $0.06, four new effects $0.01 (the other effects reused from Black Saturday at no cost).

Lula part 2 / company by company (2:49.6, six acts, four AI shots, four Commons photos and eleven logos, no cut-outs), all-in: **$6.38**: four AI clips $4.84 (calibrated rate; the fourth added after the whole-cut critic measured b-roll at 13%), two music takes (185 s each) $1.22 (the first had a 31 s silence), narration $0.19 (six acts, recorded once; four tails re-set with `--reuse` at no cost), four start frames $0.12, two new effects $0.005. Logos and photos cost nothing.

Lula / Brazil after the re-election (2:30.5, six acts, three AI shots, four Commons photos with no cut-outs), all-in: **$4.46**: three AI clips $3.63 (calibrated rate), music bed (172 s) $0.57, narration $0.17 (six acts, recorded once; two tails re-set with `--reuse` at no cost), three start frames $0.09, one new effect $0.003. Real photos cost nothing.

Chips / buyers' financing (2:12.7, six acts, two AI shots), all-in: **$3.11**: two AI clips $2.42 (calibrated rate), music bed (136 s) $0.45, narration $0.17 (six acts, recorded once), two start frames $0.06, four new effects $0.01.

Brent / Ormuz (2:59.5, six acts, two AI shots), all-in: **$3.34**: two AI clips $2.42 (calibrated rate), music bed (182 s) $0.60, narration $0.24 (six acts, recorded once), two start frames $0.06, five new effects $0.02 (the rest reused).

Presenter trial (2026-10-27, job `presenter`): eight candidate portraits $0.56 and one 10.55 s line through seven models $6.75 (list), **$7.31**; then one 6 s HeyGen segment through `make` to test the production path, $0.60, and face e's two HeyGen takes, $2.11: **$10.02** in all. A reel with the presenter (PRE-1: 20–40 s of him) adds about **$2–4** at HeyGen's list price; the key is local and free.

Anthropic before its IPO (2:59.8, six acts, five AI shots, one Commons photo and six logos, the presenter's first video), all-in: **$10.35**: five AI clips $6.20 (calibrated rate; the fifth added after the whole-cut critic), four presenter segments $3.08 (HeyGen list price, 30.8 s), music bed (185 s) and two effects $0.61, narration $0.46 (six acts recorded twice: the full script to measure the overrun, then the trimmed one).

fed28 / 28 de octubre (2:58.9, six acts, five AI shots, three Commons photos and the Fed seal, no presenter), all-in: **$7.22**: five AI clips $6.20 (calibrated rate), music bed (183 s) and four new effects $0.61, narration $0.39 (six acts, then acts 3–5 after the length trims and acts 1 and 3 for "es en pi"), one Bria cut-out $0.02.

Oracle (2:05.4, five acts, four AI shots, one Commons logo, no presenter, made unattended), all-in: **$5.63**: four AI clips $4.96 (calibrated rate, all first takes), music bed (150 s) and one new effect $0.50, narration $0.18 (five acts plus act 1's re-take with a second seed). The cheapest full reel so far: shorter script (259 words), no length trims, no photo cut-outs.

gigantes / Solo sangran los gigantes (2:58.4, six acts, six AI shots, 14 Commons logos and seals, no presenter, made unattended on the day): **$8.71**: six AI clips $7.26 and their start frames $0.18, music bed (195 s) and three new effects $0.65, narration $0.63 (16 takes: the first recording, four acts after the trims, three acts after the close and one re-take with a second seed; FC-11 costs about $0.25 of re-records).

midterms / Elecciones de medio término (2:45.1, six acts, four AI shots, six Commons photos and two logos, no presenter, made unattended): **$5.21**: four AI clips $4.84 (calibrated rate, all first takes) and their start frames $0.12, narration $0.20 (six takes, no re-records), three cut-outs $0.05, music $0 (gigantes' bed reused, L-179).

fondos / Los fondos vendieron la IA (2:27 at ×1.15, seven acts, five AI shots, one Commons photo and eight logos, no presenter, made unattended): **$6.49**: five AI clips $6.05 (calibrated rate, all first takes) and their start frames $0.15, narration $0.29 (seven takes, two act-1 re-takes, one tag A/B), one effect $0.001, music $0 (gigantes' bed reused again).
nasdaq / El Nasdaq 100 en corrección (2:21, five acts, three new AI shots of which one unused, one Commons photo, six logos, no presenter, made unattended): **$4.94**: three AI clips $3.63 (calibrated rate), three start frames $0.09, two music beds $0.99 (the used `music_v2_5` and a `music_v1` A/B take, both estimated at 900 credits a minute: the music endpoint returns no cost header), narration with two re-takes $0.23. Reused at $0: fondos' construction clip, midterms' polling place, the house effects.
patron / El patrón del 21 de 21 (2:22,8 at ×1.15, six acts, one new AI shot and four reused, six Commons photos, three flags, a seal and a wordmark, no presenter, made unattended): **$1.94**, the cheapest full reel so far: one AI clip $1.21 and its start frame $0.03, a `music_v2_5` bed (150 s, estimated) and three new effects $0.50, narration $0.20 (six takes plus act 5's second seed; four tails re-set with `--reuse` at no cost). Reused at $0: Brent's tanker and gas pump, gigantes' data hall, midterms' December street, the house effects.

Projection for a 3-minute reel with the b-roll share of CD-23 (3–5 AI shots of ~8 s, one take each at 1080p, $1.24 each with the start frame; real logos and photos free from Commons, press kits and Simple Icons; cut-outs $0.018 each): about **$5–8**, nearly all of it AI video. Model comparisons per shot (testing only, AI-5) take it to $15–20.
