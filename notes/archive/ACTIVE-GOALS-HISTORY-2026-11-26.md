# ACTIVE GOALS — cloud takeover

> **2026-11-26 22:15 root-agent addendum (Mac, live).** Stock lane PASS again:
> `evidence/m5-20261126-220118` (REPORT_DONE, 0 failed, frames, sidebars). The
> new group probe shows the temperature GroupLoader loaded (`group`+`item`) but
> the time group nil; sidebar windows still not composited. `NAC_RT_STATUSBAR_REPARENT=1`
> is implemented (opt-in; settings strict PASS `evidence/w6-statusline-reparent1`);
> stock frame proof queued as `evidence/w6-statusline-reparent-stock1`. Apps/Nav:
> the empty RCT seed unblocks PCL open but the master save still fails with
> `resource not in PRCT : ERG_OVIP_HMI_LAST_APP_ID` / `CKey::save(HmiSessionState)=FALSE`;
> HmiAfwk remains absent (`NAC_W1_HMIAFWK_NODE com=0`) and needs the real
> user-switch/`onUserChangeDetected` path. Full details + safety note in
> `notes/CLOUD-HANDOFF-2026-11-26.md` addendum.

> **Cloud session 2026-11-26 (this sandbox).** Status: ACTIVE.
> Environment rebuilt (boot-bundle + Zig from the private release, QEMU
> 10.0.13 in ~/.local/qemu). Sandbox-critical lesson: the full
> luc/statusbar lane needs **NAC_RT_SMP=4 on this host** (SMP=1 wedges the
> system bus under guest load ~12; kills 2..5 consoles) — the Mac default
> stays SMP=1. Shim v2 works in-boot (owns systemd1, answers GetAll/
> Subscribe; JobRemoved/PropertiesChanged emission + unit props ready for
> the first StartUnit). Verified: carousel + InternetApplication launch on
> the strict witness (`evidence/w6-apps-shim3/4`). Apps still 0 screen
> slots. Root-cause chain found 2026-11-26: (a) v204 `systemctl --user`
> never reaches the shim Manager, so the stock luc-manager.body never ran:
> `/tmp/luc-manager.fifo` absent; (b) `luc-manager.sh` only daemonizes when
> `/proc/$PPID/cmdline` contains `/bin/systemd` — now spawned under a parent
> whose cmdline carries that marker (shipped script untouched); (c) NSC
> still parked after Manager.Subscribe — next probe data:
> `GetNodeState=(2,1)`, `GetApplicationMode=(0,4)`, NSC tree
> `/org/genivi/NodeStartupController{,1}` introspected per boot.
> `vehicle_tested=false`, `installable=false`; never claim on-car or
> flashable proof; never edit shipped firmware/QML/binary bytes.

> **2026-11-26: everything is on `main` now.** The owner merged the local
> continuation branch. Read `notes/CLOUD-HANDOFF-2026-11-26.md` first — it has
> the verified state, dead ends and the concrete night tasks (start with the
> systemd1 shim for Apps/Nav). Also read
> `notes/LOCAL-CONTINUE-2026-11-25.md`. Verified on the owner's Mac:
> media/phone/settings/**drive** PASS = 4/6 strict; stock lane PASS with
> 0 failed units but sidebar clock/temp empty; Apps/Nav blocked on the stock NSC
> LUC path because `systemd --user` segfaults. Correction: the statusline SHM
> segment **exists** and records write (the old "absent" was a helper key bug);
> the real gap is the status-bar QML/window renderer. Cloud sandbox claims below
> stay as historical record, not current acceptance.

## 2026-11-26 late-evening cycles (root agent, owner Mac) — LUC chain proven, show half data-blocked

Biggest progress since the cloud handoff (all real gated boots, one QEMU,
`snapshot=on`; each cycle's raw console committed under `evidence/`):

- `w6-luc-target-3`: **systemd1 target synthesis works.** After fixing D-Bus
  object-path escaping (`focussed.target` -> `.../unit/focussed_2etarget`;
  the v3 shim died from an invalid object path) the shim emits the three
  startup-target `JobRemoved`s; the real NSC `target_startup_monitor` reads
  `ActiveState=active` and sets NSM node state 2 -> 3 -> 4 -> 5
  (**FullyOperational**; previously always 2). NSM DLT:
  `LC: node state : 2/3/4/5`; probe `GetNodeState=(5,1)`.
- `w6-luc-seed-1`: **`StartUnit luc@...` achieved through the stock NSC LUC
  flow.** New opt-in helper `libNacLucSeed.so` makes the three real NSC calls
  (`BeginLUCRegistration` -> `RegisterWithLUC(a{ias})` ->
  `FinishLUCRegistration`); the real NSC writes
  `/var/lib/node-startup-controller/last-user-conext`
  (`Updated LUC to: {0: ['luc@ovip-sys-conn-internet-app.service']}`), a
  restart replays it (`Starting LUC app: luc@...`) and the shim executes the
  stock `luc-client.sh` body (`StartUnit unit=luc@...`).
- `w6-luc-session-2`: the production conductor sessions were driven through
  the public NSM API (`LUCRegisterSession`, `AudioLUCRegisterSession`); the
  master reacts exactly as decompiled (`ForegroundLUCRegisterSession` becomes
  active; NSMC logs `LC: Foregorund LUC stored` / `LC: Audio LUC stored`).
- `w6-luc-watch-1`: a passive D-Bus watcher proved the master never emits
  `ClientBroker.sgnShowMainScreen` in this lane.
- `w6-luc-persist-1`: fake systemd unit cgroups (`NAC_RT_FAKE_UNITS=1`) make
  `sd_pid_get_unit()` resolve, which removes NSM's "Failed to retrieve systemd
  unit name" and makes PCL identify the master as
  `ovip-sys-hmi-uifwkmasterprocess`. **Remaining blocker is data, not logic:**
  the factory persistence RCT/factory data (`resource-table-cfg.itz`,
  `configurable-default-data.itz`, `/Data` factory tree) is not in the shipped
  emulator artifacts (rootfs `find / -name '*.itz'` = nothing; `/Data` is an
  emulator tmpfs), so `HMIMaster::readLastUserContext()` cannot load the Last
  User Context and `notifyAlive()`/`startLUCApp()` can never fire. Apps/Nav
  show half is therefore recorded BLOCKED on missing factory persistence data;
  reproducing `sgnShowMainScreen` another way would be faking, which the rules
  forbid.
- Freeze-cause correction: the cloud "NSC spawn freeze" was a dropped
  line-continuation backslash in `hmi-start.sh` (commit `6d086fd`) that ran NSC
  synchronously; fixed with a load-bearing comment.

- Task C: stock lane re-verified **PASS** after this session's changes —
  `evidence/w6-stock-stable3`: `NAC_FULLOS_REPORT_DONE`,
  `NAC_FULLOS_FAILED_COUNT n=0`, stream + 6 frames, both sidebars attach, real
  carousel PNG (clock/temp text still absent, known blocker).
- Task B: offscreen QPA diagnostic (`evidence/w6-offscreen-mac1`) — the stock
  HMI runs under offscreen but reports `SCREENAREA_UNAVAILABLE zone=-2` and
  never reaches carousel/sidebar attach; offscreen is not a viable statusline
  route. Acceptance remains unmet (no fake UI).

- Goal round 1 (late evening): closed the remaining show-path questions.
  Live D-Bus walk proved the Internet app exports no show method; full
  `libHMIMasterLib` decompile proved every show path needs a working
  persistence `mRequestedAppId`; compiled factory fallbacks are
  `ovip-sys-radio-app.service` (context) and `ovip-sys-hmi-settings.service`
  (fallback LUC). Shipped `run_after_Full_SWL.sh` names the vendor-only
  artifacts (`PSA_NAC_WAVE2_ALL_ResourceInstallation.tar.gz`,
  `genivi-pers_4096.ubifs.fsn`) that provide the missing RCT/factory data.
  Apps/Nav remain **BLOCKED on vendor-provisioned persistence data** — no
  legitimate stock path exists from the shipped artifacts. Evidence:
  `evidence/w6-app-diag-1`, `evidence/w6-app-diag-2`,
  `notes/RE-LUC-CHAIN-2026-11-26.md`.

- **Goal round 2 breakthrough: Apps tile OPENS.** Recovered the persistence
  RCT data format from the public Tizen IVI `profile.ivi.persistence-common-object`
  source and the shipped binaries (`LocalDB(ResourceID TEXT PRIMARY KEY,
  DataSize INTEGER, Data BLOB)`, row = 212-byte `PersistenceConfigurationKey_s`;
  exact lookup path `<app>/shared_public/resource-table-cfg.itz` for ldbid 0,
  resolved from GOT `gLinkedSharedPublicWtPath`). Generated
  `tools/make_rct_fixture.py` data fixture makes
  `CPersistence::CKey::save(LastAppId)` return TRUE; with a stable broker
  descriptor (`NAC_W1_ONCE=1`) the tile router's stock
  `sltMainScreenActive(unit)` sets `mRequestedAppId`, the app's own
  `sltAlive` matches and the master's `startLUCApp` shows it:
  **`SIX apps open pixels=4316`, connected frame, `evidence/w6-app-lucshow-6`**.
  Remaining for tile PASS: HOME return after the LUC app owns the content zone
  (witness now clicks the stock sidebar HOME icon). Then Nav tile and the full
  six-tile witness.

Update this file every 30–60 minute cycle. Status values: TODO / ACTIVE / PASS /
BLOCKED. A PASS needs markers + stream + PNG + HOME.

> **Session ended 2026-11-25 (sandbox takeover handed back to the owner).**
> Full handoff with root causes, PASS tally, open leads and exact commands:
> `notes/CLOUD-HANDOFF-END-2026-11-25.md`. Sandbox tally: settings/media/
> phone PASS in-sandbox; drive/apps/nav + stock clock/temp still open.

## Cloud session 2026-11-25 (Linux sandbox, Debian 13 x86_64)

- Repo cloned via connector after access grant; `main` at bd2e0e7.
- Boot assets fetched from the private `boot-assets` release and SHA-256
  verified: `tools/fetch_boot_bundle.sh` + `tools/fetch_prebuilt_initrd.sh`
  + Zig 0.14.1 from the release (`tools/zig/zig`). `check_assets.py --staged`
  → ASSETS OK. `NAC_RT_MINIMAL=1 NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py`
  rebuilt the guest guest script and both initrds cleanly. `sh tools/check_host.sh`
  → HOST CHECKS PASS.
- QEMU: no sudo → 50+ Debian trixie .debs downloaded with user apt lists and
  extracted into `~/.local/qemu`; `qemu-system-arm` 10.0.13 runs via wrapper
  `/home/appuser/bin/qemu-system-arm` (sets LD_LIBRARY_PATH), exported as
  `NAC_QEMU` from `/workspace/nac-env.sh`.
- Host tooling fix (this session): `tools/six_tile_witness.py` and
  `tools/fom_popup_witness.py` only wired the witness loop into the macOS
  AppKit viewer; on Linux they fell through to the Tk frontend and died on
  `import tkinter`. Both now use the `combined_witness.py` pattern
  (`run_headless_viewer = witness` + `--headless` on non-darwin).
- Boot discipline: the tool kills long foreground commands at ~10 min, so gated
  witnesses are launched detached (`setsid nohup sh /workspace/run-gated.sh
  <log> <cmd>`) — the gate lock stays held by the detached session for the
  whole run, one QEMU globally. One orphan from a tool-timeout kill was cleaned
  (evidence kept under `evidence/cloud-20261125-settings/orphan-1/`).
- Cycle 1: settings tile witness repro run in progress
  (`evidence/cloud-20261125-settings`). Attempt 1 hit `SIX TIMEOUT before
  carousel` — with the witness's default `NAC_RT_DBUS_TRACE=1` flooding the
  serial console, the TCG boot here is too slow and the master never owned
  `org.ovip.uifwk` before the deadline (console saved as
  `evidence/cloud-20261125-settings/timeout-1-console.log`; profile-mock
  notify fired, master mid-init). `six_tile_witness.py` now uses
  `os.environ.setdefault` for its env block, so cloud callers can override
  the noisy flags; attempt 2 runs with `NAC_RT_DBUS_TRACE=0
  SIX_DEADLINE=7200` into `evidence/cloud-20261125-settings2`.
- W5 statusline SHM fix (cycle 1): in `m5-20261125-005452` the broker's
  `statusline_shm write` reported `state=absent keyfile=absent` — write mode
  only tried the (mis-guessed) Qt key file, so the write never landed and all
  group records read back `flag=0 owner="" path=""`. `nac_statusline_shm.c`
  write mode now also scans `/proc/sysvipc/shm` like read mode, and
  `stock-overlay/broker.sh` re-writes the records inside the 90 s broker loop
  (the HMI can re-initialise the segment when its status-bar screens attach).
  Helper rebuilt (`libNacStatuslineShm.so`, 5880 bytes); takes effect on the
  next `stock_full_boot.py` image build.
- RE finding (cycle 1, host-side from `rootfs-sd.img` via debugfs, read-only):
  in the stock lane the HMI's `QServiceManager::loadInterface` for
  `com.ovip.afw.HmiAfwk.{InternalApp,Settings,CommandManager}Interface`
  returns **valid in-process objects (error=0)** — the HMI maps
  `libHmiAfwkService.so` itself (see `evidence/m5-20261125-004946/console.log`
  `NAC_HMI_QSF` lines). The remote `/com/ovip/afw/HmiAfwk/*` objects on
  `org.ovip.uifwk` are absent, but the HMI client path does not need them; the
  empty clock/temp text is therefore downstream (SHM records / visibility
  flags), not the remote publication. P0-A refocused accordingly.
- RE finding (cycle 2, same method): the master binary imports only
  `uifwk::registerUIFwkTypes()` from `libHmiAfwkService` and never references
  `createInstance`/`installService`/`loadAdaptor` directly; the
  "HmiAfwkService" string exists only in app binaries (clients) + the service
  XML. Publication is via QSF `IServiceManager` virtual calls inside the
  master, gated on its init (NSM/LUC) completing. In this sandbox the master
  never completes init inside the witness deadlines (diagnostic lane: stuck
  in the `org.ovip.uifwk` wait loop >35 min with the profile-mock notify
  delivered; stock lane: master unit killed by systemd stop-timeout).
- Cycle 2 boots: `evidence/cloud-20261125-settings` (attempt 1: TIMEOUT before
  carousel, DBUS_TRACE flooding serial) and `…-settings2` (attempt 2:
  DBUS_TRACE=0, killed by lead at 35 min while still in the master-name wait —
  premature; the loop exits after 300 attempts and proceeds regardless).
  Stock lane `evidence/cloud-20261125-m5b`: PARTIAL — systemd reached
  Multi-User + the NAC target, but the 3600 s wall timeout hit before
  REPORT_DONE; `date-and-time.service` crash-looped (13×) and the
  master/uifwkappprocess units were stop-timeout-killed. No stream/frame.
  Sandbox TCG here is far slower than the owner's Mac: full boots exceed 1 h.
- Cycle 3: settings attempt 3 (`evidence/cloud-20261125-settings3`) reached
  HMI launch but `NAC_RT_COMBINED_HMI_READY=0` and the **system bus wedged**
  (`NameHasOwner`/`connect` → NoReply even at 20 s) — master never owns
  `org.ovip.uifwk` in this sandbox. Stock lane m5b (3600 s) PARTIAL: reached
  Multi-User + NAC target, but master/app units stop-timeout-killed, no
  stream. Full account: `notes/CLOUD-SESSION-2026-11-25.md`.
- Orchestration (cycle 5): subagent tasks filed as issues (Copilot PR
  delegation 401s — the app isn't installed on this repo; issues carry the
  full briefs): **#1 boot speed** (bench harness `tools/bench_boot.py` +
  `NAC_RT_SMP/TCG_THREAD/MEM` knobs + `notes/BOOT-SPEED-2026-11-25.md` on main;
  lead is running the base-config bench now), **#2 P0-C clock/temp PNG**,
  **#3 P0-A master publish RE**, **#4 P0-B apps/nav frames**. Each issue lists
  owned files, acceptance, and the safety invariants.
- Next (see `notes/CLOUD-SESSION-2026-11-25.md` §5–6): read
  `evidence/boot-bench/base-smp1-multi-1G.json` (in flight), then bench
  `NAC_RT_SMP=2/4`; stock lane m5d evidence in `evidence/cloud-20261125-m5d/`;
  on a faster host `SIX_TILES=apps SIX_DIAG=1` for P0-B.
- Cycle 6 — ROOT CAUSE of "no NACF stream in sandbox": the emulated FEC PHY
  reported **NO-CARRIER** for the whole boot (MDIO read timeouts under TCG;
  kernel log showed `Link is Up` only after a manual `ip link set eth0
  down/up`). `connect(10.0.2.2:5555)` therefore always failed *silently*
  (`stream_connect()` returned -1 with no log), and since the HMI stops
  swapping once idle, `send_frame_packet()` never ran again → 0
  `NAC_RT_STREAM_CONNECTED`. Verified live in `evidence/cloud-20261125-settings5/`
  (guest probes P6–PD: carrier 0→1 after link cycle, `nc` probe rc=0,
  TIME_WAIT sockets to 10.0.2.2:5555). Fixes on main:
  `nac_stream_bridge.c` input thread now connects when `stream_sock < 0` and
  re-sends `cached_frame` (idle HMI can always (re)establish the stream), and
  `stream_connect()` logs `NAC_RT_STREAM_CONNECT_FAIL errno=` (throttled);
  `rt-start.sh` waits for `/sys/class/net/eth0/carrier == 1` (up to 90 polls,
  re-cycling the link every 10) before starting services, printing
  `NAC_RT_NET_CARRIER=`. Rebuilt `rt.cpio.gz`; witness rerun as
  `evidence/cloud-20261125-settings6` (NAC_RT_SMP=4).
- Cycle 7 — **SETTINGS tile PASS reproduced in-sandbox**
  (`evidence/cloud-20261125-settings7`, `SIX DONE pass=True`, commit
  `3020853`): `NAC_RT_STREAM_CONNECTED=10.0.2.2:5555`, real SettingsApp via
  broker `sltRequestShowSettingsPrimaryPanel`, **33,786 non-black px —
  byte-identical count to the owner's `evidence/guard-settings`**, HOME
  return focus=hmi. Two follow-up fixes were needed: the host viewer can drop
  an idle HMI socket and the guest never noticed (input_thread `recv<=0` now
  shutdown()s the fd and reconnects + re-sends the cached frame), and the
  tile router now performs the sidebar HOME host-side when the guest push is
  rejected (logged `host-only`). media,phone,drive repro running next
  (`evidence/cloud-20261125-mpd`), then `SIX_TILES=apps,nav SIX_DIAG=1`
  (P0-B) and the stock lane with SMP=4 (P0-C).

| # | Goal | Owner | Status | Next action / evidence |
|---|---|---|---|---|
| G1 | Full OS emulation, all six tiles + clock/temp | lead | ACTIVE | sandbox PASS: settings (settings7, 33,786 px), media (mpd, 10,712 px), phone (mpd3, 11,904 px); drive/apps/nav open |
| G1a | Media tile | W1 | PASS | `evidence/verify-media-hooks`, 10,712 px; sandbox `evidence/cloud-20261125-mpd` (10,712 px, pass) — TCG flake: aborts rc=134 pre-swap on some boots |
| G1b | Phone tile | W1 | PASS | `evidence/final-phone`, 11,904 px; sandbox `evidence/cloud-20261125-mpd3` (11,904 px, pass) |
| G1c | Settings tile | W1 | PASS | `evidence/guard-settings`, 33,786 px; sandbox `evidence/cloud-20261125-settings7` (33,786 px, `SIX DONE pass=True`) |
| G1d | Drive tile | W1 | PASS (owner) / OPEN (sandbox) | `evidence/guard-drive`, 22,428 px; sandbox: DriveApplication launches (CEA stack ok) but aborts rc=134 after NAC_QT_NATIVE_INTERFACE_FALLBACK 4/4 in dan |
| G1e | Internet/Apps tile | W4 | BLOCKED | smp4: master owns `org.ovip.uifwk` + `...screenmanagerserver`; shm `shm.screens.uifwk.ovip` readable (838,560 B, 1000×728) but **slots=0** — InternetApplication never registers; probe running (`evidence/cloud-20261125-apps1`, SIX_DIAG wchan + NAC_TILE_DBUS_TRACE=1) |
| G1f | Navigation tile | W4 | BLOCKED | same; nav starter launched but no LAUNCH marker in dan (extra.cmd backlog); focused probe next |
| G1g | Status-line clock/temp | W5 | BLOCKED | SHM group 0/1 writes, QML text empty; force helper boot PARTIAL |
| G1h | Stock-systemd entire OS | W5 | PARTIAL PASS | 0 failed units, carousel + sidebars/art; clock text missing |
| G2 | Guest script/device model lane + native UI | lead | PASS/PARTIAL | FOM popup PASS (`evidence/r28`); manager planned |
| G3 | Hardware entry point | lead | TODO | Pi Zero 2 W plan; needs bench |
| G4 | Widescreen CarPlay | lead | BLOCKED | needs iPhone + car/bench |
| G5 | Wireless CarPlay | lead | BLOCKED | needs phone/BT/WLAN/car |
| G6 | Hidden/debug inventory | lead | ACTIVE | FOM/diagnosis inventory started |

Next: HmiAfwk/master provider → Apps/Nav + statusline; run six-tile acceptance;
then commit/update this board.
