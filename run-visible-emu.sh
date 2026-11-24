#!/bin/sh
# Use macOS Python for transport; the default window is native AppKit.
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
exec /usr/bin/python3 -u tools/run_visible_emu.py "$@"
