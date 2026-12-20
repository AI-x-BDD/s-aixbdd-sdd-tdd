#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p out/chapter3
uv run scripts/chapter3.py >out/chapter3/timing.log
npx tsc -p chapter3/tsconfig.json
npx remotion render chapter3/index.tsx Chapter3 out/chapter3/video.mp4 --muted --concurrency=5
sh scripts/join-chapter3.sh
