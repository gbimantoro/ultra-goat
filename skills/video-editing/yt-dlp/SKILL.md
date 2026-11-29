---
name: yt-dlp
description: Download source video/audio, subtitles, and metadata from YouTube and 1000+ sites with yt-dlp. Use when the user gives a video URL to edit, clip, transcribe, or reference, or needs a specific format, resolution, audio-only file, or captions.
---

# yt-dlp

Command-line downloader (https://github.com/yt-dlp/yt-dlp, Unlicense). First step of most editing pipelines: get the source file locally.

## Setup

```bash
pip install -U yt-dlp   # also needs ffmpeg on PATH for merging/remuxing
```

## Recipes

```bash
# Best quality, merged to mp4
yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "%(title)s.%(ext)s" URL

# Cap at 1080p (smaller, editor-friendly)
yt-dlp -f "bv*[height<=1080]+ba/b[height<=1080]" --merge-output-format mp4 URL

# Audio only (for transcription)
yt-dlp -x --audio-format wav -o "audio.%(ext)s" URL

# Just a section (needs ffmpeg)
yt-dlp --download-sections "*00:01:30-00:02:45" -f "bv*+ba/b" URL

# Subtitles (manual + auto), no video
yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*" --convert-subs srt URL

# Metadata / available formats
yt-dlp -J URL > meta.json
yt-dlp -F URL
```

## Gotchas

- Only download content the user has rights to use; respect site terms and copyright.
- If extraction fails, update first: `pip install -U yt-dlp`.
- Use a fixed `-o` template so later steps know the filename.
