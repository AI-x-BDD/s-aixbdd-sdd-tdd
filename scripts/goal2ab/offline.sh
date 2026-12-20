#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
exec /usr/bin/env -i PATH=/usr/bin:/bin HOME=/nonexistent /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' /usr/bin/python3 -B -I -S acceptance.py "$@"
