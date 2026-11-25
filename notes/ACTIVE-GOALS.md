# ACTIVE GOALS — cloud takeover

Update this file every 30–60 minute cycle. Status values: TODO / ACTIVE / PASS /
BLOCKED. A PASS needs markers + stream + PNG + HOME.

## Cloud session 2026-11-25 (Linux sandbox, Debian 13 x86_64)

- Repo cloned via connector after access grant; `main` at bd2e0e7.
- Boot assets fetched from the private `boot-assets` release and SHA-256
  verified: `tools/fetch_boot_bundle.sh` + `tools/fetch_prebuilt_initrd.sh`
  + Zig 0.14.1 from the release (`tools/zig/zig`). `check_assets.py --staged`
  → ASSETS OK. `NAC_RT_MINIMAL=1 NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py`
  rebuilt the guest payload and both initrds cleanly. `sh tools/check_host.sh`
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
- Next (see `notes/CLOUD-SESSION-2026-11-25.md` §5): on a faster host, rerun
  the stock lane with a large `--timeout` to validate the SHM-write fix and
  hunt the clock/temp PNG (P0-C); fix the diagnostic-lane bus wedge (report
  §5.1); then `SIX_TILES=apps SIX_DIAG=1` for P0-B. m5c (9000 s) also stalled
  in `NAC_FULLOS_HMI_ASSETS_BEGIN` with the prepare job FAILED — sandbox
  TCG cannot fit a full stock boot in <2 h wall.

| # | Goal | Owner | Status | Next action / evidence |
|---|---|---|---|---|
| G1 | Full OS emulation, all six tiles + clock/temp | lead | ACTIVE | 4/6 tiles PASS; HmiAfwk is the linchpin; cloud repro of settings PASS running |
| G1a | Media tile | W1 | PASS | `evidence/verify-media-hooks`, 10,712 px |
| G1b | Phone tile | W1 | PASS | `evidence/final-phone`, 11,904 px |
| G1c | Settings tile | W1 | PASS | `evidence/guard-settings`, 33,786 px |
| G1d | Drive tile | W1 | PASS | `evidence/guard-drive`, 22,428 px |
| G1e | Internet/Apps tile | W4 | BLOCKED | master owner=1, WiFi mock ready, app registers 0 shm slots → HmiAfwk |
| G1f | Navigation tile | W4 | BLOCKED | same; map placeholder staged, GPS mock pending |
| G1g | Status-line clock/temp | W5 | BLOCKED | SHM group 0/1 writes, QML text empty; force helper boot PARTIAL |
| G1h | Stock-systemd entire OS | W5 | PARTIAL PASS | 0 failed units, carousel + sidebars/art; clock text missing |
| G2 | Payload/exploit lane + native UI | lead | PASS/PARTIAL | FOM popup PASS (`evidence/r28`); manager planned |
| G3 | Hardware entry point | lead | TODO | Pi Zero 2 W plan; needs bench |
| G4 | Widescreen CarPlay | lead | BLOCKED | needs iPhone + car/bench |
| G5 | Wireless CarPlay | lead | BLOCKED | needs phone/BT/WLAN/car |
| G6 | Hidden/debug inventory | lead | ACTIVE | FOM/diagnosis inventory started |

Next: HmiAfwk/master provider → Apps/Nav + statusline; run six-tile acceptance;
then commit/update this board.
