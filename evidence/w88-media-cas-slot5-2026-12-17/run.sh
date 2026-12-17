#!/bin/sh
# W88 media CAS open witness — gated Slot 5, diagnostic rt lane.
# Real chain: shipped /usr/bin/mms owns com.contiautomotive.Multimedia
# (NAC_RT_MMS_SERVICE=1), the shipped indexer runs as jukebox-player
# (NAC_TILE_MMS_MODE=jukebox), and the shared NAC_TILE_MEDIA_CAS=1 knob
# preloads the observe-and-forward CAS observer into MediaApp, into mms
# (18-mms-service.sh) and into the indexer (start_live_jukebox) — see
# notes/re/media-mms-cas-open-2026-12-17.md.  No NAC_RT_CAS_SEED_DB is set
# anywhere: zero path redirection.  snapshot=on via the lane default.
set -eu
cd /Users/marko/orca/workspaces/peugeot/w88-vibe-media-audio
out=evidence/w88-media-cas-slot5-2026-12-17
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
SIX_TILES=media SIX_MEDIA_MOMENTS=1 \
SIX_MEDIA_MOMENT_WAIT=25 \
SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 \
SIX_DUMP_WAIT=120 SIX_DUMP_RETRY_WAIT=60 \
SIX_EVIDENCE="$out" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
