#!/bin/sh
# Build all guest mock/service helpers that live outside prepare_rt.py's
# original build list. Called by run-full.sh before packing the initrd.
set -eu
cd -- "$(dirname "$0")/.."
sh emulator-rt/guest-src/build_mock_vehicle.sh
sh emulator-rt/guest-src/build_nac_radio_mock.sh
sh emulator-rt/guest-src/build_nac_shm_show.sh
sh emulator-rt/guest-src/build_strlen_guard.sh
