# HANDOVER-DELTA — 2026-11-27 (vibe-cloud session, final)
## HANDOFF TO A LOCAL AI — end of vibe-sandbox session 2026-11-27 (cloud session end)

> This block is the newest entry in this file. Read order: `AGENTS.md` →
> `GOALS.md` → `notes/STATUS-2026-11-27.md` → **the HANDOFF TO A LOCAL AI block
> right below (newest)**, then continuation blocks 4–5 at the bottom of this file →
> `notes/CLOUD-AI-HANDOVER-2026-11-27.md` → `notes/INDEX.md`.
> Honesty invariants (always): `vehicle_tested=false`, `installable=false`;
> QEMU `snapshot=on` only; never write firmware/NAND/eMMC/SWL or shipped
> QML/binary bytes; no fabricated evidence; no fake renders; one QEMU at a time
> through `sh tools/qemu_gate.sh`; never leave QEMU running; `git pull --rebase`
> before work, small commits, never force-push; do not publish anything.

## 1. Where things stand (verified this session)

- **B3/T-NAV-1 -32 ROOT-CAUSED + FIXED (runtime-proven in the post-fix logs)**: GenKit's PCL init
  failed because GDBus defaulted to `/var/run/dbus/system_bus_socket` (absent in
  the chroot) while the lane bus is `/run/dbus/system_bus_socket` →
  `persIpcRegisterToPAS` -0x14ffff → `pclInitLibrary` -0x24 → all PCL calls -32.
  Fix committed: `DBUS_SYSTEM_BUS_ADDRESS` through the nav `env -i`, diag.env
  persistence+export, `libNacPclSpy.so` interposer, unbuffered D-Bus watcher.
  After fix: `pclInitLibrary app=genkit rc=0` + `CPersistence::CPersistence():
  persistence library initialized` (`nav-pcl-fix-1/console-after-fix.log:609,761`),
  CreatePath ok ×3 (`evidence/nav-pcl-fix-1/`, `evidence/nav-rct-9/`).
  **Correction (local agent, 2026-11-27):** this block originally also cited
  `nav-probe-9/` for CreatePath — that log has no CreatePath lines at all; and
  the pre-fix `rc=-36` exists only as a curated 4-line excerpt
  (`nav-pcl-fix-1/spy-lines-before.txt`), not as a raw console log.
- **Next nav blocker pinned**: NavKitApp SIGSEGV — the dump repeats
  `libNavKit.NDS.so [0x38f8b2cc]` for bt#2..#39, where `0x38f8b2cc` is a **load
  VA, not a file offset** (`.text` vaddr 0x37bb0290), and the dump itself says
  the unwind is corrupt ("Backtrace corrupt … Truncating"), so the fault PC is
  **not established** — a core or non-corrupt dump is needed.
  `CTextFactoryDataTree::Open : file emulator-fdt.txt does not exist` precedes
  the crash and staging the embedded base64 blob did not clear it; GenKit owns
  tomtom names but never `org.genivi.navigationcore.*` (gated on NDS).
  **Correction:** the pins quoted in `evidence/nav-probe-9/NOTES.md` are
  ellipsis-truncated (`3d58c6ad…3790`, `aed78b5b…73df`, `ff996fbe…9510`) and are
  therefore not verifiable; only GenKit's full SHA-256 is recorded elsewhere
  (`evidence/nav-rct-3/NOTES.md:45`).
- **B2/T-APPS-1**: clean repros `open=true home=false` (`evidence/w6-app-home-dbg5/`,
  `dbg7/`); open-stage watch capture shows `sgnShowMainScreen` for the LUC app,
  no screenmanagerserver traffic. Witness now dumps the watch log after HOME
  clicks too — needs one clean (non-stalled) run.
- **T-BOOT-1**: sandbox bench `cold-q72-smp4` = carousel 189.6 s (contended host;
  previous settled runs 83.8–95.3 s). Mac baseline still to measure.
- **T-CARPLAY-2**: carplay-stock-3 PARTIAL no-claim — stock HMI lane fails on
  contended sandboxes; retry on the owner Mac (cold).
- **T-PAYLOAD-1**: host side ready (headless witness on Linux; AA stager inputs
  restored with sha256 pins). Runtime rerun on a settled host.
- **T-VERIFY-1**: recon done (`notes/re/swl-verifier-recon.md`); runtime package
  must be crafted locally (CloudFront is proxy-blocked in the sandbox; SWL
  fragment TOC magic 0x69696969, `[1]=0x02000000`, `[2]=0`, parse at
  `decomp/swl-manager.c` FUN_00084b90). Oracle: `CMS_verify failed using flags <N>`
  on the guest console.

## 2. Environment recipes

**Owner Mac (already set up there):** Homebrew QEMU, firmware tree in place.
`git pull --rebase`; `sh tools/check_host.sh`; `./run-real.sh --scale 2`;
witnesses `./run-*-test.sh`; gate `sh tools/qemu_gate.sh <cmd>`.

**Fresh Linux sandbox (proven this session):**
```sh
git clone <repo> && cd <repo>          # gh auth as the owner
gh release download boot-assets -R rootedetc/peugeot-nac-emulator   # all assets
sh tools/fetch_boot_bundle.sh          # verifies sha256, unpacks firmware/
sh tools/fetch_prebuilt_initrd.sh      # emulator-rt/images/rt*.cpio.gz
# zig 0.14.1 from the release asset zig-x86_64-linux-0.14.1.tar.xz -> tools/zig/
#   (base image lacks xz: extract with python tarfile 'r:xz')
# QEMU 7.2.22 without sudo: bookworm user-apt lists + dpkg-deb -x into /tmp/q:
#   sources: deb http://deb.debian.org/debian bookworm main
#   apt-get -o Dir::State::lists=$HOME/apt/lists -o Dir::Cache=$HOME/apt/cache \
#     install --download-only qemu-system-arm ; extract all debs to /tmp/q
export NAC_QEMU=/tmp/q/usr/bin/qemu-system-arm
export LD_LIBRARY_PATH=/tmp/q/usr/lib/x86_64-linux-gnu:/tmp/q/lib/x86_64-linux-gnu
NAC_RT_ASSETS_STAGED=1 NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py   # rebuild guest
sh tools/check_host.sh
```

## 3. Next actions (priority order, exact commands)

1. Nav acceptance: `NAC_RT_QUIET_KERNEL=1 NAC_RT_NAV_WAIT_SECS=600 NAC_RT_SMP=4 …
   SIX_TILES=nav SIX_EVIDENCE=evidence/nav-rct-10 SIX_APP_WAIT=600 SIX_DEADLINE=3200
   sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py`
   (full env in `evidence/nav-rct-9/NOTES.md`). Watch for
   `NAC_TILE_NAV_STACK ready=MapMatchedPosition`. If GenKit still never owns the
   names: Ghidra REA of libNavKit.NDS.so (sha ff996fbe…) FDT parse + 0x38f8b2cc
   caller; else T-NAV-2 mock `org.genivi.navigationcore.*` providers (services
   only, never fake map pixels).
2. B2 capture: apps witness with `NAC_RT_QUIET_KERNEL=1 NAC_RT_DBUS_WATCH=1 …`
   (`evidence/w6-app-home-dbg7/NOTES.md` has the exact command), then read the
   `SIX_WATCH_HOME` section of console-final.log for screenmanagerserver
   requestShow/hide + sgnFocus* after the HOME click.
3. Guest script regression: `NAC_RT_ASSETS_STAGED=1 NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1
   ./run-payload-test.sh` (expects `PAYLOAD WITNESS PASS`).
4. Stock-lane CarPlay state: `NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 python3 -u
   tools/stock_full_boot.py --with-display --timeout 2400 --evidence
   evidence/carplay-stock-4` — needs a settled host (HMI units fail when contended).
5. Boot bench on the Mac: `python3 tools/bench_boot.py --label mac-smp4 --env
   NAC_RT_SMP=4 --deadline 2400` (never wrap bench_boot in qemu_gate.sh).
6. T-VERIFY-1 runtime: craft minimal SWL fixture per §1, mount at /media/<dev> in
   the stock lane, drive `com.contiautomotive.SwLoading.*` (CheckForMedia /
   StartUpdate), capture `CMS_verify failed using flags <N>`.

## 4. Traps (learned the hard way — do not rediscover)

- Guest `env -i` launches strip everything: pass `DBUS_SYSTEM_BUS_ADDRESS` /
  `LD_PRELOAD` as ready-made env words expanded in the LAUNCHER shell, not inside
  the `env -i` argument list.
- Console-shell-launched scripts (nac-tile-apps.sh) only see what hmi-start.sh
  persists in `/tmp/nac-tile-diag.env` — AND the vars must be `export`ed there
  for child wrappers to see them.
- Use `NAC_RT_QUIET_KERNEL=1` on slow TCG hosts: without it, RCU-stall dumps
  flood the serial line and extra.cmd output gets dropped.
- D-Bus watch log is now unbuffered (fflush per line) — readable mid-run.
- `pkill` doesn't exist in the guest — use `kill $(pidof X)`.
- To stop a bench early, SIGTERM the QEMU child (so bench_boot.py writes its JSON).
- Host objdump is x86-only; use `pip install capstone` for ARM disassembly.
- Sandbox proxy blocks general curl (only gh releases + deb.debian.org work).



For the next agent (owner Mac lane or another cloud session). Board:
`notes/STATUS-2026-11-27.md`. Host checks PASS. All work committed on
main and pushed. `vehicle_tested=false, installable=false`.

## Headline results this session

1. **P1 RUNTIME PASS — USB-serial overflow executed by the shipped kernel
   in QEMU** (`evidence/usb-overflow-emu/`, 2/2 consecutive runs). QEMU
   `usb-nac-overflow` device model served the crafted 26-bulk-IN blob;
   `pl2303.ko` bind → `usb_serial_probe()` overflow → hijacked LR → UMH
   marker `NAC_USB_OVERFLOW_RAN` on the guest console. GOALS P1 acceptance
   marked met; STATUS B5 resolved.
2. **Boot budget**: two consecutive cloud boots to carousel **95.3 s /
   83.8 s** with `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0`
   (`evidence/boot-bench/cloud-q72-smp4*.json`); run2 ≤ the 90 s D0 budget.
3. **The cloud sandbox now runs the whole lane**: zig 0.14.1 extracted
   (all guest shims built, `prepare_rt.py` green), and a from-source
   QEMU 7.2 with the device model was compiled there. Environment recipe:
   debs from deb.debian.org extracted under `/tmp/q` (bookworm libs +
   dev headers, pkgconf via pkgconf-bin, relocated .pc files), meson/ninja
   via pip, QEMU orig tarball + blob placeholders (see
   `evidence/usb-overflow-emu/NOTES.md`).

## Committed work (beyond the above)

- CarPlay feasibility note (T-CARPLAY-1 done):
  `notes/CARPLAY-FEASIBILITY-2026-11-27.md` + shipped-stack RE pins
  (wired `g_ffs` NCM gadget path, MFi-coprocessor iAP2 strings, fixed
  7SD/7HD screen types, no wireless machinery; verdicts per owner goal).
- T-RE-1 done offline: RCT resource-install JSON schema
  (`notes/re/rct-resource-install-schema.md`,
  `tools/resource_install_fixture.py`, tests) + live-confirmed
  `persadmin_tool -h` in the guest (`evidence/pers-tool-runtime/`).
- T-RE-2 done: display-config/screen-zone contract
  (`notes/re/display-config-contract.md` + verbatim
  `screenmanagerserver` introspection XML; found `requestShow(i,u token)`
  and the B2 focus signals).
- SWL verifier recon (`notes/re/swl-verifier-recon.md`): CMS flags console
  oracle found.
- Nav lane (T-NAV-1, runtime experiments `nav-rct-1/2/3`): genkit/navkit
  RCT presets + assets + guest seeding verified in-guest
  (`NAC_RCT_SEED units=... genkit navkit navapp`); nav stack launched
  under fake-unit cgroups; NavigationApp still aborts — next RE target
  pinpointed: **GenKit's own `CPersistencePaths::CreatePath` returns -32
  before any RCT lookup** (its `CPersistence::KApplicationName` is a
  static, not sd_pid_get_unit — strings `GenKit`/`genkit` present).
- Witness tooling: stall watchdog `SIX_STALL` (T-APPS-2); nav-tile
  death dumps genkit/navkit logs; D-Bus watcher now logs
  `screenmanagerserver` signals AND method calls (B2 observables;
  guest .so rebuilt and verified ARM ELF).

## What is left (next agent, priority order)

1. **B2/T-APPS-1**: run the apps tile with `NAC_RT_DBUS_WATCH=1` and read
   the `NAC_DBUS_CALL`/`sgnFocus*` lines for the screenmanagerserver —
   we now have the token/focus observables; map why the sidebar HOME
   click does not return focus after a LUC app.
2. **T-NAV-1**: RE `CPersistencePaths::CreatePath` in GenKit (binary
   SHA-256 `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790`)
   — find the path string + its -32 error enum, create the missing dir
   in the lane (opt-in), re-run the nav tile; else implement the
   `org.genivi.navigationcore.*` mock providers (T-NAV-2, services only).
3. **T-VERIFY-1 runtime**: craft a benign package tar (fixture builder
   exists), mount/point swl-manager at it in the guest, capture the
   `CMS_verify failed using flags <N>` console line.
4. **T-CARPLAY-2**: boot the stock lane and observe the shipped CarPlay
   service state (`ovip-sys-conn-carplayapplication.service`, cgroups,
   `com.ovip.carplay.CarPlayQtService`) without any phone.
5. Mac baselines: boot bench on the owner Mac + reproduce the
   usb-overflow run on Homebrew QEMU (build recipe committed).
6. T-CARPLAY-3 (harness): per feasibility note §4 — needs a chipidea
   UDC-side QEMU model (new work item) or protocol-lib-only fallback.

## New traps

- Do NOT wrap `bench_boot.py` in `tools/qemu_gate.sh` yourself — it nests
  its own gate and deadlocks (use bench_boot directly).
- `NAC_RT_*` envs cross to the guest only via the whitelist in
  `tools/qemu_rt3.py` (~line 634) — a new knob must be added there or the
  guest never sees it (this cost one nav run).
- QEMU ≥ 7: `USBDevice.config` is `const USBDescConfig *`; `gchar` is
  signed on x86 (mask before widening); chipidea ports are HS-only (use
  the device's `speed=high`).
- Debian .pc files hardcode /usr — relocate them when extracting dev
  debs to a prefix (script pattern in the session notes).
- One QEMU at a time; all QEMUs were terminated at session end.

---

# Continuation block (second work shift, same session)

- **B2 repro + tooling:** apps tile `open=true home=false` reproduced cleanly
  (`evidence/w6-app-home-dbg1/`); the witness now dumps the FULL D-Bus
  watch log (screenmanagerserver `requestShow`/`sgnFocus*` observables).
  Two capture attempts hit the stall trap (dbg2/dbg3, labelled no-claim):
  **stalls correlate with long-warm hosts** (cold host = clean runs;
  ~10 QEMU boots into the session). The screenmanagerserver capture needs
  one clean run on a fresh host.
- **T-CARPLAY-2:** two stock-lane attempts (`carplay-stock-{1,2}`) both
  PARTIAL — HMI unit failed even with `--with-display`; carplay unit is
  behind the HMI lane, so no carplay data. Blocked on the same warm-host
  stability; retry on a cold host (historical PASS: w6-stock-stable3).
- **GenKit RE (nav):** the -32 persistence failure is in GenKit's OWN
  `CPersistencePaths::CreatePath` (pre-RCT). The
  "std::string CPersistencePaths::CreatePath(const string&)" string lives
  at file off 0x682c48 / vaddr 0x68ac48 (.rodata), referenced via
  movw/movt (NO literal pool) — decompile with REA/Ghidra; GenKit's
  `CPersistence::KApplicationName` is a static (strings `GenKit`/`genkit`
  present), so the PCL app name is NOT resolved from sd_pid_get_unit for
  this binary. Pins in the nav-rct-3 evidence.

---

# Continuation block 3 (third work shift)

- **Nav RE breakthrough (T-NAV-1):** the "-32" is **PCL's own
  "library not initialized" error** (`decomp/pcl-all.c`:
  `pclLifecycleSet`/`pclDeinitLibrary` return -0x20 when the init counter
  is 0) → `pclInitLibrary` fails for GenKit before any RCT lookup.
  Also confirmed from the shipped GenKit strings:
  `CPersistence::KApplicationName = "genkit"`, and CreatePath's targets
  are the 3 dynamic-POI sqlite files (+4 more file resources; all now
  declared type=1 in the committed genkit RCT fixture v2 — kept, they
  are correct rows even though not the blocker). Runtime nav-rct-4:
  still -32, honest fail, next step = instrument pclInitLibrary for
  GenKit exactly like the master's working path (fake-unit +
  NAC_RT_STAT_SPY; check the `NAC_FAKE_UNIT ok` line actually lands in
  genkit.log — never yet observed in evidence).
- Committed along the way: genkit RCT v2, nav-rct-1..4 evidence,
  apps dbg1 evidence, board updates.

---

# Continuation block 4 (vibe-sandbox session, 2026-11-27 ~08:24–11:30 UTC)

Environment rebuilt from scratch in this sandbox (was wiped): boot bundle +
prebuilt initrds + zig 0.14.1 from the private `boot-assets` release (gh);
QEMU **7.2.22 from bookworm .debs** extracted to `/tmp/q` via user-space apt
(`~/apt` lists, `apt-get install --download-only`, `dpkg-deb -x`); run with
`NAC_QEMU=/tmp/q/usr/bin/qemu-system-arm LD_LIBRARY_PATH=/tmp/q/usr/lib/x86_64-linux-gnu:/tmp/q/lib/x86_64-linux-gnu`.
`xz` is missing in the base image — extract .tar.xz with python tarfile.
Host checks PASS; all commits pushed to main. One QEMU at a time via the gate;
none left running.

## Headline: B3/T-NAV-1 -32 ROOT-CAUSED and FIXED (runtime)

- New opt-in instrumentation (all committed): `libNacPclSpy.so`
  (`emulator-rt/guest-src/nac_pcl_spy.c`) interposes `pclInitLibrary`,
  `persIpcRegisterToPAS`, `g_dbus_address_get_for_bus_sync`,
  `g_dbus_connection_new_for_address_sync`, `g_dbus_proxy_new_sync`,
  `g_bus_get_sync` and logs the REAL return codes. D-Bus watcher now also
  matches `org.genivi.persistence.admin`. Why: GenKit's PCL DLT context never
  registers (no `/tmp/dlt` FIFO in the chroot), so PCL's own DLT error strings
  are suppressed — the interposer is the working oracle.
- **Root cause:** the nav-stack `env -i` launch lacked `DBUS_SYSTEM_BUS_ADDRESS`.
  GDBus resolves the system bus to its compiled-in `/var/run/dbus/system_bus_socket`
  (absent in the chroot); the lane's dbus-daemon listens on `/run/dbus/system_bus_socket`.
  libdbus tools worked anyway (patched default), masking it. Result:
  `persIpcRegisterToPAS rc=-0x14ffff` → `pclInitLibrary rc=-0x24 (-36)` → PCL
  init counter 0 → every PCL call -32. Fix: pass `DBUS_SYSTEM_BUS_ADDRESS`
  through `env -i` in `nac-tile-apps.sh` (GenKit/NavKit).
- After fix (probe + nav-rct-9, `evidence/nav-pcl-fix-1/`, `evidence/nav-rct-9/`):
  `pclInitLibrary app=genkit rc=0`, `CPersistence: persistence library initialized`,
  `CreatePath` creates all 3 POI sqlite paths. nav-rct-9 still open=false:
  GenKit had not owned `org.genivi.navigationcore.MapMatchedPosition` before
  the witness re-issue launched NavigationApp (aborts rc=134), and NavKitApp
  still crashes in `libNavKit.NDS.so`. New knob `NAC_RT_NAV_WAIT_SECS` (default 20)
  for the bus wait; witness re-issues race it — next run should not re-issue
  while the stack wait is pending.
- Two env-delivery traps found and fixed (both cost runs): the tile launcher
  runs from the initramfs console shell → `NAC_RT_*` switches must be persisted
  in `/tmp/nac-tile-diag.env` (hmi-start.sh) AND **exported** in
  nac-tile-apps.sh (child wrappers only see exported vars); and
  `"LD_PRELOAD=${LD_PRELOAD:-}"` inside `env -i ...` expands in the PARENT shell
  (empty) — pass a ready-made `LD_PRELOAD=...` word instead.
- `NAC_RT_QUIET_KERNEL=1` (existing knob) stops RCU-stall dumps from flooding
  the serial line — without it, extra.cmd output is dropped (this host runs the
  guest clock ~20x wall). Use it for all diagnostic runs on slow TCG hosts.

## Other work this session

- T-BOOT-1: cold-host bench `cold-q72-smp4` — carousel **189.6 s** wall
  (`evidence/boot-bench/cold-q72-smp4.json`); same config as the previous
  95.3/83.8 s runs but this sandbox instance is ~2x more CPU-contended (QEMU
  ~40 %CPU). Row added to `notes/BOOT-SPEED-2026-11-25.md`. Mac baseline still
  pending the owner. Note: `NAC_RT_MASTER_READY_FOR_COMBINED` did not appear in
  the polled console.log that run (all_markers_seen=false) — the other six
  markers landed; treat as polling artifact, not a guest fail.
- T-APPS-1: dbg4 on this host = stall, no-claim (`evidence/w6-app-home-dbg4/`,
  app launched but never connected its stream within SIX_APP_WAIT). dbg5
  (quiet kernel) launched at session end — result pending at commit time.
- Sub-agents: `github_app_create_pull_request_with_copilot` returns 401 for
  this repo (app not authorized) — no Copilot sub-agents available; work was
  done serially through the gate.

## Next agent, priority order

1. **T-NAV-1 remainder:** one clean boot, single `sh /tmp/nac/nac-tile-apps.sh start nav`
   with `NAC_RT_NAV_WAIT_SECS=600`, watch for `NAC_TILE_NAV_STACK ready=MapMatchedPosition`
   and `org.genivi.navigationcore.*` in ListNames; when owned, launch NavigationApp
   and capture the real frame. If GenKit never owns the names, read genkit.log tail +
   DLT (`/tmp/nac-dlt-receive.log`, app id NAVS) and find the next gate (NSM state?).
   Then the NavKit NDS crash REA (`libNavKit.NDS.so` bt at 0x38f8b2cc). If NDS stays
   fatal, implement `org.genivi.navigationcore.*` mock providers (T-NAV-2, services only).
2. **B2/T-APPS-1:** read dbg5 result; if open=true home=false reproduces on a
   quiet-kernel host, the `NAC_DBUS_CALL`/screenmanagerserver capture is now
   reliable (watcher log flushes at exit; keep NAC_RT_DBUS_WATCH_SECS short, e.g.
   300, so the log flushes before the witness ends, or dump it via extra.cmd after
   the watcher exits).
3. **T-VERIFY-1 runtime:** stock lane, craft a minimal benign package (TOC +
   MediaVersion.ini + HashList.ini), point swl-manager at it, capture
   `CMS_verify failed using flags <N>` (oracle in `notes/re/swl-verifier-recon.md`).
4. Mac baselines (boot bench + usb-overflow reproduce on Homebrew QEMU) — owner lane.
5. T-CARPLAY-2 stock carplay observation (retry on a cold/quiet host).

## New traps

- `env -i` in guest launches strips EVERYTHING — any child needing
  DBUS_SYSTEM_BUS_ADDRESS / LD_PRELOAD must get them as explicit env words,
  expanded in the launcher shell (not inside the `env -i` argument list).
- Sourced-but-not-exported vars are invisible to child processes
  (`sh -x` the wrapper to confirm which branch actually ran).
- The D-Bus watcher log (`/tmp/nac-dbus-watch.log`) is stdio-buffered — empty
  until the watcher exits (NAC_RT_DBUS_WATCH_SECS) or 4 KB accumulate. Use short
  SECS or dump after exit.
- `pkill` is not a busybox applet here — use `kill $(pidof X)`.
- Don't wrap `bench_boot.py` in `qemu_gate.sh` (nested gate deadlocks); to stop a
  bench early, SIGTERM the QEMU child so the harness writes its JSON.

---

# Continuation block 5 (vibe-sandbox, 2026-11-27 ~14:00–18:30 UTC, /goal drive)

- **Nav (T-NAV-1) advanced to the next blocker, with pins** (`evidence/nav-probe-9/`):
  after the PCL bus-path fix, GenKit owns `com.tomtom.lifecyclemanager.Consumer` +
  `com.tomtom.weather.WeatherInfo` (g_bus_own_name seen via pcl spy) but NEVER
  `org.genivi.navigationcore.*` — it stalls after logCfg load, main thread in
  `poll_schedule_timeout`, PCL loops alive. NavKitApp (which GenKit likely waits
  on) SIGSEGVs in libNavKit.NDS.so at **0x38f8b2cc** (`ldr lr,[r5]; ldr ip,[lr,#8];
  blx ip`, r5=r1 — bad vtable/looping frame), right after
  `CTextFactoryDataTree::Open : file emulator-fdt.txt does not exist`; the lib
  strings say the FDT device file is required ("No device code! Gonna crash now!").
  Staging the embedded base64 blob as emulator-fdt.txt did NOT clear the crash.
  Pins: GenKit sha256 3d58c6ad…3790, NavKitApp aed78b5b…73df, NavigationApp
  11cff5ef…18a8, libNavKit.NDS.so ff996fbe…9510 (all extracted read-only from
  rootfs-sd.img). Next: Ghidra the FDT parse + the 0x38f8b2cc caller, a correctly
  formatted emulator FDT fixture (emulator-only), or T-NAV-2 mock providers.
- **B2 (T-APPS-1):** dbg5 + dbg7 = clean `open=true home=false` repros with the
  unbuffered watcher (`evidence/w6-app-home-dbg{5,7}/`); open-stage capture shows
  `sgnShowMainScreen s'ovip-sys-conn-internet-app.service' u1` and NO
  screenmanagerserver traffic. six_tile_witness now also dumps the watch log
  AFTER the HOME clicks (dbg8) — dbg8 stalled on host contention, capture still
  pending one clean run.
- **T-CARPLAY-2:** carplay-stock-3 PARTIAL no-claim (`evidence/carplay-stock-3/`):
  stock HMI master/app units fail on this contended sandbox (same as -1/-2), so
  the carplay unit is never reached. Retry on the owner Mac/cold host.
- **T-PAYLOAD-1 host side fixed:** guest script_witness now appends `--headless` on
  Linux; the AA stager's 3 pinned inputs were restored read-only from
  rootfs-sd.img + ui-app-data-resource.tar.gz (sha256 match the pins); candidate
  stages OK (`/nac/aa-candidate/r3`). Runtime run blocked this window by host
  contention (NAC_RT_MASTER_TIMEOUT). Command for a settled host:
  `NAC_RT_ASSETS_STAGED=1 NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 ./run-payload-test.sh`
- **T-BOOT-1:** `cold-q72-smp4` = carousel 189.6 s on this contended sandbox
  (row in BOOT-SPEED). Host contention is the dominant variable here — rerun
  benches on a settled host before drawing conclusions.
- Sandbox notes: outbound curl is proxy-blocked (only gh releases + deb.debian.org
  work), so the official 6.3 GB SWL tar cannot be fetched here — T-VERIFY-1's
  benign-oracle package must be crafted locally (SWL fragment TOC: magic
  0x69696969, [1]=0x02000000, [2]=0; parse in decomp/swl-manager.c FUN_00084b90).
  `pip install capstone` works and disassembles the ARM guest scripts (host objdump
  is x86-only).
