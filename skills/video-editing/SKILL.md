---
name: video-editing
description: Turn the agent into a video editor. Routes to 15 sub-skills sourced from GitHub for downloading (yt-dlp), transcribing (Whisper), cutting/encoding (FFmpeg), editing talking-head reels (ghost-editor), long-to-short clipping (claude-shorts), HTML-to-video rendering (HyperFrames), motion graphics (iart-ai, Barty-Bart, mattypark), 3D (Three.js), and AI motion transfer (MotionClone). Use for any video or audio editing, captioning, reel/short creation, motion graphics, or video generation task.
---

# Video Editing

This is the entry point. Choose a sub-skill from the table below, read its `SKILL.md`, and follow it. Most jobs chain several: **download → transcribe → edit → add motion → render/export**.

## Setup

```bash
bash setup.sh tools        # yt-dlp, whisper, faster-whisper (needs ffmpeg)
bash setup.sh <name>       # clone the runtime for ffmpeg-skill, ghost-editor, claude-shorts, motion-video-director, motionclone
```

Sub-skills that need scripts from upstream say so at the top of their `SKILL.md`. Those scripts get cloned into `<name>/upstream/`, which is gitignored.

## Sub-skills

| # | Folder | Use it to | Upstream |
|---|---|---|---|
| 1 | [yt-dlp](yt-dlp/SKILL.md) | Download source video/audio/subs from a URL | yt-dlp/yt-dlp |
| 2 | [whisper](whisper/SKILL.md) | Transcripts, SRT, word timestamps | openai/whisper |
| 3 | [ffmpeg-skill](ffmpeg-skill/SKILL.md) | 42 local FFmpeg tools: cut, reframe, captions, loudness, platform exports | kajisho5/ffmpeg-skill |
| 4 | [ffmpeg-usage](ffmpeg-usage/SKILL.md) | Plain ffmpeg recipes: convert, concat, compress, GIF, subtitles | ychoi-kr/claude-ffmpeg-skill |
| 5 | [ghost-editor](ghost-editor/SKILL.md) | Raw talking-head take → finished vertical reel, 19 styles | kurbaitaev/ghost-editor |
| 6 | [claude-shorts](claude-shorts/SKILL.md) | Long video → scored short clips with animated captions | agricidaniel/claude-shorts |
| 7 | [threejs-skills](threejs-skills/SKILL.md) | 13 Three.js skills for 3D scenes | cloudai-x/threejs-skills |
| 8 | [threejs-skill-package](threejs-skill-package/SKILL.md) | 24 deeper Three.js skills and debugging | impertio-studio/Three.js-Claude-Skill-Package |
| 9 | [motion-skills](motion-skills/SKILL.md) | 55 motion-graphics skills in 18 packs | iart-ai/motion-skills |
| 10 | [motion-graphics](motion-graphics/SKILL.md) | Explainers, motion b-roll, object separation, SFX | Barty-Bart/motion-graphics |
| 11 | [motion-video-director](motion-video-director/SKILL.md) | Full produced motion video from an idea | mattypark/Motion-graphics-skill |
| 12–13 | [motionclone](motionclone/SKILL.md) | Copy motion from a reference clip into generated video | LPengYang/MotionClone (= Bujiazi/MotionClone) |
| 14 | [hyperframes](hyperframes/SKILL.md) | Write HTML, render MP4 (HeyGen) | heygen-com/hyperframes |
| 15 | [awesome-video-skills](awesome-video-skills/SKILL.md) | Catalog of 180 more video repos for anything not covered | zhuyansen/awesome-claude-video-skills |

## Quick routing

- "Edit this talking-head video / make a reel": **ghost-editor**
- "Make shorts from this podcast/stream": **claude-shorts** (or yt-dlp → whisper → ffmpeg-skill)
- "Trim / convert / compress / add subtitles": **ffmpeg-skill**, or **ffmpeg-usage** for one-liners
- "Animated explainer / kinetic type / chart animation / lower thirds": **motion-skills** or **motion-graphics**
- "Build the whole video from a script": **motion-video-director** or **hyperframes**
- "3D in the video": **threejs-skills** first, **threejs-skill-package** for depth
- "Make the generated clip move like this one": **motionclone**

## Gotchas

- Check that the user has rights to the footage and to any downloaded source.
- Preview a few frames or a low-res render before a full render, and get the user's approval first.
- Each vendored folder has `SOURCE.md` (upstream commit) and `LICENSE`. Keep both when you redistribute.
