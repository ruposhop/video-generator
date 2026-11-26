# AI image and video prompting

How to write start-frame and image-to-video prompts for our B-roll shots, with model-by-model notes and ten ready prompt pairs for finance metaphors. Compiled 2026-10-17 by a research agent; sources at the end.

Source tags: **[O]** official vendor doc · **[H]** host/API page (fal, Runware, Picsart) · **[P]** practitioner or anecdote · **[T]** our own tests · **[House]** our reasoning.

## House notes (read first)

- **Native resolutions matter for the 1080p decision.** Gemini Omni Flash renders at 720p natively and upscales to 1080p/4K [O]. MiniMax H3's 1080P is refined from 768P [H]. Seedance 2.5 image-to-video on fal offers only 480p/720p [H]. The standing decision is still "render at 1080p" (decisions.md); this is recorded so the user can revisit it with the facts.
- **Grain in post, not in the frame.** Upscaling and temporal smoothing destroy fine noise [P]; generate clean frames and add grain and grade afterwards. Our tunnel prompt asked for grain in the frame; drop that for new shots (AI-4).
- **Start-frame resolution.** OpenAI's GPT Image 2.5 supports custom sizes up to 1440×2560 [O]; fal's endpoint returned 608×1088 for `portrait_16_9`. Trying a custom `image_size` on fal is untested.
- **Nano Banana fills empty space** reserved for type [P]; spell the empty zone out and check it.
- **Brand light color.** The research's [BRAND] block uses brand blue `#1E56E7` for the light; our tunnel used signal blue `#5B8CFF`. Either works; the code line that hands off to it should match whichever the frame uses.

## Reusable blocks

**[BRAND]**, appended to every start-frame prompt:

> Photorealistic cinematic still, vertical 9:16, cinema camera, 35mm lens unless stated. Low-key night grade: deep navy-blue shadows and midtones, near-black blacks, cool and desaturated. The only saturated colour is one cobalt royal-blue light (#1E56E7). No warm colours; no pure-white areas except tiny specular points. Real materials with wear and imperfection; clean, low-noise image; minimal background detail. No text, letters, numbers, signage, logos, watermark or people.

For Nano Banana, end with "Every surface is blank and unmarked; the scene is deserted." instead of the last sentence: Google's guide prefers describing what you want [O].

**[TAIL]**, appended to every motion prompt:

> One continuous shot, no cuts. Smooth, constant-speed camera; everything not described stays still. No people, no text, no subtitles. No music, no dialogue.

---

## 1. Start-frame prompts

```
USE: Vertical 9:16 start frame for an animated B-roll shot that sits under on-screen typography.
SHOT: Photorealistic [shot size], [camera height/angle], [lens], [perspective + vanishing point position].
SUBJECT: [one hero object in its BEFORE-event state].
SETTING: [environment, materials, little detail].
LIGHT: [single source + direction]; the only saturated colour is [brand-blue element].
COMPOSITION: Subject occupies [region]; [zone, e.g. "upper 40%"] is calm, dark, low-detail negative space for text.
[BRAND]
```

1. **Draw the "before" state.** The video model performs the event; the still shows the moment just before it [O Runway].
2. **One hero, one idea, big enough to read on a phone.** Small subjects fail even when the motion is good [P].
3. **Reserve the type zone explicitly** by position and percentage, described as empty, dark and low-detail [O OpenAI]. Test it with a 50% solid overlay [P]. Headlines belong in roughly the 15–50% height band.
4. **Fix the geometry you will draw lines against.** State "one-point perspective, vanishing point on the vertical centre line at X% height". Dolly, truck and pedestal moves keep vanishing points still; pans, tilts, orbits and shake move them [House].
5. **Leave room for the move.** A dolly-in needs real depth. Pull-backs and pans make the model invent unseen areas and warp [P].
6. **Keep detail coarse.** Foliage, crowds, window grids and fine patterns start moving on their own [P].
7. **Palette in words plus a reference image**, the hex as a hint only; no guide documents hex control. Check with a color picker. Keep white out of the image; white is for type [House].
8. **No text anywhere.** Kling preserves source-image text [O], so any garbled glyph gets animated.
9. **Grain and final grade in post** (upscale → grain → grade) [P].
10. **Edit instead of re-rolling**: one change per turn, "change only X; keep everything else the same" [O OpenAI, O Google]. The same edit makes an end frame for first/last-frame mode.

**GPT Image 2.5:** Flare for exploration, Sunburst for finals [O]. Quality `low` to `max`; use `xhigh`/`max` only to fix a specific problem [O]. Sizes are multiples of 16 up to 3,686,400 px (1440×2560 sits exactly at the limit) [O]. Labeled sections work; say "photorealistic"; lens terms are look cues, not optics [O].

**Nano Banana 2.1:** a narrative paragraph (subject + action + location + composition + style), not keywords [O]. Describe what you want ("a smooth empty navy gradient"), not what you don't [O]. `image_size` 1K/2K/4K, 9:16 supported [O]. `thinking_level` minimal/medium/high; `minimal` for literal compositions [P].

---

## 2. Image-to-video prompts

```
[CAMERA: speed + move + direction/axis]. [TIMING: "After about N seconds,"] [EVENT: start state → change → end state]. [SECONDARY: one small ambient motion, optional]. [TAIL]
```

1. **Describe motion only**; refer to "the light", "the lever" [O Runway; H fal].
2. **One camera move per clip** [P].
3. **One event per clip**, written as start state → movement → end state [P].
4. **Speed words**: slow, steady, gentle, constant speed [P].
5. **Place the event in time**: "after about two seconds", "in the final second", or timestamps (Omni accepts "after 3 seconds" or `[0-3s]` [O]; Seedance 2.5 integer seconds, 2.0 ignores timestamps [O]; Kling's examples use "at the 4th second" [O]).
6. **Always ask for a single take** [O Omni]; Kling: Multi-Shot off [O].
7. **Short negatives only** (the [TAIL]); where a `negative_prompt` field exists (Veo, Kling), list plain nouns ("text, subtitles, people, warping") [O].
8. **Control prompt rewriting**: Wan's `enable_prompt_expansion` and H3's `prompt_expansion_mode` default on [H]; turn off (or read the expanded prompt) for exact single-event shots, and A/B it.
9. **Generate short**: render 5–6 s, use 2–4; flicker grows with length [P].
10. **Draft cheap at 360p/480p** to test the prompt (Omni 360p ≈ $0.03/s) [H]; the final take is a separate render.
11. **Retakes**: re-roll a one-off artifact; if it repeats in the same place, change the image or prompt [P]. Keep seeds fixed where exposed (Veo, Wan, H3, Seedance 2.5) and change one thing at a time [H].
12. **First and last frames** when the end state matters; make the end frame by editing the start frame with identical camera and light [H]. The same image twice makes a loop [O].
13. **Audio off where possible** (Kling ~⅓ cheaper without audio; Wan `audio`, Veo `generate_audio`) [H]; Omni has no switch, so say "no dialogue, no music" and strip it.
14. **Lock 9:16**: Omni on fal defaults to 16:9 [H]; Kling and Seedance follow the input image [H/O].
15. **Finishing order**: upscale (Topaz Proteus is conservative; Starlight invents detail) → interpolate to 30 fps if needed → grain → one shared LUT [P/H].

| Write | What the model does | Reliability | Under code overlays |
|---|---|---|---|
| locked-off / static, tripod | Camera still, scene moves | High [O; P] | Best |
| slow steady dolly forward / push in | Forward travel with parallax | High if slow [T; O] | Vanishing point stays fixed |
| slow dolly back / pull back | Reveals new edges | Medium [P] | Edges may warp |
| slow zoom in | Lens zoom, no parallax | Medium; often confused with dolly [O] | Fixed only if centred |
| slow truck left/right | Sideways travel | Medium [P] | Vanishing point fixed |
| pedestal up/down | Rises or lowers, level | Medium-low [P] | Vanishing point fixed |
| slow pan / tilt | Rotates in place | Medium [P] | Vanishing point moves; needs tracking |
| crane up | Sweeping rise | Medium-low [P] | Avoid under fixed type |
| slow arc / orbit | Circular path | Low-medium, often partial [P] | Avoid |
| subtle handheld | Organic shake | Medium-high [O] | Breaks pixel-locked type |
| dolly zoom | Background stretches | Low–medium [O/P] | Test first |
| rack focus from X to Y | Focus pull | Medium; spell it out [O] | Good for revealing the type zone |
| time-lapse | Accelerated clouds, light | Medium-high [O] | Storms, skies |
| slow motion | Slowed physics | Medium-high [P] | Liquids, fire |
| whip pan / FPV | Fast blurred moves | Low [P] | Avoid |

---

## 3. Model notes

**Gemini Omni Flash 1.1** (best on our tunnel test [T])
- Builds multi-shot sequences unless told "one continuous shot" [O].
- 1080p and 4K are upscaled from native 720p [O].
- fal: 3–10 s (default 8), `end_image_url` for first/last frame, no seed, no negative prompt, set `aspect_ratio: 9:16` [H].
- Gemini API: `<FIRST_FRAME>` forces the image as the literal first frame [O].
- Edit endpoint: one-sentence change plus "keep everything else the same" removes stray artifacts without a re-roll [O/H].

**Veo 3.1:** formula cinematography + subject + action + context + style; for image-to-video keep only camera and action [O]. 4/6/8 s, 720p/1080p/4K, 9:16; `negative_prompt` and `seed` on fal, so best for controlled retakes [H]. Orbits came out partial in a third-party test [P].

**Kling 3.0:** 3–15 s, 720p/1080p, Multi-Shot off for one shot [O]; ratio follows the input [H]. `cfg_scale` default 0.5, ~0.7 more literal [H/P]. Default negative "blur, distort, and low quality"; add "text, subtitles, morphing, flicker" [H]. Preserves source text [O]. Reported to prefer static shots [P].

**Seedance 2.0 / 2.5:** rich official camera vocabulary (explain niche terms in plain words) [O]; negatives only for subtitles and audio [O]; first frame locks the ratio [O]. Don't mix 2.0 and 2.5 in one reel [O]. fal: 2.0 480p–4K, 4–15 s, no seed; 2.5 image-to-video 480p/720p, 4–30 s, seed [H].

**Wan 3.0:** motion + camera movement formula (via Segmind) [P]. fal: 480p–1080p, 2–30 s, seed, `end_image_url`, audio and prompt expansion on by default [H]. Open with "use this image as the first frame" [H]. Cuts on its own unless told; ~4 min per 5 s [P].

**MiniMax H3 (Max):** fal 480P/768P/1080P (1080P refined from 768P), 0.92–15 s, seed, `end_image_url`; `prompt_expansion_mode: disabled` keeps exact wording [H]. A camera-controls variant with keyframed paths exists (seen on Picsart; fal lists `minimax/h3-max/camera-controls`) [H]. Plain film language; bracket commands are for older Hailuo [P].

---

## 4. Prompt pairs for finance metaphors

Each = start frame (append [BRAND]) + motion (append [TAIL]).

1. **Tunnel, the light dies.** *Frame:* wide shot inside a long empty concrete service tunnel, symmetrical one-point perspective, vanishing point on the centre line at 55% height; one small cobalt-blue light at the far end; wet floor with its faint reflection; walls fall into darkness; upper third plain dark ceiling for text. *Motion:* slow steady dolly forward along the centre line; after about two seconds the far light flickers twice, then slowly fades to black, its reflection with it. *Option:* end frame = same image, light off. (Our tested version is in [05-ai-shots.md](../05-ai-shots.md).)
2. **Handbrake pulled.** *Frame:* close-up in a dark car interior; handbrake lowered between the seats, a black-gloved hand already gripping it from lower right; cobalt dashboard glow rims the metal; upper 40% out-of-focus roof for text; 50mm, shallow depth of field (allow the gloved hand). *Motion:* locked-off; after about one second the hand pulls the lever up in one firm motion and stops at the top.
3. **Fuel on fire.** *Frame:* medium shot, slight low angle; a small low fire of pale blue-white flames with cobalt cores on wet concrete; thin smoke haze; fire in the lower third, upper half empty haze. *Motion:* locked-off, slight slow motion; after about two seconds a splash of fuel arcs in from the left; the flames flare to mid-frame, then settle into a larger steady blaze.
4. **Dominoes falling.** *Frame:* low angle above a polished dark stone floor, a straight line of plain matte-black dominoes (no dots) receding into darkness, one-point perspective, vanishing point centred at 60% height; cobalt light at the far end rims each top edge; upper 40% empty. *Motion:* locked-off; after about one second the nearest domino tips away from camera and the chain travels at a steady rhythm to the far end.
5. **Cracked glass floor.** *Frame:* top-down through a thick clean glass floor high above a dark atrium; faint cobalt lights far below; steel frame at the edges; upper third smooth dark glass. *Motion:* locked-off straight down; after about two seconds a crack starts at the centre and spiderwebs outward, catching thin blue highlights; the glass holds. *Option:* end frame with the crack pattern.
6. **Tightrope over a gap.** *Frame:* wide night shot; one taut steel cable across a deep gorge from lower-left foreground to the far cliff at right; cobalt rim light on the cable; navy mist below; upper 45% smooth night sky. *Motion:* very slow constant truck right; mist drifts; midway a gust makes the cable sway, then settle.
7. **Storm approaching a skyline.** *Frame:* modern skyline across dark water in the lower third, few lit windows; a huge navy shelf cloud fills the left sky, right sky calm; faint cobalt glow on the horizon; upper-right third calm sky; locked tripod. *Motion:* locked-off time-lapse; the storm front rolls left to right over the city, darkening it; in the final second one distant flash lights the clouds blue-white; windows stay steady.
8. **Sinking anchor.** *Frame:* underwater in deep navy; a heavy iron anchor mid-frame, chain rising out of the top; dim cobalt light rays from above; depth fades to near-black; sparse particles; upper third dim water. *Motion:* locked-off slow motion; the anchor sinks straight down out of frame, chain following; small bubbles rise; rays shimmer.
9. **Ticker board flipping.** *Frame:* extreme close-up of a vintage split-flap board, matte-black flaps, every flap blank; thin cobalt edge light along the hinges; centre band sharp; upper third soft out-of-focus flaps. *Motion:* locked-off; after about one second the flaps flip in a fast wave left to right, then the board goes still; every flap stays blank. Real figures are composited in code.
10. **Vault door closing.** *Frame:* symmetrical wide shot from inside a dark vault toward its massive round steel door, open about 30°; cold cobalt light lays a long wedge across the polished floor toward camera; upper third dark ceiling. *Motion:* locked-off; after about one second the door swings shut at heavy constant speed; the light wedge narrows to a line and vanishes; in the final second the bolts slide home. *Option:* end frame = door closed, vault dark.

---

## 5. Common failures and fixes

| Failure | Fix |
|---|---|
| Warping hands | Avoid hands; if needed, a gloved hand already gripping, one simple gesture [O Luma]; cut before it becomes prominent [P] |
| Text artifacts, subtitles | Text-free frames; the [TAIL]; "text, letters, subtitles, watermark" in negative fields; Omni's edit endpoint to remove stray glyphs |
| Camera drift | Always name the move; "locked-off, tripod" for still shots; only dolly/truck/pedestal under line-locked type; stabilize or track in post |
| Flicker, boiling texture | Coarse-detail frames, one light, shorter clips; re-roll once, then change inputs; deflicker before grain |
| Too much motion | One move + one event, speed words, "everything not described stays still"; no "dramatic/epic/dynamic"; prompt expansion off; Kling `cfg_scale` up |
| Unwanted cuts | "One continuous shot, no cuts"; Kling Multi-Shot off; never write "Shot 2" |
| Event early, late or missing | A timing phrase; a first/last-frame end frame; render longer and trim; fit playback speed (AI-7) |
| Palette drift, plastic look | One model per reel; upscale → grain → shared LUT |
| Crop or aspect errors | 9:16 set explicitly, start frame generated at 9:16 |

---

## Sources

https://ai.google.dev/gemini-api/docs/omni · https://deepmind.google/models/gemini-omni/prompt-guide/ · https://fal.ai/learn/tools/how-to-use-gemini-omni-flash-1-1 · https://fal.ai/models/google/gemini-omni-flash/v1.1/image-to-video · https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1 · https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide · https://fal.ai/models/fal-ai/veo3.1/image-to-video · https://kling.ai/quickstart/klingai-video-3-model-user-guide · https://fal.ai/learn/tools/how-to-use-kling-3-0-pro · https://blog.fal.ai/kling-3-0-prompting-guide/ · https://docs.byteplus.com/en/docs/ModelArk/seedance-2-5-prompt-guide · https://fal.ai/models/bytedance/seedance-2.5/image-to-video · https://fal.ai/models/bytedance/seedance-2.0/image-to-video · https://blog.segmind.com/wan-3-prompt-guide-alibabas-official-formulas-tested/ · https://fal.ai/models/alibaba/wan-3.0/image-to-video · https://runware.ai/docs/models/alibaba-wan3-0/guides/image-inputs · https://fal.ai/models/minimax/h3-max/image-to-video · https://picsart.com/api-platform/models/minimax-h3-max-camera-controls/advanced · https://www.kapwing.com/resources/how-to-prompt-minimax-h3-hailuo-3-0-a-guide-for-ai-video-creators/ · https://help.runwayml.com/hc/en-us/articles/39789879462419-Gen-4-Video-Prompting-Guide · https://developers.openai.com/api/docs/guides/image-prompting · https://developers.openai.com/cookbook/examples/multimodal/image-gen-models-prompting-guide · https://fal.ai/learn/tools/prompting-gpt-image-2 · https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana · https://ai.google.dev/gemini-api/docs/image-generation · https://lumalabs.ai/news/image-video-prompts · https://www.cliprise.app/learn/guides/best-practices/ai-video-first-frame-design · https://docs.topazlabs.com/cloud-apps/topaz-for-web-video
