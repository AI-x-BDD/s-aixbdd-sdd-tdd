#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
base=out/final29/final.mp4
test "$(shasum -a 256 "$base" | cut -d' ' -f1)" = eca2debcaf950f677d7739a3698c9e5384b516ea9a4b9fbe4c4e7e769b1a0411
mkdir -p out/closing
npx tsc -p closing/tsconfig.json
npx remotion render closing/index.tsx Closing out/closing/tail.mp4 --muted --concurrency=5
# 108.400 秒是原片關鍵格，108.328 秒是第 28 句後停頓中的 AAC 封包邊界。
ffmpeg -v error -y -i "$base" -map 0:v -frames:v 2710 -c copy out/closing/head.mp4
ffmpeg -v error -y -i "$base" -map 0:a -t 108.328 -c copy out/closing/head.m4a
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t 2.472 -c:a aac -b:a 192k out/closing/silence.m4a
ffmpeg -v error -y -i out/closing/silence.m4a -ss 0 -c copy out/closing/tail.m4a
printf 'file head.mp4\nduration 108.4\nfile tail.mp4\n' >out/closing/video.list
printf 'file head.m4a\nduration 108.328\nfile tail.m4a\n' >out/closing/audio.list
ffmpeg -v error -y -copyts -f concat -auto_convert 0 -safe 0 -i out/closing/video.list -f concat -auto_convert 0 -safe 0 -i out/closing/audio.list -map 0:v -map 1:a -c copy -movflags +faststart out/closing/final.mp4
