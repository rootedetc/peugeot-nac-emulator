# usb-overflow-static — offline parity evidence for the QEMU malicious-USB lane

**Session:** vibe-cloud, 2026-11-27 · **Task:** T-EXPLOIT-1/T-EXPLOIT-2
(static/offline half) · **Runtime:** none — QEMU not available in this
sandbox; all observations below are static and reproducible offline.

## Commands (exact)

```sh
IMG=firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
M=/lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56
debugfs -R "dump $M/kernel/drivers/usb/serial/usbserial.ko /tmp/nacre/usbserial.ko" $IMG
debugfs -R "dump $M/kernel/drivers/usb/serial/pl2303.ko    /tmp/nacre/pl2303.ko"    $IMG
sha256sum /tmp/nacre/*.ko
nm /tmp/nacre/usbserial.ko | grep usb_serial_probe   # -> 00000d0c t usb_serial_probe
python3 - <<'EOF'   # capstone 5.0.7 (pip --user, ad hoc; not added to requirements)
from capstone import *
text = open('/tmp/nacre/usbserial.ko','rb').read()[0x34:0x34+0x28ac]  # .text
md = Cs(CS_ARCH_ARM, CS_MODE_ARM|CS_MODE_LITTLE_ENDIAN)
for start,n in ((0xd0c,0x30),(0xec4,0x20),(0x16f0,0x24)):
    for i in md.disasm(text[start:start+n], start):
        print(f"  {i.address:#06x}  {i.mnemonic:8s} {i.op_str}")
EOF
```

## Observed output (selected)

```
529eb48b88df2dfc138aa6db04d5c13a8c0f200473d8f25812d1aad29053b288  pl2303.ko
827f0d08faafb8345a89ed79705c9824d7f2d228bb7575879ae15fcaa69ce1c5  usbserial.ko
00000d0c t usb_serial_probe

== probe prologue 0xd0c ==
  0x0d0c  push     {r4, r5, r6, r7, r8, sb, sl, fp, lr}
  0x0d10  sub      sp, sp, #0xac
  ...
== store region 0xed4 ==
  0x0ec8  add      sb, sp, #0xa8
  0x0ecc  add      r0, sb, fp, lsl #2
  0x0ed0  add      fp, fp, #1
  0x0ed4  str      r3, [r0, #-0x40]
== epilogue 0x1700 ==
  0x1700  add      sp, sp, #0xac
  0x1704  pop      {r4, r5, r6, r7, r8, sb, sl, fp, pc}
```

## Conclusions (observation → inference)

- Observation: the shipped rootfs's `usb_serial_probe` frame is identical to
  the offsets documented in `repos/psa-nac-usbserial-overflow/README.md` for
  the car's own `usbserial.ko`: 9-reg push, `sub sp,#172`, bulk-in store at
  `sp+104+4i` (0xa8−0x40), epilogue popping `pc` at `0x1700`.
- Inference: `bulk_in[17]` → saved `r4`, `bulk_in[25]` → saved `lr`, i.e. the
  lab blob (`R4_CHUNK=17`, hijack 25, `ldr pc,[r4,#0x180]`) applies unchanged
  to the module the emulator guest loads.
- Observation: `pl2303.ko` exists alongside it; kernel config
  (`lab/car.config`) has `CONFIG_USB_CHIPIDEA_HOST=y`, `CONFIG_USB_SERIAL=m`.
- Observation: blob outputs of `tools/gen_usb_overflow_blob.py` (marker /
  umh-probe presets, shipped-kernel UMH address 0x8003e7c0) pass the
  kernel-walker parity checks (`tests/test_usb_overflow_blob.py`, 8 tests,
  OK, run via `sh tools/check_host.sh`).
- NOT verified here: any runtime enumeration, the zImage↔vmlinux helper
  address in the running guest, and compilation of the QEMU device model
  (no QEMU sources/toolchain in the sandbox). Runtime verification pending
  for the local agent — see `notes/USB-OVERFLOW-EMU-RUNBOOK.md`.

Also observed (config presence, supporting preconditions):
`board-rt.dtb` contains `usb@02184000` .. `usb@02184600` + `usbmisc@02184800`
nodes; upstream QEMU `hw/arm/fsl-imx6.c` instantiates four chipidea USB
controllers (buses `usb-bus.0..3`).
