#!/bin/sh
# test_in_emulator.sh — boot the RT NAC emulator (QEMU sabrelite), inject the
# payload-menu agent into the guest over slirp HTTP, and drive the menu over
# WebSocket from the host, verifying a payload toggle changes /home/root/cfg.
#
# Usage (from repo root, on the Mac with Homebrew QEMU 11.x):
#   sh payload-menu/test_in_emulator.sh            # agent + ws verification
#   sh payload-menu/test_in_emulator.sh --full-hmi # also boot the HMI; then
#        /usr/bin/python3 tools/rt_viewer.py --port 15555 --scale 2
#        and click through the menu in the emulated UI (human), or send QMP
#        input-send-event on /tmp/nac-test-qmp.sock.
#
# Everything is disposable: QEMU boots the rootfs with snapshot=on, the guest
# only writes tmpfs (/run, /tmp) and /home/root/cfg inside that snapshot.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PM=payload-menu
FW=firmware/w4-44.07.33.32/emulator
IMG=$FW/images
RT=emulator-rt
CON=/tmp/nac-test-console.sock
QMP=/tmp/nac-test-qmp.sock
HTTP_PORT=18000
WS_PORT=18765
CTRL_PORT=18766
STREAM_PORT=15555
QEMU_PID=""
HTTP_PID=""

cleanup() {
  [ -n "$QEMU_PID" ] && kill "$QEMU_PID" 2>/dev/null
  [ -n "$HTTP_PID" ] && kill "$HTTP_PID" 2>/dev/null
  rm -f "$CON" "$QMP"
}
trap cleanup EXIT INT TERM

FULL_HMI=0
[ "$1" = "--full-hmi" ] && FULL_HMI=1

echo "== building agent =="
if [ ! -x "$PM/build/nac_menu_agent" ] || [ "$PM/agent/nac_menu_agent.c" -nt "$PM/build/nac_menu_agent" ]; then
  sh "$PM/build.sh" >/tmp/nac-menu-build.log 2>&1 || { tail -20 /tmp/nac-menu-build.log; exit 1; }
fi
echo "agent: $PM/build/nac_menu_agent ($(wc -c < "$PM/build/nac_menu_agent") bytes)"

echo "== staging www dir for guest wget =="
STAGE=/tmp/nac-menu-test-www
rm -rf "$STAGE"; mkdir -p "$STAGE"
cp -r "$PM/build/install/." "$STAGE/"
python3 -m http.server "$HTTP_PORT" --bind 127.0.0.1 --directory "$STAGE" >/tmp/nac-menu-http.log 2>&1 &
HTTP_PID=$!
sleep 1

echo "== launching QEMU sabrelite (RT emulator, snapshot=on) =="
rm -f "$CON" "$QMP"
qemu-system-arm -M sabrelite -accel tcg,thread=multi -smp 1 -m 1G \
  -device loader,addr=0x02098000,data=0x349,data-len=4 \
  -display none -monitor none \
  -chardev socket,id=con0,path=$CON,server=on,wait=off -serial chardev:con0 \
  -qmp unix:$QMP,server=on,wait=off \
  -nic user,model=imx.enet,hostfwd=tcp:127.0.0.1:$WS_PORT-:8765,hostfwd=tcp:127.0.0.1:$CTRL_PORT-:8766,hostfwd=tcp:127.0.0.1:$STREAM_PORT-:5555 \
  -device usb-tablet,bus=usb-bus.3 \
  -kernel $IMG/zImage -dtb $IMG/board-rt.dtb -initrd $RT/images/rt.cpio.gz \
  -append 'console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait rdinit=/bin/sh' \
  -drive file=$IMG/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on \
  -device sd-card,drive=nacroot,bus=sd-bus >/tmp/nac-test-qemu.log 2>&1 &
QEMU_PID=$!
echo "qemu pid $QEMU_PID; console=$CON qmp=$QMP"
echo "guest fetches the staged files via slirp from the host: http://10.0.2.2:$HTTP_PORT/"
sleep 2

FLAG=""
[ "$FULL_HMI" = "1" ] && FLAG="--full-hmi"
python3 "$PM/test/emu_driver.py" --console "$CON" --ws-port "$WS_PORT" --ctrl-port "$CTRL_PORT" \
  --www "http://10.0.2.2:$HTTP_PORT/" --qmp "$QMP" $FLAG
RC=$?
echo
if [ $RC -eq 0 ]; then
  echo "EMU TEST OK. For the visual pass: sh payload-menu/test_in_emulator.sh --full-hmi,"
  echo "then /usr/bin/python3 tools/rt_viewer.py --port 15555 --scale 2 and click the menu."
else
  echo "EMU TEST FAILED (rc=$RC) — see console output above; qemu log: /tmp/nac-test-qemu.log"
fi
exit $RC
