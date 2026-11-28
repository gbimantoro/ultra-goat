---
name: tweet-video-to-doc
description: "Grab X video, subtitles and make a markdown summary doc."
---

# Tweet video → transcript → markdown summary

Use when the user gives an X/Twitter (or YouTube) video link and wants the video file, transcript, and a markdown summary document.

## Workflow

1. Probe with yt-dlp
```bash
cd /tmp/<slug> && uv venv venv -q
uv pip install -q -p venv/bin/python yt-dlp
venv/bin/yt-dlp --simulate -J "<URL>"
```
- Virtualenv is mandatory; system yt-dlp is too old for x.com. PEP 668 blocks system pip.
- JSON gives id, duration, subtitles.en, formats. Check disk before downloading.

2. Subtitles first
```bash
venv/bin/yt-dlp --skip-download --write-subs --sub-langs "en" -o "%(id)s.%(ext)s" "<URL>"
```
If no subs → download audio (-x --audio-format mp3) and transcribe.

3. Clean VTT
Python clean: parse blocks `start --> end`, strip tags `re.sub(r"<[^>]+>", "", text)`, drop empties. Write `transcript.txt` and `transcript.srt`. Sanity: line count, words, last timestamp ≈ duration.

4. Download video (background)
```bash
venv/bin/yt-dlp -f "bv[height<=720][ext=mp4]+ba[ext=m4a][br>=128]/b[height<=720]" --merge-output-format mp4 -o "<name>.mp4" "<URL>"
```
Use background terminal + process poll for long files. For Telegram, also produce a 480p copy:
`ffmpeg -i in.mp4 -vf scale=-2:480 -c:v libx264 -preset veryfast -crf 30 -c:a aac -b:a 96k out.mp4`

5. Write SUMMARY.md
- Read the full transcript, not a sample.
- Sections: meta header, numbered sections following the talk flow, concrete examples preserved, key quotes, attachments list.
- Keep the speaker's mental models in their own words.

6. Deliver
Folder `~/<slug>/` with SUMMARY.md, transcript.txt, transcript.srt, video(s). Send summary + compressed video + transcript via MEDIA.

## Pitfalls
- Old system yt-dlp fails on x.com.
- X VTT contains overlapping timing tags; naive concatenation duplicates.
- 2h+ 1080p can be >9 GB; choose 720p.
- Don't trust tweet description; verify title/duration against metadata.
