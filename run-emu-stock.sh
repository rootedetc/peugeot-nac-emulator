#!/bin/sh
# Stock-systemd lane: boot the REAL Wave-4 firmware initramfs + the stock
# initramfs init and systemd 204 as PID 1, then run the observability sidecar
# that reports what the stock boot did and drives the HMI stack out of band.
#
#   ./run-emu-stock.sh                  # stock boot + sidecar + host viewer
#   ./run-emu-stock.sh --serial-only    # no viewer: console/marker logging only
#   ./run-emu-stock.sh --skip-build     # reuse the existing rt-stock.cpio.gz
#   NAC_STOCK_RUN_DIR=/tmp/nac-stock-XXXX ./run-emu-stock.sh --follow
#                                       # re-read a finished boot's console.log
#
# This is a SEPARATE entry: ./run-emu.sh (diagnostic initramfs/chroot boot) is
# unchanged and stays the default. Both take the workspace's one emulator lock,
# so only one runs at a time.
#
# Image: emulator-rt/images/rt-stock.cpio.gz = the firmware initramfs
# (earlyaudio-dynamic-emmc.cpio, byte-for-byte, its TRAILER included) plus
# /nac-stock/* : an /init that execs the firmware /sbin/init, the sidecar, the
# systemd catch-up and the opt-in NSM stub. Built by tools/prepare_rt.py
# (pack_stock_initrd); --skip-build reuses it.
#
# HONEST SCOPE: the stock display path cannot work under QEMU -M sabrelite.
# /dev/galcore (the only GPU driver in this image is galcore.ko) and /dev/fb0 do
# not exist, /usr/bin/winston (the Vivante wayland compositor) cannot create its
# device, and the stock wayland HMI has no compositor to connect to. Those stock
# units fail or are stopped by policy (NAC_RT_GALCORE_POLICY=skip). Every pixel
# the host viewer shows comes from the sidecar's Xvfb + Mesa softpipe HMI,
# exactly like the default diagnostic lane. See notes/REALTIME-EMU.md,
# "Stock-systemd lane".
#
# Opt-in knobs (all default off / observe):
#   NAC_RT_GALCORE_POLICY=skip   stop wayland/window-manager early (fast fail)
#   SIDECAR_STOP_SYSTEMD=0       leave the stock systemd display units alone
#   SIDECAR_STACK_MASTER=1       also start NSM + the stock master process
#   SIDECAR_STUB_NSM=1           count NSM lifecycle retries (observation only)
#   NAC_STOCK_HMI_WAIT=<s>       how long the sidecar waits for the stream
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1

mode=viewer
stock_flag=--stock-initrd
extra=
for arg in "$@"; do
    case "$arg" in
        --serial-only) mode=serial ;;
        --follow) mode=follow ;;
        --skip-build) export NAC_RT_SKIP_BUILD=1 ;;
        --stock-initrd|--shell-init) stock_flag="$arg" ;;
        -h|--help) sed -n '2,/^set -eu/p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "$0: unknown argument: $arg (see --help)" >&2; exit 2 ;;
    esac
done

if [ "$mode" = follow ]; then
    # A boot whose serial data was lost leaves its console.log behind; this
    # re-reads the stock markers from it without starting QEMU.
    if [ -z "${NAC_STOCK_RUN_DIR:-}" ]; then
        echo "$0 --follow needs NAC_STOCK_RUN_DIR=<run directory>" >&2
        exit 2
    fi
    exec /usr/bin/python3 -u tools/qemu_rt3.py --reattach \
        --run-dir "$NAC_STOCK_RUN_DIR" \
        --reattach-timeout "${NAC_STOCK_FOLLOW_SECONDS:-300}"
fi

if [ "${NAC_RT_SKIP_BUILD:-0}" != 1 ]; then
    # prepare_rt.py also re-packs the diagnostic rt.cpio.gz it has always built;
    # both images are cheap and the stock one is all this lane boots.
    /usr/bin/python3 -u tools/prepare_rt.py
fi
if [ ! -f emulator-rt/images/rt-stock.cpio.gz ]; then
    echo "rt-stock.cpio.gz is missing; run without --skip-build" >&2
    exit 1
fi

run_dir=$(mktemp -d "${TMPDIR:-/tmp}/nac-stock-XXXXXX")
echo "stock-systemd lane: logs in $run_dir"
echo "  console: $run_dir/console.log"

if [ "$mode" = serial ]; then
    exec /usr/bin/python3 -u tools/qemu_rt3.py --run-dir "$run_dir" \
        "$stock_flag" $extra
fi

# Viewer: same frame/input transport as the diagnostic lane. The bridge streams
# the sidecar HMI's frames to this listener; the images were prepared above, so
# the launcher must not rebuild them (--skip-build) and hands both the run
# directory and the stock flag to qemu_rt3.py.
exec /usr/bin/python3 -u tools/run_visible_emu.py --skip-build \
    --run-dir "$run_dir" --stock "$stock_flag" $extra
