---
name: audio-drama-studio
license: MIT
description: Turn a story or audio drama (such as SeedAudio 1.5) into a 1080p illustrated motion-comic video using static stills + deterministic HyperFrames code instead of video models. Supports zero-cost image workflows (Google Flow / Nano Banana 2.1 downloads or screenshots with automatic rounded-border trimming and white-background puppet cutouts), 24kHz-safe 50ms RMS audio peak alignment, one-flag clean cinematic subtitles vs prompt-showcase overlays, and automatic social-ready faststart MP4 compression (<80MB). Use when asked to turn a novel/story into an audio drama video, animate a radio play, "广播剧配画面", "剪纸立体书视频", "静图+代码做动态漫", or "低成本音频转视频".
metadata:
  author: amandamode
  version: "1.2.0"
---

# Audio Drama Studio

Turn a multi-voice audio drama into a 1080p30 illustrated motion-comic video at a fraction of video-model cost: **static AI stills for art, deterministic HyperFrames + GSAP code for every camera move, puppet animation, SFX hit, and subtitle.**

`<skill>` below refers to this skill's directory.

## Defaults & Hard Rules

- **Canvas**: `1920x1080`, `30 fps`, duration = exact audio length (`ffprobe`).
- **Default style**: `papercut` (multi-layered colored cardstock pop-up book). Other presets in `references/styles.md` and `assets/styles.json`.
- **Caption mode**: Default `clean` (pure centered cinematic subtitles, no debug chrome). Pass `--mode showcase` only when the user wants on-screen role badges, acting cues, and SFX typewriter boxes.
- **Verbatim single-line subtitles**: Every subtitle line comes from the script file, never from raw ASR text. Keep each Chinese screen ≤ 18–20 characters to prevent orphan second-line wraps.
- **True audio-to-subtitle alignment (NO RMS-only guessing)**: Background rain, wind, or music masks RMS pauses and causes 10–15s subtitle drift on 3–5 min dramas. Always align timestamps using local Whisper/forced alignment when available, or split the audio into 60s chunks (`ffmpeg -i voice.mp3 -f segment -segment_time 60 -c copy chunk_%02d.mp3`) and listen directly to lock every spoken line and SFX cue to ±0.2s.
- **No static slideshows**: Every scene must have script-choreographed motion (weather, sparks, mist, ripples, sword slashes, parallax petals, puppet walk/enter/recoil, and multi-beat impact cuts) driven by declarative `storyboard.json` fields.
- **Deterministic rendering**: Every scene is a pure function `render(t)` of timeline time `t`. Never use `Math.random()`, `Date.now()`, `setInterval`, or CSS `@keyframes` loops; use `window.AD.rnd`, `window.AD.kf`, `window.AD.ss`, `window.AD.eio`, and `window.AD.eo`.
- **Social-ready output**: Always run `scripts/export_social.py` after HyperFrames delivery render so the final MP4 is `faststart`, `< 80 MB`, and playable in IDE previews, QuickTime, WeChat, and X.

## 6-Step Workflow

1. **Confirm 3 choices once**: story text (or existing audio + script), art style preset (default `papercut`), and caption mode (`clean` vs `showcase`).
2. **Audio drama prompt** (skip if audio already exists): Follow `references/audio-prompt-guide.md` to write a structured SeedAudio 1.5 script (`【角色｜演绎指示】原文` + `〔音效/环境声/转场：…〕`). Keep single-take segments under ~1,100 chars (~2.5–5 min). Hand off the prompt file for generation and wait for the `.mp3`/`.wav`.
3. **Audio envelope & timing first**:
   - Inspect exact duration & sample rate and extract a true 50ms RMS envelope (auto-resampled to 44.1kHz to avoid 24kHz drift):
     `python3 <skill>/scripts/audio_envelope.py <audio> --out tools/work/rms50.json --ascii`
   - Align every spoken line and silent SFX peak (e.g., chimes, clockwork snaps, heartbeats) into `tools/timing.json`. Verify no skipped or hallucinated lines exist in the audio.
   - Generate `compositions/captions.html`:
     `python3 <skill>/scripts/build_captions.py --script <script.txt> --timing tools/timing.json --style papercut --mode clean --out compositions/captions.html`
4. **Zero-cost / flexible art assets**:
   - Generate ready-to-paste English style-locked prompts from `references/styles.md` (works with Google Flow / Nano Banana 2.1 at 0 credits, or any image generator).
   - Drop raw downloads **or Retina screenshots** into `assets/raw/`. Run:
     `python3 <skill>/scripts/prep_assets.py tools/prep.json`
     to auto-trim rounded screenshot corners, flood-fill remove `#FFFFFF` backgrounds, add cardstock rims + soft shadows (`puppet`), fit plates to `1920x1080`, and write `assets/img/manifest.json`.
5. **Compile scenes from `storyboard.json` & visually inspect**:
   - Write a declarative `storyboard.json` (title, scenes, dual-angle `bg` plates, `puppet`/`puppetTalk`/`puppetPos`/`puppetEnter`/`puppetMotion`, `particles: rain|leaves|embers|petals|snow|motes`, `lightningAt`, `sparksAt`, `slashAt`, `ripplesAt`, `impacts`, `coldAt`) and compile the entire HyperFrames project in one command (also checks disk space ≥ 3 GB):
     `python3 <skill>/scripts/build_project.py storyboard.json`
   - Customize individual scene HTML only if bespoke choreography is needed (see `references/motion-recipes.md`).
   - Run `npx --yes hyperframes check --json` and `npx --yes hyperframes snapshot --at <key-beats> --out tools/work/snaps`, then inspect `contact-sheet.jpg` for overlaps, tofu fonts, or cutout edges before rendering.
6. **Render & social-ready export**:
   - Check free disk space (`df -h`, require ≥ 3 GB free).
   - Render: `npx --yes hyperframes render --quality delivery --output raw_render.mp4`
   - Compress & verify loudness parity:
     `python3 <skill>/scripts/export_social.py raw_render.mp4 final_video.mp4 --source-audio <audio> --delete-raw`

## When to Read References

| Need | File |
| --- | --- |
| Art style locks & Google Flow prompt templates | `references/styles.md`, `assets/styles.json` |
| SeedAudio 1.5 multi-voice & SFX prompt format | `references/audio-prompt-guide.md` |
| HyperFrames deterministic motion & SFX hit recipes | `references/motion-recipes.md` |
