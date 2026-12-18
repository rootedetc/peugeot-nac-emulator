# Live I2C-1 clean-NACK evidence (Slot 8, unified binary)

Two experiments, both gated slot 8, rootfs-sd.img sha256 identical
before/after in every run, no QEMU left running, sibling slots untouched.

## 1. `unified/` vs `control-vuc-only/` — plain native stock lane (negative result, lane-limited)

`run-i2c-ab.sh` ran `tools/native_qemu_smoke.py --stock-os --deadline 180`
(headless plain `run-native-qemu.sh --stock-os`) twice, differing ONLY in the
binary selected via `NAC_NATIVE_VUC_SYNC=1 NAC_VUC_QEMU=`:

| run | binary | addr:21 lines | "i2c i2c-1: Timeout!" | adv7182 lines |
|---|---|---|---|---|
| `unified/` | `/tmp/w90-qemu-unified/bin/qemu-system-arm` (vuc-sync + clean-nack) | 0 | 0 | 0 |
| `control-vuc-only/` | `$HOME/nac-qemu-native-vuc/qemu-system-arm` (vuc-sync only) | 0 | 0 | 0 |

Both consoles register only `i2c-0 @ 021A0000` and `i2c-2 @ 021A8000`:
**`i2c@021a4000` (the adv7182 bus) does not register at all** in this lane,
for either binary. Reason: `tools/native-lcdif.dtsi` (commit `45ec615e`,
2026-12-12) deliberately sets `status = "disabled"` on
`/soc/aips-bus@02100000/i2c@021a4000` in the composed dtb — the repo already
solved the native-lane i2c-1 boot crawl at the device-tree level ("QEMU has
no camera/peripheral I2C slaves behind i2c1 … each probe stalls … so systemd
boots crawl"). The 2026-12-12 reference
(`evidence/native-stock-os-2026-12-12-slot2/console.log`, 29 timeouts,
i2c-1 @ 021A4000 registered) predates that change. Conclusion: the plain
native lane **cannot** exercise the NACK path with any binary — a lane
property, not a binary property. (Both runs exited 1 = the smoke tool's
bounded-deadline exit; rootfs sha identical before/after in both.)

The same dtb limit applies to the Objective 2 witness run
(`../stock-vuc-i2c/`): its console likewise never probed addr:21.

## 2. `carplay-s3-unified/` — full-OS lane that reaches the probe (positive result)

`run-i2c-carplay-s3.sh` re-ran the exact witness lane of
`evidence/w88-carplay-s3-2026-12-18-slot4` (which probed addr:21 at guest
37–138 s TODAY 00:38 with **29** "i2c i2c-1: Timeout!" on the stock homebrew
QEMU `/opt/homebrew/bin/qemu-system-arm`, see its `boot/qemu-argv.txt`),
changing only the binary (`NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm`),
the slot (8 vs 4) and SMP (2 vs 1, host-load courtesy; i2c behavior is
SMP-independent). This lane boots the UNMODIFIED `board-rt.dtb`, so
`i2c-1 @ 021A4000` registers (verified in this wave's smoke/bench consoles
too) and the shipped `adv7182_tvin.ko` probe runs.

Observed in `carplay-s3-unified/witness/boot/console.log` (verbatim lines in
`probe-lines.txt`, console preserved as `console.log`):

```
[   16.688934] adv7182 1-0021: allways-powered setting is not found
[   16.726501] i2c i2c-1: i2c_imx_check_bus i2c_imx_xfer start 00000001 SCL:0 & SDA:0
[   16.726920] i2c i2c-1: i2c_imx_check_bus msg 1/1 W addr:21, flags 0000 len:  2 done:  0
[   16.732127] i2c i2c-1: i2c_imx_check_bus i2c_imx_xfer end FFFFFFFB SCL:0 & SDA:0
[   16.732464] i2c i2c-1: i2c_imx_check_bus msg 1/1 W addr:21, flags 0000 len:  2 done:  0
```

* The absent slave at addr 0x21 **is probed** (2 `addr:21` transfer lines,
  1 `adv7182` probe line) — the NACK path is genuinely exercised.
* Each transfer completes in **~5.6 ms** (xfer start 16.726501 → end
  16.732127, status `FFFFFFFB` = error) instead of stalling ~3.6–4.8 s to a
  timeout: **0 "i2c i2c-1: Timeout!" lines** in the whole console, vs 29 in
  every stock-binary reference (`evidence/carplay-stock-1/console.log`,
  `evidence/native-stock-os-2026-12-12-slot2/console.log`,
  `evidence/p0-stock-mac7/console.log`,
  `evidence/w88-carplay-s3-2026-12-18-slot4/boot/console.log`).
* The boot proceeds normally past the probe (sound/SSI mapping continues at
  16.78 s) — no multi-second stall.

Honest notes: the fast-fail changes the driver's retry behavior, so fewer
probe attempts appear than in the stock references (which retried through
each multi-second timeout); the kernel log goes quiet after guest ~43 s
(loglevel), so any later probes would not print. The claim is exactly what
the console shows: probes exercised, each NACK completed via the raised
interrupt in milliseconds, zero timeout stalls.

**Run outcome** (`carplay-s3-unified/witness/summary.json`): `boot_rc: 0`
(full boot completed, `NAC_FULLOS_REPORT_DONE` present in the console),
`rootfs_sha_match: true`, DIPO seed `ok: true` (15 RCT copies, PAS owned),
`owned_interface: false` / `pass: false` — the lane's standing open CarPlay
S3 ownership problem, identical to the reference run's verdict
("reproduced and diagnosed, not fixed"); it is not a regression from this
binary and not part of this wave's claims. Final probe counts
(`probe-counts.txt`): `addr21=2 timeouts=0 adv7182=1` over the 2,341-line
console. Witness exit 1 reflects `pass: false` above, not a boot failure.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
