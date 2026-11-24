#!/usr/bin/env python3
"""Boot the FULL NAC system (initramfs -> eMMC rootfs -> systemd) in QEMU, capture serial."""
import subprocess, time, os
from pathlib import Path

BASE = str(Path(__file__).resolve().parents[1] / "firmware/w4-44.07.33.32/emulator")
IMG = os.path.join(BASE, "images")
LOG = os.path.join(BASE, "boot-full.log")

cmd = [
    "qemu-system-arm", "-M", "sabrelite", "-accel", "tcg,thread=multi",
    "-smp", "1", "-m", "1G",
    "-device", "loader,addr=0x02098000,data=0x349,data-len=4",
    "-display", "none", "-monitor", "none", "-nic", "none",
    "-kernel", os.path.join(IMG, "zImage"),
    "-dtb", os.path.join(IMG, "board-headless.dtb"),
    "-initrd", os.path.join(IMG, "earlyaudio-dynamic-emmc.cpio"),
    "-append", "console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait",
    "-drive", f"file={IMG}/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on",
    "-device", "sd-card,drive=nacroot,bus=sd-bus",
    "-serial", "file:" + LOG,
]
p = subprocess.Popen(cmd, cwd=BASE)
print("full-system boot started; capturing serial to", LOG, flush=True)
# let it run ~6 minutes of TCG boot
t0 = time.time()
while time.time() - t0 < 360:
    time.sleep(5)
    if os.path.exists(LOG):
        with open(LOG, "rb") as f:
            d = f.read()
        if b"login:" in d or b"Started" in d and len(d) > 40000:
            pass
try:
    p.kill()
except Exception:
    pass
print("captured", os.path.getsize(LOG), "bytes", flush=True)
