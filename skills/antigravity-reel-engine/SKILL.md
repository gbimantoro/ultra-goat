---
name: antigravity-reel-engine
description: "Free reels with Antigravity: HyperFrames, FFmpeg, Whisper."
version: 1.0.0
author: learned from 43s vertical demo (Antigravity)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [antigravity, reel, short-form, video, hyperframes, ffmpeg, whisper, ai-video, s0]
    related_skills: [hyperframes-cli, ffmpeg-skill, whisper, remotion-video-creation]
---

# Antigravity Reel Engine — $0 Reels in 4 Steps

Video source: 43-second vertical demo of **Google Antigravity** ("The S0 reel engine"), a mobile AI app that builds a free video engine for short-form content.

## When to Use
Use when the user wants to create short-form reels for free using the Antigravity workflow: analyze a reference reel → auto-generate a master style sheet → enforce style rules across reels → drop voiceover → live preview → render. Also use to understand the 4-tool engine (HyperFrames, FFmpeg, Whisper) that powers it.

## The 4-Step Workflow

### Step 1 — Open Google Antigravity (Free Plan)
- Go to the Antigravity app (Google Antigravity, free plan).
- This is the entry point; no cost, no credit card.

### Step 2 — Set Up Your Free Video Engine (4 Tools)
In the Antigravity "Reel Studio," configure 4 free tools:
1. **HyperFrames** — motion graphics / animation engine
2. **FFmpeg** — cuts, concatenation, encoding
3. **Whisper** — transcription / captions
4. *(4th slot empty in demo — reserved for future tool)*

The app calls this "Your free video engine" and shows each tool as "Free."

### Step 3 — Analyze, Write, and Enforce Style
- **Read**: Drop a sample reel ("reel you like") → Antigravity analyzes it ("Antigravity reading 0/3").
- **Write**: Antigravity generates a **Master style sheet** covering **Transitions, Animations, Sound design** ("Antigravity writing..." → "Master style sheet").
- **Save as Rule**: The style is saved as `style.md` with a `RULE` tag (path shown: `.agents/rules/style.md`).
- **Enforce**: Check new reels against the rule — "3/5 reels follow the rule." User controls the rule ("YOU MAKE").

### Step 4 — Voiceover + Live Preview + Render
- **Drop voiceover**: Drag `voiceover.mp3` into the chat-like input ("Drop it in.").
- **Live preview**: Real-time preview panel with toggles — **Font** ("swap the type"), **Sound** ("effects on"), **LIVE** indicator.
- **Render**: Hit "▶ Render" to export the final reel.

## Key Files & Paths
- `.agents/rules/style.md` — the saved style rule (markdown)
- `voiceover.mp3` — input audio asset
- `Antigravity` app UI — mobile-first, chat-style input, live preview

## Tool Stack (already available as skills)
| Tool | Skill | Purpose |
|------|-------|---------|
| HyperFrames | `hyperframes-cli` / `hyperframes-registry` | Motion graphics, animation, HTML→MP4 rendering |
| FFmpeg | `ffmpeg-skill` / `ffmpeg-usage` | Cuts, joins, encoding, format conversion |
| Whisper | `whisper` | Transcription, SRT/VTT, word timestamps |

The 4th slot was empty — could be filled with any additional free tool (e.g., a TTS, a stock footage fetcher, etc.).

## Reproducing the Engine Outside Antigravity
You don't need the mobile app to use this stack. The same 3 tools are installable and composable:
- `hyperframes-cli` for programmatic motion graphics (HTML→MP4)
- `ffmpeg` for all cutting/encoding
- `whisper` (faster-whisper) for transcription/captions
- Combine in a script or agent workflow: analyze reference → extract style rules → apply to new assets → render.

## Notes
- Branding: "The S0 reel engine", orange accent, "$0 REELS", "4-STEP SETUP".
- The demo shows a mobile app, but the underlying tools are cross-platform CLIs.
- Style enforcement via `style.md` is a portable pattern — can be used with any agent that reads markdown rules.
