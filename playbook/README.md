# Wall Street Easy reel playbook

> **Inherited playbook.** Written by Wall Street Easy's reel studio (Spanish-language finance) while it made its reels, and kept whole here because every rule came from a real correction. Read its Spanish, narrator and finance specifics as this studio's equivalents per [decisions.md](decisions.md); `optimize-script` and the presenter are not active in this kit.
>
> **Case tags.** Tags such as Black Saturday (bsat), CoreWeave, HSBC, Brent, Chips, Lula, Anthropic, fed28, Oracle, gigantes, semana2, fondos, nasdaq, midterms and patron in rule origins and the lessons log refer to the original studio's videos, which are **not included** in this kit (only CoreWeave Act I ships, as the template act in `studio/src/act1/` and `work/act1/`). Later lessons describe videos made for other brands by neutral descriptions. The tags record where a rule came from; the rule text carries the pattern.

How we make narrated, subtitled Instagram reels (9:16 by default; any frame size works): what to do, in what order, and why. Every rule here came from a real decision or a real correction while making a video. The playbook grows with each video through the retro in [11-retro.md](11-retro.md).

Machine-readable brand values (colors, sizes, easing, safe zones) live in [`brand/brand.json`](../brand/brand.json). This playbook explains them and everything the JSON can't hold.

## Starting a new video

Read in this order:

1. [decisions.md](decisions.md): standing decisions the user has made. They override everything else here.
2. [10-lessons-log.md](10-lessons-log.md): the latest entries first. These are the mistakes not to repeat.
3. [00-workflow.md](00-workflow.md): phases, gates and commands.
4. [prompt-library/brief-template.md](prompt-library/brief-template.md): the brief format and its quality bar (the original studio's first approved act, CoreWeave Act I, whose spec files are in `work/act1/`).
5. The chapters for the phase you are in, plus [prompt-library/](prompt-library/README.md) for creative options.

## Chapters

| File | Covers |
|---|---|
| [00-workflow.md](00-workflow.md) | Phases, human gates, commands, what runs in parallel |
| [01-creative-direction.md](01-creative-direction.md) | Story, structure, transitions, honesty in visuals |
| [02-brand-and-legibility.md](02-brand-and-legibility.md) | Brand use, minimum sizes, safe zones, Spanish number formatting |
| [03-script-and-narration.md](03-script-and-narration.md) | Script markup, length budget, voice, listen-back check |
| [04-fact-check.md](04-fact-check.md) | Verifying every figure before it is recorded |
| [05-ai-shots.md](05-ai-shots.md) | When to use AI footage, start frames, models, prompts, alignment |
| [05b-sourced-media.md](05b-sourced-media.md) | Real logos, photos and stock: when, licences, honesty, credits, treatments, `pipeline.media` |
| [05c-presenter.md](05c-presenter.md) | The presenter: one designed character, part-time, lip-synced to our narration, keyed; models, layouts, honesty, `pipeline.avatar` |
| [06-audio.md](06-audio.md) | Music bed, sound effects, levels, mastering |
| [07-engineering.md](07-engineering.md) | Remotion structure, word-anchored timing, known pitfalls |
| [08-qa-checklist.md](08-qa-checklist.md) | The two review passes every render goes through |
| [09-costs.md](09-costs.md) | Cost ledger, real prices, projections |
| [10-lessons-log.md](10-lessons-log.md) | Every correction, with cause and the rule it produced |
| [11-retro.md](11-retro.md) | How the playbook updates itself after each video |
| [decisions.md](decisions.md) | Standing user decisions |
| [prompt-library/](prompt-library/README.md) | Brief template, agent briefs, art-direction menu, prompting guides |

## How rules are written

Each rule has an ID, a status and its origin:

> **LEG-1** `core` Labels 40 px, data labels 40 px, card fields 44 px, nothing meant to be read below 36 px. *Origin: user reviews on a phone, 2026-10-17 and 2026-10-18 (L-010, L-013, L-040).*

- `core`: confirmed by the user, held across two or more videos, or a verified technical fact or bug fix (a measurement, a reproduced failure).
- `trial`: adopted from one video; confirm or drop at the next retro.
- `retired`: kept in the lessons log for history, removed from the chapter.

Precedence: the user's instruction for the current video, then [decisions.md](decisions.md), then `core` rules, then `trial` rules, then the agent's own taste. If the user overrides the same rule twice, the retro reopens it. When two rules, decisions or instructions conflict, **the one that landed later wins**, whatever its status; mark the older one superseded or retired (decisions.md, 2026-10-23).
