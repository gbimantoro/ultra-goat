---
name: whisper
description: Transcribe speech in video/audio to text, SRT/VTT subtitles, and word-level timestamps with OpenAI Whisper (or faster-whisper). Use when making captions, finding cut points by what is said, picking best takes, or translating speech to English.
---

# Whisper

Speech recognition (https://github.com/openai/whisper, MIT). Timed transcripts drive captions, jump cuts, and clip selection.

## Setup

```bash
pip install -U openai-whisper      # needs ffmpeg on PATH
# Faster on CPU/GPU, same models:
pip install -U faster-whisper
```

Models: `tiny`, `base`, `small`, `medium`, `large-v3`, `turbo`. Use `small`/`base` on CPU, `turbo`/`large-v3` on GPU.

## Recipes

```bash
# Subtitles + JSON with word timings
whisper input.mp4 --model turbo --output_format all --word_timestamps True --output_dir out/

# Force language (faster, fewer errors)
whisper input.mp4 --model small --language en --output_format srt

# Translate any language to English
whisper input.mp4 --model medium --task translate
```

```python
from faster_whisper import WhisperModel
m = WhisperModel("small", compute_type="int8")
segments, _ = m.transcribe("input.wav", word_timestamps=True, vad_filter=True)
for s in segments:
    for w in s.words:
        print(f"{w.start:.2f}\t{w.end:.2f}\t{w.word}")
```

## Feeding the edit

- Burn captions: `ffmpeg -i in.mp4 -vf subtitles=out/input.srt out.mp4` (see `../ffmpeg-usage`).
- Cut silences/retakes: use word gaps > ~0.4 s as cut candidates.
- Short-form clipping: give the timed transcript to the model to score segments (see `../claude-shorts`).

## Gotchas

- Whisper can hallucinate text over silence or music; use `vad_filter=True` (faster-whisper) or trim silence first.
- Segment timestamps are approximate; use word timestamps for frame-accurate cuts.
