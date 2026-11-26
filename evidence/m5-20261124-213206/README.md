# M5 boot 1 — RAM overlay staging blocked by the initramfs busybox

This is the **first** W5 full-OS attempt (image sha256 prefix in `qemu-argv.txt`
is not recorded; the image was the first `rt-stock-full.cpio.gz`, before the
fix described below). It is kept as evidence for the exact failure, not as a
PASS.

Reached:

```
NAC_FULLOS_INITRD_ENTRY init=stock-overlay/init pid=1
NAC_FULLOS_INITRD_ROOT root=mmcblk3 init=/sbin/init
NAC_FULLOS_INITRD_ROOTFS mounted=1
NAC_FULLOS_STAGE_BEGIN pid=523
/nac-full/stage.sh: line 30: [: not found
/nac-full/stage.sh: line 65: syntax error: you disabled math support for $((arith)) syntax
Something went wrong. Dropping to a shell.
NAC_FULLOS_RESCUE_SHELL
```

Root cause: the firmware initramfs busybox is **minimal**. Its applet list is
`ash bash mkdir modprobe mount sed sh switch_root chroot rmmod sleep`; it has
no `[`, no `test` applet, no `cp/ln/rm/grep/ls/wc/chmod`, and no math support.
The W5 `stage.sh` used a normal shell. Fix in the next image:

* `stage.sh` calls the full **rootfs** busybox (`/mnt/root/bin/busybox`) for
  every non-builtin applet, exactly as the diagnostic `enter-guest.sh` already
  does (`/mnt/root/bin/busybox cp -r /nac ...`).
* `init` uses `/bin/busybox switch_root`.
* both scripts avoid `[ ... ]` and `$((...))`.

The corrected boot is the next `evidence/m5-<stamp>` directory. No firmware or
rootfs file was written: the failure happened before the `/etc/systemd/system`
bind mount and before switch_root.
