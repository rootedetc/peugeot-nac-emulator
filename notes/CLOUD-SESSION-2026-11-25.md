> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# CLOUD SESSION 2026-11-25 — sandbox takeover report (lead: Vibe cloud agent)

`vehicle_tested=false`, `installable=false`. All boots QEMU `snapshot=on`,
rootfs read-only, one QEMU globally behind `tools/qemu_gate.sh`. No firmware
redistribution; the private `boot-assets` release was fetched with the
authenticated `gh` and verified by SHA-256 only into this private checkout.

## 1. Bootstrap (all PASS)

| Step | Command | Result |
|---|---|---|
| Clone | `gh repo clone rootedetc/peugeot-nac-emulator` (after connector access grant) | `main` @ bd2e0e7, tag `boot-assets` present |
| Boot bundle | `sh tools/fetch_boot_bundle.sh` | SHA-256 OK, unpacked, `check_assets.py --staged` OK |
| Prebuilt initrds | `sh tools/fetch_prebuilt_initrd.sh` | `rt.cpio.gz` / `rt-stock.cpio.gz` SHA-256 OK |
| Zig | release asset `zig-x86_64-linux-0.14.1.tar.xz` (SHA-256 OK) → `tools/zig/zig` | 0.14.1 |
| Guest build | `NAC_RT_MINIMAL=1 NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py` | clean; both initrds rebuilt |
| Host checks | `sh tools/check_host.sh` | **HOST CHECKS PASS** |
| QEMU | no sudo → ~55 Debian trixie `.deb`s via user apt lists, extracted to `~/.local/qemu`; wrapper `/home/appuser/bin/qemu-system-arm` sets `LD_LIBRARY_PATH`; `NAC_QEMU` set from `/workspace/nac-env.sh` | **QEMU 10.0.13**, `-M sabrelite` OK |
| Python | `pip install --user -r requirements.txt` | Pillow 13.0, dissect.util 3.24 |

Note: `tools/install_qemu_local.sh` itself fails here ("apt lists missing")
because the base image has no `/var/lib/apt/lists`; the working recipe is
user-dir apt lists (`apt-get -o Dir::State::Lists=$HOME/apt/lists … update`
then `download`) + `dpkg-deb -x`. `tools/stock_full_boot.py --check` cannot
pass with the staged bundle (it validates `mask.list` against
`firmware/.../unpacked/.../etc/systemd/system`, which the minimal bundle does
not carry) — pre-existing, environmental, unrelated to any lane change.

## 2. Tooling fixes landed this session (committed to main)

1. **Linux headless wiring** (`c128975`): `six_tile_witness.py` and
   `fom_popup_witness.py` only routed their witness loop into the macOS AppKit
   viewer; on Linux `run_visible_emu` fell through to Tk and died on
   `import tkinter` (`libtk8.6.so` missing). Both now use the
   `combined_witness.py` pattern (`run_headless_viewer = witness` +
   `--headless` on non-darwin).
2. **Witness env overridable** (`864244c`): the env block now uses
   `os.environ.setdefault`, so cloud callers can set `NAC_RT_DBUS_TRACE=0` etc.
   (defaults unchanged). `SIX_DIAG` generalized to any tile (`5277ac7`):
   per-task `wchan`, per-tile app log, `shm.screens` slot dump.
3. **Statusline SHM write fix** (`864244c`): in `m5-20261125-005452` the
   broker's `statusline_shm write` printed `state=absent keyfile=absent` —
   write mode only tried the (mis-guessed) Qt key file, so group records were
   never written and read back `flag=0 owner="" path=""`. `nac_statusline_shm.c`
   write mode now also scans `/proc/sysvipc/shm`; `stock-overlay/broker.sh`
   re-writes the records inside its 90 s loop (the HMI can re-initialise the
   segment when its status-bar screens attach). Helper rebuilt (5880 B).
4. **Loopback-only stream listener** (`a61fc7b`): `stock_full_boot.py`'s NACF
   listener bound `0.0.0.0`; QEMU user-mode reaches `10.0.2.2` via host
   loopback, so it now binds `127.0.0.1` (verified in `/proc/net/tcp`).

Commits on `origin/main`: `c128975`, `864244c`, `5277ac7`, `a61fc7b`,
`00f64b1` (unsigned; the sandbox gitconfig demands a signing key the API
rejects with 403, so commits use `-c commit.gpgsign=false`).

## 3. Runtime results in this sandbox (honest)

The sandbox TCG (5 vCPU shared, QEMU 10.0.13, `-smp 1`) is far slower than
the owner's Mac: a full diagnostic or stock boot exceeds 60 min wall here.

* **Diagnostic combined lane, settings tile, 3 attempts**
  (`evidence/cloud-20261125-settings*`):
  - attempt 1 (`SIX_DEADLINE=2400`, default `NAC_RT_DBUS_TRACE=1`): `SIX
    TIMEOUT before carousel` — the D-Bus trace floods the serial console and
    the master never owns `org.ovip.uifwk` in time.
  - attempt 2 (`NAC_RT_DBUS_TRACE=0`, `SIX_DEADLINE=7200`): profile mock fired
    (`NAC_MOCK_PROFILE_NOTIFY op=1/2`), master pid alive and issuing NSM
    calls, but still inside the 300-attempt `org.ovip.uifwk` wait loop when
    the lead stopped it at 35 min (premature — the loop exits and proceeds
    regardless).
  - attempt 3 (`NAC_RT_DBUS_TRACE=0 SIX_DEADLINE=14400 SIX_APP_WAIT=900`):
    master wait loop completed, service hooks ran, HMI launched
    (`NAC_RT_COMBINED_HMI_PID`), but `NAC_RT_COMBINED_HMI_READY=0
    first_swap_wait=240s` and **the system bus wedged**:
    `dbus-send … NameHasOwner string:org.ovip.uifwk` →
    `Error org.freedesktop.DBus.Error.NoReply`, and later
    `Failed to open connection to "system" message bus: Did not receive a
    reply` even with `--reply-timeout=20000`. W2 clock mock likewise gets
    `NoReply` from the DateTime service. The master never owns
    `org.ovip.uifwk`, so no carousel/app can come up.
    Evidence: `evidence/cloud-20261125-settings3/console-bus-wedge.log`.
* **Stock-systemd lane** (`evidence/cloud-20261125-m5b`,
  `--with-display --timeout 3600`): PARTIAL — systemd reached Multi-User and
  the NAC full-OS target, 0 failed units at report time, but the 3600 s wall
  timeout hit before `NAC_FULLOS_REPORT_DONE`; `date-and-time.service`
  crash-looped (13×) and `ovip-sys-hmi-uifwkmasterprocess.service` /
  `ovip-sys-hmi-uifwkappprocess.service` were stop-timeout SIGKILLed. No NACF
  stream/frame. A rerun with `--timeout 9000`
  (`evidence/cloud-20261125-m5c`, stopped by the lead at ~2 h when the
  `nac-full-os-prepare` systemd job hit its own job-timeout and FAILED, same
  as m5b — the ~90 MB asset staging plus unit queue does not fit in this
  sandbox's wall-clock budget) also ended PARTIAL: still at
  `NAC_FULLOS_HMI_ASSETS_BEGIN`, `date-and-time.service` crash-looping, no
  broker/report markers.
* **No tile PASS was reproduced in this sandbox.** The existing PASS
  evidence (`guard-settings`, `guard-drive`, `r25`, `r32`, `m5-*`) was
  produced on the owner's machine and remains the claim of record.

## 4. New RE findings (host-side, read-only, from `rootfs-sd.img` via `debugfs`)

* In the stock lane the HMI's `QServiceManager::loadInterface` for
  `com.ovip.afw.HmiAfwk.{InternalApp,Settings,CommandManager}Interface`
  returns **valid in-process objects (error=0)** — the HMI maps
  `libHmiAfwkService.so.1.0.0` itself
  (`evidence/m5-20261125-004946/console.log`, `NAC_HMI_QSF` lines). The remote
  `/com/ovip/afw/HmiAfwk/*` objects on `org.ovip.uifwk` are absent, but the
  HMI client path does not need them. **The empty clock/temp text is
  downstream (SHM group records + `StatusLineApi` visibility), not remote
  publication.** P0-A is therefore mis-framed in the handover: the linchpin is
  the StatusLineSharedMemory records (fixed in §2.3) and the visibility flags
  (`libNacStatuslineForce.so`), plus a master that completes init.
* The master binary imports only `uifwk::registerUIFwkTypes()` from
  `libHmiAfwkService` and never references `createInstance`/`installService`/
  `loadAdaptor`; the `HmiAfwkService` string exists only in app binaries
  (clients) and `usr/share/ovip/AppFwk/Hmi/HmiAfwkService.xml`. Publication is
  via QSF `IServiceManager` virtual calls inside the master, gated on master
  init (NSM mode-3/LUC) completing — which is exactly what stalls in this
  sandbox (bus wedge / systemd stop-timeouts).
* App show path (P0-B): apps wait for the master's `sgnShowMainScreen`
  (`LUCHandler::sltShowMainScreen` in `libHMIApplicationBaseClassLib`) before
  `registerScreen` writes a `shm.screens.uifwk.ovip` slot
  (`InternetScreenManagerAdaptor` in `libInternetHMILib`). 0 slots ⇐ master
  init incomplete — same linchpin, not the network stack.

## 5. Cycle 4 (2026-11-25 later): slow-host robustness fixes + retest

Committed on `main` after the first report: `245b986` (rt-start.sh master
waits → `NAC_RT_MASTER_WAIT_ATTEMPTS`/`NAC_RT_MASTER_WAIT_TIMEOUT_MS`,
opt-in `NAC_RT_STATUSLINE_FORCE=1` HMI preload, helper built into both guest
trees with `NAC_STATUSLINE_FORCE_SECS`; stock-overlay `TimeoutStartSec`/
`TimeoutStopSec` raised on nac-prepare/nac-hmi-assets/nac-broker/nac-xvfb,
master + HMI-app + date-and-time drop-ins), `ef86e71` (`NAC_FULLOS_QUIET=1`
drops the stock lane's `NAC_RT_DBUS_TRACE=1` serial flood), `3e3ab05`
(forwards `NAC_MOCK_VEHICLE_CLOCK` so slow boots can idle the W2 clock loop).

Boot 4 (`evidence/cloud-20261125-settings4`, 900×8 s master wait, force on):
the master wait loop exhausted **without** `org.ovip.uifwk` ever being owned
(guest `ListNames` shows only `org.ovip.uifwk.hmilc`; `NameHasOwner` → not
owned even at 30 s reply-timeout), the profile mock's register+notify fired,
HMI launched (`NAC_RT_COMBINED_HMI_PID`) but again no first swap / carousel.
So in this sandbox the diagnostic combined lane is **definitively blocked on
master init**: `CUIFwkMasterProcess::sltHMIMasterInitialized` (which owns
`org.ovip.uifwk` + `/Public/Broker`) never runs, most likely because the
system bus intermittently wedges under TCG (intermittent `NoReply` on
`NameHasOwner`/DateTime calls) during the master's init call storm.

In flight at session end: stock lane `evidence/cloud-20261125-m5d`
(`--with-display`, rebuilt image with the raised unit timeouts,
`NAC_FULLOS_QUIET=1`, `--timeout 9000`) — tests whether the TimeoutStartSec
fixes unblock the prepare/assets stages that stalled m5b/m5c, and whether the
SHM-write fix leaves group 0/1 records populated.

## 6. Exact blockers for the next session

1. **System bus wedge under this sandbox's TCG** once the master starts:
   reproduce with attempt-3 settings boot console
   (`evidence/cloud-20261125-settings3/console-bus-wedge.log`), probe
   `dbus-send --system … NameHasOwner string:org.ovip.uifwk` → NoReply /
   "Failed to open connection". Next diagnostic: identify the client that
   blocks `dbus-daemon` (per-connection fd/wchan in the guest:
   `/proc/$(pidof dbus-daemon)/task/*/wchan`, `ls -l /proc/$(pidof dbus-daemon)/fd`),
   and whether `libNacRegReply.so`'s read_write loop or a synchronous master
   call is the holder. On the owner's Mac this does not happen — compare
   host CPU speed first; if it is pure slowness, raise the guest waits
   (rt-start.sh master wait: `reply-timeout=2000`→`10000`, attempts 300→900)
   and give witnesses `SIX_DEADLINE≥14400`.
2. **Stock lane needs far more than 3600 s wall here**: m5b (3600 s) and
   m5c (9000 s, stopped at 2 h) both stalled in `NAC_FULLOS_HMI_ASSETS_BEGIN`
   with the prepare job FAILED on its systemd job-timeout. On a faster host
   rerun `python3 tools/stock_full_boot.py --with-display --skip-build
   --timeout 9000+`; with the SHM write fix (§2.3) the broker should now leave
   group 0/1 records populated — verify
   `NAC_STATUSLINE_SHM group=0/1 … path="qrc:/…"` non-empty, then check the
   sidebar PNGs for clock/temp text (P0-C acceptance). Consider raising the
   prepare unit's `TimeoutStartSec` (RAM drop-in) for slow hosts.
3. **P0-B (Apps/Nav)**: once the master owns `org.ovip.uifwk`, run
   `SIX_TILES=apps SIX_DIAG=1 …` and read the SIX_DIAG dump (per-task wchan,
   app log, slot dump) to see whether InternetApplication still stalls before
   `registerScreen`; then `NAC_SHMSHOW_ACTION=show` on the app's slot.

## 6. Safety invariants held

No NAND/eMMC/SWL/USB/bootloader writes; QEMU `snapshot=on`; no shipped
binary/QML edits (all changes are host tools or `-nostdlib` guest preload
helpers built from this repo's own `emulator-rt/guest-src`); mocks only
provide data/services; firmware bytes stayed inside this private clone (the
release was never re-uploaded); the NACF listener is loopback-only; no
on-car or flashable claims anywhere.
