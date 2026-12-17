# W88 P0-1 + P0-3 combined: genuine native_p0_witness pass on Slot 1

Base: branch `rootedetc/w88-vuc-rtp-useron` rebased onto `dev` `0ee1d5a3`
(P0-3 `/dev/persist` + `Data-mnt-wt` + `REPORT_DONE` fix). Run on the owner
Mac, gated Slot 1 only (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`), QEMU
`snapshot=on`. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware, QML, GAL or witness changes;
`tools/native_p0_witness.py` is byte-identical to the prior runs (witness
SHA-256 `b4447b6dacc0ada7f6796a2ecf5f37be2b3463d34a04138bf5249667a0fb8a73`).

## Result

`run2/witness/result.json`: **pass=true**, exit 0.

- `rendering.verdict="p0-genuine-compositing"`, `frames_exact_dims=true`,
  `frames_lit=true`, `unexpected_failed_units=[]`, `missing_evidence=[]`,
  `snapshot_observed=true`, `dispmgr_sustained=true`,
  `com.contiautomotive.DisplayManager` owned, `multi-user.target` active.
- `input.verdict="causal"` (`sustained-causal`): QMP `usb-tablet` click at
  (109, 142) — the lit stock left-sidebar menu icon, baseline pixel
  (237, 237, 255), `on_content=true` — opened the stock menu list
  (post-click frames show the "24/11/2026" / "Empty list" view instead of
  the LOADING panel). `post_click_min_px=20988` > `max(20000, 3*0)`;
  per-frame diffs vs the no-click controls `[34631, 55619, 20988]`;
  animation floor 0. Real touch delivery: `NAC_MT_TOUCH_EMIT` press+release
  in the console.
- `rootfs_integrity.verified=true`: `rootfs-sd.img` SHA-256
  `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
  before AND after; observed drive `id=nacroot`, `format=raw`,
  `snapshot=on`, one `sd-card` attached, `matching_drive_count=1` (the
  opt-in persist drive resolves and is correctly NOT the rootfs drive).
- `cleanup.verified_no_descendants=true`; externally re-checked: 0 Slot 1
  QEMU processes, 0 Slot 1 gate locks after exit.
- P0-3 active: `vuc_persist.present=true`, `ready=true`
  (`NAC_VUC_PERSIST_READY`, `/Data/mnt-wt` mounted, `/run/data_mnt_wt_mounted`
  published, `ntw.ko` loaded, `/dev/vuc_key` + `/dev/vuc_can` ready).
- P0-1 active: `NAC_NATIVE_VUC_SYNC=1` with the VUC-synced QEMU
  (`$HOME/nac-qemu-native-vuc/qemu-system-arm`, SHA-256
  `768e7664a0b6baa3df5dc547ec2d73a2f155ca052a0b0960cba4ea638e30a099`,
  reproduced from `tools/patches/qemu-vuc-sync.patch` via
  `tools/build_qemu_native.sh`); 9 `VUC ECSPI1` peer-clock lines in the
  console. `NAC_VUC_LATE_HOME` was NOT needed: the w87-proven env
  (`NAC_STOCK_HOME_RETRY=1`) already settles the screen before the input
  window.

## Why the prior runs were "no-claim" and what changed

The earlier `w88-follow` runs clicked (550, 110) / (570, 255), which sample
black field on the post-report screen; the witness honestly records
`no-claim` (empty click target). The w87 runs (2026-12-16) had already
proven (109, 142) — the lit sidebar menu icon — causal on this lane; this
task re-proves it with P0-1 + P0-3 combined.

`run1` (same env, persist image inside the launcher `$tmp`) reached
`input.verdict="causal"` (34,631 px min) but `rendering.verdict=
"rootfs-integrity-not-verified"`: the launcher exit trap deleted the
persist drive image before the witness's post-exit argv re-inspection, which
correctly fails closed on unresolvable drives. Fixed on the launcher side
only — opt-in `NAC_VUC_PERSIST_DIR` in `tools/native_vuc_persist_hook.sh`
moves the staging dir out of `$tmp` (default unchanged; new test in
`tests/test_stock_persist_vuc.py`). `run2` sets
`NAC_VUC_PERSIST_DIR=/tmp/nac-vuc-persist-w88-p0-run2` and passes.

Also fixed (step 3 of the task): `run-native-qemu.sh` now defaults
`NAC_NATIVE_VUC_SYNC=1` to the dedicated build destination
`$HOME/nac-qemu-native-vuc/qemu-system-arm` and fails closed with build
instructions when it is missing, instead of silently running the unpatched
stock binary. `NAC_NATIVE_VUC_SYNC=0` default path unchanged.

## Files

- `run.sh` — exact gated Slot 1 invocation for both runs.
- `run1/witness/result.json` — causal input, rootfs-integrity diagnosis.
- `run2/witness/result.json` — the pass (full field set).
- `run2/witness/pre-1.png`, `control-3.png`, `post-1.png`, `post-3.png` —
  baseline, last no-click control, and after-tap frames.
- Raw console logs, diag frames and `home-trace.local` remain untracked
  working-tree artifacts, per this branch's evidence convention.
