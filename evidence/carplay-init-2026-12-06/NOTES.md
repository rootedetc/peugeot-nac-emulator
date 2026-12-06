# CarPlay app-init probe — 2026-12-06 (P5a / B6), NO-CLAIM runs

`vehicle_tested=false`, `installable=false`. No firmware/NAND/eMMC/SWL byte was
written; QEMU ran `snapshot=on` through `tools/qemu_gate.sh`; no bind mount, no
shipped-byte edit.

**Host class (every run):** `host_class=owner-mac qemu=11.1.4 slot=3`.

**Command (all runs):**

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=3 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
CAPP_SETTLE=150 CAPP_RETRIES=1 python3 tools/carplay_init_witness.py
```

Guest half (packed, one short `extra.cmd` line):

```sh
sh /tmp/nac/nac-carplay-init-probe.sh /tmp/nac-capp-init.log probe 150
```

## Verdict: NO-CLAIM for the runtime gate (B8 no-setup, 3/3 boots)

Every boot reached `NAC_RT_START_END` but **never owned `org.ovip.uifwk`**, so
the shipped app ran without the app framework and never reached
`onStartApplication`:

```
NAC_MASTER_PROBE t=173 socket=1 listnames=1 path=/run/dbus/system_bus_socket
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=576 lived=0 comm=UIFwkMasterProc
NAC_MASTER_RETRY reason=not_owned attempt=2
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1042 lived=0 comm=UIFwkMasterProc
NAC_MASTER_START_FAILED attempts=2
NAC_MOCK_NET_MASTER_OWNER=0 name=org.ovip.uifwk
CAPP_MASTER_WAIT wait=180s
CAPP_MASTER=0
```

`lived=0` = the master process died in both guard attempts (the known B8
`sig=11` in `ld.so`); this is not a probe timing artefact (the guard owns in
14–35 s on healthy boots).

| run | boot | master | app | gate values |
|---|---|---|---|---|
| `run1-slot3-nomaster` | 2026-12-06 12:13 | `owned=0`, `START_FAILED attempts=2` | alive 150 s, 6 threads, no log output | none |
| `run2a-slot3-nomaster` | 2026-12-06 12:31 | `owned=0` | alive 150 s, no log output | none |
| `run2b-slot3-nomaster` | 2026-12-06 12:36 (retry) | `owned=0` | alive 150 s, no log output | none |

Consequence: `appFwk_scGetFeatureCapValue("DIPO")` and
`DIAG_DIPO_ON_OFF` were **not** observed. `CAPP_GATE_CAP=none`,
`CAPP_GATE_DIPO=none`, `CAPP_GATE_REACHED` empty, `CAPP_SYSCFG_MAPPED=0`
(`libSystemConfigurationService.so` never loaded into the app), and no
`NAC_CAPP_PCL_INIT` from the app (the `CCarPlayDiagnosis` ctor never ran).

## What these runs did establish (lane facts, all measured in-guest)

1. **The app's stdio is not its log channel.** `CAPP_FD1`/`CAPP_FD2` point at
   `/tmp/nac-capp-init.log`, yet `CAPP_LOG_BYTES=0`: the app wrote nothing to
   stdio. Its own fds include `/tmp/dlt` and `/tmp/dlt<pid>` — the shipped
   binary links `libQLogger`/`libOvipLogger`/`libdlt.so.2` and logs through the
   DLT daemon (already running: `CAPP_DLT_PID=558`). So "read the app log"
   requires the DLT channel, not the unit's stderr.
2. **The PCL backend is not up in this lane.** `CAPP_SVC name=pers_admin_svc
   pid=` (empty) and `ssw_pers_cache_svc` empty. The independent read-only PCL
   probe confirms the consequence:
   `NAC_CAPP_PCL_INIT app=ovip-sys-conn-carplay rc=-36` (PCL refuses: no
   persistence administrator). Even on a master-owning boot the second gate
   input (the persistency byte) needs `pers_admin_svc` up first.
3. **The app is alive but inert without the framework:** `CAPP_ALIVE=1
   settle=150s`, state `S`, `wchan=poll_schedule_timeout`; threads
   `CarPlayApplicat`, `dlt_receiver`, `dlt_segmented`, `QThread`,
   `QDBusConnection`, `QQmlThread`; it maps
   `/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` (sha `d413022b0a324ac1…`) and the
   HMILib, and opens the QSF system db
   `/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db`, but opens **0** `.qml`
   files (`CAPP_OPEN_QML_COUNT=0`, `CAPP_APP_FD_QML=0`): the QML entry is never
   reached.
4. **`dlt-receive` is not in the booted SD rootfs** (`CAPP_DLT_RECEIVE
   unavailable`), although `/usr/bin/dlt-receive` exists in the unpacked NAND
   tree; the daemon runs with `CAPP_DLT_CONF=1`.

## Next discriminating observation (one boot, when a slot is granted)

The gate values are one master-owning boot away, but the capture must use the
DLT channel and `pers_admin_svc` must be up:

1. Boot until `NAC_MASTER_WAIT owned=1` appears in the console (healthy boot).
   If the guard reports `START_FAILED`, the boot is no-setup again — stop
   (B8), do not spend the slot.
2. Before launching the app: `pidof pers_admin_svc` must be non-empty (start it
   the way the stock stack does if the lane did not: it is the PCL
   administrator; `pclInitLibrary` returns `-36` without it).
3. Capture the app's own gate lines from DLT. In the booted SD image check
   `ls /usr/bin/dlt*`; if `dlt-receive` is absent, configure the running
   daemon's offline trace in a RAM copy (`OfflineTraceFileName=` in
   `/etc/dlt.conf`, restart `dlt-daemon`) and grep that file for
   `CPAL_Diag`/`DIAG_DIPO_ON_OFF`.
4. Read the two markers: `CAPP_GATE_CAP=<N>` (the `DIPO` feature cap) and, only
   if `N=<1>`, `CAPP_GATE_DIPO=<byte>`; then `CAPP_GATE_FEATURE` and
   `CAPP_GATE_DECISION`.
5. If the app still never prints `CPAL_Main :: onStartApplication`, the break is
   upstream of the gate (app-framework registration: the app opens the QSF db
   but never loads a QML entry) — the next observation is the AppFwk
   registration path, not DIPO.

`setClientProperties` remains unreached and unsupported by any evidence here:
no geometry, no wireless claim.
