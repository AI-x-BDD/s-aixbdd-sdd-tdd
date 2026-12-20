#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${W:=$(mktemp -d)}" "${M:=$HOME/Movies/Connect-Four/production}" "${H:=$W}"
echo "$W"
mkdir -p "$W/scene"
if [[ ! -x "$H/node_modules/.bin/hyperframes" ]]; then
 npm install --prefix "$H" --no-audit --no-fund hyperframes@0.10.55 gsap@3.15.1
fi
cp "$H/node_modules/gsap/dist/gsap.min.js" "$W/scene/"
ffmpeg -y -v error -ss 9.45 -i "$M/local.webm" -t 3.3 -vf "crop=656:568:312:222,scale=1184:1024,fps=25" -crf 13 -pix_fmt yuv420p "$W/scene/game.mp4"
ffmpeg -y -v error -ss 11.25 -i "$M/a.webm" -vf crop=604:532:38:210 -frames:v 1 "$W/scene/board.png"
python3 compose.py "$W/scene/index.html"
"$H/node_modules/.bin/hyperframes" render "$W/scene" --fps 25 --workers 5 --output "$W/film.mp4"
uv run --with numpy python sound.py "$1" "$M/track.wav" "$W"
ffmpeg -n -v error -i "$W/film.mp4" -i "$W/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$W/story.mp4"
