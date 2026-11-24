#!/usr/bin/env python3
"""Visible QEMU demo: cocoa window + QMP screendumps + serial transcript file."""
import subprocess, time, socket, json, os, sys
from pathlib import Path

BASE = str(Path(__file__).resolve().parents[1] / "firmware/w4-44.07.33.32/emulator")
IMG = os.path.join(BASE, "images")
FRAMES = os.path.join(BASE, "emu-frames")
os.makedirs(FRAMES, exist_ok=True)
LOG = os.path.join(BASE, "boot-demo.log")
QMP = os.path.join(BASE, "qmp.sock")
try: os.unlink(QMP)
except FileNotFoundError: pass

cmd = [
    "qemu-system-arm", "-M", "sabrelite", "-accel", "tcg,thread=multi",
    "-smp", "1", "-m", "1G",
    "-device", "loader,addr=0x02098000,data=0x349,data-len=4",
    "-display", "cocoa", "-monitor", "none", "-nic", "none",
    "-kernel", os.path.join(IMG, "zImage"),
    "-dtb", os.path.join(IMG, "board-headless.dtb"),
    "-initrd", os.path.join(IMG, "earlyaudio-dynamic-emmc.cpio"),
    "-append", "console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait init=/bin/sh",
    "-drive", f"file={IMG}/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on",
    "-device", "sd-card,drive=nacroot,bus=sd-bus",
    "-serial", "stdio",
    "-qmp", f"unix:{QMP},server=on,wait=off",
]
logf = open(LOG, "wb")
p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=logf, stderr=subprocess.STDOUT, cwd=BASE)
print("QEMU started (cocoa window should appear); booting...", flush=True)

def send(s, delay=0.04):
    for ch in s:
        try:
            p.stdin.write(ch.encode()); p.stdin.flush()
        except BrokenPipeError:
            return
        time.sleep(delay)
    time.sleep(0.3)

def wait_for(marker, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(1)
        if os.path.exists(LOG):
            with open(LOG, "rb") as f:
                if marker.encode() in f.read():
                    return True
    return False

def screendump(path):
    try:
        s = socket.socket(socket.AF_UNIX); s.connect(QMP)
        f = s.makefile("rwb")
        f.readline()
        def q(c):
            f.write((json.dumps({"execute": c})+"\n").encode()); f.flush()
            while True:
                d = json.loads(f.readline())
                if "return" in d or "error" in d: return d
        q("qmp_capabilities")
        q({"execute": "screendump", "arguments": {"filename": path}})
        print("screendump ->", path, flush=True)
        s.close()
    except Exception as e:
        print("screendump failed:", e, flush=True)

wait_for("# ", timeout=300)
time.sleep(2)
screendump(os.path.join(FRAMES, "boot-shell.png"))
for c in ["echo ===EMU-DEMO===\n", "uname -a\n", "id\n", "head -2 /etc/passwd\n",
          "ls /lib/modules/*/kernel/drivers/usb/serial/\n",
          "insmod /lib/modules/*/kernel/drivers/usb/serial/usbserial.ko && echo INSMOD_USB_SERIAL_OK\n",
          "insmod /lib/modules/*/kernel/drivers/usb/serial/pl2303.ko && echo INSMOD_PL2303_OK\n",
          "cat /proc/modules | grep -E 'usbserial|pl2303'\n", "echo ===END===\n"]:
    send(c); time.sleep(2)
screendump(os.path.join(FRAMES, "boot-after-insmod.png"))
send("poweroff -f\n")
time.sleep(5)
try: p.kill()
except Exception: pass
logf.close()
with open(LOG, "rb") as f:
    data = f.read()
i = data.find(b"===EMU-DEMO===")
print("---- serial transcript (from marker) ----")
print(data[i:i+2500].decode(errors="replace") if i >= 0 else data[-2500:].decode(errors="replace"))
