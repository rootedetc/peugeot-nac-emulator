# W84-factorial — NSM × Settings on the W84 base, slot 4 (2026-12-15)

Sequential gated runs testing the experiment proposed in
`notes/re/w83-home-prereq-loading-to-home-2026-12-15.md` (commit `943aebf5`).
Base for all arms: `e2d6727e` = `943aebf5` + the four W84 FILTER_DAMAGE files
taken verbatim from `464541b4` on `rootedetc/w84-contract`
(`emulator-rt/guest-src/nac_gal_soft2d.c`, `tools/build_gal_shim_overlay.py`,
`tests/test_nac_gal_soft2d.c`, `tests/test_native_gal_shim.py`; offline tests
72/72 OK before running). Experimental mode 1
(`NAC_STOCK_GAL_FILTER_DAMAGE=1`) was used only as a visibility aid so centre
content is not lost to the known page-1 clip defect; it is not a proposed
default and no stock GAL semantics are claimed for it.

Safety: `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Every run: `sh tools/qemu_gate.sh`,
`NAC_QEMU_SLOTS=10`, `NAC_QEMU_SLOT_PREF=4` (slot 4 acquired in all arms,
verified in each `launcher.log`), live argv `snapshot=on`, rootfs
`6c83c8b1…fd` sha256 before **and** after each run (match in all arms),
witness cleanup `verified_no_descendants=true`, slot-4 lock free after each
run. Raw frames/logs remain in local tmp dirs (paths in `summary.json`);
this directory holds only the sanitized summary.

Concurrency note: `NAC_QEMU_MAX_HOST_SLOTS=3` cannot be combined with
`SLOT_PREF=4` — the gate clamps the preference to the cap
(`tools/qemu_gate.sh` lines 51–55 and 183), which would silently move the
run to slot 3. The ≤3-QEMU bound was therefore enforced by sequential
dispatch plus a pre-run process count: observed totals were 2 QEMUs during
A0 (one other worker's guest on another slot) and 1 (ours alone) for
A1/A2/A3/A0b starts. A0's pre-run `prepare_rt` substring count was 1 with no
identifiable build process (all other arms 0; A0b under a clean count
replicates A0 exactly, so A0 stands). No `prepare_rt` build was started by
this lane.

Interrupted attempt (disclosed): the first A2 attempt was interrupted by
SIGTERM before post-click frames; its orphaned QEMU was terminated by this
lane, the slot lock was free and the rootfs hash unchanged afterwards. That
partial directory is excluded; the recorded A2 arm is the clean rerun.

## Factor independence (verified before running, no fabricated state)

- `run-native-qemu.sh` validates/exports `NAC_STOCK_NSM_ADVANCE` and
  `NAC_STOCK_SETTINGS_START` independently (separate case checks);
  `tools/build_gal_shim_overlay.py` passes each to the broker drop-in only
  when `=1`.
- NSM arm = the guarded stock-home.sh advance: read mode/state, set only if
  needed, steps 2→3→4→5 each read back (`NAC_STOCK_NSM_FULLY_OPERATIONAL=1`
  in A1/A3). No NodeState forcing beyond that existing opt-in.
- Settings arm = broker.sh queued start of the stock
  `ovip-sys-hmi-settings.service` when `SettingsHMI` is unowned
  (`NAC_STOCK_SETTINGS=queued owner=1 waits=2` in A2/A3); under
  `NAC_STOCK_FOREGROUND=1` which the lane sets. No persistence writes,
  `NAC_STOCK_VUC_PERSIST=0` in all arms.

## Results (per-arm detail in `summary.json`)

Constant in all arms: `home_bus signals=2`, two
`CCarouselHandler::sltInputCommandReceived((32,0,178),…)` DLT entries,
`requestShow(HMI_2115/MenuPopup…)` count **0**, zero DLT hits for
`UserOn` / `applicationStarted` / `closeLoadingPanel` /
`loadingPanelWasHidden` / `triggerCachedKey` (see limitation below).

| Arm | NSM final | Settings | First HOME → centre screen `SR_SHOWN_FOCUSED` | Centre RGB pre→post | Witness |
|---|---|---|---|---|---|
| A0 | 2 (skipped) | skipped | `ONOFF_0017_ModuleIsCharging.qml` (+1 `sltShowLoadingPanel`) | 14112 → 7175 | pass (P0 input causal) |
| A1 | **5** (FULLY_OPERATIONAL) | skipped | `ONOFF_0017_ModuleIsCharging.qml` (+1 `sltShowLoadingPanel`) | 14112 → 7175 | pass |
| A2 | 2 (skipped) | queued owner=1 | `SETTINGS_0003SkinLogic.qml` (no loading panel) | 34912 → 7175 (post-1 transient 0) | pass |
| A3 | **5** | queued owner=1 | `SETTINGS_0003SkinLogic.qml` (no loading panel) | 0 → 7175 (see limitation) | **fail** (input no-claim) |
| A0b | 2 (skipped) | skipped | `ONOFF_0017_ModuleIsCharging.qml` (+1 `sltShowLoadingPanel`) | 14112 → 7175 | pass |

Visual check of captured PNGs: A0/A1/A0b pre frames are the stock
“LOADING… / The module is loading.” dialog (14,112 px); A2 pre frames are
the real stock Settings OPTIONS/Profile screen (34,912 px); post frames in
all arms are Notification Center “Empty list” (7,175 px). No arm shows six
carousel tiles in any frame. `pass=true` above is the P0 witness
(compositing + causal input), **not** carousel acceptance.

## Exact distinctions

1. **NSM factor works but changes nothing observable.** A1 vs A0/A0b are
   identical in DLT outcome and centre counts despite verified
   BaseRunning(2)→FullyOperational(5). H-signal in its “NSM state prevents
   carousel” form is refuted as a sufficient explanation at this boundary.
2. **Settings factor works and changes the first-HOME outcome.** With
   Settings prestarted/owned, first HOME leads (~6 s later, token delay as
   in W83) to `SETTINGS_0003SkinLogic.qml` shown-focused instead of the
   ONOFF loading panel, and `sltShowLoadingPanel` disappears. H-settings is
   supported for *panel/fallback choice*, not for carousel appearance.
3. **No interaction.** A3 (both on) upstream outcome equals A2; the
   both-prerequisites hypothesis is refuted within this harness.
4. **Second HOME never produces a centre show** in any arm (handler entry
   only). The single centre show after first HOME is whichever non-carousel
   screen the fallback/loading path selects.
5. Remaining blocker is therefore downstream of both factors: the carousel
   handler's UserOn gate (`this[0x54]`, set only via
   `applicationStarted→onEnterUserOnState`) and/or the Launcher routing that
   presents exactly one fallback screen. Published DLT cannot see `+0x54`;
   the next discriminator needs handler-internal observation of that byte /
   the `requestShow(HMI_2115)` call site (home-trace-plugin style), not more
   NSM/Settings variation.

## Limitations

- DLT absence is weak evidence: the guest observer retains bounded rows per
  category (A0: matches=99 shown=52), and `UserOn`/`applicationStarted`/
  `triggerCachedKey` may simply not be logged at this verbosity. Raw
  console grep was also zero for those strings, but internal execution
  without a log line cannot be excluded.
- Frame centre counts can false-negative under mode 1: A3 pre/control/probe
  centre is 0 on page 0 (`CUR_BUF=0x45700000`, bounded markers 45 vs 60–62
  in A1/A2) while DLT proves `SETTINGS_0003` was shown focused. DLT
  `SR_SHOWN_FOCUSED` is the upstream truth; frames are the visibility check.
  A3's witness `pass=false` (input no-claim) reflects that black-centre
  baseline, not a crash (`failed_units=[]`, report completed).
- Timing was uncontrolled (guest-clock DLT ticks differ per arm; A0/A0b
  replicate exactly, including frame totals). Single run per arm except A0.
- Mode 1 remains an experimental diagnostic with page-dependent artefacts
  (bounded counts 29–62 across arms); strict/default clipping would black
  the centre regardless of upstream state (W84 control).
- Other workers' QEMUs shared the host during A0 (and possibly late A0b);
  total concurrency stayed ≤2.

Raw dirs (local only, hashes in `summary.json`): A0
`/tmp/w84fact-a0.tkZNOq`, A1 `/tmp/w84fact-a1.RwXk8R`, A2
`/tmp/w84fact-a2.FCpb4L`, A3 `/tmp/w84fact-a3.PuZHdJ`, A0b
`/tmp/w84fact-a0b.u20HrO`.
