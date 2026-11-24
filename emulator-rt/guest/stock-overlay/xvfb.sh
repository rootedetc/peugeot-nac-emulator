#!/bin/sh
# xvfb.sh --- W5 full-OS lane software display (:0), only with --with-display.
#
# The stock display path is Vivante/wayland: wayland.service starts
# wayland-viv-compositor (winston), which needs /dev/galcore and /dev/fb0, and
# neither device exists under QEMU -M sabrelite. The diagnostic lane has always
# substituted Xvfb + Mesa softpipe for the compositor; this unit does the same
# substitution for the stock systemd lane, without a shell wrapper around the
# HMI unit's stock ExecStart semantics.
#
# Differences from emulator-rt/guest/software-display.sh:
#   * /usr is read-only here (the stock rootfs is mounted ro and the QEMU disk
#     is snapshot=on). That script creates /usr/bin/xkbcomp and bind-mounts
#     /usr/share/X11/xkb; this lane must not write /usr. Xvfb is started with
#     -xkbdir pointing at the payload's xkb data; the missing xkbcomp is
#     non-fatal for the HMI (no keyboard input is needed for the W5 markers).
#   * the Mesa symlink farm and LD_LIBRARY_PATH match the diagnostic lane, so
#     the stock Qt apps link against the same softpipe EGL/GLES.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

exec >/dev/console 2>&1

echo "NAC_FULLOS_XVFB_BEGIN pid=$$"
# The packed Xvfb is patched: its XKB bin directory is /tmp/xbi. Provide the
# payload's xkbcomp at both concat forms (the server's format string is %s%s).
mkdir -p /tmp/xbi 2>/dev/null
ln -sf /tmp/nac/mesa/bin/xkbcomp /tmp/xbi/xkbcomp 2>/dev/null
ln -sf /tmp/nac/mesa/bin/xkbcomp /tmp/xbixkbcomp 2>/dev/null
mkdir -p /tmp/nac-mesa-client 2>/dev/null
for library in /tmp/nac/mesa/lib/*; do
    case "${library##*/}" in
        libfreetype.so*) continue ;;
    esac
    ln -sf "$library" /tmp/nac-mesa-client/ 2>/dev/null
done
echo "NAC_FULLOS_XVFB_LIBS dir=/tmp/nac-mesa-client"
echo "NAC_FULLOS_XVFB_EXEC /tmp/nac/Xvfb :0 -screen 0 1920x720x24 -nolisten tcp -ac -xkbdir /tmp/nac/mesa/share/X11/xkb"
LD_LIBRARY_PATH=/tmp/nac/mesa/lib \
    /tmp/nac/Xvfb :0 -screen 0 1920x720x24 -nolisten tcp -ac \
    -xkbdir /tmp/nac/mesa/share/X11/xkb \
    >/tmp/nac-xvfb.log 2>&1 &
xvfb_pid=$!
count=0
while [ ! -S /tmp/.X11-unix/X0 ] && [ "$count" -lt 60 ]; do
    kill -0 "$xvfb_pid" 2>/dev/null || break
    count=$((count + 1))
    sleep 1
done
# The unit is Type=oneshot + RemainAfterExit=yes: returning here leaves Xvfb
# running in the unit cgroup and lets After=nac-xvfb.service units see a real
# /tmp/.X11-unix/X0. Do NOT wait for Xvfb.
if [ -S /tmp/.X11-unix/X0 ]; then
    echo "NAC_FULLOS_XVFB_READY display=:0 pid=$xvfb_pid waited=${count}s"
    exit 0
fi
echo "NAC_FULLOS_XVFB_FAIL pid=$xvfb_pid waited=${count}s"
tail -n 20 /tmp/nac-xvfb.log 2>/dev/null
echo "NAC_FULLOS_XVFB_EXIT rc=1"
exit 1
