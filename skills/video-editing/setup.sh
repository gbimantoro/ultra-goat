#!/usr/bin/env bash
# Fetch upstream runtimes (scripts, models, tools) that are not vendored in this repo.
# Usage: bash setup.sh [name...]   (no args = all)
# Clones go into <name>/upstream/ (gitignored). Paths in those SKILL.md files are relative to upstream/.
set -euo pipefail
cd "$(dirname "$0")"

declare -A REPO=(
  [ffmpeg-skill]=kajisho5/ffmpeg-skill
  [ghost-editor]=kurbaitaev/ghost-editor
  [claude-shorts]=agricidaniel/claude-shorts
  [motion-video-director]=mattypark/Motion-graphics-skill
  [motionclone]=LPengYang/MotionClone
)

clone() {
  local name=$1 dir=$1/upstream
  if [ -d "$dir/.git" ]; then git -C "$dir" pull -q --ff-only
  else git clone -q --depth 1 "https://github.com/${REPO[$name]}" "$dir"; fi
  echo "ok: $name -> $dir"
}

names=("$@"); [ ${#names[@]} -eq 0 ] && names=(tools "${!REPO[@]}")
for n in "${names[@]}"; do
  case $n in
    tools) pip install -q -U yt-dlp openai-whisper faster-whisper
           command -v ffmpeg >/dev/null || echo "warn: install ffmpeg (apt/brew/winget)";;
    hyperframes) echo "hyperframes runs via npx; nothing to clone (npx hyperframes --help)";;
    *) [ -n "${REPO[$n]:-}" ] || { echo "unknown: $n"; exit 1; }; clone "$n";;
  esac
done
