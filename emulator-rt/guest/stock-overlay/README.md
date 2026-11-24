# W5 full-OS stock-systemd lane (RAM-only overlay)

This directory is the **guest-side** half of the entire-OS lane. Nothing here
edits the stock rootfs: `tools/stock_full_boot.py` packs it into
`emulator-rt/images/rt-stock-full.cpio.gz` as `/nac-full/*`, and the lane's
`/init` (last cpio member) copies it into the initramfs `/run` tmpfs before the
firmware initramfs hand-off. The stock init moves `/run` into the new root, so
systemd sees:

```
/run/systemd/system/nac-full-os.target           selected with systemd.unit=
/run/systemd/system/nac-prepare.service          tmpfs roots + stock D-Bus
/run/systemd/system/nac-report.service|.timer    unit matrix + D-Bus owners
/run/systemd/system/nac-xvfb.service             only with --with-display
/run/systemd/system/nac-mocks.target             W2-W4 hook units
/run/systemd/system/<stock unit>.d/90-nac-qemu.conf
/run/systemd/system/<hardware unit> -> /dev/null masks
/run/nac-full/{prepare,report,xvfb}.sh
/run/nac-full/mocks/<hook>.sh
```

`mask.list` is the authoritative mask list. `variants/hmi-app-*.conf` holds the
two HMI ExecStart variants (offscreen default, Xvfb with `--with-display`).
