# Native P0 acceptance witness — `tools/native_p0_witness.py` (2026-12-12)

- Lane: `zeron/fleet-w61-witness` (w61), baseline `45ec615e`
- Method: **offline only** — witness tool + offline logic tests implemented and
  tested; no QEMU was run by this lane (the lead alone runs QEMU, integrates
  and pushes). `vehicle_tested=false`, `installable=false`,
  `installability_verified=false`.
- Read-only inspection of the preserved w60 tree `/tmp/nac-w59/w60-libgal-shim`
  (clean at `1739b164`; contains only the RE dumps `decomp/viv-shim/*` and the
  design note — no shim implementation, no uncommitted work).

## 1. Why a new witness (existing harness does not suffice)

`tools/native_qemu_smoke.py --stock-os` proves lit scanout pixels only. The
baseline `45ec615e` fb0 run (`evidence/native-stock-os-fb0-2026-12-12-slot2/`,
466,755 non-black px) is **bridge output**: the HMI presents through the fb0
`libNacStreamBridge.so` build (`NAC_NATIVE_FB_FRAME 1920x720` in its console)
while `wayland.service` is still masked in `stock-overlay/mask.list`,
`DispMgrDaemon pid=0`, `SurfaceManager pid=0`,
`com.contiautomotive.DisplayManager owner=0`. That run must never be counted
as the P0 acceptance. The three classes the P0 verdict must distinguish:

| Class | Distinguishing facts |
|---|---|
| splash / boot logo | lit pixels, static across a settle window, compositor not active |
| merely lit pixels | lit 1920x720 scanout but no compositor stack / no causal input response |
| bridge output | `NAC_NATIVE_FB_FRAME` line (fb0 libNacStreamBridge.so), wayland masked → always fail |
| genuine compositing | unmasked active `wayland.service` + live `wayland-viv-compositor` + `DispMgrDaemon` + `SurfaceManager` + owned DisplayManager names + causal USB-tablet response |

## 2. Witness contract (`tools/native_p0_witness.py`)

Gate-only (refuses without `NAC_QEMU_GATE_HELD=1`); boots
`run-native-qemu.sh --stock-os` headless (`NAC_NATIVE_DISPLAY=none`, QMP unix
socket via the existing `NAC_NATIVE_QMP` passthrough), waits for the
**unmodified** `report.sh` `NAC_FULLOS_REPORT_DONE` table, then — without any
guest-side helper — performs a QMP phase:

1. three baseline screendumps (2 s apart) = the animation floor (status-bar
   clock etc.); recorded per-frame size + non-black count;
2. one click injected with `input-send-event` on the emulated `usb-tablet`
   (abs-move to `--click-x/--click-y`, default carousel centre 960,360; left
   press; release — three ordered QMP batches);
3. three post-click screendumps; causality rule:
   `min post-click diff vs all pre frames > max(20000 px, 3 × baseline max diff)`.
   A half-injected click (any QMP error) sets `causal=null` → never a pass.

**Input rationale:** `input-send-event` enters at the emulated usb-tablet
device — the same device `systemd-udevd` binds as `/dev/input/event0`
(`hid-generic 0003:0627:0001`, verified in the baseline console at 21.2 s) — so
the event traverses the real shipped kernel hid/evdev stack. No host-side
input shortcut into any UI process exists on this lane; offline NACI/stream
clicks are a different transport and are not used here. **Delivery evidence is
required, not assumed:** the console must show the kernel binding
(`input: QEMU QEMU USB Tablet as …input/input0` + `hid-generic …[QEMU QEMU USB
Tablet]`); without it the input verdict is `no-claim` even if pixels changed.
Per-event delivery tracing inside the guest (a lead-side trace hook) remains
an open item.

**Causal response — controlled comparison (Luna review):** the tool takes a
pre-click triple AND a no-click control triple before the click, so the
animation floor is measured at the same dump cadence as the click arm.
Causality rule: `min post-click diff vs all pre+control frames >
max(20000 px, 3 × no-click animation floor)`. If the change cannot be
attributed (QMP error → half-injected click, or the bound is not exceeded),
the input verdict is `no-claim` **separately from rendering** — the run still
records the full rendering evidence and completes, so the first gated smoke
stays runnable.

**Verdict ladders** (pure, offline-tested):
- rendering: `snapshot-not-observed` → `no-report` →
  `rootfs-integrity-not-verified` → `bridge-output` →
  `no-multiuser` → `no-compositor` → `compositor-partial` →
  `display-names-unowned` → `unexpected-failed-units` → `frame-dimensions` →
  `p0-genuine-compositing`;
- input (independent): `not-measured` / `no-claim` / `causal`.

**Enforced postconditions and policy (Luna review):**
- **Rootfs identity and snapshot:** the tool reads the OBSERVED argv of its
  spawned `qemu-system-arm` descendant (`ps` ancestry walk, pid-scoped to this
  run). It requires exactly one `-drive` whose resolved `file=` path matches
  the independently hashed `rootfs-sd.img`, `id=nacroot`, `format=raw`, and
  `snapshot=on`, plus exactly one `sd-card` device attached to `nacroot`.
  The rootfs SHA-256 must be present and equal before and after the run;
  snapshot text on another drive is not evidence. The asset-path resolver
  follows `NAC_ASSETS` and the launcher's `$HOME/Documents/peugeot` fallback.
  These checks establish observed argv identity and stable host-file bytes,
  not guest mount provenance or a general guarantee that firmware writes are
  impossible.
- **Exact dimensions:** every captured screendump must be exactly 1920x720
  and lit; a dark or wrong-size capture fails the rendering ladder.
- **Ownership + multi-user:** `multi-user.target` must report `active` and
  `com.contiautomotive.DisplayManager` must be owned. The
  DisplayConfigurationService lifecycle is observed from samples but does not
  request a well-known name.
- **Failed-unit policy:** bluetooth-class hardware-absence failures
  (`bluetooth.service`, `conn_recovery@bluetooth.service`, per
  `notes/re/native-stock-os-gaps-2026-12-12.md` P4) are recorded but do not
  gate P0; ANY other failed unit blocks the pass.
- **Cleanup:** after the stop, the tool verifies no `qemu-system-arm`
  descendant of its own run survives (SIGKILL escalation, three checks); an
  unverified cleanup fails the run. The gate keeper is the backstop.

**Overall pass** (`exit 0`) = rendering verdict `p0-genuine-compositing` AND
input verdict `causal` AND verified cleanup AND verified rootfs identity/hash.

**Snapshot/integrity/cleanup checks recorded in `result.json`:** `qemu_observed`
(pid + full argv + rootfs-drive fields and drive-specific `snapshot_on`),
`rootfs_integrity` (before/after SHA-256, hash match, QEMU drive identity and
verified result), `cleanup` (`verified_no_descendants`, escalation log), and
sha256 of the witness + `run-native-qemu.sh`. The launcher snapshot setting
is additionally checked offline by `tools/test_native_qemu.py`.

Exact gate command for the lead (pick a free slot, ports shift by 100/slot):

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
    python3 tools/native_p0_witness.py \
    --out evidence/p0-native-<date>-slot2 --deadline 300
```

## 3. Integration contract for the lead (winston lane, Option B)

The witness reads only unmodified `report.sh` markers. For it to be able to
pass at all, the winston lane must:

1. **Unmask** `wayland.service` (+ `ovip-core-ssw-window-manager.service`) for
   this lane variant (`stock-overlay/mask.list` currently masks both).
2. Keep `/run/nac-software-compose` **absent** so
   `ovip-core-ssw-display-config`, `ovip-core-ssw-display-manager` and
   `ovip-sys-hmi-uifwksurfacemanager` are not skipped.
3. Provide an openable `/dev/galcore` before the `wayland-patch.conf`
   ExecStartPre poll (`mknod /dev/galcore c 1 3` null-clone; QEMU-lane-only)
   and stage the 32-symbol software `libGAL.so` shim (design:
   `notes/re/winston-fbdev-design-2026-12-12.md` §4; enum pins:
   `/tmp/nac-w59/w60-libgal-shim/decomp/viv-shim/galabi_*.txt`,
   `galcore_cmd_consts.txt`, `libGAL_ioctls.txt`) so the stock
   `libwlxs-viv-output.so` blits onto `/dev/fb0`.
4. **Not** install the fb0 `libNacStreamBridge.so` overlay in this variant
   (`run-native-qemu.sh --stock-os` currently always does; the HMI must go
   through the real wayland/QPA path or the witness records `bridge-output`).
5. Extend `report.sh` (additive, W5-lane-safe — a masked wayland just reports
   `active=unknown`/masked on the offscreen lane): add `wayland.service` to
   the watched-unit list and `wayland-viv-compositor` to the proc-pattern
   list, so `NAC_FULLOS_UNIT unit=wayland.service` and
   `NAC_FULLOS_PROC pattern=wayland-viv-compositor` lines exist.

Until items 1–5 land, a witness run honestly records `missing_evidence` /
`bridge-output` / `no-compositor` and exits 1 — that is the intended
fail-closed behaviour, and the current baseline would fail exactly that way.

## 4. Offline tests

`tools/test_native_p0_witness.py` — 145 tests, all green offline (`python3 -m
unittest tools.test_native_p0_witness` at the current revision): parser (incl.
tablet delivery evidence),
abs-coordinate scaling (0..0x7FFF), click-batch shape, the full rendering
ladder (snapshot-not-observed / rootfs identity and hash / bridge / masked /
no-multiuser / partial / names-unowned / known-vs-unexpected failed units /
dark / wrong dimensions / no-report / missing-rows), the independent input
ladder (causal / no-claim without delivery / no-claim without causality /
not-measured), frame diff, gate refusal, `snapshot=on` + `NAC_NATIVE_QMP` passthrough in
run-native-qemu.sh, `input-send-event` presence in the lead's
`~/nac-qemu-native/qemu-system-arm` (string scan, no QEMU started), and a
regression over the REAL committed baseline console
(`evidence/native-stock-os-fb0-2026-12-12-slot2/console.log`) proving the
witness classifies the bridge lane as **not** a pass.
Synthetic fixtures are asserted to be logic coverage only; nothing offline can
set `pass=true` — the tool computes pass solely from its own gated run.

## 5. Board wording draft (DO NOT apply until runtime evidence exists)

Conditional G-list/STATUS wording, to be used by the lead only if a gated
witness run records `verdict=p0-genuine-compositing`:

> **P0 native stock-OS compositor — ACCEPTED in QEMU, `<commit>`
> (`evidence/p0-native-<date>-slot< n>/`):** `run-native-qemu.sh --stock-os`
> boots the unmodified stock `/sbin/init` and the **unmodified shipped
> graphics stack composites onto `/dev/fb0`**: `wayland.service` active with a
> live `wayland-viv-compositor` process, `DispMgrDaemon` and `SurfaceManager`
> running, `com.contiautomotive.DisplayManager` +
> `DisplayConfigurationService` owned, 1920×720 lit scanout, and a QMP-injected
> `usb-tablet` click changed the scanout by `<N>` px against a `<M>` px
> no-click animation floor (`rendering=p0-genuine-compositing`,
> `input=causal`, no `NAC_NATIVE_FB_FRAME` bridge marker). Snapshots only
> (`snapshot=on` verified from the observed QEMU argv),
> `vehicle_tested=false`, `installable=false`. If the shim/galcore stub was
> used, record it as the documented emulator-side stand-in replacing the
> Vivante kernel driver (replaces the fb0-bridge stand-in on this lane).

If instead rendering reaches `ok` while input stays `no-claim`, the wording
is: "stock wayland.service + winston + DispMgrDaemon + SurfaceManager
compositing onto /dev/fb0 verified (lit `<N>` px); USB-tablet visible response
**no-claim** — click causality not attributable this run
(`anim_floor_px=<M>`, `post_click_min_px=<N>`), next discriminator `<...>`."
If only `lit-not-causal`-class rendering states are reached, the wording is:
"stock wayland.service + winston up on /dev/fb0 (lit `<N>` px) but input
causality / full display-stack not yet proven — bridge stand-in retired /
still in place (`bridge_frame=<0|1>`), next discriminator `<...>`."

## 6. Follow-up (lead `9f08daec` Slot 3 audit — implemented 2026-12-12)

Lead's first gated witness run on the gal-shim lane (`swift-maple` worktree,
result.json witness sha matches this tool) passed the two Winston crashes
after the GAL ABI fixes (`0ab26d11` three-arg `gcoSURF_Lock`, `f8ec47e3`
plane/pointer outputs, `9b1fd882` readback order, `9f08daec` SetTarget stock
stride; console shows `NAC_GAL_SHIM_CPIO … mask_removed=wayland.service`,
`NAC_FULLOS_STAGE_COMPOSE=stock-wayland gal=1`, and winston (pid 1496)
dynamically loading its full plugin set `ivi, viv-output, xkb, screenshooter,
notify`). But the report stalled mid-`report.sh` (last console marker
`NAC_FULLOS_HMIAFKW_STATE`; the lead's staged report prints its unit matrix
after that section) and the witness deadline cut the boot wait with **no
frame captured** because the QMP phase was keyed on `NAC_FULLOS_REPORT_DONE`.
Changes, all fail-closed for acceptance:

- **Periodic raw framebuffer snapshots** (`diag-NN`, first immediate once QMP
  is reachable, then every 10 s, bounded 12): pre-report diagnostic frames are
  recorded evidence. The rendering ladder keeps the report gate FIRST, so a
  stalled report with lit diagnostic frames still classifies `no-report` —
  never a pass ("fail closed unless the existing gates pass").
- **Report timeouts:** `report_timeout=true`, `last_confirmed_stage` =
  latest known stage marker **by position** in the console (the staged
  report's section order differs between lanes), and the click/causality
  phase still runs, labelled `input_phase_started=report-timeout` — more
  evidence, same gates (`report done` still required for a rendering pass).
- **Durable partial results (exec session can disappear):** `result.json` is
  written atomically (tmp+rename) at start, after every phase step, and on
  every catchable early exit (SIGTERM/SIGINT are converted so the durable
  partial + own-descendant cleanup still run; a SIGKILL cannot be caught,
  which is exactly why partials are written per step). Partial states carry
  `finalized=false`, `pass=false` and **explicit** `not-measured` rendering/
  input verdicts unless that phase actually measured; interrupted runs exit
  130 and claim no runtime verdict.
- **Cleanup observed only when verified:** `cleanup.verified_no_descendants`
  stays `None` until the post-stop `ps` ancestry check returns; it is never
  preset or inferred.
- **Locking discipline:** the witness kills only its own spawned process
  group and verifies only its own `qemu-system-arm` descendants (ancestry
  walk from its child pid); it never removes or signals
  `/tmp/nac-qemu-gate.lock*` holders — gate locks belong to gate ownership.
  Recovery of a dead gate's stale lock is the lead's separate manual
  operation (see `notes/re/native-p0-witness-interrupt-2026-12-12.md`).

## 7. Follow-up on lead `fe7105cb` — name correction, sustained readiness, uniform-frame rejection (2026-12-13)

Three corrections requested by the lead after the Slot 3 Slot 2 audits, kept
offline, focused, and fail-closed (`d4fdd864`, on top of the isolated
report-stall evidence `fe6fde96`+`1b3ef704`):

- **Bus-name correction.** `DisplayConfigurationService` is removed from the
  required well-known names: static RE
  (`notes/re/display-config-contract.md` §2) identified **no well-known name
  request** for it — it exports its lifecycle object on a unique connection
  and readiness is judged from its notify unit state. `DisplayManager` stays
  REQUIRED, and process evidence does not substitute for it. The
  `NAC_DISPMGR_BUS name=DisplayConfigurationService owner=0` sample rows are
  still parsed and recorded as observations, never as a requirement.
- **Tablet index follows the LVDS A/B (d1873840):** with LVDS on, the
  Continental gesture devices take `input0/1/2` and the tablet binds as
  **`input3`**; with LVDS off it is `input0`. The witness records the actual
  index (`tablet_device_index`) instead of requiring a fixed one, and keeps
  the bind (kernel `input: QEMU QEMU USB Tablet as …input/inputN` +
  `hid-generic` probe) as CAPABILITY evidence, distinct from event delivery —
  a measured zero-delta click stays `no-claim` even when the bind is green
  (tested against both actual /tmp consoles, skip-guarded).
- **Sustained readiness vs name ownership.** The ladder requires the
  `dispmgr-watch.sh` samples to show the `ovip-core-ssw-display-manager`
  unit **active with no subsequent loss**: an initial `activating` prefix is
  allowed (the actual good runs start `activating`, then go `active` for the
  rest of the window), with at least TWO `active` samples required
  (`dispmgr_sustained`); a name owned at one instant with no/short/unstable
  samples classifies `dispmgr-not-sustained`, and a lane with no
  `NAC_DISPMGR_*` markers fails closed with a missing-evidence row.
- **Uniform white frames.** A blank 0xff fill is "lit", full-size and
  indistinguishable from a stuck scanout by the lit/dims checks alone; a new
  ladder step `uniform-frame` rejects any captured frame whose sampled
  top-colour fraction is >=99% white. Per-frame `uniform_white` is computed
  at capture time by a pure sampled helper.

**Missing-report trigger (corrected diagnosis — an earlier draft here
claimed a serial >=780 s wait sum; that arithmetic is UNSUPPORTED because
the broker/mock waits can run concurrently as parallel systemd jobs, and it
is withdrawn).** What the committed evidence actually shows
(`evidence/p0-native-w61-slot2/`, 300 s deadline run):

- `NAC_FULLOS_REPORT_BEGIN` never appeared in either audit console — the
  report unit had not even STARTED by the witness deadline in the slot 2
  run and in the good LVDS Slot 3 run (`/tmp/w61-native-lvds-slot3/`). The
  last confirmed stages are broker/mock stages, not report stages.
- The report unit's start trigger is multi-user.target completion or the
  240 s `nac-report.timer` fallback; which of the two applies in these runs
  is NOT yet determined — the witness deadline (capped 360 s) can expire
  before either, so no report-based gate can pass there (fail closed).
- The `wait=240s` lines (`NAC_MOCK_NET_ENV_READY`, `NAC_FULLOS_BROKER_MASTER
  owner=0 wait=240s` in slot 2) belong to PRE-report stage scripts and must
  not be assumed serial. In the good LVDS run the same broker wait resolved
  in 1 s (`owner=1 wait=1s`) and the report STILL never began — so master
  name ownership alone does not explain the missing report trigger either.
- Verification is now timestamp-based, not inferred: the witness records a
  host-wall-clock `stage_timeline` ({marker, at_s, line} at every confirmed
  stage transition) plus `report_stall` (wait lines, max_wait_s) in its
  durable partials, so the next run shows exactly when the boot stopped
  advancing and whether the report ever began.

**Exact gated command for the next runtime run — observer + GAL + LVDS all
explicitly enabled (each is opt-in by design; `build_gal_shim_overlay.py:139`
gates the dispmgr observer on `NAC_STOCK_DISPMGR_TRACE=1` — without it the
`NAC_DISPMGR_*` markers never print and the witness honestly records
`missing_evidence`):**

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
NAC_STOCK_GAL_SHIM=1 NAC_STOCK_GALCORE_STUB=1 NAC_STOCK_LVDS=1 \
NAC_STOCK_DISPMGR_TRACE=1 NAC_STOCK_REPORT_TRACE=1 \
    sh tools/qemu_gate.sh \
    python3 tools/native_p0_witness.py \
    --out evidence/p0-native-2026-12-13-slot3 --deadline 360
```

- `NAC_STOCK_GAL_SHIM=1` (implies the galcore stub path) assembles the
  software libGAL + wayland unmask via `tools/build_gal_shim_overlay.py`;
  `NAC_STOCK_LVDS=1` appends the stock LVDS platform DTB node before
  display-manager registration (required for DispMgr readiness,
  `fe7105cb`).
- `NAC_STOCK_DISPMGR_TRACE=1` packs the passive `dispmgr-watch.sh`
  observer (NAC_DISPMGR_* samples — sustained DispMgr readiness input).
- `NAC_STOCK_REPORT_TRACE=1` (new, minimal + reversible: RAM-only overlay
  members, gone when the flag is unset) packs `report-watch.sh` —
  observation only, no unit started/edited — recording the report
  unit/timer status that explains a missing report:
  `NAC_REPORTWATCH_REPORT/TIMER/BROKER/HMIUNIT` (ActiveState/SubState/
  Result of `nac-report.service`/`nac-report.timer`/`nac-broker.service`/
  the HMI app unit), `NAC_REPORTWATCH_MULTIUSER`, and the HMI journal's
  `status=127` lines. This is the early observer for the report-ordering
  diagnosis: `nac-report.service` is `After=nac-broker.service`, the
  broker sits in its HMI wait loop while the HMI app unit is failed
  (`status=127` after the wayland client disconnects — loader diagnosis
  owned by the runtime worker), and the 240 s `nac-report.timer` fallback
  exceeds the witness budget. The witness records the `status=127` lines
  and the broker HMI-wait line as `hmi_unit_failure` observation on every
  finalized run.

## 8. Blockers / open questions for the runtime run

1. QMP `input-send-event` routing with `-display none`: the usb-tablet binds
   to the default console; if QMP events do not reach it, the fallback is
   `-display none -vga none` variance or a QEMU `-device usb-tablet` +
   `-object filter` trace — must be verified at runtime (the string scan only
   proves the command exists in the binary).
2. Click position: default (960, 360) assumes the carousel occupies the
   centre; if the P0 lane renders a different layout, rerun with
   `--click-x/--click-y` on a visibly interactive control — never on a dead zone.
3. Watchdog: `wayland.service` is `Type=notify` + `WatchdogSec=10`; if the
   software-blit shim is too slow, the unit restart-loops and the witness
   records `no-compositor` — that is a real result, not a harness failure.
4. The 32-symbol shim enum values (galabi_*.txt) are w60 RE output — unverified
   at runtime; a mismatch shows up as winston crashDump/restart in the console.
