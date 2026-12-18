#!/bin/sh
# W90 Wave 3F run B — 7 real tracks (alt tree), gated Slot 5, diagnostic rt lane.
#
# Real chain, zero redirection (NAC_RT_CAS_SEED_DB unset everywhere):
#   NAC_RT_MMS_SERVICE=1      shipped /usr/bin/mms owns com.contiautomotive.Multimedia
#   NAC_TILE_MMS_MODE=jukebox shipped indexer runs as jukebox-player over the
#                             staged WAV tree (primary 3-file tree)
#   NAC_TILE_MMS_INDEX=1      ... and writes /var/lib/mms/jukebox.db itself
#   NAC_TILE_MEDIA_JBX_SRC    stages the packed 7-file alt tree instead of
#                             the primary 3-file tree (same builder, own manifest)
#   NAC_TILE_MEDIA_CAS=1      observe-and-forward CAS observer into MediaApp,
#                             mms and the indexer (no redirect)
#   NAC_RT_MEDIA_TOUR=1       NEW (Wave 3F): the app-stream NACI releases are
#                             completed through the stock UiKit focus/activate
#                             channel (BaseButton::activate) instead of the
#                             inert raw-mouse path; NAC_RT_HIT_PROBE=1 logs the
#                             item under each delivered point
#   SIX_MEDIA_CLICKS=...      data-driven browse click plan (app-local coords)
#   SIX_MEDIA_PLAYBACK=1      bounded live playback probe against the real mms
#                             + stock PulseAudio null sink (nac-media-playback.sh)
#
# snapshot=on via the lane default (tools/qemu_rt3.py opens the firmware SD
# image format=raw,snapshot=on). Rootfs SHA-256 is recorded before/after by
# the wrapping commands in README.md; slot 5 only, released on exit.
set -eu
cd /Users/marko/orca/workspaces/peugeot/w90-media-rows-playback
out=evidence/w90-media-rows-playback-2026-12-18-slot5/run-b-7tracks
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
NAC_ASSETS=/Users/marko/Documents/peugeot \
NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_STATUSLINE_FORCE=0 NAC_PROFILE_DET=1 \
NAC_RT_MMS_SERVICE=1 NAC_RT_MMS_JUKEBOX_REG=1 \
NAC_TILE_MMS_MODE=jukebox \
NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_TILE_DBUS_TRACE=1 \
NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=300 \
NAC_RT_DBUS_TRACE=1 \
NAC_TILE_MEDIA_JBX_SRC=/tmp/nac/assets/media-jukebox-alt \
NAC_RT_MEDIA_TOUR=1 NAC_RT_HIT_PROBE=1 \
SIX_TILES=media SIX_MEDIA_MOMENTS=1 \
SIX_MEDIA_MOMENT_WAIT=20 \
SIX_MEDIA_CLICKS='1487,668,sourcesWin;1167,668,sourcesLocal;1264,668,listWin;944,668,listLocal;960,360,bandWin;640,360,bandLocal' \
SIX_MEDIA_PLAYBACK=1 SIX_MEDIA_PLAYBACK_WAIT=150 \
SIX_BOOT_RETRIES=0 SIX_DEADLINE=2700 SIX_STALL=600 \
SIX_DUMP_WAIT=120 SIX_DUMP_RETRY_WAIT=60 \
SIX_EVIDENCE="$out" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
