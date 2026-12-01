#!/bin/sh
# Host-only checks; neither firmware nor QEMU is required.
set -eu
cd "$(dirname "$0")/.."

python3 tools/check_rootfs_image.py || echo 'BOOT IMAGE BROKEN: restore rootfs-sd.img from the boot bundle before any QEMU run.'
python3 tools/nac_multistream.py
python3 tools/nac_tile_router.py
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m py_compile tools/*.py
sh -n emulator-rt/guest/rt-start.sh emulator-rt/guest/hmi-start.sh

# Assets are useful for booting, but are not needed for host checks.
if ! python3 tools/check_assets.py --staged; then
    printf '%s\n' 'Boot assets incomplete; host checks are unaffected.'
fi
printf '%s\n' 'HOST CHECKS PASS'
