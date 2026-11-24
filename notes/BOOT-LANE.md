# BOOT-LANE — guest boot-lane changes (AEC/persistence, regreply bus, combined mode, DLT)

Scope: `emulator-rt/guest/hmi-start.sh`, `emulator-rt/guest/rt-start.sh` (and the 5
read-only probe scripts left untouched). Firmware is **read-only**; all guest changes
are tmpfs / initramfs-overlay / bind mounts, `QEMU snapshot=on`. No NAND/eMMC/SWL/
bootloader/OCOTP writes. No QEMU run, no `prepare_rt.py`, no `.so` build was performed
while preparing this note; only `strings -a` / config reads / `sh -n`.

Firmware: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (ARM i.MX6,
Qt 5.5.0, dbus 1.8.13). Prior findings: `RE-REGDONE.md`, `RE-HMIAFKW.md`,
`RE-STATUSLINE.md`, `RE-APPSHOW.md` §1.4, `REAL-APPS.md` §3g/§3h,
`evidence/r13/console-exit.log`, `/tmp/r13_probe.log`.

---

## 0. Why this round exists (the single blocker)

r12/r13/r14 console logs: the real `MediaApp` reaches real subsystems, streams 2
black GL frames (`NAC_RT_GLDIAG swap#0/1`), then exits with `NAC_RT_APP_EXIT=0`.
`REGREPLY SENT` never appears; `NAC_AFW_INIT loaded (deferred to exec)` is the
**only** `NAC_AFW_INIT` line. Per `RE-REGDONE.md` the app parks in
`CControlService::onCallError` / its ~3 min watchdog because the delayed reply to
`onRegisterApplication` never arrives. That reply is sent **only** by
`CApplicationManager::onRegisteredApplication` → `CallerReference::send()`, which is
gated on `CApplicationManager::onDatabaseReady(bool)` → the AEC sqlite DB. Two
concrete causes, both now addressed:

1. **Writable AEC/persistence paths were missing** (this file, §1). `hmi-start.sh`
   mounted `tmpfs` on `/Data` and then only untarred `./var` and `./media`, so the
   stock `/Data/mnt-wt`, `/Data/mnt-rd`, `/Data/mnt-c`, `…/public/efs`,
   `…/shared/public` trees were **EMPTY**. The persistence write-through root
   `/Data/mnt-wt` (and the recovery DB `/tmp/aec.db.sqlite`) had nowhere to go.
2. **The AFW extensions were never instantiated.** `libNacAfwInit.so`'s
   `QCoreApplication::exec()` interposer never fires, so `libDatabaseAccessManagement.so`
   and `libPersistenceAccessManagement.so` (2 of the 8 stock extensions) never got
   their `qt_plugin_instance` ctors. **Agent A is fixing `nac_afw_init.c`** to load
   all 8 at constructor time. This half is outside this file's scope.

Both halves are needed. Additionally the forged-reply helper is **not** a reliable
substitute (§3): dbus-daemon 1.8 requires a `method_return`'s sender to be the
connection the call was addressed to (`com.ovip.afw.ApplicationExecutionControl`,
owned by AFW), so a third-party forged reply is dropped even though the shipped
`session.conf` allows eavesdrop. Making the real AFW reply natively is the fix.

---

## 1. AEC / persistence RE — exact paths found (all literals, read-only `strings -a`)

### 1.1 The registration chain (proven symbol names/strings)

`usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so`:

| Literal / symbol | Meaning |
|---|---|
| `ApplicationExecutionControl.db.sqlite` | the AEC sqlite **file name** |
| `CDatabaseHandler::onDatabasePathAvailable: database Path: ` | slot that receives the DB path |
| `CApplicationExecutionControl::databasePathAvailable(QString)` | signal carrying the path |
| `CDatabaseHandler::databaseReady(bool)` | signal emitted after the DB opens |
| `CApplicationManager::onDatabaseReady(bool)` | sets the ready flag, starts PolicyManager |
| `CApplicationManager::onDatabaseReady: Unable to start. Database not initialized successfully!` | failure log when the DB is absent |
| `CApplicationManager::onDatabaseReady: Could not register the AEC D-Bus service!` | **extra dependency**: the `com.ovip.afw.ApplicationExecutionControl` bus name must be registrable |
| `; Database path: `, `databasePath`, `databasePathAvailable`, `onDatabaseReady` | signal/slot names |

`libDatabaseAccessManagement.so`:

| Literal | Meaning |
|---|---|
| `/tmp/aec.db.sqlite` | **RECOVERY** DB path (full file path) |
| `onFilePathRead(): ERROR RETURNED BY THE PERSISTENCE! SWITCHING TO RECOVERY PATH ` | proof that `/tmp/aec.db.sqlite` is the fallback |
| `onFilePathRead(): Failed to create recovery database ` / `PATH: ` | recovery failure logs |
| `readPersistence(): Failed to read file path from the persistence!` | primary path comes from persistence |
| `aec.db.sqlite`, `*.xml`, `.hash` | DB basename, manifest glob, checksum cache suffix |
| `/usr/share/ovip/AppFwk/InstalledApplications/` | manifest folder (30 shipped `*.xml`) |
| `ERG_OVIP_APP_FWK_CORE_DATABASE_HASH` | persistence **key** holding the manifest-folder checksum |
| `QSQLITE`, `QSqlDatabase::setDatabaseName/open/addDatabase`, `QCryptographicHash`, `QXmlStreamReader` | sqlite driver + manifest checksum + XML read |
| `CREATE TABLE app_actions … app_capabilities … capabilities … mimetypes … unfinished_resets` | DB is generated from manifests |
| `onActivate(): Persistence extension loaded!` / `dependency not available` | needs `libPersistenceAccessManagement.so` |
| `notifyClients(): Notified client ` → `databasePath` to `CDatabaseHandler` | how the path reaches libAEC |

`libContentBrokerManager.so`, `libResetManager.so`: `; Database path: `,
`databasePath`, `onDatabaseStatus`, `databaseReady` — same `databasePath` signal
consumers. `libResetManager.so` also has
`/mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy/`.

`libAppExecControlBackendPlugin.so`: **no** DB/path literals. It carries
`DBusServiceWatcher` / `QDBusServiceWatcher` on `/org/freedesktop/systemd1`,
`/org/genivi/NodeStateManager/Consumer`,
`/org/genivi/NodeStateManager/LifeCycleConsumer`, and
`CApplicationExecutionControlBackend::onStartUnitReply` (systemd `StartUnit`).
So `onStart()`/`onDatabaseReady` also depend on the **NSM/systemd1 bus names**
being present, not only on the DB file.

`libPersistenceAccessManagement.so`: `libpersistence_client_library.so.7`,
`pclFileCreatePath` / `pclFileReleasePath` / `pclInitLibrary`,
`onReadFilePath`, `onReleaseFilePath`, `Persistence initialized successfully!`.

`usr/lib/libpersistence_client_library.so.7.3.10`:

| Literal | Meaning |
|---|---|
| `/Data`, `/Data/mnt-rd`, `/Data/mnt-rd/%s%s` | read-only mirror root |
| `/Data/mnt-wt/`, `/Data/mnt-wt/%s%s` | **write-through (RW) root** |
| `/Data/mnt-wt/%s/shared_public%s`, `/Data/mnt-wt/%s/shared_group_%x%s` | shared WT paths |
| `/etc/pclCustomLibConfigFile.cfg`, `/etc/pclBackupBlacklist.txt` | plugin config |
| `gLocalRdPath`, `gLocalWtPath`, `gWTPathPrefixSize`, `dbPath=`, `get_db_path_and_key`, `get_db_context`, `resource_table` (`RCT`) | path resolution from the **resource config table** |
| `pclCreateInnerPath: Failed to create path`, `pclCreateFile ==> no valid path to create: ` | needs the WT directory tree to exist/writable |

`usr/lib/libpers_common.so.2.1.6`: `/Data`, `/Data/mnt-c/%s%s`,
`/Data/mnt-c/shared/public%s`, `/Data/mnt-c/shared/group/%x%s`,
`/Data/mnt-wt/%s%s`, `/Data/mnt-wt/shared/public%s`,
`/resource-table-cfg.itz`, `/wt.itz`, `/wt-default.itz`, `RCT`, `ResourceID`,
`/org/genivi/persistence/admin`, `/org/genivi/persistence/pcl`.
(`/Data/mnt-c` is a **symlink → `mnt-wt`** in the shipped rootfs; it is the
persistence cache alias.)

Config / unit evidence:

- `etc/ovip-sys-rw-mount-points.cfg`: `/Data/mnt-wt` is an RW filesystem; also
  `/Data/mnt-wt/public/efs`, `/var/persistency/recovery`, `/var`,
  `/media/datastore`, `/media/datastore_rw`, `/mnt/mmc_ovip`, `/mnt/mmc_ovip_rw`,
  `/opt`, `/mnt/oip_rw_data`.
- `etc/systemd/system/Data-mnt\x2dwt.mount`: `What=/dev/persist Where=/Data/mnt-wt`.
- `etc/phm_detect_db_corruption.cfg`: `/Data/mnt-wt/shared/public/wt.itz`,
  `/Data/mnt-wt/shared/public/cached.itz`.
- `etc/msgConfigFile`: `m_dbPath=/Data/mnt-wt/msgManager/node/CONNSVC_MsgDB.db`.
- `etc/cbConfigFile`: `m_dbPath=/media/datastore_rw/var/local/cbManager/node`.
- `etc/swl-manager.conf`: `swl-package-db=/Data/mnt-wt/opkg`.
- `emulator-rt/guest/assets/readwrite-data.tar.gz`: contains `./var`, `./opt`
  (and `./media` in `ui-app-data-resource.tar.gz`) — **no `./Data` entries at all**.
- `notes/PAYLOAD-MENU.md`: `/Data/mnt-wt` is the Wave-3 NAND `/dev/ubi0_17`
  persistence partition; telemetry keys persist there via
  `libpersistence_client_library.so.7`.

### 1.2 The exact directory: honest answer

**Proven:**
- Recovery DB: **`/tmp/aec.db.sqlite`** (literal in `libDatabaseAccessManagement.so`).
- Persistence write-through root: **`/Data/mnt-wt`** (persistence lib literals +
  `ovip-sys-rw-mount-points.cfg` + `Data-mnt-wt.mount` + `phm_detect_db_corruption.cfg`).
- Manifest folder (read-only input): `/usr/share/ovip/AppFwk/InstalledApplications/`.
- Logical DB file name: `ApplicationExecutionControl.db.sqlite` (libAEC.so).

**NOT provable from the shipped snapshot:** the *primary* DB directory. It is
returned at runtime by the persistence client library's `pclFileCreatePath(resourceId)`
using the RCT (`resource-table-cfg.itz` / `wt.itz`) and the persistence admin
D-Bus service (`org.genivi.persistence.admin`). No `.rct`/`.itz` file is present in
this rootfs snapshot and the persistence daemons (`ssw_pers_cache_svc`, PCL
lifecycle consumer) are not started in this lane, so `readFilePath` is expected to
fail and the manager to fall back to the recovery path `/tmp/aec.db.sqlite`. I
**cannot prove** the exact primary directory, so implemented a **broad candidate set**
(§1.3) exactly as instructed.

### 1.3 What `hmi-start.sh` now does BEFORE `ApplicationFwkCore` starts

Inserted after the tmpfs mounts / tar extraction, before `dbus-daemon` and the
dlt/NSM/framework services:

- `mkdir -p /Data/mnt-wt /Data/mnt-rd`; recreate `/Data/mnt-c` as a **symlink →
  `mnt-wt`** (stock alias).
- Best-effort nested `mount -t tmpfs tmpfs` on `/Data/mnt-wt` and `/Data/mnt-rd`
  (the parent `/Data` is already tmpfs, so `mkdir` alone is writable if refused).
- `mkdir -p` a broad candidate set, all effectively writable (on `/Data` tmpfs,
  `/var` tmpfs, `/media` tmpfs, `/dev/shm` tmpfs, or the initramfs overlay):

  `/Data/mnt-wt`, `/Data/mnt-wt/public/efs`, `/Data/mnt-wt/shared/public`,
  `/Data/mnt-wt/shared/group`, `/Data/mnt-wt/msgManager/node`,
  `/Data/mnt-wt/opkg`, `/Data/mnt-rd`, `/Data/mnt-c`, `/Data/public/efs`,
  `/Data/shared/public`, `/var/persistency/recovery`,
  `/var/lib/node-startup-controller`, `/media/datastore_rw`,
  `/mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy`, `/tmp`.

- `/usr/share/ovip/AppFwk/InstalledApplications/` is under `/usr` (**not tmpfs**).
  `CDatabaseAccessManager` only READS it (`QXmlStreamReader` + `QCryptographicHash`),
  so a blind tmpfs bind would **hide the 30 shipped `*.xml` manifests** and break
  `generateAECTables()`. It is made writable **only after** copying all `*.xml` into
  `/tmp/nac-aec-manifests` and verifying two sentinel files, then
  `mount --bind` that tmpfs copy over the folder (byte-identical content → same
  checksum). If the copy or bind fails, the state is reported as
  `(read-only,bind-skipped)` and the boot continues — read-only is safe here.
- `ifconfig lo 127.0.0.1 up` (needed by DLT, §4).

Markers (one short line per path, because the serial console wraps at ~80 columns):

```
NAC_RT_AEC_WRITABLE=<each path>          # 16 lines
NAC_RT_AEC_WRITABLE_COUNT=16
```

### 1.4 `onDatabaseReady` dependencies beyond the DB file (searched)

- `databasePathAvailable(QString)` from `CDatabaseAccessManager`
  (`onFilePathRead` → `notifyClients`) — needs persistence `readFilePath` OR the
  `/tmp/aec.db.sqlite` recovery fallback; both need a writable directory.
- `QSQLITE` driver — `libqsqlite.so` is shipped (lead verified).
- Manifest folder readable + `ERG_OVIP_APP_FWK_CORE_DATABASE_HASH` key in persistence.
- `com.ovip.afw.ApplicationExecutionControl` AEC D-Bus service registration on the
  **system** bus (`Could not register the AEC D-Bus service!`).
- NSM / systemd1 bus names (`libAppExecControlBackendPlugin.so`
  `DBusServiceWatcher` on `/org/freedesktop/systemd1`,
  `/org/genivi/NodeStateManager/Consumer`, `/LifeCycleConsumer`) plus
  `CApplicationExecutionControl::onStart()` starting the AppManager QThread
  (`RE-REGDONE.md` §4).
- **No `QFileSystemWatcher`, `QSettings`, `addPath`, `fileChanged` strings exist in
  `libAEC.so`** — there is no watcher/settings path to pre-create. Searched and
  confirmed absent.
- All 8 AFW extensions instantiated (agent A's fix, §0).

### 1.5 Verification markers added (per lead's request)

A background watcher (non-blocking, 8 s early dump, then up to 120 s DB poll,
then a final dump) emits:

```
NAC_RT_AFW_LOG_BEGIN
<tail -n 200 /tmp/nac-hmi-framework.log>       # proves "Database initialized successfully!" / onDatabaseReady
NAC_RT_AFW_LOG_END
NAC_RT_AEC_LS_BEGIN
<ls -l /tmp/aec.db.sqlite /tmp/ApplicationExecutionControl.db.sqlite /Data/mnt-wt>
NAC_RT_AEC_LS_END
NAC_RT_AEC_DB_CHECK=FOUND path=<...>            # or =ABSENT after=Ns
```

The DB sweep is broad: `find /tmp /Data /var/persistency /media /mnt/mmc_ovip_rw
-name aec.db.sqlite -o -name ApplicationExecutionControl.db.sqlite`.
Watcher pid: `/tmp/nac-aec-check.pid`.

---

## 2. Task 1 — cleaned `hmi-start.sh` conditions (behaviour preserved)

Lines 15/17 had a corrupted duplicate test (~35× and ~30×). Now single, identical
tests:

```sh
[ -n "$NAC_RT_LOGGER" ] && mount --bind /tmp/nac/logger /usr/lib/ovip/OVIPLogger/backends
[ -x /tmp/nac/qt-probe ] && /tmp/nac/qt-probe -platform offscreen
```

All pre-existing `NAC_RT_*` markers (`NAC_RT_AFW_INIT_PRELOADED`,
`NAC_RT_SYSTEMD_USER_READY/TIMEOUT`, `NAC_RT_LUCMGR_STARTED/_START_FAILED`,
`NAC_RT_NSC_STARTED`, `NAC_RT_SIDEBAR_SERVICES_STARTED`) are preserved verbatim,
as are `NAC_HMI_START_BEGIN/END` and `HMI_QT_PROBE_STATUS`.

---

## 3. Regreply helper — bus environment, one-shot guard

`emulator-rt/guest-src/nac_regreply.c` (owned by another agent; **not edited**) calls
`dbus_bus_get(DBUS_BUS_SYSTEM, 0)`, so it reads `DBUS_SYSTEM_BUS_ADDRESS`.
`hmi-start.sh` still exports only `DBUS_SYSTEM_BUS_ADDRESS` globally and starts one
`dbus-daemon --session --fork --address=$DBUS_SYSTEM_BUS_ADDRESS` on
`unix:path=/run/dbus/system_bus_socket`. `DBUS_SESSION_BUS_ADDRESS` was previously
set only per-process for a few services — any client asking libdbus/Qt for the
**session** bus landed elsewhere.

Changes:

- New shared function `arm_regreply()` in `hmi-start.sh` (available to `rt-start.sh`
  because that script sources `hmi-start.sh`):
  - guard file **`/tmp/nac/.regreply-armed`** → exactly **one** arm per boot; a
    second call prints `NAC_RT_REGREPLY_ALREADY_ARMED`; if the `.so` is missing or
    `NAC_RT_REGREPLY=0` it prints `NAC_RT_REGREPLY_SKIPPED`.
  - sets **BOTH** `DBUS_SYSTEM_BUS_ADDRESS` and `DBUS_SESSION_BUS_ADDRESS` to
    `nac_bus_addr` (= the single socket) for the helper, plus `NAC_REGREPLY_SECS`
    (default 900) and `LD_PRELOAD=/tmp/nac/libNacRegReply.so`.
  - prints the bare `NAC_RT_REGREPLY_ARMED` (unchanged for host witnesses) plus a
    separate `NAC_RT_REGREPLY_BUS=<addr>` diagnostic; pid in `/tmp/nac-regreply.pid`.
- The **app lane keeps the arming** (`rt-start.sh` `app:` calls `arm_regreply`).
- **`NAC_RT_REGREPLY_EARLY=1`** optionally arms it from `hmi-start.sh` instead;
  the guard makes either order safe.
- The **app process** (and every combined-mode process) now gets **BOTH** bus vars
  set to the same socket in its `env` line.
- `NAC_RT_REGREPLY` is honored by `arm_regreply()` and is therefore propagated into
  the combined lane.

Honest caveat: even with the correct bus, this helper is a **fallback**. dbus-daemon
tracks pending replies and requires the `method_return` sender to be the connection
the call was addressed to; a forged reply from a third party is dropped (lead's
finding). Its match rule also lacks `eavesdrop='true'` (agent A owns the `.c`). The
authentic fix is §1 (real AFW reply). Do **not** rely on the forgery.

---

## 4. Task 5 — DLT capture (RE + fix)

Shipped facts:

- `etc/dlt.conf`: `OfflineTraceDirectory=/tmp/dltoffline`,
  `OfflineTraceFileSize=5000000`, `OfflineTraceMaxSize=20000000`,
  `LoggingMode=0`, `LoggingFilename=/tmp/dlt.log`, `ECUId=ECU1`.
  **No TCP port setting.**
- `etc/systemd/system/dlt.service`: `ExecStart=/usr/bin/dlt-daemon` (no args),
  `Type=notify`, `StandardOutput=tty`. `dlt.socket` is a **FIFO**
  `ListenFIFO=/tmp/dlt` (`SocketMode=0666`), **not** a TCP socket.
- `/usr/bin/dlt-daemon -h` strings: only `-d`, `-h`, `-c filename`; contains
  `%s: Listening on the default DLT port.`, `dlt_daemon_socket_open: bind()
  failed! / listen() failed! / socket() failed!`,
  `%s/dlt_offlinetrace_%s.dlt`, `LISTEN_FDS/LISTEN_PID/NOTIFY_SOCKET`.
  The daemon binds the GENIVI **default TCP port 3490** (compiled-in; no config
  overrides it). `dlt-receive -a localhost` connects to `localhost:3490`.
- Root cause of `ERROR: connect() failed!` in r13: **no guest script ever brings
  `lo` up** (127.0.0.1 unreachable), and/or the daemon bound before any interface
  was configured. r12/r13/r14 show `/tmp/nac-dlt-receive.log` empty.

Fix (new `start_dlt_capture()` in `rt-start.sh`, called by `app` and `combined`):

1. `ifconfig lo 127.0.0.1 up` (also done early in `hmi-start.sh`, before
   `dlt-daemon`), `mkdir -p /tmp/dltoffline`.
2. **Keeps** `dlt-receive -a localhost >>/tmp/nac-dlt-receive.log 2>&1 &` (the
   original line is not broken; pid still in `/tmp/nac-dlt-receive.pid`).
3. Adds a reliable fallback: shipped `/usr/bin/dlt-convert -a /tmp/dltoffline/*.dlt`
   decodes the daemon's offline trace files into the **same** log (so
   `nac-app-show.sh` / `nac-trace-probe.sh` greps keep working), repeated a few
   times for messages written later; pid `/tmp/nac-dlt-convert.pid`.
4. Markers after 12 s:
   `NAC_RT_DLT_DIAG bytes=… offline_files=… tcp_pid=… tcp_alive=…`, then
   **`NAC_RT_DLT_OK tcp_alive=… offline_files=… bytes=…`** or
   **`NAC_RT_DLT_FAIL reason=no_tcp_client_and_no_offline_trace`**.
   `dlt-receive` exits on connect failure, so "still alive" is a genuine TCP
   success; offline `.dlt` files existing is the other success signal. OK is not
   claimed from mere log bytes (which can be usage text).

---

## 5. Task 4 — `NAC_RT_MODE=combined`

New `case` branch in `rt-start.sh` (portal / probe / app / hmi modes unchanged).
It boots the same real service stack (`. hmi-start.sh`, `start_display_stack`,
`start_software_display`), waits for `org.ovip.uifwk`, arms the guarded regreply
helper, starts DLT capture, then launches **concurrently**:

- **HMI lane**: stock `HMIInternalApplication -platform minimalegl` with
  `LD_PRELOAD=libNacStreamBridge.so`, `NAC_RT_STREAM=10.0.2.2:5555` (default) —
  the real WHD carousel + sidebars.
- **App lane(s)**: one real process per comma-separated path in `NAC_RT_APPS`
  (default `/usr/bin/ovip/Media/MediaApp`), each with its **own** port
  `10.0.2.2:5556`, `5557`, … and its own log `/tmp/nac-combined-app-<n>.log`.

All processes are launched with `&`; **no `wait` on the first process** —
`wait $combined_pids` waits for all of them and keeps every one alive.
`NAC_RT_DBUS_TRACE`, `NAC_RT_REGREPLY` and `NAC_RT_SCREEN_DEBUG` are propagated
to HMI and apps; both bus vars are set on every process.

Markers:

```
NAC_RT_MASTER_READY_FOR_COMBINED
NAC_RT_COMBINED_PORTS hmi=<port> app_base=<port>
NAC_RT_COMBINED_HMI_PID=<pid>
NAC_RT_COMBINED_APP_PID_<n>=<pid> app=<path> port=<port>   # n = 1,2,3,...
NAC_RT_COMBINED_APPS_COUNT=<n>
NAC_RT_COMBINED_EXIT=<rc>
```

### Port contract / host prerequisites

Host `tools/nac_multistream.py` already defines `BASE_PORT=5555`,
`DEFAULT_PORTS=(5555,5556,5557)` and the convention `5555→hmi, 5556→app0,
5557→app1` — exactly matching the guest defaults. `tools/run_visible_emu.py`
passes `NAC_RT_PORT=<base>` and `NAC_RT_PORTS=<comma list of listener ports>` to
the guest and binds one listener per port with `--ports 5555-5557` /
`--port-range` / `NAC_RT_STREAM_PORTS`.

Guest-side derivation: HMI port = `${NAC_RT_HMI_PORT:-${NAC_RT_PORT:-5555}}`;
app #n port = `${NAC_RT_APP_PORT_BASE:-$(hmi_port+1)} + n - 1`. So with the host's
dynamic `NAC_RT_PORT`, HMI uses that base and apps use base+1, base+2, … — which
must equal the remaining entries of `NAC_RT_PORTS`. **`len(NAC_RT_APPS)` must be
`len(NAC_RT_PORTS)-1`** for every stream to be consumed.

**Host-side prerequisite owned by the tools agent:** `run_visible_emu.py`'s
`--mode` `choices=('portal','probe','hmi','app')` must also accept `combined`
(otherwise `NAC_RT_MODE=combined` in the environment fails argparse). Also the
host `rt_viewer.py` must bind/listeners for all `NAC_RT_PORTS`.

### How the lead should invoke the combined lane (once the host side is ready)

```sh
# host: 3 listeners = 1 HMI + 2 real apps
NAC_RT_APPS=/usr/bin/ovip/Media/MediaApp,/usr/bin/ovip/Radio/RadioApp \
./tools/run_visible_emu.py --mode combined --ports 5555-5557 \
    --stream-names 5555=hmi,5556=media,5557=radio
```

Equivalent explicit guest-side contract (for the diagnostic `extra.cmd` lane):

```
DE=combined NAC_RT_APPS=/usr/bin/ovip/Media/MediaApp NAC_RT_PORT=5555
NAC_RT_REGREPLY=1 NAC_RT_DBUS_TRACE=1 NAC_RT_SCREEN_DEBUG=1
```

To combine with the authentic AEC fix, also set (agent A's build):
`NAC_RT_AFW_INIT=1` (default) and optionally `NAC_RT_REGREPLY_EARLY=1`.

---

## 6. Env vars (complete)

| Var | Default | Meaning |
|---|---|---|
| `NAC_RT_MODE` | `hmi` | `portal`/`probe`/`app`/`hmi` unchanged; **`combined`** new |
| `NAC_RT_APPS` | `/usr/bin/ovip/Media/MediaApp` | comma-separated real app binaries (combined) |
| `NAC_RT_HMI_PORT` | `$NAC_RT_PORT` → `5555` | HMI stream port (combined) |
| `NAC_RT_APP_PORT_BASE` | `hmi_port+1` → `5556` | first app stream port (combined) |
| `NAC_RT_PORT` | dynamic from host | base/HMI port (existing; now also combined HMI) |
| `NAC_RT_PORTS` | host-provided | host listener list (documented; host side) |
| `NAC_RT_REGREPLY_EARLY` | `0` | `1` arms the regreply helper in `hmi-start.sh` |
| `NAC_RT_REGREPLY` | `1` | enable/disable the (fallback) forged-reply helper |
| `NAC_REGREPLY_SECS` | `900` | helper lifetime seconds |
| `NAC_RT_DBUS_TRACE` | `0` | propagated to HMI/apps/framework (existing) |
| `NAC_RT_SCREEN_DEBUG` | HMI `1` / app `0` | propagated in combined |
| `DBUS_SYSTEM_BUS_ADDRESS` | `unix:path=/run/dbus/system_bus_socket` | existing global export |
| `DBUS_SESSION_BUS_ADDRESS` | **same socket** | now set explicitly on helper + app + combined processes |

Guard/pid files: `/tmp/nac/.regreply-armed`, `/tmp/nac-regreply.pid`,
`/tmp/nac-aec-check.pid`, `/tmp/nac-dlt-receive.pid`, `/tmp/nac-dlt-convert.pid`.

## 7. All NEW `NAC_RT_*` markers

`NAC_RT_AEC_WRITABLE`, `NAC_RT_AEC_WRITABLE_COUNT`, `NAC_RT_AEC_DB_CHECK`,
`NAC_RT_AFW_LOG_BEGIN`, `NAC_RT_AFW_LOG_END`, `NAC_RT_AEC_LS_BEGIN`,
`NAC_RT_AEC_LS_END`, `NAC_RT_REGREPLY_ARMED` (bare, unchanged),
`NAC_RT_REGREPLY_BUS`, `NAC_RT_REGREPLY_ALREADY_ARMED`, `NAC_RT_REGREPLY_SKIPPED`,
`NAC_RT_DLT_DIAG`, `NAC_RT_DLT_OK`, `NAC_RT_DLT_FAIL`,
`NAC_RT_MASTER_READY_FOR_COMBINED`, `NAC_RT_COMBINED_PORTS`,
`NAC_RT_COMBINED_HMI_PID`, `NAC_RT_COMBINED_APP_PID_<n>`,
`NAC_RT_COMBINED_APPS_COUNT`, `NAC_RT_COMBINED_EXIT`.

## 8. Files changed / validation

- `emulator-rt/guest/hmi-start.sh` — cleaned conditions, AEC/persistence writable
  staging, loopback up, `arm_regreply()` + `nac_aec_dump()`, early/late evidence
  watcher, `NAC_RT_REGREPLY_EARLY` hook. **No other block altered.**
- `emulator-rt/guest/rt-start.sh` — `start_dlt_capture()`, guarded `arm_regreply()`
  call + both bus vars in `app`, DLT fix in `app`, new `combined)` branch.
  `portal`/`probe`/`app`/`hmi` control flow otherwise unchanged.
- `notes/BOOT-LANE.md` — this file (new).
- **Not modified:** the 5 probe scripts (no task required it; they keep using
  `dbus-send --system` and grep `/tmp/nac-dlt-receive.log`, which the DLT fix still
  populates), `emulator-rt/guest-src/*`, `tools/*`, `firmware/`, `repos/`,
  `patched/`, `payload-menu/`.

`sh -n` on all 7 in-scope scripts: **OK**. The `NAC_RT_APPS` CSV→ports loop and the
`.regreply-armed` guard were simulated with `sh -c` and behave as specified.

## 9. Honest limits

- The **exact primary AEC DB directory cannot be proven** from the shipped snapshot
  (runtime-resolved by the persistence RCT, which is absent here). A broad candidate
  set was made writable instead; the recovery path `/tmp/aec.db.sqlite` is proven.
- This note does **not** prove that `onDatabaseReady` will fire: it also needs agent
  A's 8-extension constructor fix, the `QSQLITE` driver, the AEC D-Bus service
  registration, and NSM/systemd1 bus names. The new `NAC_RT_AFW_LOG_*` /
  `NAC_RT_AEC_DB_CHECK` markers exist precisely to settle that on the next boot.
- The forged-reply helper cannot be made reliable by bus env alone (dbus-daemon
  sender attribution); it is explicitly a fallback.
- DLT: the daemon's TCP listener on port 3490 is a compiled-in GENIVI default, not
  stated in any config; I could not run QEMU to confirm the `lo` fix makes
  `dlt-receive -a localhost` connect. The offline-trace `dlt-convert` fallback is
  guaranteed by `dlt.conf` and does not depend on TCP.
- No QEMU boot, `prepare_rt.py`, or `.so` build was run; all conclusions are from
  read-only `strings -a` / config reads / `sh -n`.
