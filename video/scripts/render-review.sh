#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
base=out/hold/final.mp4
test "$(shasum -a 256 "$base" | cut -d' ' -f1)" = a3f5c413cbcd18d5a2124ca0ecd6b9980f25bd9ceafb877b85b3690548920409
mkdir -p out/review
npx tsc -p chapter3/tsconfig.json
# 由第一個受影響畫面前的關鍵格接入。保留原片 AAC 和前 1931 格。
ffmpeg -v error -y -i "$base" -map 0:v -frames:v 1931 -c copy out/review/head.mp4
npx remotion render chapter3/index.tsx Chapter3 out/review/words.mp4 --frames=306-1084 --muted --concurrency=5
npx remotion render chapter3/index.tsx Hold out/review/tail.mp4 --frames=1085-1111 --muted --concurrency=5
printf 'file head.mp4\nduration 77.24\nfile words.mp4\nduration 31.16\nfile tail.mp4\n' >out/review/video.list
ffmpeg -v error -y -copyts -f concat -auto_convert 0 -safe 0 -i out/review/video.list -i "$base" -map 0:v -map 1:a -c copy -movflags +faststart out/review/final.mp4
