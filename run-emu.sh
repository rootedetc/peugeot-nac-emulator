#!/bin/sh
# One-command interactive emulator: real firmware boot (Peugeot welcome ->
# factory carousel), mouse-as-touch, and the Settings -> Patches & Payloads page.
#
#   ./run-emu.sh [WIDTH HEIGHT] [--scale 2 | other runner flags]
#
# WIDTH HEIGHT are optional guest framebuffer pixels. The DEFAULT is the real
# car geometry, WHD 1920x720 (two 320px status-bar/sidebar columns around a
# 1280x720 content area -- ScreenAreas.ini [WHD]); the stock carousel and the
# bridge's payload page both scale to it.
#
#   ./run-emu.sh 800 480     SD diagnostic: the older 800x480 layout
#   ./run-emu.sh 1280 768    HD diagnostic
#
# Any leading flag (e.g. --scale 1) is forwarded to the viewer runner instead.
set -eu
cd -- "$(dirname -- "$0")"
if [ "$#" -ge 1 ] && [ -n "$1" ]; then
    case "$1" in
        *[!0-9]*) exec ./run-carousel.sh "$@" ;;
    esac
fi
export NAC_RT_W="${1:-${NAC_RT_W:-1920}}" NAC_RT_H="${2:-${NAC_RT_H:-720}}"
if [ "$#" -ge 2 ]; then shift 2; else shift "$#" 2>/dev/null || true; fi
exec ./run-carousel.sh "$@"
