#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=tools
if [ "${NAC_OFFLINE_NO_SD:-0}" = 1 ]; then
    echo 'SD verification explicitly skipped (offline, no SD access)'
else
    python3 tools/check_rootfs_image.py
fi
python3 tools/check_assets.py --native
python3 -m py_compile tools/*.py
for script in run-native-qemu.sh tools/build_qemu_native.sh tools/qemu_gate*.sh tools/native*.sh emulator-rt/guest/stock-overlay/*.sh; do
    sh -n "$script"
done
python3 tools/full_os_witness.py --self-test
python3 -m unittest discover -s tools -p 'test_*.py'
python3 -m unittest discover -s tests -p 'test_*.py'
echo 'HOST CHECKS PASS'
