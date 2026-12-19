#!/bin/bash
set -eu
dir=$(cd "$(dirname "$0")" && pwd)
name=$1; shift
set -C
{
  printf '%s\n' "$PWD"
  printf '%q ' "$@"; echo
  code=0
  "$@" || code=$?
  echo "exit=$code"
} > "$dir/$name.log" 2>&1
tail -5 "$dir/$name.log"
exit "$code"
