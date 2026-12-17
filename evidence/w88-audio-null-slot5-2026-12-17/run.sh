#!/bin/sh
# W88 stock PulseAudio null-sink verification — gated Slot 5, native stock lane.
# NAC_STOCK_AUDIO_NULL=1 (commit 28be6c14): RAM-only pulseaudio config that
# keeps the shipped null sink + native protocol socket, drops only the ALSA
# hardware sink line, then probes socket+sink after the stock Type=notify
# ready edge and prints NAC_STOCK_AUDIO_NULL_READY to /dev/console.
# Serial console is stdout (-serial stdio); snapshot=on via the lane default.
set -eu
cd /Users/marko/orca/workspaces/peugeot/w88-vibe-media-audio
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 \
NAC_STOCK_AUDIO_NULL=1 \
NAC_ASSETS=/Users/marko/Documents/peugeot \
NAC_RT_SMP=4 \
sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-os --headless
