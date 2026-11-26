# Reel studio setup (instructions for Claude Code)

You are setting up a local reel studio in this folder for the person you are working with. The folder holds a working copy of a production pipeline that turns a finished narration script into a polished, narrated, subtitled 9:16 Instagram reel (1080×1920, up to 3:00):

narration with word timings (ElevenLabs) → real logos and photos with their licences (Wikimedia Commons) and AI metaphor shots (fal.ai) → motion graphics written in code (Remotion, React) → music bed and sound effects (ElevenLabs) → mastering (ffmpeg, −14 LUFS) → automated QA → a review page.

Script research and script optimization are **not** part of this kit: the person brings finished scripts. A fact check of the script is optional (the person decides in phase 6).

Work through the phases in order. Keep a task list with one item per phase. Where a phase says **STOP**, wait for the person. Rules that hold the whole time:

- **Never print, echo or log an API key.** Never ask the person to paste a key into the chat: they paste keys into `.env` themselves. If they paste one into the chat anyway, write it to `.env` without repeating it, and suggest they rotate it later, since it is now in the transcript.
- Before you install anything on the system, show the person the list of what is missing and the exact commands, then install once they say go.
- Run long commands (installs, renders, model downloads) in the background and tell the person what is running.
- Python tools always run from the project root as `.venv/Scripts/python -m pipeline.<tool>` (phase 2 makes that path work on macOS and Linux too).

---

## Phase 0: orient

1. Read `CLAUDE.md`, then this file to the end, then `playbook/README.md`.
2. Find the operating system, CPU, RAM and free disk space. Needed: Windows 10/11, macOS 13+ or a recent Linux; 16 GB RAM recommended (8 GB works, renders are slower); **at least 15 GB free** (Node packages ~1 GB, the Whisper model ~1.5 GB, renders and AI clips grow with every video).
3. Check where this folder lives. If it is inside OneDrive, Dropbox, iCloud Drive or Google Drive, **STOP** and ask the person to move it (for example to `C:\reels` or `~/reels`): `node_modules` and render caches would sync nonstop. Prefer a path without spaces or accents.
4. Tell the person in a few lines what you are about to do (tools, keys, brand guideline, a first test video) and roughly how long it takes (about 30–60 minutes of setup, most of it downloads, plus the brand session).

## Phase 1: tools (check, then install what is missing)

Check every row; collect what is missing or too old; show the list with the install commands; install on the person's go.

**The package manager comes first.**
- **Windows:** `winget` (built into Windows 10/11; `winget --version`). Always pass `-e --source winget --accept-source-agreements --accept-package-agreements`: without them winget's first run asks to accept its source terms and fails in this non-interactive shell. Machine-wide installers raise a Windows permission (UAC) dialog: tell the person to watch for it and click Yes.
- **macOS:** Homebrew (`brew --version`). If it is missing, Claude can't install it: its installer needs the person's password in a real Terminal. Ask them to open Terminal, paste the one-line install command from brew.sh, enter their password, accept the Command Line Tools dialog if it appears, and run the two `eval "$(/opt/homebrew/bin/brew shellenv)"` lines the installer prints at the end. Then restart Claude Desktop and continue.
- **Linux:** the distribution's package manager (`apt`, `dnf`); `sudo` needs the person's password, so give them the command to run if this shell can't.

| Tool | Needed for | Check | Install (Windows / macOS / Linux) |
|---|---|---|---|
| **Git** 2.40+ | Versioning: the studio commits after every review round. On Windows, Claude Code itself uses Git Bash | `git --version` | `winget install --id Git.Git` (+ the flags above) / `brew install git` / `sudo apt install git` |
| **Python 3.12** (exactly 3.12; tested 3.12.10) | Every `pipeline` tool. The pinned `faster-whisper`, `ctranslate2` and `av` wheels are tested on 3.12; 3.13 may have no wheels | Windows: `py -3.12 --version`; others: `python3.12 --version` | `winget install --id Python.Python.3.12` / `brew install python@3.12` / `sudo apt install python3.12 python3.12-venv` (or the deadsnakes PPA) |
| **Visual C++ 2015–2022 runtime** (Windows only) | `ctranslate2`, the engine under faster-whisper, loads it; without it phase 2 step 3 fails with a DLL error | `Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64' -ErrorAction SilentlyContinue` shows `Installed : 1` | `winget install --id Microsoft.VCRedist.2015+.x64` |
| **Node.js 22 LTS**, with npm (the original studio ran 20.10; Node 20 is past end of life) | Remotion (the studio), the text census and caption tools | `node --version` (v22.x; v20 works), `npm --version` | `winget search OpenJS.NodeJS` and install the 22 package, or the v22 LTS installer from nodejs.org / `brew install node@22`, then `brew link --force --overwrite node@22` (the formula is keg-only: without the link `node` stays "not found") / NodeSource or `nvm install 22` |
| **ffmpeg + ffprobe**, a full build | Mastering (`loudnorm`), audio checks (`volumedetect`), contact sheets and grids (`drawtext`), clip probing, the presenter's alpha video (`libvpx-vp9`), MP4 (`libx264`), MP3 (`libmp3lame`) | `ffmpeg -version`, `ffprobe -version`, then confirm the pieces: `ffmpeg -hide_banner -encoders` lists `libx264`, `libvpx-vp9`, `libmp3lame`; `ffmpeg -hide_banner -filters` lists `drawtext`, `loudnorm`, `volumedetect` | `winget install --id Gyan.FFmpeg` (the full build) / `brew install ffmpeg`; if its filter list lacks `drawtext`, `brew install ffmpeg-full` and put its `bin` first on PATH (keg-only, like node@22) / `sudo apt install ffmpeg` |
| **Chrome Headless Shell** | Remotion renders frames in it | installed in phase 2 | `npx remotion browser ensure` (inside `studio/`) |

Notes:

- **PATH after an install.** A tool installed with winget, Homebrew or an installer is often not visible to this session until the app restarts. If `ffmpeg`, `node` or `py` is still "not found" right after installing, check the install location (winget's ffmpeg lands under `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\…\bin`; Homebrew's under `/opt/homebrew/bin` or, for keg-only formulas, `/opt/homebrew/opt/<name>/bin`), and ask the person to quit and reopen Claude Desktop, then resume from this phase.
- On Windows, if `py` is missing but `python --version` says 3.12, use that.
- No GPU is needed. Transcription runs on the CPU.
- Optional: Microsoft Edge (Windows) or Chrome for quick headless screenshots of HTML pages (playbook/07-engineering.md, ENG-8).

## Phase 2: the project environment

From the project root:

1. **Git.** If there is no `.git`, run `git init` (the first commit comes at the end of setup). Set `user.name` / `user.email` for this repo if git has none.
2. **Python environment.**
   - Windows: `py -3.12 -m venv .venv`
   - macOS / Linux: `python3.12 -m venv .venv`, then `ln -s bin .venv/Scripts` so every `.venv/Scripts/python …` command in the playbook and skills works unchanged.
   - Then: `.venv/Scripts/python -m pip install --upgrade pip` and `.venv/Scripts/python -m pip install -r requirements.txt`.
3. **The Whisper model** for the listen-back check (local, no API): download it once now (~1.5 GB, a few minutes):
   `.venv/Scripts/python -c "from faster_whisper import WhisperModel; WhisperModel('medium', device='cpu', compute_type='int8')"`
4. **The studio.** In `studio/`: `npm ci` (exact versions from `package-lock.json`; never `npm install` with new versions, ENG-5b), then `npx remotion browser ensure`.
5. **Remotion licence.** Tell the person: Remotion is free for individuals, non-profits and companies with up to 3 employees; a larger company needs a company licence (remotion.pro). Record their answer in phase 6.

## Phase 3: API accounts and keys

Explain each service in a few lines (what it does in the pipeline, what it costs), then have the person create the accounts. Copy `.env.example` to `.env`, open `.env` for the person (the app's file pane or their editor), and let them paste the keys.

### Required

**1. ElevenLabs** → `ELEVEN_LABS` (elevenlabs.io → Developers → API keys)
- **Narration:** text-to-speech with the `eleven_v4` model, returned with character timestamps. `pipeline.narrate` turns those into word timings, and every visual beat in a video is anchored to a spoken word.
- **Voice auditions and Voice Library voices** (`pipeline.audition`; adds a library voice to "My Voices").
- **Music beds** (Music API, `music_v1` / `music_v2` / `music_v2_5`) and **sound effects** (`pipeline.audio_assets`).
- Plan: a paid plan (commercial use, Voice Library and music through the API; the original studio uses Creator). If the person creates a restricted key, it needs Text to Speech, Sound Effects, Music, Voices (read and write) and Models (read).
- The ledger turns ElevenLabs credits into dollars at the Creator price (`PLAN_USD_PER_CREDIT = 22 / 100_000` in `pipeline/eleven.py`). Ask which plan the person bought and set it to that plan's price per credit (monthly price ÷ monthly credits).
- Typical cost per 3-minute reel: narration $0.20–0.60, a music bed ~$0.50–0.65, effects ~$0.01.

**2. fal.ai** → `FAL_AI` (fal.ai → Dashboard → Keys)
- **Start frames and style stills:** GPT Image 2.5 (`openai/gpt-image-2.5/sunburst/text-to-image`), ~$0.03 an image.
- **AI b-roll video:** image-to-video with the top model of the scorecard in `playbook/05-ai-shots.md` (Gemini Omni Flash 1.1, `google/gemini-omni-flash/v1.1/image-to-video`, 1080p, 8 s), ~$1.21 a clip. This is most of a reel's cost.
- **Photo cut-outs:** Bria background removal (`pipeline.media cutout`), ~$0.02 a photo.
- **Presenter lip-sync** (HeyGen Avatar IV through fal): only if the person later casts a presenter; off in this kit.
- Prepaid credits: $20 covers setup and the first two or three reels.
- Optional `FAL_ADMIN`: an ADMIN-scope key lets `pipeline.fal reconcile <job>` replace cost estimates with billed amounts.

### Free, no key

- **Wikimedia Commons API**: search and fetch real logos and photos with their licence and author on record (`pipeline.media search` / `fetch`). Commons asks every client for a User-Agent that names it and its owner; `pipeline/media.py` builds it from `brand/brand.json` `name` and `url`, set in phase 5. Files from press kits or Simple Icons go in by hand with `pipeline.media add`.
- **Google Fonts**, through `@remotion/google-fonts`: the brand fonts load at render time, so renders need internet.
- **Hugging Face**: the one-time Whisper model download in phase 2.
- **Remotion**: renders locally; no key (licence note in phase 2).

### Optional

- **Meta Graph API** → `META_PAGE_TOKEN` (or `META_ACCESS_TOKEN`), and optionally `META_PAGE_ID` and `META_IG_USER_ID` to pick the Page and Instagram account when the token reaches several: only for `pipeline.publish`, which posts a finished reel to an Instagram professional account and a Facebook Page. Scopes: `instagram_basic`, `instagram_content_publish`, `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`. Limits: the API refused Instagram Reels longer than ~40 s when tested (Nov 2026), so longer reels may need posting by hand from Meta Business Suite. Skip this unless the person wants API posting.

### Claude

The studio runs in Claude Desktop's Code tab on the person's Claude plan; no Anthropic API key. A full reel runs several agents at once (act builders and fresh-eyes critics), so a Max plan is recommended; Pro works for short reels but will hit usage limits.

### Check the keys without spending

Write a small script in a scratch folder that imports `pipeline.env` from the project root and makes free calls, printing only the HTTP status and a count, never the key or a header:
- ElevenLabs: `GET https://api.elevenlabs.io/v1/models` and `GET https://api.elevenlabs.io/v1/voices` with header `xi-api-key`.
- fal: `GET https://api.fal.ai/v1/models/pricing?endpoint_id=openai/gpt-image-2.5/sunburst/text-to-image` with header `Authorization: Key <FAL_AI>`.

A 401 or 403 means a wrong key or a missing permission: tell the person which service, never the key.

Typical cost of a finished 2–3 minute reel: **$2–8**, nearly all of it AI video (see `playbook/09-costs.md`). Rendering is local and free. Every paid call is logged in `costs/ledger.jsonl` by the clients themselves.

## Phase 4: adapt to this machine and smoke-test

1. **The project path.** Search the project for `<PROJECT_ROOT>` (Grep, excluding `.venv` and `node_modules`): the builder brief in `playbook/prompt-library/agent-briefs.md` and ENG-8 in `playbook/07-engineering.md` use it as a placeholder for this folder's absolute path. Replace it with this folder's path, in the form this machine's shell uses.
2. **Platform specifics.** This kit was last run on macOS (Apple Silicon); the original studio ran on Windows. Adapt what doesn't match this machine:
   - `pipeline/sheet.py` and `pipeline/clip_probe.py` (`FONT`) and `pipeline/avatar.py` (`GRID_FONT`) give ffmpeg's `drawtext` the macOS font `/System/Library/Fonts/Supplemental/Arial.ttf`. On Windows point them at `C\:/Windows/Fonts/arial.ttf`, on Linux at `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`, and confirm `drawtext` can read it (after `mkdir -p renders/setup`): `ffmpeg -v error -f lavfi -i color=c=black:s=320x120 -frames:v 1 -vf "drawtext=fontfile='<font path>':text=ok:fontcolor=white:fontsize=48" -y renders/setup/drawtext.png`.
   - `pipeline/__init__.py` puts Homebrew's keg-only `ffmpeg-full` first on PATH when it exists (macOS only; harmless elsewhere).
   - `playbook/07-engineering.md` ENG-8 and the builder brief in `playbook/prompt-library/agent-briefs.md` are written for macOS (`pkill -f remotion`, `bash -c 'cd <PROJECT_ROOT>/studio && …'`, the mac-arm64 headless Chrome path). On Windows rewrite those lines for Git Bash (`taskkill /T /F` on the render's process tree, `bash -c 'cd /c/…/studio && …'`, Edge or Chrome headless for HTML screenshots).
   - `pipeline/clean_temp.py` (step 4) lists running renders through PowerShell; elsewhere it falls back to keeping anything changed in the last 30 minutes, which is fine.
3. **Smoke tests**, all free. Fix anything that fails before moving on:
   - `.venv/Scripts/python -m pipeline.lint_text` (finds no problems)
   - in `studio/`: `npx tsc --noEmit` (no errors)
   - in `studio/`: `npx remotion still src/index.ts Frame06-EndCard ../renders/setup/endcard.png --frame=59` and `npx remotion still src/index.ts Ending ../renders/setup/ending.png --frame=150`, then look at both PNGs: the placeholder "YOUR BRAND" end cards on the default navy. This proves Chrome, fonts, the logo code and the brand tokens work.
   - `.venv/Scripts/python -m pipeline.shot work/act1/shots.json --dry-run` and `.venv/Scripts/python -m pipeline.audio_assets work/act1/audio.json --dry-run` (print estimates; they prove the spec tools run, not the keys: their prices are calibrated offline)
   - `.venv/Scripts/python -m pipeline.audition act1 faraon --dry-run` (prints the credits a take would cost and asks ElevenLabs whether the voice is in "My Voices": proves the ElevenLabs key)
4. **Temp-folder cleanup.** Every Remotion render or still bundles a full copy of `studio/public` into the system Temp folder, and on Windows Remotion often fails to delete it: the original studio found ~230 GB there after nine days. `.claude/settings.json` runs `pipeline.clean_temp --hook` after every shell call that renders (it deletes only Remotion's own bundle folders that no running render can be using). Tell the person it is there, and that `.venv/Scripts/python -m pipeline.clean_temp --dry-run` shows what it would delete. Confirm the hook ran after the stills above: `renders/clean_temp.log` has a line.
5. Tell the person the studio works, in two or three lines.

## Phase 5: the brand guideline (the first real step)

**Every video inherits one brand guideline, so it comes first and nothing is produced before it is approved.** It fixes the look and feel (logo, colour roles, fonts, type scale, captions, end card, motion) and the sound (narrator voice, music mood), so every reel comes out looking and sounding like the same channel.

The studio is multi-brand (CLAUDE.md "Projects"): each project the person runs gets its own brand, and a fresh copy holds only `brands/_template`. Run the `brand-setup` skill (`.claude/skills/brand-setup/SKILL.md`) with the person for their first project. It creates the project (`pipeline.brand new <slug>`), interviews them, turns their logo, colours and fonts into `brand/brand.json` and the studio's brand files, auditions narrator voices, renders the style frames and the logo sting, and builds the brand guide page. **STOP** until the person approves the brand; `brand-setup` records their words in `brands/<slug>/decisions.md` and adds the project's row to CLAUDE.md. More projects later go through `brand-setup` the same way.

## Phase 6: language and house decisions

1. **Language port (only if the reels are not in Spanish).** The pipeline and playbook were tuned on Spanish narration. `brand-setup` already set `brand.json` `locale`, which the listen-back transcription (`pipeline/qa_audio.py`) reads. Change the rest, then re-run the checks of phase 4:
   - `pipeline/qa_audio.py`: `_norm` keeps Latin letters only; for a non-Latin script (Greek, Cyrillic, Hebrew, Arabic, CJK) widen its character class, or every transcript match reads as a failure.
   - `studio/src/components/Caption.tsx` and `pipeline/srt.py`: the subtitle chunker's word lists (`FUNCTION_WORDS`, `NAMES`, `UNITS`, `NAME_RUNS`, the month and day rules) keep short function words with their next word and names together. Rewrite every list for the language, keep the two files in step, then run `.venv/Scripts/python -m pipeline.caption_parity` (CAP-1).
   - `pipeline/pron.py`: its heuristics flag words that look foreign to Spanish. Re-tune them to flag what this narrator may say wrong in this language (acronyms, foreign brand names). `brand/pronunciation.json`: keep entries that still apply, drop the rest.
   - `studio/src/brand/tokens.ts` (`esNumber`, `latNumber`, `pct`) and `brand/brand.json` `numberFormat`: the on-screen number style of this locale.
   - `pipeline/media.py`: the credit lines it burns into the video and the post-caption credit block are Spanish ("Foto:", "dominio público", "autor desconocido"): translate them.
   - `pipeline/lint_text.py` and `pipeline/lint_brief.py`: the NUM-2 check for "millones" written in full, and `lint_brief`'s check of the word "hoy"; adapt them to the language or drop them.
   - `pipeline/text_load.py`: check its unit and period word lists.
   - `playbook/02-brand-and-legibility.md` (number formatting) and `playbook/03-script-and-narration.md` (markup examples, the words-per-minute budget NAR-4: until the new voice is measured on a first video, plan ~140 script words a minute for a 3:00 ceiling of ~380 words).
   - Add a row to `brands/<slug>/decisions.md`: the language, and that Spanish-specific rules read as their equivalent in it.
2. **House decisions.** Ask the person, and add each answer as a row with today's date and their words: to `brands/<slug>/decisions.md` when it holds for this project only (language, fact check, length, never-show list), to "Your decisions" in `playbook/decisions.md` when it holds for every project (unattended runs, posting, the Remotion licence):
   - **Fact check:** do their scripts state figures or claims that must be verified before they are narrated? On: `make-reel` runs the fact-check agent and Gate 1. Off: a script is taken as approved; figures that appear only on screen are still sourced and shown at Gate 2.
   - **Unattended runs:** may Claude take the gates itself when they say so (00-workflow "Unattended runs")?
   - **Length:** the longest reel they want (≤ 3:00).
   - **Posting:** by hand (default) or through `pipeline.publish`.
   - **Remotion licence** answer from phase 2.
   - Anything else they never want shown or said.
3. Check the project's row in CLAUDE.md's "Projects" table (slug, name, language, default voice, status).

## Phase 7: a first test video

Prove the whole chain on something short before a full reel (the original studio's own first step, decisions.md 2026-10-16: "Show one portion before building a full video"). Ask the person for a script of 30–45 seconds (about 70–100 words), or offer to write a neutral one about their channel for the test only. Run the `make-reel` skill on it as a one-act video. It stops at its gates. Expected cost: about $1–2.

At the end the person has a mastered MP4 with burned-in subtitles and an `.srt`, plus a review page. The studio judges every cut on a phone: `SendUserFile` puts the phone copy in the conversation, and the person sees it on their phone when they follow this session from the Claude mobile app. Without that tool, open the file for them and tell them its path, so they can send it to their phone themselves. Then run `reel-retro` for the first round.

## Phase 8: hand over

1. Add a row to `playbook/decisions.md`: "Setup complete" with the date.
2. Commit everything (`git add -A`, then a commit "Studio setup: tools, brand, first test video"). `.gitignore` keeps media, renders, `.env`, `.venv` and `node_modules` out of git. Never push unless the person asks.
3. Tell the person how to work from now on, in a few lines:
   - Start a new Code session in this folder for each video and paste the script: "Make a reel from this script: …". `make-reel` runs it with gates where they approve (the facts if on, the concept sheet and look, the pacing for long reels, the final cut on their phone).
   - Feedback on a cut goes into the same session; `reel-retro` writes the lessons into the playbook, so the next video inherits them.
   - The brand changes only through `brand-setup`.
   - Costs: `.venv/Scripts/python -m pipeline.ledger <job>`.

---

## Where things are

| Path | Holds |
|---|---|
| `CLAUDE.md` | The studio's standing instructions (read every session) |
| `playbook/` | The rules, workflow, gates, QA checklist, costs, lessons log and prompt library. `README.md` is the entry point |
| `.claude/skills/` | `brand-setup` (the brand guideline), `make-reel` (the running order of a video), `reel-retro` (lessons back into the playbook) |
| `brand/` | `brand.json` (every token the studio and pipeline read), `logo/`, `guide/` (the brand guide page), `pronunciation.json` |
| `pipeline/` | Python tools: narration, AI shots, music and effects, sourced media, mastering, subtitles, QA scans, cost ledger |
| `studio/` | The Remotion project: `src/brand`, `src/components` (including `Ending.tsx`, the end card), `src/lib/timeline.ts` (word-anchored timing), `src/compositions` (brand renders), `src/act1` (the template act's shape), `src/brands/<slug>/` (each brand's fonts, logo paths and style frames). Each new video gets its own `src/<slug>-<video>/` (`src/EXAMPLES.md`) |
| `.claude/settings.json` | The hook that cleans Remotion's leftovers out of the Temp folder after renders |
| `work/<act>/` | Per video and act: script, pauses, shot and audio specs, brief, review page. `work/act1/` holds the spec examples and the review-page template |
| `renders/` | Rendered and mastered videos and `.srt` files (not in git) |
| `costs/ledger.jsonl` | Every paid API call |
