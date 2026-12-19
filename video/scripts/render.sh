#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
node scripts/prepare.mjs
uv run scripts/mix.py >out/mix.txt
npm run typecheck
npx remotion render Fixed out/V3-fixed.mp4 --concurrency=5
uv run scripts/check.py V3-fixed
