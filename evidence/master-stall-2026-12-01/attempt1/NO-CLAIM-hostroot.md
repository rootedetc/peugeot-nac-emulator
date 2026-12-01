# attempt1 — HOST-STATE aborted (no claim about the master)

`vehicle_tested=false`, `installable=false`.

2026-12-01, slot 2 (5655+), `run_f3_boot.sh attempt1`, `NAC_RT_SMP=2`, combined lane,
`NAC_RT_CRASH_PRELOAD=1`, SIX_BOOT_RETRIES=2. Started 20:14 UTC.

/nac/enter-guest.sh: line 16: /mnt/root/bin/busybox: not found
mount: mounting /dev on /mnt/root/dev failed: No such file or directory
mount: mounting /proc on /mnt/root/proc failed: No such file or directory
mount: mounting /sys on /mnt/root/sys failed: No such file or directory
mount: mounting tmpfs on /mnt/root/tmp failed: No such file or directory
mount: mounting tmpfs on /mnt/root/run failed: No such file or directory
/nac/enter-guest.sh: line 22: /mnt/root/bin/busybox: not found
/nac/enter-guest.sh: line 23: /mnt/root/bin/busybox: not found

GUEST_NEVER_ENTERED (no `NAC_ROOTFS_OK`, no [Errno 32] Broken pipe): the boot died while
mounting the SD rootfs — the host image was re-staged at 19:50 without a JBD2 journal.
Not a result for B8: the master guard never ran. QEMU stopped by me; gate lock released.
