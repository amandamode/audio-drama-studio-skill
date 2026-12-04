# Audio Drama Studio Skill

Turn any story or multi-voice AI audio drama (e.g. **SeedAudio 1.5**) into a **1080p 30fps illustrated motion-comic video**—with **zero video generation models** and **zero image API cost** (works smoothly with free Google Flow / Nano Banana 2.1 stills or screenshots).

All camera motion, pop-up parallax, paper-puppet acting, SFX impact shakes, particles, and film subtitles are driven by deterministic **HyperFrames + GSAP** code.

## Why This Skill?

- **Zero video-model burn**: Pair one-shot multi-voice audio (SeedAudio 1.5) with 10–14 static stills instead of generating minutes of video clips—tens of times cheaper and 100% character-consistent.
- **Zero-cost art pipeline**: Works seamlessly with **Google Flow (Nano Banana 2.1)** downloads *or* macOS Retina screenshots—`prep_assets.py` automatically trims rounded screenshot borders, flood-fills pure white backgrounds into transparent cutouts, and adds cardstock rims & soft 3D drop shadows.
- **24kHz-safe RMS audio alignment**: Automatically resamples to 44.1kHz before computing true 50ms RMS envelopes (`audio_envelope.py`) so silent SFX peaks (snaps, bells, heartbeats) land on the exact frame.
- **Clean Cinema vs Prompt Showcase mode**: One `--mode clean` / `--mode showcase` flag switches between clean centered movie subtitles (ready for X / YouTube / Douyin / Xiaohongshu) and full prompt-review overlays.
- **Data-driven one-click project compiler (`build_project.py`, v1.2)**: Describe scenes in a concise `storyboard.json` with grounded/mirrored puppet placement (`puppetPos`, `puppetEnter`, `puppetMotion`), declarative weather & action FX (`rain`, `lightningAt`, `sparksAt`, `leaves`, `slashAt`, `ripplesAt`, parallax `petals`, `embers`), multi-beat `impacts`, high-contrast title cards, and cold desaturation—compile a full HyperFrames project in one command.
- **Exact ±0.2s audio-to-subtitle alignment (v1.2)**: Enforces Whisper forced alignment or 60s-chunk direct listening (never RMS-only guessing under ambient rain/music) + single-line Chinese caption discipline.
- **Auto social-ready compression**: Transcodes raw ~200MB renders into crisp ~60–70MB `faststart` 1080p MP4s with lossless audio copy (`export_social.py`), avoiding 200MB preview/upload limits.

## Quick Install

```bash
npx skills add amandamode/audio-drama-studio-skill
```

## 5-Step Workflow

1. **Script**: Give your AI agent a story (500–1,100 chars for a 2–5 min piece) and generate a SeedAudio 1.5 multi-voice + SFX + music prompt.
2. **Audio**: Paste the prompt into Dreamina **SeedAudio 1.5** to generate the complete audio drama track in one shot.
3. **Art**: Generate 10–14 style-locked stills (scene plates + white-background character puppets) in **Google Flow** (or any image tool) and drop them into `assets/raw/`.
4. **Code & Sync**: Run `audio_envelope.py`, `prep_assets.py`, and `build_captions.py`, then let the agent author deterministic HyperFrames scenes and verify keyframe snapshots.
5. **Render & Ship**: Render 1080p30 via `npx hyperframes render` and run `export_social.py` for an instant-play MP4.

## Requirements

- **Node.js ≥ 22** (`npx hyperframes`)
- **Python ≥ 3.9 + Pillow** (`pip install pillow`)
- **FFmpeg & ffprobe**

## Repository Layout

```text
audio-drama-studio-skill/
├── SKILL.md                       # Agent entry point, hard rules & 6-step workflow
├── README.md                      # Overview & install guide
├── LICENSE                        # MIT
├── references/
│   ├── styles.md                  # 5 art style locks & Google Flow prompt templates
│   ├── audio-prompt-guide.md      # SeedAudio 1.5 prompt structure & pacing rules
│   └── motion-recipes.md          # Deterministic HyperFrames animation patterns
├── scripts/
│   ├── audio_envelope.py          # 44.1kHz-resampled 50ms RMS envelope & ASCII peaks
│   ├── prep_assets.py             # Screenshot border trim, unwhite cutout, paper puppet & 1080p fit
│   ├── build_captions.py          # Clean cinema or prompt-showcase caption generator
│   ├── build_project.py           # Declarative storyboard.json -> HyperFrames compiler (v1.2)
│   └── export_social.py           # Faststart <150MB 1080p compression & loudness check
└── assets/
    ├── styles.json                # Style lock sentences, cutout specs & subtitle palettes
    └── index.tpl.html             # HyperFrames root template with window.AD helpers
```

## License

MIT © 2026
