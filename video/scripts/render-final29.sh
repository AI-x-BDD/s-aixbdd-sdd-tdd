#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p out/final29 public/final29
base=out/chapter3/final.mp4
test "$(shasum -a 256 "$base" | cut -d' ' -f1)" = d2b6bd6b3123141a7b5d1b690f4fb5f51655fb072606b98866fdc8a2c531830d
python3 scripts/final29.py
npx tsc -p chapter3/tsconfig-final29.json
npx remotion render chapter3/final29.tsx LastLine out/final29/tail.mp4 --muted --concurrency=5
ffmpeg -v error -y -i "$base" -map 0:v -frames:v 2710 -c copy out/final29/head.mp4
ffmpeg -v error -y -i "$base" -map 0:a -t 108.328 -c copy out/final29/head.m4a
ffmpeg -v error -y -i public/final29/voice.wav -c:a aac -ar 48000 -b:a 192k -t 10.072 out/final29/encoded.m4a
ffmpeg -v error -y -i out/final29/encoded.m4a -ss 0 -c copy out/final29/tail.m4a
printf 'file head.mp4\nduration 108.40\nfile tail.mp4\n' >out/final29/video.list
printf 'file head.m4a\nduration 108.328\nfile tail.m4a\n' >out/final29/audio.list
ffmpeg -v error -y -copyts -f concat -auto_convert 0 -safe 0 -i out/final29/video.list -f concat -auto_convert 0 -safe 0 -i out/final29/audio.list -map 0:v -map 1:a -c copy -movflags +faststart out/final29/final.mp4
