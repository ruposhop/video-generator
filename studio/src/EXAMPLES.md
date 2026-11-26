# Videos in `src/`

This kit came from the reel studio of Wall Street Easy (a Spanish-language finance channel). **Its finished example videos are not included.** The playbook still cites them by name (Black Saturday / bsat, HSBC, Brent, Chips, Lula, fed28, gigantes, semana2, fondos, nasdaq, patron, …) as the origin of its rules; the patterns are described in the playbook itself (`playbook/07-engineering.md`, `playbook/00-workflow.md` "Build protocol").

What ships here:

- `brand/`, `lib/`, `components/`, `compositions/`: the shared kit every video uses (`components/Ending.tsx` is the end card, driven by `brand.json`, CD-19).
- `brands/<slug>/`: each project's fonts, logo paths and style frames (`brands/_template/` is the starting point; `pipeline.brand new <slug>` copies it).
- `act1/` (with `work/act1/` and `data/act1.timeline.*.json`): a neutral demo act, the template whose shape a new act copies. It ships synthetic word timings and no audio, so it renders as is.

**A new video** lives in `src/<slug>-<video>/` (its acts, `timeline.ts`, and, for several acts, its own `kit.tsx` and `objects.tsx`), imports only `brand/`, `components/` and `lib/`, and registers its compositions in `Root.tsx`. Any frame size works: 1080×1920 (9:16) is the default, and a composition can pass 1920×1080, 1080×1350, 1080×1080 or any other width and height. Promote a piece into `components/` once a second video needs it.
