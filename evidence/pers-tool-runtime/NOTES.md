# pers-tool-runtime — guest runtime confirmation of pers_admin install tooling

Boot: stock initramfs shell lane (`init=/bin/sh`, root=/dev/mmcblk3,
snapshot=on), QEMU 7.2.0 (from-source build with the usb-nac-overflow
device model present but not attached for this probe).

## Observed (probe.txt)

- `persadmin_tool -h` runs and prints the exact help text recorded
  statically in `notes/re/rct-resource-install-schema.md`:
  VERSION 3.1.2.0 ("modified by IIE 20140331"), commands
  `backup recovery export import install userDataCopy userDataDelete
  restore convert`, user/seat numbers 1..4/-1, restore types
  FactoryDefault/ConfigDefault. → the T-RE-1 install-contract
  (`persadmin_tool -c install -p <tar.gz>`) is live-confirmed on the
  shipped rootfs.
- `swl-manager --help` prints nothing (DLT-only service; no CLI help) —
  the verifier must be observed via its service path/DLT, not a help flag.
- `/media/sd` and `/media/nav` do not exist in the bare shell lane
  (update-package entry dirs appear only when mounted) — T-VERIFY-1's
  runtime half must mount/point the tool at a crafted package path.

vehicle_tested=false, installable=false. QEMU terminated, none left
running.
