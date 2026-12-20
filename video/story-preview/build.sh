#!/bin/bash
# 從保存的實拍與原片旁白重製 15 秒樣片。所有中間檔寫到暫存目錄。
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
original="$here/../out/道館四介紹影片.mp4"
source_dir="$HOME/Movies/Connect-Four/production"
work="$(mktemp -d)"
echo "$work"
cd "$work"
npm install --no-audit --no-fund hyperframes@0.10.55 gsap@3.15.1
mkdir scene
cp "$here/index.html" node_modules/gsap/dist/gsap.min.js scene/
ffmpeg -v error -ss 9.45 -i "$source_dir/local.webm" -t 3.3 -vf "crop=656:568:312:222,scale=1184:1024,fps=25" -crf 13 -pix_fmt yuv420p scene/game.mp4
ffmpeg -v error -ss 15 -i "$source_dir/a.webm" -vf "crop=604:532:38:210" -frames:v 1 scene/board.png
node_modules/.bin/hyperframes render scene --fps 25 --workers 3 --output "$work/raw.mp4"
bash "$here/mix.sh" "$work" "$original" "$source_dir/track.wav"
