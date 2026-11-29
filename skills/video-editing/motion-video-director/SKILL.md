---
name: motion-video-director
description: End-to-end motion-graphics video director (plan, script, voiceover, animate with Three.js/GSAP/p5, edit, caption, sound-design, render locally without After Effects). Use when the user wants a complete produced motion video from an idea, not just an edit of existing footage.
---

# Motion Video Director (mattypark)

Upstream: https://github.com/mattypark/Motion-graphics-skill (`skills/motion-video-director`).

> [!WARNING]
> The upstream repo has no license file, so its content is not copied here. Run `bash ../setup.sh motion-video-director` to clone it into `./upstream`, then read and follow `upstream/skills/motion-video-director/SKILL.md`.

## What it does

The agent acts as director, producer, motion designer, editor, and sound designer:

1. Preflight: checks Node 18+, Python 3.10+, Playwright/Chromium, ffmpeg, three/gsap/p5, and faster-whisper, and asks before installing anything missing.
2. Keeps `PROGRESS.md` and `LOG.md` in the project folder so work can resume later.
3. Plans and writes the script first. It waits for the user's final voiceover MP3 before building any scenes.
4. Builds scenes with a fast preview loop, and only does a full render after the user approves.
5. Finds assets itself (it can use Playwright MCP) and never prints or commits API keys.

## Related

- Just editing existing footage: use `../ghost-editor` or `../ffmpeg-skill`.
- Single motion-graphics elements: use `../motion-skills` or `../motion-graphics`.
