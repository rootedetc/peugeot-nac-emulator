#!/usr/bin/env python3
"""Drive the NAC QEMU boot: wait for shell prompt, send commands slowly, log serial."""
import subprocess, time, sys, os
from pathlib import Path

BASE = str(Path(__file__).resolve().parents[1] / "firmware/w4-44.07.33.32/emulator")
IMG = os.path.join(BASE, "images")
LOG = os.path.join(BASE, "boot2.log")

cmd = [
    "qemu-system-arm", "-M", "sabrelite", "-accel", "tcg,thread=multi",
    "-smp", "1", "-m", "1G",
    "-device", "loader,addr=0x02098000,data=0x349,data-len=4",
    "-display", "none", "-monitor", "none", "-nic", "none",
    "-kernel", os.path.join(IMG, "zImage"),
    "-dtb", os.path.join(IMG, "board-headless.dtb"),
    "-initrd", os.path.join(IMG, "earlyaudio-dynamic-emmc.cpio"),
    "-append", "console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait init=/bin/sh",
    "-drive", f"file={IMG}/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on",
    "-device", "sd-card,drive=nacroot,bus=sd-bus",
    "-serial", "stdio",
]

logf = open(LOG, "wb")
p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=logf, stderr=subprocess.STDOUT, cwd=BASE)

def send(s, delay=0.04):
    for ch in s:
        try:
            p.stdin.write(ch.encode()); p.stdin.flush()
        except BrokenPipeError:
            break
        time.sleep(delay)
    time.sleep(0.3)

def wait_for(marker, timeout=300):
    t0 = time.time()
    buf = b""
    while time.time() - t0 < timeout:
        time.sleep(1)
        try:
            with open(LOG, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            continue
        if marker.encode() in data:
            return True
    return False

print("waiting for boot...", flush=True)
if not wait_for("# ", timeout=240):
    # initramfs may print 'Starting' etc; try again with looser marker
    wait_for("sh", timeout=60)
time.sleep(2)
cmds = [
    "echo ===EMU-SHELL===\n",
    "uname -a\n",
    "cat /proc/cmdline\n",
    "id\n",
    "ls /\n",
    "head -2 /etc/passwd\n",
    "ls /lib/modules/*/kernel/drivers/usb/serial/\n",
    "ls /usr/bin | grep -iE 'hab|sem|swl|flash'\n",
    "cat /usr/share/ovip/ScreenManager/ScreenAreas.ini | head -20\n",
    "ls /home/root/\n",
    "insmod /lib/modules/*/kernel/drivers/usb/serial/usbserial.ko && echo INSMOD_USB_SERIAL_OK\n",
    "insmod /lib/modules/*/kernel/drivers/usb/serial/pl2303.ko && echo INSMOD_PL2303_OK\n",
    "ls /sys/bus/usb/drivers/ | grep -i serial\n",
    "cat /proc/modules | grep -iE 'usbserial|pl2303'\n",
    "echo ===END===\n",
    "poweroff -f\n",
]
for c in cmds:
    send(c)
    time.sleep(2)

time.sleep(5)
try:
    p.kill()
except Exception:
    pass
logf.close()
print("DONE", flush=True)
with open(LOG, "rb") as f:
    data = f.read()
i = data.find(b"===EMU-SHELL===")
print(data[i:i+3000].decode(errors="replace") if i >= 0 else data[-3000:].decode(errors="replace"))
