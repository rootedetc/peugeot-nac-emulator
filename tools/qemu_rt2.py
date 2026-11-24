#!/usr/bin/env python3
"""Launch the real-time NAC emulation:
QEMU sabrelite + board-rt.dtb (FEC on) + rt.cpio.gz overlay + slirp NIC,
drives enter-guest.sh -> rt-start.sh, then keeps QEMU alive for rt_viewer.py.
Console and QMP sockets are left on /tmp/nac-console.sock and /tmp/nac-qmp.sock.
"""
import subprocess, socket, os, time, sys
from pathlib import Path
GDB_PORT = os.environ.get("GDB_PORT", "1235")

ROOT = str(Path(__file__).resolve().parents[1])
FW = ROOT + "/firmware/w4-44.07.33.32/emulator"
IMG = FW + "/images"
RT = ROOT + "/emulator-rt"
SOCK_CONSOLE = "/tmp/nac-console.sock"
SOCK_QMP = "/tmp/nac-qmp.sock"
for s in (SOCK_CONSOLE, SOCK_QMP):
    try: os.unlink(s)
    except FileNotFoundError: pass

cmd = [
    "qemu-system-arm", "-M", "sabrelite", "-accel", "tcg,thread=multi", "-smp", "1", "-m", "1G",
    "-device", "loader,addr=0x02098000,data=0x349,data-len=4",
    "-display", "none", "-monitor", "none",
    "-nic", "user,model=imx.enet",
    "-qmp", f"unix:{SOCK_QMP},server=on,wait=off",
    "-serial", "stdio",
]
if os.environ.get("QEMU_INT_LOG"):
    cmd += ["-d", "int", "-D", os.environ["QEMU_INT_LOG"]]
cmd += [
    "-device", "usb-tablet,bus=usb-bus.3",
    "-kernel", IMG + "/zImage",
    "-dtb", IMG + "/board-rt.dtb",
    "-initrd", RT + "/images/rt.cpio.gz",
    "-append", "console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait rdinit=/bin/sh",
    "-drive", f"file={IMG}/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on",
    "-device", "sd-card,drive=nacroot,bus=sd-bus",
]
errf = open("/tmp/nac-rt-qemu-err.log", "wb")
p = subprocess.Popen(cmd, cwd=FW, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errf)
print("QEMU pid", p.pid, flush=True)

import threading
cbuf = b""
logf = open("/tmp/nac-rt-console.log", "wb")
import os as _os
def reader():
    global cbuf
    fd = p.stdout.fileno()
    while True:
        d = _os.read(fd, 65536)
        if not d: break
        cbuf += d
        logf.write(d); logf.flush()
threading.Thread(target=reader, daemon=True).start()
time.sleep(2)

def drain():
    time.sleep(0.2)  # let the reader thread accumulate
def send(s, delay=0.04):
    for ch in s:
        p.stdin.write(ch.encode()); p.stdin.flush(); time.sleep(delay)
    time.sleep(0.3)
def wait_for(marker, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(1)
        if marker.encode() in cbuf:
            print("saw:", marker, flush=True)
            return True
    return False

print("waiting for initramfs shell...", flush=True)
wait_for("# ", timeout=300)
drain()
send("export PATH=/bin:/sbin:/usr/bin:/usr/sbin; echo ---NAC---; /bin/ls / ; echo ---NAC2---; /bin/ls /nac 2>&1 | /bin/head -20; echo ---END---\n")
wait_for("---END---", timeout=60)
drain()
entry = os.environ.get("NAC_GUEST_ENTRY", "rt-start.sh")
w = os.environ.get("NAC_RT_W", "")
h = os.environ.get("NAC_RT_H", "")
port = os.environ.get("NAC_RT_PORT", "")
env = f"NAC_GUEST_ENTRY={entry}"
if w: env += f" NAC_RT_W={w}"
if h: env += f" NAC_RT_H={h}"
if port: env += f" NAC_RT_PORT={port}"
send(f"{env} /bin/sh /nac/enter-guest.sh\n")
print("enter-guest launched; HMI will start inside chroot. Watch for NAC_RT_* markers.", flush=True)
DIAG = ("chroot /mnt/root /bin/sh -c 'echo ===DIAG; "
        "tail -3 /tmp/nac-rt-hmi.log 2>&1; echo ===; "
        "tail -6 /tmp/nac-hmi-display.log 2>&1; echo ===; "
        "ps 2>/dev/null | grep -a HMI | head -3; echo ===; "
        "tail -3 /tmp/nac-hmi-master.log 2>&1; echo ===; "
        "dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>&1 | tail -2; "
        "dmesg 2>/dev/null | tail -40; "
        "/bin/busybox tail -25 /tmp/nac-lddebug.log 2>&1; "
        "echo ===DIAG-END'\n")
last_diag = [0.0]
print("Viewer: /usr/bin/python3 tools/rt_viewer.py --port 5555 --scale 2", flush=True)
print("Console: /tmp/nac-console.sock  QMP: /tmp/nac-qmp.sock", flush=True)
# keep printing new console output so the log stays visible in the job
try:
    while True:
        time.sleep(2)
        now = time.time()
        if now - last_diag[0] > 45:
            last_diag[0] = now
            try: send(DIAG, delay=0.02)
            except Exception: pass
        out = cbuf.decode(errors="replace")
        for marker in ("NAC_ROOTFS_OK", "NAC_HMI_START_END", "NAC_RT_NET_READY", "NAC_RT_HMI_LAUNCH",
                       "NAC_RT_PBUFFER_CREATED", "NAC_RT_STREAM_CONNECTED", "NAC_RT_HMI_EXIT",
                       "NAC_RT_MASTER_TIMEOUT", "NAC_RT_XVFB_FAILED", "NAC_EGL_SWAP_CAPTURE"):
            if marker in out:
                print("[guest]", marker, flush=True)
                cbuf = b""
                break
except KeyboardInterrupt:
    p.kill()
