#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
base=out/closing/final.mp4
test "$(shasum -a 256 "$base" | cut -d' ' -f1)" = aa47ff7ab78de03f93a63a815f076438303d9e3c3b1544a52ccbe2ed19077bcb
mkdir -p out/hold
npx tsc -p chapter3/tsconfig.json
# 使用既有第三章時間表，僅重繪文字所在的關鍵格區間和新片尾。
npx remotion render chapter3/index.tsx Chapter3 out/hold/words.mp4 --frames=56-887 --muted --concurrency=5
npx remotion render chapter3/index.tsx Hold out/hold/tail.mp4 --frames=1085-1111 --muted --concurrency=5
ffmpeg -v error -y -i "$base" -map 0:v -frames:v 1681 -c copy out/hold/head.mp4
ffmpeg -v error -y -ss 100.52 -i "$base" -map 0:v -frames:v 197 -c copy out/hold/messages.mp4
printf 'file head.mp4\nduration 67.24\nfile words.mp4\nduration 33.28\nfile messages.mp4\nduration 7.88\nfile tail.mp4\n' >out/hold/video.list
# 109.48 秒同時是影格和原 AAC 的封包邊界，僅截短無聲區。
ffmpeg -v error -y -copyts -f concat -auto_convert 0 -safe 0 -i out/hold/video.list -i "$base" -map 0:v -map 1:a -c copy -t 109.48 -movflags +faststart out/hold/final.mp4
