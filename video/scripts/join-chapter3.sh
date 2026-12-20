#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# 先保留預覽的 AAC 首包與 MP4 edit list，只排除新增段的 AAC 編碼預捲。
ffmpeg -v error -y -i public/chapter3/voice.wav -c:a aac -ar 48000 -b:a 192k -t 50 out/chapter3/encoded.m4a
ffmpeg -v error -y -i out/chapter3/encoded.m4a -ss 0 -c copy out/chapter3/audio.m4a
ffmpeg -v error -y -i out/Part1-3.mp4 -map 0:a -c copy out/chapter3/original.m4a
printf 'file original.m4a\nduration 65\nfile audio.m4a\n' >out/chapter3/audio.list
printf 'file ../Part1-3.mp4\nduration 65\nfile video.mp4\n' >out/chapter3/video.list
ffmpeg -v error -y -copyts -f concat -auto_convert 0 -safe 0 -i out/chapter3/audio.list -c copy out/chapter3/combined.m4a
if [ "${1:-}" = audio ]; then exit 0; fi
ffmpeg -v error -y -copyts -f concat -auto_convert 0 -safe 0 -i out/chapter3/video.list -i out/chapter3/combined.m4a -map 0:v -map 1:a -c copy -movflags +faststart out/chapter3/final.mp4
