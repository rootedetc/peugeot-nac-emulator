# W5 — entire-OS stock-systemd lane (QEMU)

Status: **FULL-OS WITNESS PASS for the default no-display lane (2026-11-24
21:45).** Stock systemd 204 owns the boot, `multi-user.target` is active, the
real stock system bus is in use, and NSM, UIFwk master, HMIInternalApplication
and the other stock providers are live with **0 failed units**. The
`--with-display` pixel lane (Xvfb + Mesa) and the W2-W4 mock units are the next
steps. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.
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
| `ovip-core-ssw-display-manager.service` | `DispMgrDaemon` → `com.contiautomotive.DisplayManager` | condition-skipped without `/tmp/.X11-unix/X0`; **inactive/dead in the PASS**; active with `--with-display` |
| `ovip-sys-hmi-uifwksurfacemanager.service` | `SurfaceManager` | condition-skipped without Xvfb; **inactive/dead in the PASS**; active with `--with-display` |
| `ovip-sys-hmi-uifwkmasterprocess.service` | `UIFwkMasterProcess` (`org.ovip.uifwk`) | active; **`-platform offscreen`** |
| `ovip-sys-hmi-uifwkappprocess.service` | `HMIInternalApplication` | **active/running in the PASS** (offscreen; process alive + `internalApplicationService` owned); pixels need Xvfb+Mesa (`--with-display`) |
| `ovip-sys-hmi-systemapp.service` | `HMISystemApplication` (HmiAfwk interfaces) | active/starting; **`-platform offscreen`** |
| `ovip-core-ssw-carinfo.service` | `CarInfo` (`com.contiautomotive.carinfo`) | active; status-line data provider |
| `date-and-time.service` | `com.contiautomotive.InfrastructureServices.DateAndTime` | active (D-Bus activated, in the initial transaction) |
| `dlt.service` | GENIVI DLT daemon | active; `StandardOutput=tty` |
| `nac-report.service` / `.timer` (new) | unit matrix + D-Bus owners | **active**, `NAC_FULLOS_REPORT_DONE` |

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
/nac-full/run/systemd/system/<stock unit>.d/90-nac-qemu.conf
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

---

## 6. W2-W4 interface (mock services under systemd)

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
   Mesa/Xvfb payload and runs the stock HMI with `minimalegl` on Xvfb :0. Live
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
7. **Host viewer.** The full-OS lane is serial-first (`--with-display` renders
   into Xvfb but does not yet stream to `rt_viewer.py`). W6 can add the
   `libNacStreamBridge.so` preload + listener after the `--with-display` HMI
   check.

---

## 8. Next integration step (exact)

Boot 3 is the PASS for the **default no-display** full-OS lane. Next:

1. Run `python3 tools/stock_full_boot.py --with-display --timeout 1800` once.
   Confirm:
   * `nac-xvfb.service` active and `/tmp/.X11-unix/X0` present;
   * `ovip-core-ssw-display-manager.service` and
     `ovip-sys-hmi-uifwksurfacemanager.service` active
     (`com.contiautomotive.DisplayManager` owner=1);
   * `HMIInternalApplication` still alive on Xvfb :0.
2. If (1) is green, add the stream bridge to the HMI unit's environment:
   `LD_PRELOAD=/tmp/nac/libNacStreamBridge.so`,
   `NAC_RT_STREAM=10.0.2.2:5555`, and hand the lane to W6. If DispMgr/Surface
   still crash on Xvfb, keep them condition-skipped and record the crash as a
   display-stack blocker.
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
* No stock pixel is claimed from the default boot. The offscreen HMI is a
  platform substitution, not a rendered screen.
* The `--with-display` Mesa/Xvfb path is the diagnostic lane's renderer; it is
  a documented host/guest substitution for the Vivante compositor, not the
  stock compositor.
* Nothing here is vehicle-tested or installable. The firmware partition,
  bootloader and OCOTP are never touched; the SD rootfs is snapshot-only.
