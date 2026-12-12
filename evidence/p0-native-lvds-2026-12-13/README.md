# P0 native stock LVDS runs — sanitized evidence summaries (2026-12-13)

Four P0 stock-OS witness runs (`tools/native_p0_witness.py`, mode
`stock-os-p0`, headless QMP + `snapshot=on`), preserved here as SANITIZED
SUMMARIES ONLY — the raw consoles/PNGs stay in `/tmp` (not committed; no raw
logs in the repo). Every summary carries the witness + launcher SHA-256 the
run actually used, cross-checked against the commit under test.

vehicle_tested=false · installable=false · installability_verified=false ·
all runs `snapshot=on` · QEMU SIGTERMed and verified child-free at the end
of every run.

## Runs

| Summary | Run dir (source) | Commit | Launcher SHA-256 (match) | Outcome |
|---|---|---|---|---|
| `p0-lvds-slot3.json` | /tmp/w61-native-lvds-slot3 | fe7105cb | `28d8f237…` (yes) | no-report |
| `p0-lvds-repeat-slot3.json` | /tmp/w61-native-lvds-repeat-slot3 | fe7105cb | `28d8f237…` (yes) | no-report (reproduces run 1) |
| `p0-lvds-default-A-slot3.json` | /tmp/w61-lvds-default-slot3 | c5cf0eca | `08feaa35…` (yes) | no-report |
| `p0-lvds-off-B-slot4.json` | /tmp/w61-lvds-off-slot4 | c5cf0eca | `08feaa35…` (yes) | no-report |

Runs 1–2 are the native stock LVDS boots at fe7105cb; runs A/B are the
NAC_STOCK_LVDS default-vs-opt-out pair at c5cf0eca (A: LVDS platform match
default-on via the GAL lane; B: `NAC_STOCK_LVDS=0`). The witness assigned
**Slot 3 to both A and B** (B's Slot-4 preference was clamped by the gate;
the run dir keeps the requested name — gate slot assignment is not
persisted, recorded as orchestrator-reported).

## Shared outcome (all four runs)

- **Verdict `no-report`** (`report_timeout=true`, `pass=false`): the stock
  report never ran; last confirmed stage `NAC_FULLOS_HMI_ASSETS_DONE`.
  Root cause chain (independently reviewed, see below): `nac-report.service`
  is `After=nac-broker.service`; the broker's oneshot was still inside its
  240 s HMI-wait loop when the witness budget (90.6–110.9 s wall) SIGTERMed
  QEMU; the 240 s `nac-report.timer` fallback also never fired.
- **White fill, cause UNRESOLVED:** after the 640×480 boot splash
  (#aaaaaa-on-black) and two uniform black 1920×720 frames, every
  pre/control/post frame is a uniform **#ffffff** fill (1,382,400/1,382,400
  px non-black, exactly 1 distinct colour, zero UI content). Identical with
  LVDS on and off, so the fill is not the LVDS platform match; what writes
  it is unbound (c5cf0eca adds tracing for exactly this).
- **Input zero delta ≠ delivery:** the QMP click at (960,360) produced a
  **zero-pixel** frame delta (`post_click_min_px=0`, `causal=false`) in all
  runs — recorded as a separate fact from delivery, which stays
  **`no-claim`** (QMP accepted the event with no errors; whether it reached
  the guest HID stack is unproven). Notably the A/B flips the tablet's
  input index: with LVDS on, the Continental gesture devices take
  input0/1/2 and the tablet lands on input3 (`kernel_bind_input0=false`);
  with LVDS off the tablet is input0 (`kernel_bind_input0=true`).
- **A/B display-stack contrast:** with LVDS on, the stock stack gets much
  further — `/dev/lvds_ts` (char 10:57) and the `lvds_display_driver` module
  appear, DispMgrDaemon stays alive and watchdog-pinging (monotonic
  22.7→47.1 s) and `DisplayManager` is bus-owned from the second observer
  sample on. With LVDS off, `/dev/lvds_ts` never appears, DispMgr never
  pings (WatchdogTimestampMonotonic=0 in every sample) and
  `ovip-core-ssw-display-manager.service` enters failed state.
  `DisplayConfigurationService` stays unowned in every sample of every run.
- In all runs the HMI app unit (stock ExecStart `-platform wayland`, the W5
  substitutions skipped on GAL boots) enters failed state with `status=127`
  after its wayland client disconnects; the OnFailure enqueue fails with
  "Cannot assign requested address" (`recovery@` masked in this lane).
- The late (~90–110 s) witness readback finds no live
  winston/DispMgrDaemon/SurfaceManager processes in any run, while the early
  passive observer saw DispMgr alive — exit times/causes are not in the
  consoles (unknown).

## Readiness times

Per-run guest-kernel-second readiness tables (boot splash → initrd → rootfs
→ stage → bus → GAL stub/bind → HMI assets → broker) are in each JSON under
`readiness_times_guest_s`. They are lower bounds: each is the last kernel
timestamp before the marker, and the kernel goes quiet after ~25 s, so late
markers are unbounded above in these consoles. Repeat run 2 tracks run 1
within ~1–2 s per stage; the A/B pair likewise.

## Reviews carried out with this evidence (independent)

1. **Default/opt-out offline tests:** all green at c5cf0eca —
   `tests.test_native_gal_shim` 28/28 (includes the LVDS default-on,
   `NAC_STOCK_LVDS=0` opt-out and diag-keeps-LVDS-off pins),
   `tests.test_run_real_defaults` + `tests.test_stock_startup_order` +
   `tests.test_stock_masks` 50/50, `tools/stock_full_boot.py --check` PASS.
   `tools/test_qemu_rt3_stock.py` is 23/23 only with `NAC_RT_STREAM_PARK=0`
   in the environment (the fleet-brief default); without it the park
   hostfwd changes the pinned diagnostic argv — environment-sensitive, not
   a regression.
2. **report-service blocked prerequisites:** `nac-report.service`
   (`After=multi-user.target nac-prepare.service nac-broker.service`,
   `DefaultDependencies=no`) was blocked by `nac-broker.service`: the
   broker oneshot (`broker.sh`) never left its
   `NAC_FULLOS_BROKER_HMI_SECS` (default 240 s) wait loop because the HMI
   app died (status=127) and never owned its internal service — no
   `NAC_FULLOS_BROKER_HMI` line ever printed. multi-user.target and
   nac-prepare.service were reached/done in every run. The 240 s
   `nac-report.timer` fallback exceeds the witness budget, so the report
   could not have run inside these budgets even without the broker block.
   No fix applied here (review only).
