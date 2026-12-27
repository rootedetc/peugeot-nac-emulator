#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=tools
# Host e2fsprogs live off a default non-root PATH: Homebrew keg-only sbin on
# macOS, /usr/sbin and /sbin on Linux. Prepend them so persist/nav-map tests
# see mkfs.ext4 and debugfs the same way the launcher does.
case $(uname -s) in
    Darwin)
        for _e2fs_sbin in /opt/homebrew/opt/e2fsprogs/sbin /usr/local/opt/e2fsprogs/sbin; do
            if [ -d "$_e2fs_sbin" ]; then
                PATH="$_e2fs_sbin:$PATH"
            fi
        done
        unset _e2fs_sbin
        ;;
    Linux)
        PATH="/usr/sbin:/sbin:/usr/local/sbin:$PATH"
        ;;
esac
export PATH
if [ "${NAC_OFFLINE_NO_SD:-0}" = 1 ]; then
    echo 'SD verification explicitly skipped (offline, no SD access)'
else
    python3 tools/check_rootfs_image.py
fi
python3 tools/check_assets.py --native
# Compile every tools/*.py without relying on a host `timeout` binary; Python
# unittest timeouts cover the suites below on both macOS and Linux.
python3 -m py_compile tools/*.py
for script in run-native-qemu.sh tools/build_qemu_native.sh tools/qemu_gate*.sh tools/native*.sh emulator-rt/guest/stock-overlay/*.sh; do
    sh -n "$script"
done
python3 tools/full_os_witness.py --self-test
python3 -m unittest discover -s tools -p 'test_*.py'
python3 -m unittest discover -s tests -p 'test_*.py'
echo 'HOST CHECKS PASS'
