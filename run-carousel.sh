#!/bin/sh
# Interactive NAC emulator: boots the real Wave-4 firmware HMI under QEMU
# (Peugeot welcome -> factory MenuPopup_GeneralMenuLogic carousel), and shows it
# in the native macOS viewer with live mouse-as-touch.
#
#   Display: WHD 1920x720 by default (the car's real geometry -- two 320px
#   status-bar columns around a 1280x720 content area). run-emu.sh 800 480
#   selects the older SD diagnostic layout. The viewer window is half size by
#   default (tools/run_visible_emu.py --scale 2); pass --scale 1 for 1:1.
#
#   Mouse:  clicks in the viewer window are streamed to the guest as NACI and
#           injected as genuine Qt touch/mouse events. Input is handled on the
#           stream thread, so clicks keep working after the HMI goes idle.
#   Tiles:  a click on Media / Navigation / Phone / Apps / Drive runs the STOCK
#           carousel navigation on the Qt GUI thread (BaseScreen::setFocusIndex
#           + activateCurrentFocusItem -> BaseButton::activate -> the button's
#           own QTimer -> released/clicked -> QML onClicked ->
#           CCarouselHandler::applicationChanged). See notes/NAV-PAYLOADS-EMU.md.
#   Bridge:  this lane needs the DIAGNOSTIC bridge (payload page + WHD shell).
#           The 1:1 artifact has that drawing compiled out. Build it first:
#             NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py
#   Bottom-left tile (SETTINGS / CLIMATE): opens the native-looking SETTINGS /
#           PATCHES & PAYLOADS page. Touch a row to apply or revert a payload in
#           the guest; BACK returns to the carousel. That tile keeps the payload
#           page (NAC_RT_PAYLOAD_MENU=1); set NAC_RT_PAYLOAD_MENU=2 to give the
#           page its own bottom-left button and let ALL six tiles navigate.
#   Stop:   close the viewer window or Ctrl-C.
#
# Diagnostic-only env additions used here (see notes/REALTIME-EMU.md):
#   NAC_RT_CAROUSEL_TEST=1        opt-in lifecycle pulse + input driver
#   NAC_RT_CAROUSEL_KEEP_OPEN=1   deny the stock ~5s zone auto-hide of the menu
#   NAC_RT_SUPPRESS_ONOFF=1       skip the charging popup that missing power
#                                services raise over the menu
#   NAC_RT_PAYLOAD_MENU=1|2       interactive Settings/payload page (2 = page
#                                owns a 44px carousel button instead of the
#                                bottom-left tile)
#   NAC_RT_NAVIGATE=1             native carousel navigation on GUI thread
#   NAC_RT_NAV_TICK_MS=60         GUI-side cooldown between two tile activations
#   NAC_RT_NAV_TTL_MS=1500        a request older than this is dropped (STALE)
#   NAC_RT_SCREEN_DEBUG=1         QScreen geometry markers (default on here)
#   NAC_RT_SCREEN=primary|all     per-screen surface split (see nac_rt_resolution.h)
set -eu
cd -- "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
. tools/require_diag_bridge.sh
# NAC_RT_NAVIGATE=1: carousel tiles drive the stock navigation/activation path
# on the GUI thread; the bottom-left tile still opens the payload page
# (NAC_RT_PAYLOAD_MENU=1). Nothing here changes when NAC_RT_NAVIGATE is unset.
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 \
       NAC_RT_PAYLOAD_MENU="${NAC_RT_PAYLOAD_MENU:-1}" NAC_RT_NAVIGATE=1 \
       NAC_RT_WHDSHELL="${NAC_RT_WHDSHELL:-0}" \
       NAC_RT_STATUSBAR_SHOW="${NAC_RT_STATUSBAR_SHOW:-1}" \
       NAC_RT_COMPOSE="${NAC_RT_COMPOSE:-1}" \
       NAC_RT_NAV_TICK_MS="${NAC_RT_NAV_TICK_MS:-60}" \
       NAC_RT_NAV_TTL_MS="${NAC_RT_NAV_TTL_MS:-12000}" \
       NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
exec /usr/bin/python3 -u tools/run_visible_emu.py --mode hmi --console-commands "$@"
