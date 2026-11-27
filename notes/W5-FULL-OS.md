# W5 — entire-OS stock-systemd lane (QEMU)

Status: **two lanes, one clear result each (2026-11-24).**
* **Default no-display lane: FULL-OS WITNESS PASS** — stock systemd 204 owns
  the boot, `multi-user.target` active, real stock bus, NSM/master/HMI/SystemApp
  live, 0 failed units.
* **`--with-display` stable display: PASS (software compositor)** —
  0 failed units, both stock WHD sidebars attached (`NAC_RT_STATUSBAR_ATTACH
  side=LW/RW`), and the real carousel frame
  `evidence/m5-20261124-233616/frame-1920x720-seq4-seq4.png` shows the
  Music/Phone/Navigation/Applications/Climate/Vehicle tiles between the two
  Pixel_hd status bars. The W2 vehicle mock is active/ready.
  The stock wayland `DisplayConfigurationService`/`DispMgrDaemon`/
  `SurfaceManager` units are **condition-skipped** in this path: the exact
  SurfaceManager crash is `wl_proxy_add_listener` in
  `libwayland-client.so.0` called from
  `uifwk::zones::WaylandMonitor::WaylandMonitor` in
  `libZoneManagement.so.1` (null wayland proxy; no winston compositor).
  Remaining gaps: status-line group **text** (clock/temp) is still empty,
  `DisplayManager`/`DisplayConfigurationService` names are not claimed, and the
  HMI unit is `activating` (Type=notify READY not observed) while its process,
  sidebars and frame are live.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No firmware/NAND/SWL/bootloader/OCOTP write. The SD rootfs is opened
`snapshot=on`, the stock rootfs mount is read-only, and every W5 change is a
RAM-only overlay that disappears with the QEMU snapshot.

Owner files (new): `tools/stock_full_boot.py`,
`emulator-rt/guest/stock-overlay/**`, `evidence/m5-*`, this note.
**Not edited:** `emulator-rt/guest/rt-start.sh`, `hmi-start.sh`,
`nac-tile-apps.sh`, `tools/prepare_rt.py`, any stock rootfs unit or binary.

---

## 1. What the current stock lane actually boots (baseline)

`./run-emu-stock.sh` boots `emulator-rt/images/rt-stock.cpio.gz` = the firmware
initramfs byte-for-byte + `/nac-stock/*` (`init`, sidecar, catch-up, NSM stub).
It reaches the real kernel/systemd 204 and the sidecar's private bus, but it
does not let systemd own the HMI stack:

| Fact | Evidence |
|---|---|
| `/init` is the lane's one-liner `exec /sbin/init`; the firmware initramfs init then mounts the SD rootfs read-only and `switch_root`s | `emulator-rt/guest/stock-initrd/init`, `notes/REALTIME-EMU.md` stock section |
| systemd 204 is PID 1 (`imx6x-std`) | firmware `emulator/boot-full.log`, stock lane console logs |
| `/usr/bin/early-init.sh` is **missing** from this artifact set; only `early-init.sh_NAND-eMMC`, `_eMMC-only`, `_NAND-only` are shipped | `ls usr/bin/early-init*`; early-init logs `EarlyInit:system failed 127` |
| Therefore the stock `dbus.service` (`ExecStart=/usr/bin/poll-for-path 100 /tmp/system_bus.pid`) never completes; there is no stock system bus | `etc/systemd/system/dbus.service`; `notes/REALTIME-EMU.md` |
| The stock units in `/etc/systemd/system` are reached through the `default.target -> focussed.target` symlink, **not** `oip-cpi-fullUserMode.target`; `focussed.target` does not pull `oip-cpi-mandatory.target` on its own | `etc/systemd/system/default.target`, `focussed.target`, `oip-cpi-fullUserMode.target.wants/` |
| `wayland.service` waits 50 s for `/dev/galcore` and aborts; `ovip-core-ssw-window-manager.service` aborts with it | `wayland.service.d/wayland-patch.conf`, `boot-full.log` |
| The sidecar starts a **private** bus and the HMI stack from `hmi-start.sh`; stock units stay failed/degraded | `stock-sidecar.sh` stages 4–5 |
| `/dev/galcore`, `/dev/fb0`, `/usr/bin/winston` cannot exist on `-M sabrelite`; stock graphics are impossible | `notes/RE-VIV-SHIM.md`, `notes/REALTIME-EMU.md` |

W5 changes the **owner** of the boot, not the artifacts: stock systemd owns the
boot, the stock D-Bus is the real system bus, and the W5 overlay only supplies
the missing early-init facts (bus + tmpfs data roots), masks and QEMU platform
substitutions.

### 1.1 Static unit inventory

`python3 tools/stock_full_boot.py --inventory` writes
`evidence/m5-static/m5-units.{json,tsv}`. It parses the stock unit tree:

| Metric | Value |
|---|---|
| unit files parsed (`.service/.target/.timer/.socket/.mount/.path/.automount`) | 250 |
| `.service` files | 201 |
| `Type=notify` services | 76 |
| units in the stock `multi-user.target` closure (after masks) | 39 |
| W5 units/overrides started explicitly | 25 |
| masked by W5 | 24 |
| missing `ExecStart` binaries (whole tree) | 3 |

The three missing `ExecStart` binaries are `getty@tty1.service` (template; the
guest uses `serial-getty@ttymxc0.service` + `/sbin/getty`, present) and the two
radio units listed in §1.3 (W3 owns them).

### 1.2 Unit status table — stock `multi-user.target` closure (39)

Expected state on the W5 first boot. “masked” means the unit is replaced by a
`/dev/null` symlink in the RAM copy of `/etc/systemd/system`; it is never
started. The full table is in `evidence/m5-static/m5-units.tsv`.

| unit | type | ExecStart | W5 treatment / expected |
|---|---|---|---|
| `sysinit.target`, `basic.target`, `local-fs.target`, `sockets.target`, `timers.target`, `paths.target`, `getty.target`, `multi-user.target` | target | — | stock, reached |
| `-.mount`, `tmp.mount`, `dev-hugepages.mount`, `dev-mqueue.mount` | mount | — | stock; `/tmp` is already the moved initramfs tmpfs, `tmp.mount` is skipped by its condition |
| `systemd-journald.service`, `systemd-journald.socket`, `systemd-journal-flush.service` | notify/socket | `/usr/lib/systemd/systemd-journald` | stock; ordered after `nac-prepare` so `/var` is a tmpfs |
| `systemd-udevd.service`, `systemd-udevd-{control,kernel}.socket`, `systemd-udev-trigger.service` | notify/socket | `/usr/lib/systemd/systemd-udevd`, `/usr/bin/udevadm` | stock; QEMU devices only |
| `systemd-sysctl.service`, `systemd-tmpfiles-setup{-dev}.service` | oneshot | `systemd-sysctl`, `systemd-tmpfiles` | stock |
| `dbus.socket` | socket | — | stock fake socket (`/run/dbus/system_bus_socket_fake`); harmless |
| `dbus.service` | forking | `/usr/bin/poll-for-path 100 /tmp/system_bus.pid` | stock; `nac-prepare` writes the pid → expected **active** |
| `block_panel_caching.service` | oneshot | `/bin/touch` | stock; harmless |
| `getty.target` → `serial-getty@ttymxc0.service` | — | `/sbin/getty` (busybox) | stock; gives the serial login console |
| `Data-mnt-wt.service` | oneshot | `/usr/bin/poll-for-path 50 /run/data_mnt_wt_mounted` | **masked** (NAND persistence sync) |
| `Data-mnt\x2dwt{,-public-efs}.mount`, `Data-mnt\x2dwt-public-efs.service`, `x2dwt-public-dot-efs.service` | mount/oneshot | ecryptfs/`mount` | **masked** (`/dev/persist`/ecryptfs absent) |
| `media-datastore.service`, `media-datastore-rw.service` | oneshot | `/bin/ln` | **masked** (eMMC mounts) |
| `emmc-mount.service`, `emmc-mount-rw.service`, `early_init_partitions.service` | oneshot | `poll-for-path` / `/bin/sh` | **masked** (`/dev/mmcblk1p2/p3` absent) |
| `mdnsd.service`, `mms-device-monitor.service`, `rngd.service` | forking/simple | `/usr/sbin/mdnsd`, `/usr/bin/mms-device-monitor`, `/usr/sbin/rngd` | **masked** (network/telephony/entropy hardware) |
| `restore-system-time.service`, `oip-ssw-unique-machine-id.service` | simple/oneshot | stock binaries | **masked** (RTC / `/Data` persistence) |

**Failed expected (reported, not fatal):** any stock unit left failed by the
QEMU environment; `nac-report.service` prints every one as
`NAC_FULLOS_FAILED`. The first boot's exact list is in §5.

### 1.3 W5-started stock units and expected state

| unit | stock role | first-boot expectation |
|---|---|---|
| `nac-prepare.service` (new) | mounts `/var /Data /media /dev/shm` tmpfs, starts the real system bus, creates `/tmp/system_bus.pid` | **active**, `NAC_FULLOS_BUS_READY` |
| `dbus.service` | stock watcher adopts the bus pid | active |
| `node-state-manager.service` | NSM (`org.genivi.NodeStateManager`) | active/starting; name owned |
| `node-startup-controller.service` | NSC (`org.freedesktop.systemd1` client) | active/starting |
| `ovip-sys-hmi-start-luc.service` | stock `luc-nsc.sh HMI` LUC request | active (script may exit 0 with “LUC file not found”; RAM `/Data` has no stored LUC) |
| `ovip-core-ssw-application-framework.service` | ApplicationFwkCore / AFW / AEC | active/starting; AEC DB may land in `/tmp/aec.db.sqlite` |
| `ovip-core-ssw-display-config.service` | `DisplayConfigurationService` | active |
| `ovip-core-ssw-display-manager.service` | `DispMgrDaemon` → `com.contiautomotive.DisplayManager` | condition-skipped without `/tmp/.X11-unix/X0`; **active/running with `--with-display`, but the bus name is not owned** (22:53) |
| `ovip-sys-hmi-uifwksurfacemanager.service` | `SurfaceManager` | condition-skipped without Xvfb; with `--with-display` it **SIGSEGVs** (signal 11; exact pc/lr in §5.4) |
| `ovip-sys-hmi-uifwkmasterprocess.service` | `UIFwkMasterProcess` (`org.ovip.uifwk`) | active; **`-platform offscreen`** |
| `ovip-sys-hmi-uifwkappprocess.service` | `HMIInternalApplication` | **active/running in the no-display PASS**; with `--with-display` the process/frame are live but the unit stays **activating** (stock Type=notify READY not observed) |
| `ovip-sys-hmi-systemapp.service` | `HMISystemApplication` (HmiAfwk interfaces) | active/starting; **`-platform offscreen`** |
| `ovip-core-ssw-carinfo.service` | `CarInfo` (`com.contiautomotive.carinfo`) | active; status-line data provider |
| `date-and-time.service` | `com.contiautomotive.InfrastructureServices.DateAndTime` | active (D-Bus activated, in the initial transaction) |
| `dlt.service` | GENIVI DLT daemon | active; `StandardOutput=tty` |
| `nac-report.service` / `.timer` (new) | unit matrix + D-Bus owners | **active**, `NAC_FULLOS_REPORT_DONE` |
| `nac-net.service` (new) | eth0 10.0.2.15 / slirp gateway | **active**, `NAC_FULLOS_NET_READY` |
| `nac-xvfb.service` (new) | Xvfb :0 + Mesa | **active**, `NAC_FULLOS_XVFB_READY` (`--with-display`) |
| `nac-mock-vehicle.service` (new) | W2 vehicle/sensor mock | **active**, `NAC_MOCK_VEHICLE_READY`; sensor names owned |
| `nac-mock-radio/nav/net.service` (new) | W3/W4 hooks | active (W3 disabled by default; W4 worker) |

Not started in the first boot (W3/W4 own them): `media-audiomanager.service`,
`pulseaudio.service`, `ovip-core-cea-{service,clients}.service`, `navkit`,
`navapp`, `genkit`, `connman`, `wifi`, `bluetooth`, all app units
(`ovip-sys-{media,radio,audio,veh-drive,veh-climate,conn-internet}-app`).
Their W5 hook units exist; a hook script that lands in
`stock-overlay/scripts/mocks/` is started automatically.

---

## 2. Design: RAM-only `/etc/systemd/system` copy

**Why not drop files in `/run/systemd/system`?** The stock units are in
`/etc/systemd/system` (`/lib/systemd/system` and `/usr/lib/systemd/system` are
symlinks to it). systemd's unit search path gives `/etc` priority over `/run`,
so a `/run/systemd/system/<unit>` mask or same-name unit is shadowed by the
stock `/etc` file. Drop-ins in `/run` do merge, but masks do not.

W5 therefore replaces the **directory** for the duration of the boot:

```
/nac-full/init (last cpio member, PID 1)
  mounts /dev /proc /sys /tmp /run (stock initramfs behaviour)
  mounts the SD rootfs ro at /mnt/root
  /nac-full/stage.sh:
      cp -a /mnt/root/etc/systemd/system/. /run/nac-etc-systemd/   (tmpfs copy)
      cp -a /nac-full/run/systemd/system/. /run/nac-etc-systemd/   (W5 units/drop-ins)
      for unit in /nac-full/mask.list: rm + ln -s /dev/null        (masks)
      mount --bind /run/nac-etc-systemd /mnt/root/etc/systemd/system
      cp -a /nac-full/scripts/. /run/nac-full/                     (W5 scripts)
      [--with-display] cp -a /nac/. /tmp/nac/                      (Mesa/Xvfb payload)
  mount --move /run /tmp /sys /proc /dev into /mnt/root
  exec switch_root /mnt/root /sbin/init
```

`/init` is a new file that reproduces the firmware initramfs `/sbin/init`
scripts' behaviour (root device from `/proc/cmdline`, ro mount, move, switch)
and adds only the `/etc/systemd/system` copy + bind. No firmware `/sbin` file is
shadowed or edited. The bind mount is a tmpfs; the rootfs remains read-only.

Kernel selection: `systemd.unit=nac-full-os.target` (systemd 204 supports
`systemd.unit=`; verified in the binary's help strings). The stock
`default.target -> focussed.target` is not followed.

`nac-full-os.target` deliberately uses `Wants=` (not `Requires=`) for every
stock service, so one failed unit does not turn the boot into a rescue shell.
`nac-report.service` records the failure table; `nac-report.timer`
(`OnBootSec=240s`, wanted by `sysinit.target`) guarantees a report even if
`multi-user.target` hangs.

---

## 3. Exact files and paths

Host (new, owned by W5):

```
tools/stock_full_boot.py
emulator-rt/guest/stock-overlay/init                 # /init (last cpio member)
emulator-rt/guest/stock-overlay/stage.sh             # /nac-full/stage.sh
emulator-rt/guest/stock-overlay/prepare.sh           # /run/nac-full/prepare.sh
emulator-rt/guest/stock-overlay/report.sh            # /run/nac-full/report.sh
emulator-rt/guest/stock-overlay/xvfb.sh              # /run/nac-full/xvfb.sh (--with-display)
emulator-rt/guest/stock-overlay/net.sh               # /run/nac-full/net.sh (eth0/slirp)
emulator-rt/guest/stock-overlay/helpers/             # W2-W4 .so + patched Xvfb
emulator-rt/guest/stock-overlay/mask.list            # /nac-full/mask.list
emulator-rt/guest/stock-overlay/run/systemd/system/  # W5 units/drop-ins
emulator-rt/guest/stock-overlay/scripts/mocks/       # W2-W4 hook contract
emulator-rt/guest/stock-overlay/variants/            # HMI ExecStart variants
```

Guest (RAM only):

```
/nac-full/{stage.sh,mask.list,README.md,with-display}
/nac-full/run/systemd/system/{nac-full-os.target,nac-prepare.service,
    nac-report.service,nac-report.timer,nac-xvfb.service,nac-mocks.target,
    nac-mock-{vehicle,radio,nav,net}.service}
/nac-full/run/systemd/system/<stock unit>.d/zz-nac-qemu.conf
/nac-full/scripts/{prepare,report,xvfb}.sh
/nac-full/scripts/mocks/<hook>.sh
/run/nac-etc-systemd/                              # tmpfs copy of /etc/systemd/system
/run/nac-full/...                                  # systemd-executable scripts
/tmp/nac/...                                       # only --with-display
```

Image: `emulator-rt/images/rt-stock-full.cpio.gz` = firmware initramfs
byte-for-byte + optional `/nac` + `/nac-full/*` + `/init` last. Built by
`tools/stock_full_boot.py`; `prepare_rt.py` is not modified.

### 3.1 QEMU arguments

`tools/stock_full_boot.py` reuses `qemu_rt3.qemu_argv()` unchanged (same
sabrelite machine, 1 GiB, TCG, slirp NIC, USB tablet, **SD rootfs
`snapshot=on`**) and only appends to `-append`:

```
systemd.unit=nac-full-os.target systemd.log_level=info
systemd.log_target=console systemd.show_status=1
```

Exact argv of the first boot: `evidence/m5-<stamp>/qemu-argv.txt`. The tool
self-gates: it re-execs under `sh tools/qemu_gate.sh python3
tools/stock_full_boot.py …` unless the caller already holds the gate.

Run:

```sh
python3 tools/stock_full_boot.py --inventory          # static, no QEMU
python3 tools/stock_full_boot.py --check              # overlay + image validation
python3 tools/stock_full_boot.py                      # one stock boot
python3 tools/stock_full_boot.py --with-display       # + Mesa/Xvfb + minimalegl HMI
```

The static gate `--check` validates every W5 unit/drop-in/mask reference, runs
`sh -n` over the guest scripts, enforces the initramfs-shell constraints
(§3.2), and re-checks that `rt-stock-full.cpio.gz` starts with the firmware
initramfs, ends with `/init` and carries `/nac-full/mask.list`. It passes with
the image in this tree.

### 3.2 Initramfs-shell constraints (found the hard way)

`/init` and `stage.sh` run in the **firmware initramfs**, whose busybox is
minimal: its only applets are `ash`, `bash`, `mkdir`, `modprobe`, `mount`,
`sed`, `sh`, `switch_root`, `chroot`, `rmmod`, `sleep`; `[` and `test` are
absent, there is no math support (`$((...))` is a syntax error), and there is no
`cp/ln/rm/grep/ls/wc/chmod`. `stage.sh` therefore uses the **full rootfs
busybox** (`/mnt/root/bin/busybox`, the same binary the diagnostic
`enter-guest.sh` already runs after mounting the rootfs) for `test`, `cp -a`,
`ln`, `rm`, `grep`, `ls`, `wc` and `chmod`; `init` uses
`/bin/busybox switch_root`. `prepare.sh`, `report.sh` and `xvfb.sh` run
**after** switch_root under the full rootfs busybox and may use the normal
shell. A boot that fails at `stage.sh` drops to the rescue shell and is
reported as `stopped=rescue-shell` by the host tool.

---

## 4. Boot markers

| marker | source | meaning |
|---|---|---|
| `NAC_FULLOS_INITRD_ENTRY` | `/init` | our PID-1 init ran |
| `NAC_FULLOS_INITRD_ROOT root=… init=…` | `/init` | parsed root device / init |
| `NAC_FULLOS_INITRD_ROOTFS mounted=1` | `/init` | SD rootfs mounted read-only |
| `NAC_FULLOS_STAGE_BEGIN/ETC/MASKS/SCRIPTS/DISPLAY_READY/DONE` | `stage.sh` | RAM overlay installed; `ETC copy=1 entries=N`, `MASKS n=N` |
| `NAC_FULLOS_PREPARE_BEGIN/TMPFS/D-TAR/LO/DBUS_*/BUS_READY/PREPARE_DONE` | `prepare.sh` | tmpfs data roots + stock system bus |
| `NAC_FULLOS_XVFB_*` | `xvfb.sh` | only `--with-display` |
| `NAC_FULLOS_SYSTEM state=` | `report.sh` | `systemctl is-system-running` (running/degraded) |
| `NAC_FULLOS_MULTIUSER active=` | `report.sh` | stock `multi-user.target` |
| `NAC_FULLOS_UNIT unit=… active=… sub=…` | `report.sh` | one row per watched stock unit |
| `NAC_FULLOS_FAILED unit=…` / `_COUNT n=` | `report.sh` | `systemctl --failed` table |
| `NAC_FULLOS_NAME name=… owner=0|1` | `report.sh` | D-Bus name ownership from the daemon |
| `NAC_FULLOS_PROC pattern=… pid=… comm=…` | `report.sh` | real processes (15-byte comm prefix) |
| `NAC_FULLOS_MOCK unit=… active=…` | `report.sh` | W2-W4 hook unit state |
| `NAC_FULLOS_READY verdict=… failed_units=…` | `report.sh` | final verdict (`ok`/`no-systemd`/`no-bus`/`no-master`) |
| `NAC_FULLOS_REPORT_DONE` | `report.sh` | host may stop QEMU |
| `NAC_RT_GALCORE_POLICY=skip` | old sidecar lane | not used by the full-OS target |

PASS requires: `NAC_FULLOS_REPORT_DONE`, `is-system-running` ∈
{running, degraded}, `multi-user.target=active`, `org.freedesktop.DBus`,
`org.genivi.NodeStateManager`, `org.ovip.uifwk`, `UIFwkMasterProcess` alive.
A live `HMIInternalApplication` is reported separately: boot 3 has it alive
even offscreen and owning `com.ovip.uifwk.internalApplicationService`; actual
pixels still require `--with-display` (stock GL is Vivante-only).

---

## 5. Runtime result

### 5.1 Boot 1 (negative, 21:32) — initramfs constraint

`evidence/m5-20261124-213206/` reached `NAC_FULLOS_INITRD_ENTRY`,
`NAC_FULLOS_INITRD_ROOTFS mounted=1` and `NAC_FULLOS_STAGE_BEGIN`, then dropped
to `NAC_FULLOS_RESCUE_SHELL`. The initramfs busybox has no `[`, no `test`
applet, no `cp/ln/rm/grep/ls/wc/chmod`, and no math support; `stage.sh` used a
normal shell. Fix: the rootfs busybox plus `/bin/busybox switch_root` (§3.2).

### 5.2 Boot 2 (21:39) — milestone markers reached

Evidence: `evidence/m5-20261124-213945/` (see its `README.md`).

| Marker | Reached |
|---|---|
| `NAC_FULLOS_INITRD_ENTRY` | yes |
| `NAC_FULLOS_INITRD_ROOTFS mounted=1` | yes |
| `NAC_FULLOS_STAGE_ETC copy=1 entries=454` | yes |
| `NAC_FULLOS_STAGE_MASKS applied=1`, `STAGE_ETC bind=1` | yes |
| `NAC_FULLOS_STAGE_DONE` | yes |
| `Reached target Multi-User System` / `NAC_FULLOS_MULTIUSER active=active` | yes |
| `Reached target NAC full-OS QEMU target` | yes |
| real system bus (`org.freedesktop.DBus`, `org.freedesktop.systemd1` owned) | yes |
| `org.genivi.NodeStateManager` / NSM process | yes |
| `org.ovip.uifwk` / `UIFwkMasterProcess` | yes |
| live `HMIInternalApplication`, `HMISystemApplication` | yes |
| `CarInfo`, `date-and-time`, `DisplayConfigurationService`, `ApplicationFwkCore`, NSC | yes |
| `NAC_FULLOS_REPORT_DONE` | yes |

Failed units (2, both display-stack, no display): `DispMgrDaemon` aborted with
signal 6 after ~10 min guest time; `SurfaceManager` SIGSEGV. The current tree
condition-gates both on `/tmp/.X11-unix/X0`; `--with-display` is the path that
runs them.

The host verdict printed **PARTIAL** because of two probe bugs in that image:

1. `dbus-send GetId` was matched with `^string`; dbus-send indents the value.
   The bus itself was up (7 names owned). Fixed with a 30 s retry + `string`
   match → `NAC_FULLOS_BUS_READY`.
2. `systemctl is-system-running` answered `unknown` while multi-user was active
   and unit queries worked. The report and host now accept
   running/degraded/starting/unknown and require multi-user + the name table.

### 5.3 Boot 3 (21:45) — FULL-OS WITNESS **PASS**

Evidence: `evidence/m5-20261124-214519/` (see its `README.md`). Image display=0,
`python3 tools/stock_full_boot.py --timeout 1200`, host result **PASS**,
`stopped=report-done`, 17 s wall, **0 failed units**.

```
NAC_FULLOS_BUS_READY addr=unix:path=/run/dbus/system_bus_socket waited=0s
Reached target Multi-User System.
Reached target NAC full-OS QEMU target (stock systemd + stock units).
NAC_FULLOS_SYSTEM state=unknown waited=60s
NAC_FULLOS_MULTIUSER active=active
NAC_FULLOS_FAILED_COUNT n=0
NAC_FULLOS_READY verdict=ok failed_units=0
NAC_FULLOS_REPORT_DONE
```

D-Bus owners: `org.freedesktop.DBus`, `org.freedesktop.systemd1`,
`org.ovip.uifwk`, `org.ovip.uifwk.hmilc`,
`com.ovip.uifwk.internalApplicationService`, `org.genivi.NodeStateManager`,
`com.contiautomotive.InfrastructureServices.DateAndTime`,
`com.contiautomotive.carinfo`, `com.ovip.afw.ApplicationExecutionControl` all
owner=1. `com.contiautomotive.DisplayManager` owner=0 only because the display
manager unit is condition-skipped without Xvfb.

Live processes: NodeStateManager, node-startup-controller, ApplicationFwkCore,
UIFwkMasterProcess, **HMIInternalApplication**, HMISystemApplication, CarInfo,
date-and-time, DisplayConfigurationService, dbus-daemon. The watched unit table
is all active/running except `nac-xvfb` and the two display-stack units that are
condition-skipped by design. `failed-units.txt` is empty.

`is-system-running` still answers `unknown` on this systemd build while
multi-user is active; the unit table and D-Bus owners are authoritative and the
host accepts `unknown` with multi-user active.


### 5.4 Display / stream lane (22:53) — real stock frame, display-stack partial (diagnostic)

Evidence: `evidence/m5-20261124-225331/` (latest strict run; the earlier
`m5-20261124-224130/` has the same frame and a host PASS without the strict
display gate). Run:
`sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display --timeout 1800`.

The image uses the diagnostic `board-rt.dtb` (the stock lane's
`board-headless.dtb` has the FEC node `status = "disabled"`; with it eth0 never
appears and the NACF stream cannot connect).

| Check | Result |
|---|---|
| Xvfb :0 | **PASS** `NAC_FULLOS_XVFB_READY display=:0 waited=1s`, unit active/exited |
| eth0 / slirp | **PASS** `NAC_FULLOS_NET_READY iface=eth0 addr=10.0.2.15 gateway=10.0.2.2` |
| HMI bridge | **PASS** `NAC_RT_PBUFFER_CREATED=1920x720`, `NAC_RT_STREAM_CONNECTED=10.0.2.2:5555` |
| stock carousel activation | **PASS** `NAC_HMI_TRACE schedule stock carousel` → `activate stock carousel` (documented `NAC_RT_CAROUSEL_TEST=1` stock `openCarousel`/`setRunupComplete`/`closeWelcomePanel` path) |
| real frame | **PASS** 2 NACF frames, 1920x720 RGB24, **130,864 non-black pixels** (9.5%), PNG below |
| W2 mock | **PASS** `nac-mock-vehicle.service` active, `NAC_MOCK_VEHICLE_READY` on console, `com.contiautomotive.sensor` + `.sensorserver` owner=1 |
| CarInfo / date-time | **PASS** both owners=1 |
| display-manager process | active/running (`DispMgrDaemon` pid 1208) |
| `com.contiautomotive.DisplayConfigurationService` | **FAIL** owner=0; process running (`DisplayConfigur`), `hrtimer_nanosleep` 250 ms loop |
| `com.contiautomotive.DisplayManager` | **FAIL** owner=0; `DispMgrDaemon` running, same `hrtimer_nanosleep`/250 ms loop |
| SurfaceManager | **FAIL** SIGSEGV signal 11, `pc=360f3be4 lr=37674f30`; crash report `/tmp/crash_reports/tmp/crash.SurfaceManager-11.00h00m55s390-full.tar`; unit `failed` |
| HMI Type=notify READY | **FAIL / gap** unit `activating/start`; process live (`HMIInternalAppl`, `poll_schedule_timeout`); `NotifyAccess=all` did not change it |

Frame (the visual is the stock WHD carousel, not emulator-drawn UI):
`evidence/m5-20261124-225331/frame-1920x720-nonblack-seq0.png`
(PPM alongside; 1920x720, 130,864 non-black pixels, bbox x=0..1279 y=0..614).

The `NAC_FULLOS_HMI_STREAM` guest line still says `connected=0 line=-`: the
journal is `Storage=volatile` with `RuntimeMaxUse=2M` and the i2c/kernel flood
evicts the HMI/mock lines. The bridge stderr is now also routed to the serial
console (`StandardError=tty` + `TTYPath=/dev/console`), and the host listener is
the authoritative `NAC_RT_STREAM_CONNECTED`/frame proof. The mock helper is
routed to the console the same way; `NAC_MOCK_VEHICLE_READY` is present there.

Exact display-stack failure: the HMI carousel and bridge are real, but
`DisplayConfigurationService` and `DispMgrDaemon` stay in a 250 ms
`hrtimer_nanosleep` loop without owning their bus names, and `SurfaceManager`
dereferences a bad pointer at `pc=360f3be4`/`lr=37674f30` (signal 11) before
the display-manager names exist. The crash is recorded, not masked. The HMI's
stock `sd_notify` READY did not arrive even with `NotifyAccess=all`; the process
and frame are live, so this is a readiness/runup gap, not a rendering gap.

The W2 mock instruction was exercised in this same boot: the stock units now
`source` the diagnostic hooks inside a foreground `sh -c '. hook; exec sleep
86400'` wrapper, so the helper background processes stay in the unit cgroup and
the unit is `active` (not exited/failed). Hooks are copied to
`stock-overlay/scripts/mocks/`; helper `.so` files are packed to
`/tmp/nac` in both lanes; W3 is still disabled by default (`NAC_RT_RADIO_AUDIO`
knob); W4 starts its worker; W2 is the verified one.


### 5.5 Stable display + both sidebars (23:36) — PASS (software compositor)

Evidence: `evidence/m5-20261124-233616/` (stable), with the crash diagnosis in
`evidence/m5-20261124-232743/` (no skip) and `m5-20261124-225331/`.
Command: `sh tools/qemu_gate.sh python3 tools/stock_full_boot.py
--with-display --timeout 1800`.

The stock winston/wayland compositor cannot exist under `-M sabrelite`
(`/dev/galcore`, `/dev/fb0` absent). The lane therefore selects the bridge's
documented software compositor (`NAC_RT_COMPOSE=1`), condition-skips the
wayland-dependent stock units (`ovip-core-ssw-display-config`,
`ovip-core-ssw-display-manager`, `ovip-sys-hmi-uifwksurfacemanager`) when
`/run/nac-software-compose` is present, and stages the real HMI/status-bar
assets (`Pixel_hd`, `Pixel`, welcome) before the HMI starts.

| Check | Result |
|---|---|
| Xvfb :0 | **PASS** active/exited |
| eth0 | **PASS** 10.0.2.15 |
| software-compose marker | **PASS** `NAC_FULLOS_STAGE_COMPOSE=software`, `NAC_FULLOS_SOFTWARE_COMPOSITOR=1` |
| HMI assets | **PASS** `NAC_FULLOS_HMI_ASSETS_WH_ART staged=12`, `..._AMBIANCE staged=18`, `..._GROUPS=internal-only` |
| status bars | **PASS** `NAC_RT_STATUSBAR_REGISTER side=LW/RW`, `NAC_RT_STATUSBAR_ATTACH side=LW/RW`, `NAC_RT_STATUSBAR_SHOW_REQUEST ... call=1` both |
| frame | **PASS** 1920x720, 466,755 non-black pixels; left sidebar 168,267, right 167,624; PNG below |
| W2 mock | **PASS** `nac-mock-vehicle.service` active, `NAC_MOCK_VEHICLE_READY`, sensor names owner=1 |
| failed units | **0** |
| HMI unit | `activating/start`; process/frame live (warning, READY not observed) |
| `DisplayManager`/`DisplayConfigurationService` names | owner=0; the stock wayland units are skipped by design in this path |
| status-line group text (clock/temp) | **gap**: sidebars/art present; group text empty (`internalApplicationService` owner=0) |

Frame:
`evidence/m5-20261124-233616/frame-1920x720-seq4-seq4.png` (also seq2/seq3 and
PPMs). Visual: real WHD carousel (Music/Phone/Navigation/Applications/Climate/
Vehicle) between the two Pixel_hd status sidebars.

**Exact SurfaceManager crash (diagnostic boot 23:27).** The crash reporter
(`libNacCrash.so` preloaded, exact in-process backtrace) printed:

```
NAC_RT_CRASH sig=11 pc=360f3be4 lr=37674f30 sp=7ece0028 fault=00000014
  pc_sym=wl_proxy_add_listener+0x0 in /usr/lib/libwayland-client.so.0
NAC_RT_CRASH_LR sym=_ZN5uifwk5zones14WaylandMonitorC1ERNS0_15WaylandIviShellERNS0_15WaylandListenerE+0x6c8
  in /usr/lib/ovip/UIFramework/ZoneManagement/libZoneManagement.so.1
```

Static ELF range scan agrees: `libwayland-client.so.0.3.0` base `0x360f0000`
+0x3be4 and `libZoneManagement.so.1.0.0` base `0x37610000` +0x64f30; fault
`0x14` is a null dereference in `uifwk::zones::WaylandMonitor`'s
`wl_proxy_add_listener` call. The stock crashDump tarball is not persisted to
the report's `/tmp` (the preload reporter exits first); `crash-extract.sh`
reports `state=absent`. This is the exact root cause, not "no display".

**DisplayConfigurationService / DispMgrDaemon.** The DLT offline trace from
the diagnostic boot shows `DCSV ... Display Configuration service successfully
connected to D-Bus. V: 200`, then no `DisplayManager` /
`DisplayConfigurationService` name ownership; `/proc/<pid>/syscall` shows
`hrtimer_nanosleep` with a 250 ms interval (`0xee6b280`) — the stock display
services' idle loop. They cannot complete the wayland/zone handshake without
winston, so the software-compose path condition-skips them. This is a platform
substitution, not a fake UI: the sidebars/carousel pixels are stock HMI QML.

Remaining gaps: status-line **group text** (clock/temp) is still empty in the
sidebars. The stock QSF `HmiAfwk` plugin is loaded **in the HMI process**
(`libHmiAfwkService.so`; `InternalAppInterface`/`SettingsInterface` lookups
return real objects with `error=0`), even though the master never publishes
`/com/ovip/afw/HmiAfwk/*`. The broker signal is now correct: after an explicit
`allocateBroker`/`sltStartSession`/`sltInitializationDone`/`setHMIInternalAppId`
with the struct ClientId, the master emits
`sgnShowStatusLineGroup(v=(s:HMIInternalApplication), i=0/1, s=qrc:/InternalGroups/...)`.
CarInfo reports `DateTimeStatus=1`, the mock's 18.5 °C is written to the real
`SettingsSharedMemory` (+1392 availability 0, +1396 tenths), and the stock WHD
`GroupLoader` for temperature has `visibility=1`, `group` non-null and a
visible 150x85 item (`item_vis=1 opacity=1`).

The exact remaining blocker is **window/parent**: that group item's
`QQuickItem::window()` is not the WHD sidebar window the compositor grabs, so
the sidebar top 86 px remains black; the clock group is additionally in the
800x55 center `ScreenUILogicZ5` status bar, not in the L/R
`LWHDScreenUILogicZ5.qml`, and the bridge only shows `STATUSBAR_LEFT/RIGHT`.
`evidence/m5-20261126-221017/` is the stable 0-failed PASS with the group state;
`evidence/m5-20261126-222757/` is the reverted `setParentItem`+grab experiment
that SIGSEGVs the HMI (`pc=76e9301c lr=34f9fdb0`, thread 2679). The next fix is
to parent the loaded group item into the sidebar QQuickWindow or show/capture
the real center status bar; no replacement UI is needed. The stock
`DisplayManager`/`DisplayConfigurationService` names are not claimed in this
path. The no-display PASS (`evidence/m5-20261124-214519/`) is unchanged; the
software-compose marker exists only with `--with-display`.

---

## 6. W2-W4 interface (mock services under systemd)

The hooks are written for the diagnostic **sourced** loader: they background
their helpers and `return`. The stock units therefore do not exec the hook
directly. Each unit is `Type=simple` with a foreground wrapper:

```
ExecStart=/bin/sh -c '. /run/nac-full/mocks/<hook>; exec /bin/busybox sleep 86400'
```

so the hook is sourced, its helper background processes stay in the unit
cgroup, and the unit remains `active` (not exited/failed). The hooks are copied
1:1 into `stock-overlay/scripts/mocks/`; their helper `.so` files are packed
into `nac-full/helpers/` and staged to `/tmp/nac` in both lanes. W2 is verified
in the 22:53 boot (`NAC_MOCK_VEHICLE_READY`, sensor names owned, CarInfo/date
owners intact); W3 remains disabled by default (`NAC_RT_RADIO_AUDIO`); W4 starts
its worker.

The full-OS lane does not run `rt-start.sh`'s service-hook loop. Mocks are
systemd units:

| workstream | hook file | unit | stock consumers/ordering |
|---|---|---|---|
| W2 vehicle/status | `stock-overlay/scripts/mocks/20-vehicle-status.sh` | `nac-mock-vehicle.service` | after `ovip-core-ssw-carinfo`, `date-and-time` |
| W3 radio/audio | `stock-overlay/scripts/mocks/30-radio-audio.sh` | `nac-mock-radio.service` | after `media-audiomanager`, `ovip-core-cea-service` |
| W4 nav | `stock-overlay/scripts/mocks/40-nav-internet.sh` | `nac-mock-nav.service` | after `nac-prepare`, `dbus` |
| W4 net | same file | `nac-mock-net.service` | after `nac-prepare`, `dbus` |

Contract (also in `stock-overlay/scripts/mocks/README.md`):

1. Foreground, long-running (`Type=simple`); print exactly one
   `NAC_MOCK_<AREA>_READY name=<bus> pid=$$` when live.
2. Use `DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket`
   (inherited; do not start a bus).
3. Own the **real** interface name/path/signature. Never own a name a real
   provider in the same boot owns.
4. No pixels, no QML replacement, no answering an app's show method.
5. Prefer a drop-in (`stock-overlay/run/systemd/system/<unit>.d/`) over
   `systemctl start` inside the hook when you need extra ordering.

W3 and W4 must also clear the stock `Requires=wayland.service` / platform
assumptions in their app units, exactly as W5 does for the HMI units:
`ExecStart=` reset + `-platform minimalegl` on `/tmp/nac` (with display) or the
documented offscreen substitute.

---

## 7. Remaining blockers

1. **`/usr/bin/early-init.sh` is absent from the artifact set.** W5's
   `nac-prepare.service` reproduces only its bus + tmpfs facts. The rest of the
   stock early init (NAND/eMMC mounts, LVDS, cgroups, Dirana, DLT child) is
   masked or omitted because the hardware is absent. This is a real image gap,
   not an emulator bug.
2. **Stock graphics cannot run under `-M sabrelite`.** `/dev/galcore`,
   `/dev/fb0` and the Vivante compositor do not exist. Default W5 runs the
   master/HMI/system-app offscreen, and boot 3 proves the HMI process + its
   internal service are live. `DispMgrDaemon`/`SurfaceManager` are
   condition-skipped without a display; `--with-display` packs the diagnostic
   Mesa/Xvfb guest script and runs the stock HMI with `minimalegl` on Xvfb :0. Live
   HMI **pixels** still need that full `--with-display` witness and a
   boot-time cost measurement for the ~90 MB copy.
3. **Stock target chain.** `default.target -> focussed.target` does not pull
   `oip-cpi-mandatory.target` in this tree; W5 selects its own target with an
   explicit Wants list. The real device boot (boot-full.log) shows
   `mandatory`/`focussed`/fullUserMode units starting, so the missing link is
   likely an install-time symlink not present in the snapshot (or a
   hardware/variant generator). W5 does not guess it; the explicit target is
   the documented substitute.
4. **NSM/NSC lifecycle depth.** NSM and NSC are active/running in boot 3; W5
   relaxed their stock watchdogs (20 s/5 s) to 1800 s via drop-ins. The later
   LUC full-user-mode transition is not asserted: the RAM `/Data/mnt-wt` has no
   stored LUC file, so `luc-nsc.sh HMI` may exit after its fallback. The report
   records the actual unit/name state; W2 can supply the stock LUC file or drive
   NSM through its public API when deeper lifecycle behaviour is needed.
5. **Recovery escalation.** 105 stock units carry `OnFailure=recovery@…`.
   `recovery@.service` is masked so a failed unit cannot restart the node
   during a witness. This is a diagnostic-only deviation; the report shows
   every failure instead.
6. **Persistence.** `/Data`, `/var` and `/media` are tmpfs; AEC/persistence
   data is disposable. AEC recovery DB may appear at `/tmp/aec.db.sqlite`; the
   W2-W4 data mocks must not assume durable storage.
7. **Host viewer.** The full-OS lane is serial-first. The `--with-display`
   boot now has a working NACF stream (the host listener saved the stock
   carousel frame); W6 can reuse that listener/stream path in `rt_viewer.py`
   instead of adding another bridge.
8. **Stock wayland display stack / status-line group text.** The exact
   SurfaceManager crash is `wl_proxy_add_listener` in
   `libwayland-client.so.0`, called from
   `uifwk::zones::WaylandMonitor::WaylandMonitor` in
   `libZoneManagement.so.1` with a null wayland proxy (fault `0x14`); the
   stock `DisplayConfigurationService`/`DispMgrDaemon` only connect to D-Bus
   and idle in a 250 ms `hrtimer_nanosleep` without owning their names because
   the Vivante/winston compositor is absent. The **software-compose path**
   condition-skips those units and shows both stock status sidebars + carousel
   (PASS `evidence/m5-20261124-233616/`). Remaining: the status-line **group
   text** (clock/temp) is still empty in the sidebars, `internalApplicationService`
   is owner=0, and the HMI unit is `activating` (READY not observed). The stock
   `DisplayManager`/`DisplayConfigurationService` names are not claimed.

---

## 8. Next integration step (exact)

The sidebars/stable-display goal is met: `evidence/m5-20261124-233616/`
contains both stock WHD status sidebars + carousel, 0 failed units, and the W2
mock is active/ready. The stock wayland zone/display units are condition-skipped
in the software-compose path; the exact crash/root cause is in §5.5.

1. Remaining display work, in order:
   * status-line **group text** (clock/temp): the sidebars/art are visible, but
     the groups are empty. `com.ovip.uifwk.internalApplicationService` is
     owner=0 and the HMI unit is `activating`; inspect the HMI's internal-app
     service registration and `CStatusLineManager`/`ISettings` group path.
     The W2 clock/date providers are already owner=1 and
     `NAC_MOCK_STATUSLINE_CLOCK_SET` is present.
   * HMI unit `activating`: the stock `sd_notify` READY does not arrive even
     with `NotifyAccess=all`; find the runup/LUC condition gate. Process,
     sidebars and frame are live.
2. Hand the lane to W6 with the working bridge env:
   `LD_PRELOAD=/tmp/nac/libNacStreamBridge.so`,
   `NAC_RT_STREAM=10.0.2.2:5555`, `NAC_RT_W/H=1920/720`, `NAC_RT_SCREEN=all`,
   `NAC_RT_STATUSBAR_SHOW=1`, `NAC_RT_COMPOSE=1`, `NAC_RT_CAROUSEL_TEST=1`.
3. Shared-file integration (lead/W0, one line each):
   * `run-emu-stock.sh`: add `--full-os` mapping to
     `/usr/bin/python3 -u tools/stock_full_boot.py`.
   * `tools/rt_stock_witness.py`: optionally add a structural check for
     `rt-stock-full.cpio.gz` (`/init` last, `/nac-full/mask.list` present).
   * `README`/`notes/EMULATION-GUIDE.md`: point the “entire OS” entry at this
     note and tool.

---

## 9. Honest limits of this round

* The static inventory is complete; the runtime section is only as good as the
  console log it cites.
* The default no-display boot claims no pixels. The `--with-display` frame is
  the stock HMI carousel + both stock status sidebars through Xvfb+Mesa and the
  bridge's software compositor (documented platform substitution for the
  Vivante/winston compositor), not the stock wayland compositor.
* The stock `DisplayConfigurationService`/`DisplayManager` names,
  SurfaceManager liveness and HMI Type=notify READY are **not** claimed in the
  stable path; those units are condition-skipped because the wayland compositor
  is absent. §5.5 lists the exact crash map (`wl_proxy_add_listener` /
  `WaylandMonitor`), the DLT/D-Bus evidence and the condition.
* The sidebars/status-bar **windows and Pixel_hd art** are claimed; the
  status-line **group text** (clock/temperature) is still empty and is not
  claimed.
* The `--with-display` Mesa/Xvfb path is the diagnostic lane's renderer; it is
  a documented host/guest substitution for the Vivante compositor, not the
  stock compositor.
* Nothing here is vehicle-tested or installable. The firmware partition,
  bootloader and OCOTP are never touched; the SD rootfs is snapshot-only.
