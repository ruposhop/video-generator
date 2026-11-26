---
name: reel-retro
description: Update the reel playbook from what just happened — the user's feedback, fixes, QA findings, costs, model and voice results — so future videos inherit the lessons. Use after any review round on a reel, when the user gives feedback on a video, or when a video is finished.
---

# Reel retro

Follow `playbook/11-retro.md`. In short:

1. **Collect** the person's feedback for this round (verbatim), every code/brand change since the last retro (`git log` / `git diff` since the last retro commit), QA findings that needed a fix, the cost ledger against provider bills, and any new model/voice/prompt results.
2. **Classify** each item: rule gap, rule miss, taste (→ `playbook/decisions.md`, "Your decisions"), bug, tooling, calibration.
3. **Write it down:**
   - a row in `playbook/10-lessons-log.md` (newest first) with ID, date, video, source, what happened, cause, fix, rule;
   - new or edited rules in the right chapter (`trial` for new ones, citing the lesson);
   - promote `trial` → `core` when confirmed by a second video or stated by the person; retire rules that misled. An inherited rule the person overrides is marked superseded, not deleted;
   - automate checks where possible (extend `pipeline/lint_text.py`, add scripts) and point `playbook/08-qa-checklist.md` at them;
   - update the AI scorecard (`05-ai-shots.md`), the sources that worked for real logos and photos (`05b-sourced-media.md`), voices and the measured words per minute (`03`), measured prices (`09-costs.md`); while CD-23 is a trial, record the video's b-roll share and how the post performed;
   - a brand change goes through the `brand-setup` skill (brand.json, the guide page, a decisions row);
   - update `work/<video>/case-study.md`.
4. **Sweep for the same mistake elsewhere.** When the person points at one instance (a small label, a clipped number), search the whole codebase for other instances and fix them too.
5. **Keep it lean:** one rule in one place; consolidate long chapters; add a line to the changelog in `11-retro.md`.
6. **Commit** the round (code, specs, playbook) with a message naming the video, the round and the main changes. Pre-authorized (decisions.md 2026-10-17); never push without asking.
7. Tell the person in a few lines what changed in the playbook.

**Multi-brand:** a lesson about craft, process or legibility goes to the shared playbook (every project inherits it). A lesson about one project's taste (its colours, tone, voice, words to avoid) goes to that project's `brands/<slug>/decisions.md` instead, so it never leaks into another brand.
