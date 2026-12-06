# CarPlay app-init gate — exactly what `isCarPlayAvailable()` reads (RE, 2026-12-06)

**Lane:** `zeron/orch-carplay-init` (P5a / B6) · **Scope:** static RE of the
shipped image (§1–§4) plus the runtime status of the probe that this note
specifies (§5). Runtime evidence is `evidence/carplay-init-2026-12-06/`.
`vehicle_tested=false`, `installable=false`. Nothing here writes firmware,
NAND, eMMC or SWL bytes.

**Artifacts (sha256 pinned):**

| artifact | sha256 |
|---|---|
| `usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` (== `libCarPlayAL.so.1`) | `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` |
| `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` | `usr/share/ovip/Si/` shipped registry (no exec bits) |
| `etc/SysCfg/CodingCstCodingFile.xml`, `etc/SysCfg/SysCfgMapCodingFile.xml` | shipped coding documents |

Addresses are file virtual addresses (ELF32 ARM, `.text` load vaddr
`0x37d00000`); the decompilation used is `decomp/libCarPlayAL.c` on this
branch.

---

## 1. The stop point, in the shipped app's own control flow

```
CarPlayApplication main()                         (exported main, .text)
 └ CCarPlayAppLogicMain::onStartApplication()     0x37d49ca8   CPAL_Main ::
    └ CCarPlayDiagnosis::getInstance()             0x37d8def0  (lazy singleton)
       └ CCarPlayDiagnosis::CCarPlayDiagnosis()    0x37d8dc00  (ctor, 604 B)
          ├ pclInitLibrary("ovip-sys-conn-carplay", 1)
          ├ readCarPlayVideoLUMFromPersitency(this)
          ├ readProductPlanIDFromPersistency(this)
          └ readInfoFromSSW(this)                  0x37d8d534
             ├ Qt SFW: service "SystemConfigurationService",
             │          interface com.contiautomotive.ssw.diag.ISystemConfigurationService
             │          (both strings in the shipped lib; SFW descriptor
             │           /usr/share/ovip/AppFwk/Ssw/Diag/SystemConfigurationService.xml
             │           says <customproperty key="bustype">local</customproperty>
             │           -> the plugin loads IN-PROCESS, not a D-Bus name)
             └ readCarPlayAvailability(this, iface)   0x37d869f0
                └ iface->vtable[0x30](iface, "DIPO", 0)   == appFwk_scGetFeatureCapValue
                   ├ != 1 -> this[8] = 0;  "Carplay Feature NOT available"
                   └ == 1 -> this[8] = 1;  "Carplay Feature coded available, checking persistency key"
                              └ readCarPlayAvailabilityKeyFromPersistency(this)  0x37d8630c
                                 └ readSingleByteKeyFromPCL(0, "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000", &byte)  0x37d852a8
                                    ├ pclKeyGetSize(0,key,0,0) -> n
                                    ├ if n < 1: warns "error while reading key size" -> rc false
                                    ├ pclKeyReadData(0,key,0,0,buf,n) -> rc
                                    ├ if rc < 0: warns "error while reading key data" -> rc false
                                    └ *out = buf[0]                              <-- the byte
                                    then this[8] = (byte != 0)   [decomp 0x37d8630c tail]
    └ if (this[8] == 0) { qWarning "CarPlay session is not enabled"; emitStopApplication(); }
       else            { iface->vtable[0x30](); emitStartApplication(); }
```

`isCarPlayAvailable()` itself is a one-instruction answer: `0x37d831bc`
returns `this+8` (the decompiled body at `decomp/libCarPlayAL.c`
"isCarPlayAvailable @ 37d831bc"). So the **exact input** is `this[8]`, and
`this[8]` is written by exactly two paths:

1. `readCarPlayAvailability` — the SSW feature-cap query for the literal
   `"DIPO"`;
2. `readCarPlayAvailabilityKeyFromPersistency` — **only if (1) returned 1** —
   the first raw byte of PCL key `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`.

There is no third writer. If the SFW object cannot be resolved, the code
logs `CPAL_Diag :: readInfoFromSSW Null Cfg pointer` and leaves `this[8]` at
its ctor value `0`, i.e. "not available" without ever reading the key.

### 1.1 The shipped binary prints both inputs itself

Every string below is in `libCarPlayAL.so.1.0.0`; the values are streamed by
`QTextStream::operator<<` right after them. One `qDebug`-enabled app run
therefore contains the gate answer with its numbers, e.g.:

```
CPAL_Diag :: CCarPlayDiagnosis: pclInitLibrary for ovip-sys-conn-carplay
CPAL_Diag :: readCarPlayAvailabilityKeyFromSSWConfig::appFwk_scGetFeatureCapValue = <N>
CPAL_Diag :: Carplay Feature NOT available            # when <N> != 1
                     ... or ...
CPAL_Diag :: Carplay Feature coded available, checking persistency key
CPAL_Diag :: readCarPlayAvailabilityKeyFromPersistency
CPAL_Diag :: DIAG_DIPO_ON_OFF = <byte>
CPAL_Diag :: isCarPlayAvailable
CPAL_Main :: onStartApplication
<qWarning> CarPlay session is not enabled             # gate false -> emitStopApplication
```

This is why the runtime probe below needs **no patched bytes** to read the
gate: the shipped code logs what it decided and why.

---

## 2. The DIPO telecoding gate (offline record — read-only, no firmware write)

`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` is a coded bit, not a plain config string.

| fact | source |
|---|---|
| registry id `0x010088b4`, size 1, default data `"00"` | `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv:214` |
| owner application `ovip-sys-conn-carplay` (same PCL namespace the AL ctor initialises), group `CONNSVC`, class `Coding`, `Telecoding_Fct_BTEL`, uid `uidn3539` | same row |
| description: *"flag that stores the information about the CarPlay feature activation"* | same row |
| storage: `Address ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`, `Offset 00h`, `Size 01h`, `Type ldbid=0h User=SYS Seat=0h` | `etc/SysCfg/SysCfgMapCodingFile.xml:1134-1152` (Function `DZR_BTEL_DIPO_ON_OFF_000`) |
| coding constant: `Start 07h End 07h Size 01h Mask 20h`, `DefVal 00` → **bit 5 of telecoding byte 7** | `etc/SysCfg/CodingCstCodingFile.xml:949-961` |
| readers that name the key | `libCarPlayAL.so.1.0.0`, `UIFwkMasterProcess`, `InternetApplication` (`CWifiPersistenceClient::readCarPlayState`), `libHMIMasterLib.so.1.0.0` |
| write path (production) | `ovip-core-ssw-diagnosis` (`diagMgrProcess`) → `DiagSvcPrdTelecoding` / `DiagSvcPrdRdbi`, both on `pclKeyWriteData`/`pclKeyReadData` |
| likely *feature-cap* companion (open question) | `ERG_OVIP_SVR_APPLE_DIPO` `0x0100bf80`, size 1, default `"00"`, owner `ovip-core-ssw-diag-calibration`, class `Calibration_Fct_SVR` — the `"DIPO"` cap queried by `appFwk_scGetFeatureCapValue` may be answered from this calibration bit rather than from the coding bit. Not proven; see §4 |

**So the gate has two layers:** a feature-cap (`"DIPO"`, calibration/coding
backend) and, behind it, the persistency byte. Enabling only the PCL byte is
useless if the cap query answers != 1 — and that is exactly what the runtime
probe distinguishes, because the app prints both.

### 2.1 What a reversible in-emulator enablement requires

All of it is data, none of it is a shipped-byte edit; `snapshot=on` makes the
whole experiment disposable:

1. **Measure first (this run).** Read the gate values: app log feature-cap
   number + `DIAG_DIPO_ON_OFF` byte, and an independent `pclKeyReadData(0,
   ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000, ...)` in-guest through the real PCL.
2. **Write through the real API, in the guest's RAM overlay only.** Either the
   diag telecoding service (`DiagSvcPrdTelecoding`) or `pclKeyWriteData(0, key,
   0, 0, buf, n)` from the observation helper with the app namespace
   `ovip-sys-conn-carplay` (the same `pclInitLibrary` call the AL ctor makes).
   One byte: `01` (byte 7 bit 5 set in the coding frame; the mapped key value
   is a 1-byte value, not the ASCII string "00" — see §3).
3. **Also set the feature-cap input if it is the calibration bit** and the
   probe shows the cap query returning != 1 with the coding byte already `01`.
   That is the next discriminating observation (§4), not an assumption.
4. **Restart the consumer** (the app process) so the ctor re-reads; the gate is
   evaluated once per process.
5. **Revert** = `poweroff`/reboot the QEMU guest: `snapshot=on` discards the
   overlay, and the next boot's independent PCL read must again show the shipped
   `00`. Record base `rootfs-sd.img` sha256 before/after as for every lane.
6. **Nothing here is installable or car-tested**; it only shows whether the
   shipped code's own gate opens, which is a prerequisite for any geometry
   (B6/P5b) work.

---

## 3. PCL byte semantics (important correction to a natural assumption)

`readSingleByteKeyFromPCL` reads the key's **raw stored bytes** and takes
`buf[0]`; it does not parse a hex string. With `pclKeyGetSize` = 2 and a
shipped `"00"` tripled into the store, `buf[0]` is `0x30` (`'0'`), which is
`!= 0` — i.e. if the shipped default is stored as two ASCII characters the
gate would read *true*. The conclusion "ships 00 therefore unavailable" is
therefore **not** safe from the coding document alone; it is only safe when
the runtime value is actually the 1-byte `00`. That is precisely what the
independent readback in the probe is for. `pclKeyWriteData` returns the number
of bytes stored (measured in this repo: `rc=1` for a 1-byte value), so a
1-byte `00`/`01` is written as `len=1`.

---

## 4. Open questions this probe does not close (next observations)

- Does `appFwk_scGetFeatureCapValue("DIPO")` read `ERG_OVIP_SVR_APPLE_DIPO`
  (calibration, owner `ovip-core-ssw-diag-calibration`) or the coding bit
  `DZR_BTEL_DIPO_ON_OFF_000`? Observation: boot 2 with the coding byte set to
  `01`; if the cap number stays 0, set/read the calibration bit via the
  real calibration path.
- Does the app ever reach `onStartApplication` in this lane? If the probe log
  has no `CPAL_Main :: onStartApplication`/`CPAL_Diag :: CCarPlayDiagnosis:
  pclInitLibrary for ...` line, the app stalls before the app-framework start
  callback and the gate is not even being evaluated; then the next observation
  is the app-framework registration (`com.ovip.carplay.CarPlayQtService` /
  `HmiAfwk` handshake), not the DIPO value.
- Geometry (widescreen profile, `setClientProperties`) and wireless remain out
  of scope until the gate is observed open **and** a real frame exists.

---

## 5. Runtime status (2026-12-06, this branch) — NO-CLAIM for the gate

Three gated boots (`evidence/carplay-init-2026-12-06/`, one at 12:13 and a
12:31/12:36 pair) all hit B8: `NAC_MASTER_WAIT owned=0 wait=60s` twice then
`NAC_MASTER_START_FAILED attempts=2`, `CAPP_MASTER=0`. The shipped app ran
without the app framework (`CAPP_ALIVE=1`, 6 threads, `QQmlThread` +
`QDBusConnection`) and therefore never reached `onStartApplication`; the gate
values were **not** observed (`CAPP_GATE_CAP=none`, `CAPP_GATE_DIPO=none`,
`CAPP_SYSCFG_MAPPED=0`, no app-side `NAC_CAPP_PCL_INIT`).

Two measurements from those runs change the next-run recipe and are worth
recording as lane facts:

1. **The app's stdio is not its log channel.** `CAPP_FD1`/`CAPP_FD2` point at
   the unit log file, yet `CAPP_LOG_BYTES=0`; the process holds `/tmp/dlt` and
   `/tmp/dlt<pid>` (the binary links `libQLogger`/`libOvipLogger`/`libdlt.so.2`
   and `dlt-daemon` was already running, `CAPP_DLT_PID=558`). The `CPAL_Diag`
   lines go to **DLT**, and `dlt-receive` is absent from the booted SD rootfs,
   so the next run must harvest the daemon (offline trace / daemon log), not
   the unit's stderr.
2. **PCL is not initialised in this lane.** `pers_admin_svc` and
   `ssw_pers_cache_svc` are not running, and the read-only in-guest readback
   returns `NAC_CAPP_PCL_INIT app=ovip-sys-conn-carplay rc=-36`. Even on a
   master-owning boot the second gate input is unreadable until the persistence
   administrator is up; the feature-cap query (SSW, not PCL) can still be
   evaluated first.

Next discriminating observation: one master-owning boot (`NAC_MASTER_WAIT
owned=1`) with `pers_admin_svc` up, harvesting DLT for
`appFwk_scGetFeatureCapValue = <N>` and ` DIAG_DIPO_ON_OFF = <byte>`.
`setClientProperties` remains unreached; no geometry claim.
