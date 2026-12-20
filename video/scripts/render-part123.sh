#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p out/part123
uv run scripts/part123.py >out/part123/timing.txt
npx tsc -p preview/tsconfig.json
npx remotion render preview/index.tsx Part1-3 out/part123/video.mp4 --muted --concurrency=5
duration=$(node -p 'require("./public/part123/timing.json").frames/25')
ffmpeg -v error -y -i out/part123/video.mp4 -i public/part123/voice.wav -map 0:v -map 1:a -c:v copy -c:a aac -ar 48000 -b:a 192k -t "$duration" -movflags +faststart out/Part1-3.mp4
