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
/run/systemd/system/<stock unit>.d/zz-nac-qemu.conf
/run/systemd/system/<hardware unit> -> /dev/null masks
/run/nac-full/{prepare,report,xvfb}.sh
/run/nac-full/startup-order.list
/run/nac-full/mocks/<hook>.sh
```

`mask.list` is the authoritative mask list. `variants/hmi-app-*.conf` holds the
two HMI ExecStart variants (offscreen default, Xvfb with `--with-display`).

## gal-shim/ (opt-in, not packed by default)

`gal-shim/` holds the opt-in `/dev/galcore` stub + software libGAL overlay
units for the stock wayland lane (`run-native-qemu.sh --stock-os` with
`NAC_STOCK_GALCORE_STUB=1` or `NAC_STOCK_GAL_SHIM=1`; option B of
`notes/re/winston-fbdev-design-2026-12-12.md`). The directory is not walked
by `tools/stock_full_boot.py`, so the default packed image stays
byte-identical; the units are appended by an extra RAM cpio built by
`tools/build_gal_shim_overlay.py`. Flags, rollback and opt-out are documented
in `gal-shim/README.md`.
`scripts/startup-order.list` is the guest-visible ordering contract: report.sh
checks every edge against the effective `systemctl show -p After`/`-p Before`
state and emits `NAC_FULLOS_ORDER` markers; `tools/stock_full_boot.py --check`
validates the same edges from the overlay files, and
`tools/stock_unit_order.py` reads recorded `units.tsv`/`console.txt` evidence.
