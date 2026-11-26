> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# CLOUD SESSION — 2026-11-26 (sandbox, main)

Autonomous session per `notes/CLOUD-HANDOFF-2026-11-26.md`. `vehicle_tested=false`,
`installable=false`. All boots gated (`sh tools/qemu_gate.sh`, one QEMU,
`snapshot=on`), no firmware/QML/binary edits, no fabricated evidence — every
claim below is backed by a committed console/log/summary under `evidence/`.

## Environment (rebuilt from scratch in this sandbox)

- `tools/fetch_boot_bundle.sh` → minimal boot bundle from the private
  `boot-assets` release (SHA verified). Zig 0.14.1 from the same release.
- QEMU: no sudo → Debian trixie `.debs` (qemu-system-arm 10.0.13 + deps)
  extracted into `~/.local/qemu`; run via `PATH` + `LD_LIBRARY_PATH` +
  `NAC_QEMU` (see `/tmp/rw3.sh` pattern in this report).
- `python3 tools/check_assets.py --staged` → ASSETS OK, `check_host.sh` PASS.
- `NAC_RT_ASSETS_STAGED=1 NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` OK.

## Boot-speed/`-smp` lesson (verified here, supersedes nothing on the Mac)

- Default `NAC_RT_SMP=1` on this sandbox wedges the full
  statusbar/luc lane: guest load ~12 (top evidence), even direct
  `NameHasOwner org.freedesktop.DBus` calls time out, master never comes up
  (`evidence/w6-apps-shim3-kill2..kill5`).
- Per-run `NAC_RT_SMP=4` (NOT the Mac default — Mac keeps SMP=1 per
  `evidence/boot-bench`) makes the same lane healthy: carousel ready, real
  HMI, app launch (`evidence/w6-apps-shim3`, `w6-apps-shim4`).
- **Recurring TCG failure remains:** at the NSC-start point the lane froze
  in repeated boots (`w6-apps-shim6/7/8/9/10-frozen` consoles), usually
  preceded by `rcu_preempt detected stalls` and an MTTCG in-guest spin
  (QMP shows all vCPU PC in-kernel idle; host witnesses healthy — a
  userspace/kernel scheduling deadlock, sometimes recovers, shim5 had 10
  stall dumps and survived). `NAC_RT_TCG_THREAD=single` also froze.
  This appears host/TCG-specific: the owner's Mac runs the same lane
  to completion (`evidence/w6-lucprobe2`).

## systemd1 shim (Task A) — implemented and partly verified in-boot

Source: `emulator-rt/guest-src/nac_systemd_shim.c` (built 16.9 KB, packed).
Contract verified against the shipped `node-startup-controller` binary
strings (StartUnit/StopUnit/GetUnit/Subscribe/Unsubscribe/JobRemoved/
PropertiesChanged, `org.freedesktop.DBus.Properties.Set`, object paths
`/org/genivi/NodeStartupController1/{NodeStartupController,ShutdownConsumer,
LegacyAppHandler}`).

- v2 features: JobRemoved(u,o,s,s="done") after StartUnit replies; stable
  per-unit object paths with Properties.Get/GetAll (LoadState/ActiveState/
  SubState/UnitFileState); PropertiesChanged on the unit path; empty
  ListUnits/ListUnitFiles; Introspect/Ping; per-call logging.
- **Bug fixed:** an exact handler + fallback on the same object path made
  libdbus reject the registration; the old code then exited the dispatch
  thread while still owning `org.freedesktop.systemd1` → every systemd1
  caller (NSC/systemctl) hung and the bus looked wedged
  (`evidence/w6-apps-shim3-kill1`, "A handler is already registered").
  The fallback now registers on the parent path and the loop never exits.
- Verified in healthy boots: shim owns systemd1, answers
  Manager.GetAll + Subscribe (`evidence/w6-apps-shim3` console 649-661);
  names list contains org.ovip.uifwk, org.ovip.uifwk.hmilc,
  org.genivi.NodeStartupController1, org.genivi.NodeStateManager.
- Still NOT seen from NSC: GetUnit/StartUnit. NSC parks after Subscribe +
  manager GetAll. Task A acceptance (StartUnit luc@ → master
  sgnBeginLUCRegistration → sgnShowMainScreen → screens slot → pixels)
  NOT reached yet — honest state: apps tile FAIL with 0 screen slots
  (`evidence/w6-apps-shim3/summary.json`, `w6-apps-shim4` analog).

## NSC/LUC findings (RE, from the shipped files via debugfs — no edits)

- `/tmp/nsc-bin` strings: NSC is itself an NSM **LifeCycleConsumer**
  (`node_startup_controller_application_handle_lifecycle_request`), a
  ShutdownConsumer, and exposes
  `org.genivi.NodeStartupController1.NodeStartupController` whose service
  methods are `handle_begin/finish_luc_registration` and
  `handle_register_with_luc` — i.e. the master register-with-LUC handshake
  is exactly there.
- `luc_starter_check_luc_required*` → the StartUnit luc@ chain is triggered
  from NSM's LifecycleRequest (LUC_REQUIRED), not by the Manager API alone.
- NSM Consumer state in the lane (`evidence/w6-apps-shim5-kill1`):
  `GetNodeState` → (2, 1), `GetApplicationMode` → (0, 4); GetSessionState's
  real signature is (s, i).
- LUC units (rootfs): `luc@.service` → `luc-client.sh %i` (sends the LUC
  request string down `/tmp/luc-manager.fifo`), `luc-manager.service` →
  `luc-manager.sh` (daemonizes only when `/proc/$PPID/cmdline` contains
  "/bin/systemd"), configs in `/lib/systemd/system/cgroups/config/*`
  (e.g. `ovip-sys-conn-internet-app` → `ovip-sys-conn-internet-app.service:
  start,boost`, `focussed`, `NaviApplication` → Eaglet + NaviApplication).
- Negative results this session (honest):
  - The v204 `systemctl --user` never reached the shim Manager
    (`LUCMGR_STARTED` printed but no StartUnit in the shim log; fifo never
    existed) → gated OFF in the shim lane.
  - Running `luc-manager.sh` directly exits in its client branch; running
    it under a `/bin/systemd` cmdline-marker parent DOES reach its daemon
    path (kernel kmsg "Start LUC Manager" in `w6-apps-shim6-frozen`), but
    its dlt-adaptor-stdin chain is not safe in this lane → reverted;
    the shim/StartUnit markers do not require the manager (luc-client
    creates the FIFO; its write may block harmlessly in the background).

## Final freeze tally (end of session)

- Eight consecutive boots froze at the same point (right after the NSC
  spawn, before the `NAC_RT_NSC_STARTED` echo), with and without the
  early-probe function, with and without `NAC_RT_LUC_ONLY=1`, with
  MTTCG (`thread=multi`) and `thread=single`, with the systemctl call
  gated out, and with the shim's dispatch loop yielding (w6-apps-shim6..13
  frozen consoles; the early-probe block was removed again to restore the
  exact shim5-era hmi-start and the freeze persisted in shim13).
- QMP forensics on a frozen guest: all four vCPUs parked in kernel idle
  (PC=0x80019a88); the host witness/python processes were healthy —
  guest-side deadlock, not host-side starvation.Freeze-then-recover boots succeed only
  stochastically earlier in the day (shim3 final/shim4/shim5 completed).
- The early-probe instrumentation was therefore removed from hmi-start
  (it didn't cause the freeze and its output was only reachable in healthy
  boots anyway); the late `_luc-probe` retains everything.
- shim12's frozen console was lost to an rm-before-copy (shim6..11 + 13 are
  kept); noted for honesty.

## Next concrete steps (Task A)

1. Stable-lane boot (Mac or a luckier sandbox boot) with the extended
   probes: capture `NodeStartupController1.NodeStartupController`
   introspection + `ShutdownConsumer` and the master→NSC
   Begin/Finish/RegisterWithLUC calls; the NSC waits for NSM's
   LifecycleRequest (LUC_REQUIRED), so the next missing piece is NSM's
   state machine: drive it via the *registered* consumer path (not the
   public setters — dead end) or find what NSM needs to progress
   (`GetNodeState=2` today; likely staged-boot/lazy-target flow).
2. The出货 `staged-boot.sh` + `luc-test.sh` + `luc-nsc.sh` under
   `/lib/systemd/system/cgroups` are worth reading for the stock
   "NSC replacement" flow.
3. Re-run the strict six-tile witness once StartUnit luc@ is observed;
   acceptance remains: shim StartUnit log + master
   `[NSMWrapper::LifecycleRequest()]`/sgnBeginLUCRegistration + bus-wide
   sgnShowMainScreen + `shm.screens.uifwk.ovip` INTERNET_ slot + pixels.

## Files touched this session (all on `main`, committed)

- `emulator-rt/guest-src/nac_systemd_shim.c` (v2 + dispatch-loop yield)
- `emulator-rt/guest/hmi-start.sh` (early LUC probe, LUC_ONLY knob,
  luc-manager gate, systemctl gating in shim lane)
- `emulator-rt/guest/services.d/98-luc-probe.sh` (NSM state + NSC API dump)
- `tools/qemu_rt3.py` (forward NAC_RT_LUC_ONLY)
- `notes/ACTIVE-GOALS.md`, `notes/END-TO-END-STATUS.md` (real matrix)
- `evidence/w6-apps-shim3..11*` (full runs, frozen consoles saved)

## Continuation cycles (end of session, second batch)

- NAC_RT_NSC_DELAY=90 (park the NSC spawn past the init churn): did NOT help —
  frozen at the same code point (`evidence/w6-apps-shim14-frozen`). The freeze
  follows the `start_native nsc` execution itself on this host.
- Stock lane check (Task C): `NAC_FULLOS_QUIET=1 python3 tools/stock_full_boot.py
  --with-display --timeout 7200 --frame-wait 2400 --evidence
  evidence/w6-stock-cloud-20261126` → honest **PARTIAL**: timed out at 7201s
  inside the boot service crash-restart storm (wd_trigger cycles), 0 failed
  units, but no NAC_FULLOS_REPORT_DONE / no stream / no sidebar markers. The
  Mac reaches REPORT_DONE at uptime 292s (`evidence/w6-stock-stable2`): this
  host's TCG is too slow for the stock lane's timers.
- NEW KNOB `NAC_RT_LUC_SKIP_NSC=1` (hmi-start): keeps the statusbar/sidebar
  services (datetime/carinfo/systemapp/settingsapp) but skips the
  systemd-user/shim/NSC stack — unblocks statusbar experiments on hosts where
  the NSC spawn freezes. Verified in-boot (`evidence/w6-offscreen-1-partial`):
  LUC_STACK_SKIPPED → SIDEBAR_SERVICES_STARTED → MASTER_READY_FOR_COMBINED →
  **NAC_RT_COMBINED_CAROUSEL_READY with QT_QPA_PLATFORM=offscreen** — the HMI
  and carousel run under the offscreen QPA (run stopped at handback; the
  STATUSBAR_ATTACH markers had not fired yet at that point; Task B's next step
  is to let such a boot run to sidebar attach and check per-window
  afterRendering / the group dump).
- Forwarded env knobs now: NAC_RT_LUC_ONLY, NAC_RT_LUC_SKIP_NSC,
  NAC_RT_QPA_PLATFORM (HMI QPA override), NAC_RT_NSC_DELAY.


## CORRECTION (local session, 2026-11-26 evening) — freeze cause found

The "host/TCG-specific guest deadlock" conclusion in the freeze tally above is
**wrong**. The freezes were caused by a shell bug introduced in commit
`6d086fd`: `emulator-rt/guest/hmi-start.sh` lost the trailing backslash after
`start_native nsc /bin/busybox env` (a trailing space was left instead). That
made the line run `busybox env` as the "NSC" background job and then execute
`/usr/lib/node-startup-controller-1/node-startup-controller` **synchronously
in hmi-start.sh**, which blocks forever before `NAC_RT_NSC_STARTED` — exactly
the observed freeze point, with a healthy host and idle vCPUs. The backslash
is restored on main (with a load-bearing comment). This also means
`NAC_RT_NSC_DELAY` was chasing a bug, not a scheduler stall.
