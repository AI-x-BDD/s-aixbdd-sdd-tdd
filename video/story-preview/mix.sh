#!/bin/bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$1"
python3 "$here/sound.py" "$2" "$3"
ffmpeg -v error -n -i raw.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 224k -movflags +faststart preview.mp4
echo "$PWD/preview.mp4"
