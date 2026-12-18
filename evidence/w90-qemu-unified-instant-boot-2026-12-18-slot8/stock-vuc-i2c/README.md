# Objective 2 — stock-lane proof on the unified QEMU (Slot 8)

Run: `run-stock-vuc-i2c.sh` (verbatim, in this directory), executed
2026-12-18 ~04:19–04:22 local on the owner Mac, gated slot 8
(`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`, gate log line
`qemu-gate: acquired slot 8 (pid 45357)` in `launcher.log`).

Binary: `/tmp/w90-qemu-unified/bin/qemu-system-arm` sha256
`8692bc878ea94f3ffeb9817966f986d6e2e89b4e30e08aefe66d9f6d7ccdc9fa`
(`qemu-sha256.txt`) — the unified build carrying BOTH `qemu-vuc-sync.patch`
and `imx-i2c-clean-nack.patch` (see `../binary-verification/README.md`).
Selected via `NAC_VUC_QEMU` (the `NAC_NATIVE_VUC_SYNC=1` contract in
`run-native-qemu.sh`) and `NAC_QEMU` (same path).

Lane: `tools/native_p0_witness.py --out witness --deadline 360
--click-x 109 --click-y 142` wrapping `run-native-qemu.sh --stock-os`, with
`NAC_NATIVE_VUC_SYNC=1 NAC_STOCK_VUC_PERSIST=1 NAC_STOCK_GAL_SHIM=1`
(+ the w88-peer wire knob set: GALCORE_STUB/LVDS/INPUT/MT_TOUCH,
HOME_PLUGIN/HOME_TRACE, VUC_WATCH, AEC/GAL traces) and
`NAC_VUC_PERSIST_DIR=$PWD/vuc-persist` so the staged persist image survives
the launcher's exit trap for post-exit inspection (`vuc-persist/mnt-wt.img`
+ `vuc-persist.cpio.gz` are still present after the run).

## Results

**1. VUC-sync non-regression — PROVEN (ProductLcSession=32).**
`witness/home-trace.local` (home-trace plugin, `NAC_STOCK_HOME_PLUGIN=1`)
records the complete LC-session chain on the unified binary, matching the
`evidence/w88-peer/wire` signature produced on the vuc-sync-only binary:

```
176 aec_producer event=onuser_event   ... verified=1 translated_match=1
177 aec_producer event=onuser_entry  ... verified=1 translated_match=1
178 aec_producer event=onuser_dispatch ... verified=1 translated_match=1
179 aec_producer event=session_write  ... r1=32
180 aec_producer event=product_pack   ... value=32
181 aec_producer event=nsm_set        ... r0=3 ... value=32
182 aec_producer event=nsm_result     ... r0=1 ... value=32
209 aec_producer event=lc_received    ... arg1=32 arg2=1
211 aec_producer event=lc_convert     ... arg1=32
212 aec_producer event=lc_signal      ... arg1=2
210/217 aec_producer event=lc_changed ... arg3=32
```

i.e. the ECSPI1 VUC peer still clocks the shipped ntw slave, the LC session
write completes, and the downstream NSM publication lands on
**ProductLcSession=32** — with the clean-NACK patch also compiled into the
same binary. (The `aec_reject site=... translated_match=0` rows are the
plugin's own control-site rejects, present in the w88-peer wire trace too.)

**2. Boot non-regression — PROVEN.** `witness/result.json`: phase `done`,
finalized, `NAC_FULLOS_REPORT_DONE` at wall 137.3 s (stage_timeline), gate
record slot=8, rootfs_integrity `sha_match=true`
(`6c83c8b1…87d` before and after; independently re-hashed in
`rootfs-sha256-before.txt` / `rootfs-sha256-after.txt`, identical),
`snapshot=on` drive verified in the observed QEMU argv. Witness verdict
`pass=false` with rendering `frame-dimensions` / input `no-claim` — the same
honest no-claim as the w88-peer wire run; rendering/input acceptance is NOT
claimed here and is not part of this objective.

**3. I2C-1 clean-NACK — NOT EXERCISED in this lane (honest no-claim).**
`witness/console.log` (3,373 lines, full boot to REPORT_DONE) contains
**0** `i2c i2c-1: Timeout!` lines — but also **0** `addr:21` probe lines and
0 `adv7182` lines: in this pure `--stock-os` lane the shipped
`adv7182_tvin.ko` capture module (loaded from
`/etc/modules-load.d/00-modules.conf` when the capture stack starts) never
probed the absent addr 0x21 device within the boot, so the NACK path was
never exercised here. The reference consoles that DO show the probes
(`evidence/carplay-stock-1/console.log`: 29 timeouts; 
`evidence/native-stock-os-2026-12-12-slot2/console.log`: 29;
`evidence/p0-stock-mac7/console.log`: 29;
`evidence/w88-carplay-s3-2026-12-18-slot4/boot/console.log`: 29, probes at
guest 37–138 s) are combined/full-OS lanes whose capture stack starts. The
discriminating observation for the clean-NACK claim is therefore taken from
the combined-lane runs of this same wave (Objective 3b/3c consoles, same
unified binary): see `../instant-smoke/` and `../bench-det-smp4/` and the
wave report.

**Cleanup.** Slot 8 lock released, no QEMU process of this run remains
(verified by `ps` after exit; sibling slots 1/2/5/7 were never touched),
rootfs SHA-256 identical before/after, persist image left in
`vuc-persist/` for inspection.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
