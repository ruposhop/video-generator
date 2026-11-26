# Reel studio: start here

This folder is a complete, local reel studio driven by Claude Code. You give it a finished script; it produces a polished vertical video for Instagram Reels (1080×1920, up to 3 minutes): a narrator voice, burned-in subtitles, real logos and photos of the companies and people you mention (with their licences), AI-generated b-roll for metaphors, motion graphics and charts drawn in code, a music bed and sound effects, mastered loudness, and a review page. It stops at a few checkpoints for your approval, and it learns from your feedback after every video.

It came out of a studio that has made more than fifteen finished reels with it. Its rulebook (`playbook/`) carries everything that studio learned. Script research and script writing are not included: you bring the script.

## What you need

| | |
|---|---|
| **Computer** | Windows 10/11 or a Mac (macOS 13+). 16 GB RAM recommended. At least 15 GB of free disk. |
| **Claude** | The Claude Desktop app with a paid plan. **Max is recommended**: a full reel runs several AI agents at once. Pro works for short videos but will hit its limits. |
| **ElevenLabs** (elevenlabs.io) | Paid plan (Creator, $22/month, is what the original studio uses). Narrator voice, music and sound effects. |
| **fal.ai** | Prepaid credits; $20 is plenty to start. AI images and AI video clips. |
| **Meta** (optional) | Only if you later want Claude to post reels for you through the API. |

**Cost per finished 2–3 minute reel: about $2–8**, almost all of it AI video clips. Rendering happens on your computer and is free. Every paid call is logged, and Claude reports the real cost when a video is done.

Remotion (the video engine) is free for individuals and companies with up to 3 employees; larger companies need a licence from remotion.pro.

## Install

1. **Unzip** this folder somewhere simple that is **not** synced by OneDrive, Dropbox, iCloud or Google Drive, ideally a path without spaces. For example `C:\reels` on Windows or `~/reels` on a Mac.
2. **Install Claude Desktop** from claude.ai/download and sign in. Before the first session:
   - **Windows:** install Git for Windows (git-scm.com/download/win, default options). Claude Code uses it to run commands.
   - **Mac:** install Homebrew if you don't have it: open Terminal, paste the one-line command from brew.sh, type your password when asked, accept the "Command Line Tools" pop-up, and run the two lines it prints at the end. Claude installs everything else through it.
3. Open the **Code** tab and start a new session in this folder (choose the folder as the session's working folder, on your local machine).
4. **Paste this prompt** and send it:

   > Set up this folder as my reel studio: read SETUP.md and follow it phase by phase. Check which tools I'm missing and install them (show me the list first), help me put my API keys in .env without ever printing them, then create my brand guideline with me before we make any video, and finish with a short test video.

5. Answer Claude's questions as it goes. It will:
   - check for Git, Python 3.12, Node.js, ffmpeg and a headless Chrome (plus a Microsoft runtime on Windows), and install what is missing once you say go (on Windows it uses `winget`, and Windows may ask you to click Yes on a permission pop-up; on a Mac, Homebrew). If a freshly installed tool isn't found, quit and reopen Claude Desktop and say "continue the setup";
   - set up the Python and Node environments and download the speech-recognition model it uses to check the narration (about 1.5 GB);
   - ask you to create the ElevenLabs and fal.ai keys and paste them into the `.env` file it opens for you. **Never paste keys into the chat;**
   - **create your brand guideline first**: your logo, colours, fonts, subtitle style, end card and narrator voice, so every video comes out with the same look and feel. You approve it before any video is made;
   - ask a few house questions (your language, whether scripts need fact-checking, how long your reels run);
   - make a short test video end to end (about $1–2) and send it to you.

Setup takes about an hour, most of it downloads and the brand session.

## Making a video afterwards

Open a new Code session in this folder and paste your script:

> Make a reel from this script: …

Claude runs the whole process and stops at its checkpoints: the look and the plan for every scene (with the real photos and logos it found), the pacing for long videos, and the final cut. Judge every cut on your phone, the way viewers will see it: follow the session from the Claude app on your phone and the video Claude sends shows up there, or copy the file from `renders/` to your phone. Give feedback in the same session; after each round it writes the lessons into the playbook, so the next video gets them too. To change the brand later, say "update the brand guideline".

## Where things are

- `SETUP.md`: the setup instructions Claude follows (you don't need to read it)
- `CLAUDE.md`: the studio's standing rules, read by Claude every session
- `playbook/`: the full rulebook, workflow and lessons log
- `brand/`: your brand tokens, logo and brand guide page (after setup)
- `renders/`: finished videos and subtitle files
- `costs/ledger.jsonl`: every paid API call
