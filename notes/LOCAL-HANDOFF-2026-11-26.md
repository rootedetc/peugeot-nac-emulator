> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# LOCAL HANDOFF — 2026-11-26 (to the local AI on the owner's Mac)

Work autonomously on **main** in this private repo (`rootedetc/peugeot-nac-emulator`).
Read in this order, then start **Task A** immediately:
1. `notes/LOCAL-HANDOFF-2026-11-26.md` (this file)
2. `notes/CLOUD-SESSION-2026-11-26.md` — everything the cloud session did/learned today
3. `notes/LOCAL-CONTINUE-2026-11-25.md` — previous local state, dead ends
4. `notes/ACTIVE-GOALS.md`, `notes/END-TO-END-STATUS.md` — boards (keep them honest)

Work in 30–60 min cycles: one concrete task → real gated QEMU boot → evidence →
commit/push `main` → update the board. Do not stop at one obstacle; if something
is impossible on your host, record the exact blocker and move to the next task.

## Safety (unchanged)

- `vehicle_tested=false`, `installable=false`, `installability_verified=false`.
  Never claim on-car or flashable proof.
- Never edit shipped firmware/QML/binary bytes; mocks may only provide
  data/services. No firmware/NAND/SWL writes.
- QEMU `snapshot=on`, one QEMU globally via `sh tools/qemu_gate.sh`.
- A PASS = markers + stream + non-black PNG + strict HOME return. Never claim
  from a marker or a launch command. No fabricated evidence.
- Witness HOME is strict; `NAC_TILE_HOST_HOME=1` is lab-only.
- Keep the default `NAC_RT_SMP=1` on the Mac (bench in `evidence/boot-bench/`).

## Verified state (do not re-litigate)

- Strict six-tile witness on the Mac: **4/6 PASS** — media 10,712 px, phone
  11,904 px, settings 33,786 px, drive 22,428 px (`evidence/w6-six-tile-1`).
  Apps/Nav FAIL (0 pixels, `shm.screens.uifwk.ovip` slots=0).
- Stock systemd lane on the Mac: PASS, `NAC_FULLOS_REPORT_DONE`, 0 failed units,
  stream + frames, sidebars attach; clock/temperature text still empty
  (`evidence/w6-stock-stable2`).
- Statusline SHM segment `shared.hmicommon.syshmi.ovip` exists and records
  write (old "absent" was a helper key bug); correct Qt keyfile is
  `/tmp/qipc_sharedmemory_sharedhmicommonsyshmiovip7c15d0dc6a4931bcbf4b1f7fa15bd4799f61772c`.
- systemd1 shim **v2 is on main** and verified in-boot (`evidence/w6-apps-shim3`):
  it owns `org.freedesktop.systemd1` and answers the NSC's real contract —
  `Manager.GetAll` + `Subscribe` answered; JobRemoved/PropertiesChanged
  emission, unit object paths and Properties answers are implemented and
  waiting for the first `StartUnit` (see
  `emulator-rt/guest-src/nac_systemd_shim.c`; contract cross-checked against
  the shipped `node-startup-controller` binary strings).
- Names alive in a healthy luc-lane boot: `org.ovip.uifwk`,
  `org.ovip.uifwk.hmilc`, `org.genivi.NodeStartupController1`,
  `org.genivi.NodeStateManager`, `com.ovip.afw.ApplicationExecutionControl`.
- NSM state in the lane: `Consumer.GetNodeState` → (2,1),
  `GetApplicationMode` → (0,4); `GetSessionState`'s signature is (s,i).
- New opt-in knobs on main (all default-off, forwarded by `tools/qemu_rt3.py`):
  `NAC_RT_LUC_ONLY`, `NAC_RT_LUC_SKIP_NSC`, `NAC_RT_QPA_PLATFORM`,
  `NAC_RT_NSC_DELAY`.

## Dead ends — DO NOT RETRY

- `QQuickWindow::grabWindow()` from eglSwapBuffers/afterRendering/
  sendPostedEvents crashes HMIInternalApplication. Keep
  `NAC_RT_GRAB_STATUSLINE` off.
- `XGetImage()` on the Xvfb root with the live EGL HMI blocks forever. Keep
  `NAC_RT_X11_GRAB/STREAM` off.
- `NAC_RT_NSM_DRIVE=1`: master never owns `org.ovip.uifwk`. Off.
- Public NSM setters (SetApplicationMode/SetNodeState/SetSessionState) never
  produce `sgnShowMainScreen`. Off.
- v204-era `systemctl --user` cannot reach the shim Manager (private socket
  preference); the luc-manager.service start call is gated off in the shim lane.
- Running `luc-manager.sh` directly exits via its client branch (it daemonizes
  only under a `/bin/systemd` cmdline parent); under a cmdline-marker parent it
  daemonizes, but its `dlt-adaptor-stdin` pipeline froze the whole lane —
  reverted; the manager is NOT needed for the StartUnit/LUC markers
  (`luc-client.sh` creates the FIFO itself).
- Registering a libdbus fallback on an already-handled path fails ("A handler
  is already registered"); never exit the shim dispatch thread on a register
  failure — a non-dispatching name owner wedges every systemd1 caller.
- (Cloud-sandbox-only) `NAC_RT_SMP=1` wedges the full luc lane there and the
  NSC spawn froze 10 consecutive boots (`evidence/w6-apps-shim6..14-frozen`);
  the Mac is stable — do not port sandbox workarounds into Mac defaults.

## TASK A (top priority): finish the systemd1 shim → Apps/Nav

Why: real `systemd --user` segfaults on this 3.10 kernel; the stock NSC never
starts its `luc@` units, NSM never reaches LUC registration, so the master never
emits `sgnShowMainScreen` and Internet/Navigation never register a screen
(`shm.screens.uifwk.ovip` slots=0).

Where it stands: the shim answers Subscribe/GetAll; **NSC parks right after
Subscribe** — no GetUnit/StartUnit yet. Today's RE (all from shipped files via
`debugfs`, no edits) pinned the missing step:

- NSC is itself an NSM **LifeCycleConsumer**
  (`node_startup_controller_application_handle_luc_request` in the binary's
  strings) and registers as a ShutdownConsumer.
- Its D-Bus service is
  `org.genivi.NodeStartupController1.NodeStartupController` at
  `/org/genivi/NodeStartupController1/NodeStartupController` with methods that
  map to `handle_begin_luc_registration`, `handle_finish_luc_registration`,
  `handle_register_with_luc` (plus `/ShutdownConsumer`, `/LegacyAppHandler`).
- So the LUC chain is driven by NSM's LifecycleRequest (LUC_REQUIRED), not by
  the Manager API; `luc_starter_check_luc_required*` is the gate.

DO THIS:
1. Boot the luc lane on the Mac (stable there) with
   `NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1` and read the new
   `98-luc-probe.sh` dump: it prints `Consumer.GetNodeState`,
   `GetApplicationMode`, the NSM root tree, and the full
   `NodeStartupController1` API introspection. Capture the API method names
   and NSM state transitions.
2. Identify what NSC's `luc_starter_check_luc_required` waits on and make it
   true with the stock flow (NSM conductor), not by faking replies. Candidate
   leads: NSM's node-state machine progression
   (GetNodeState=2 today), the LUC persistence files
   (`/var/lib/node-startup-controller/last-user-conext`,
   `/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/node/hmi-ovip-luc-application.txt`
   — the stock `luc-nsc.sh` reads these), and the master↔NSC
   Begin/Finish/RegisterWithLUC service calls.
3. Once `StartUnit luc@...` appears in the shim log, verify the chain in one
   boot: shim StartUnit log → master `[NSMWrapper::LifecycleRequest()]` /
   `sgnBeginLUCRegistration` → bus `sgnShowMainScreen` →
   `shm.screens.uifwk.ovip` INTERNET_ slot >0 → witness `SIX apps` open
   pixels>2000 with PNG+stream → then `SIX_TILES=nav` → then the full
   six-tile witness. Commit evidence per cycle.
4. If the NSC still never calls StartUnit: read the shipped
   `/lib/systemd/system/cgroups/staged-boot.sh`, `luc-test.sh` and
   `luc-functions.sh` (from the rootfs; see
   `notes/CLOUD-SESSION-2026-11-26.md` for the paths/paths and what they do)
   and consider whether NSC's target_startup_monitor needs systemd target
   state the shim can synthesize (e.g. answering GetUnit for
   `focussed.target`/`lazy.target` with active properties, or ListUnits
  content instead of empty lists).

Test loop (Mac):
```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1 SIX_TILES=apps \
  SIX_EVIDENCE=evidence/<new> SIX_APP_WAIT=240 SIX_DEADLINE=900 \
  SIX_TILE_RETRIES=0 SIX_DIAG=1 \
  sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## TASK B: statusline clock/temp

Root cause so far: under minimalegl all QQuickWindows share one EGL surface;
sidebar windows never get their own afterRendering; grabWindow/X11 paths are
dead ends (above).

New result to build on: with `NAC_RT_LUC_SKIP_NSC=1` +
`NAC_RT_QPA_PLATFORM=offscreen` the HMI lane runs and reaches
`NAC_RT_COMBINED_CAROUSEL_READY` (`evidence/w6-offscreen-1-partial`; run was
stopped at handback before the sidebar attach markers fired).

1. On the Mac, run a full boot with `NAC_RT_LUC_SKIP_NSC=1
   NAC_RT_QPA_PLATFORM=offscreen` (plus the usual witness env) and let it run
   past sidebar attach. Record: `NAC_RT_STATUSBAR_ATTACH side=LW/RW` markers,
   the `NAC_RT_GROUP_DUMP` QQuickItem tree, whether per-window afterRendering
   fires under offscreen, and whether a safe GUI-thread grabWindow there
   yields real sidebar pixels. No stream is expected under offscreen — this is
   a diagnostic boot; document pixels via the group dump/console, not PNGs.
2. If offscreen gives clean per-window rendering: evaluate whether the
   compositor can be fed from offscreen grabs (the `comp_store_qimage` role
   crop/placement plumbing already exists behind
   `NAC_RT_GRAB_STATUSLINE=1`), or record the exact blocker and stop.
3. Acceptance (unchanged): stock-lane PNG with real clock HH:MM and outside
   temperature text in the WHD sidebars from the stock QML; no emulator-drawn
   UI. If impossible, record the exact blocker and stop; do not fake.

## TASK C (always): keep acceptance/docs honest

- After guest-source edits: `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`.
- Stock check after relevant cycles:
  `NAC_FULLOS_QUIET=1 python3 tools/stock_full_boot.py --with-display \
  --timeout 1200 --frame-wait 240 --evidence evidence/<new>`;
  require `NAC_FULLOS_REPORT_DONE` and `NAC_FULLOS_FAILED_COUNT n=0`
  (Mac reference: `evidence/w6-stock-stable2`; the cloud sandbox only reaches
  PARTIAL — host-specific, documented in
  `evidence/w6-stock-cloud-20261126`).
- Update `notes/ACTIVE-GOALS.md` and `notes/END-TO-END-STATUS.md` with the real
  matrix after each cycle; commit/push `main` every cycle.

## Quick command reference

```sh
sh tools/check_host.sh
SIX_TILES=settings sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
NAC_RT_DBUS_TRACE=0 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_LUC_PROBE=1 \
  SIX_TILES=apps SIX_APP_WAIT=240 SIX_DEADLINE=900 SIX_TILE_RETRIES=0 \
  SIX_DIAG=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
python3 tools/stock_full_boot.py --with-display --timeout 1200
```

Evidence lives under `evidence/` (new dir per boot; keep killed/partial runs
too, labelled). Commit every cycle. Do not leave QEMU running.
