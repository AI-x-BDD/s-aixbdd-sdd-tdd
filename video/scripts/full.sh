#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p out/parts public
uv run scripts/mix.py >out/mix-next.txt
npm run typecheck
npx remotion render Workflow out/parts/video.mp4 --muted --concurrency=5
ffmpeg -v error -y -i out/parts/video.mp4 -i public/narration.wav -map 0:v -map 1:a -c:v copy -c:a aac -ar 48000 -b:a 256k -t 60 -movflags +faststart out/Workflow-next.mp4
uv run scripts/check.py Workflow-next
uv run scripts/audio-check.py out/Workflow-next.mp4 >out/audio-check-next.txt
