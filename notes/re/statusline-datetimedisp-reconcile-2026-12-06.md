# B3 status line — W26/W27 reconciliation and the opt-in DateTimeDisp fixture

**Lane:** `zeron/orch-status-fidelity-terra` (offline) · **Date:** 2026-12-06
**Scope:** reconcile `zeron/orch-re-status-key` (W26, `1b6e78a`) and
`zeron/orch-re-status-writepath` (W27, `59d39d4`) against the pinned rootfs
artifacts; implement the smallest real data path that can flip the clock gate.
No QEMU, no build, no firmware/QML/binary byte written or modified.
`vehicle_tested=false`, `installable=false`.

**Verdict in one paragraph.** W26 and W27 are both right about different
layers and both contain one implementation-level error. The HMI app getter
`uifwk::InternalAppImpl::isDateTimeDisp()` reads only shared memory (W26). That
shared memory is filled at master construction by
`CSettingsManager::C1 -> CPersistence::CKey::load(bool&) ->
pclKeyReadData("ERG_DSN_BTEL_DATE_TIME_DISP_000")` (W27). The key is a real
PCL resource in the **master's** namespace (`ovip-sys-hmi-uifwkmasterprocess`);
the on-car origin is the SSW telecoding/Coding byte `0x0100a48d` and the two
are separate layers, not alternatives. Declaring the RCT row is required when
the app's RCT file exists; the “auto-create absent resources” comment in
`hmi-start.sh` is not the LDB-0 path used by this `CKey`. W26's “not an RCT
resource row” is therefore wrong for the master's PCL client, and W27's
`CSettingsManager::C1` “1880 B” is the decompiler's truncated size (dynsym
`0x848`). The status-line evidence lane is the **stock systemd** lane, where
`hmi-start.sh`'s diagnostic RCT seeding does not run and `pers_admin_svc` is
not active; the stock master starts before any sidecar. The missing step is
therefore a pre-master stock-lane data/service fixture, not another D-Bus
signal. That fixture is implemented here and covered by offline tests.

## 1. Artifact pins (all re-verified on this host, 2026-12-06)

Paths are under `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`
(read-only).

| artifact | sha256 |
|---|---|
| `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` |
| `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` |
| `usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1.0.0` | `2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8` |
| `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0` | `b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607` |
| `usr/lib/libpersistence_client_library.so.7.3.10` | `7efeed9a6bd8364f705e7a919beee3ae91a8996cb723be983acfd3a01a08255a` |
| `usr/lib/ovip/GroupsPlugins/libInternalApplicationGroupPlugin.so` | `c6b050004989b3e126b9583ae40cc00aa957775598cda959ce5681919b4f3282` |
| `usr/bin/pers_admin_svc` (PAS) | `3c6c4895428f5a078b2b7da12115aa630e89aa9c83ae522a797493ee6fa0d788` |
| `etc/SysCfg/SysCfgMapCodingFile.xml` | `99158f334f7abf3619fedd2d1b8203809aedfa8258368c8740190646730bb4a8` |
| `etc/SysCfg/CodingCstCodingFile.xml` | `358091db0e28147692c4ec2a4d238318542d8168c97923324cd43c59e23ea59a` |
| `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` | `e83eca1d264a736ae21ac9fdec562474705986ee2666137327a2183587c3a820` |
| `emulator-rt/guest/assets/rct-localdb.itz` (4 rows) | `6f2cea2ae0238934743ecaeaf73b961fc485cbf052a3414e7d86cd6ae81787d2` |

## 2. The reconciled chain

```
registry / SSW coding            ERG_DSN_BTEL_DATE_TIME_DISP_000, 1 byte
  CodingCstCodingFile.xml        datagroup Telecoding_Fct_OBC, address 2125h,
  + EmbRegistryIDs.csv           byte 03h, mask 02h, default 00
        |  (on the car, the SSW/PAS coding store materialises it)
        v
PCL resource (master app)        CPersistence("ovip-sys-hmi-uifwkmasterprocess")
  per-app RCT LocalDB            row ERG_DSN_BTEL_DATE_TIME_DISP_000
        |
        v
master ctor                      CSettingsManager::C1 @ 0x377a0e3c (0x848 B)
  CKey at +0x48                  CKey("ERG_DSN_BTEL_DATE_TIME_DISP_000", 0)
  load call 0x377a114c           CKey::load(bool&) @ 0x3754d6a0
  pclKeyReadData call 0x3754d78c   return must be exactly 1 (cmp #1 @ 0x3754d790)
  byte != 0 -> true              adds/adcs @ 0x3754d954..0x3754d95c
  set call 0x377a121c            SharedMemoryManager::setDateTimeDisp
  listener 0x377a1228            CKey::setListener (runtime changes)
        |
        v
shared memory                    SettingsSharedMemory::set/getDateTimeDisp
                                  libHmiCommon 0x375a1b98 / 0x375a1c78
                                  slot [[shm+0xc] + 1392 + 8]
        |
        v
app getter                       uifwk::InternalAppImpl::isDateTimeDisp
                                  libHmiAfwkService 0x376f0fa8 (0x10c B)
                                  vtable index 25 / +0x64 -> 0x376f0fa8
                                  getDateTimeDisp call 0x376f1040
        |
        v
status line                      TimeGroup::getTime @ 0x79fc
                                  strb 1 -> this[0x45] @ 0x7bb4
                                  vtable +0x5c call @ 0x7bc8
                                  strb result -> this[0x45] @ 0x7bd0
                                  nonzero -> clock label actually gets text
```

The temperature label is a **different** gate (§5), not a second
`isDateTimeDisp`-style boolean.

## 3. Claim-by-claim reconciliation

| Claim | Verdict | Evidence |
|---|---|---|
| W26: `isDateTimeDisp` reads no key itself; it reads `SettingsSharedMemory::getDateTimeDisp` | **confirmed** | `0x376f1040` is the only data access in the 0x10c-byte function; vtable index 25 = `0x376f0fa8` |
| W26: shared memory is fed from `CSettingsManager::C1`'s `CKey("ERG_DSN_BTEL_DATE_TIME_DISP_000")` | **confirmed** | literal at `0x377d73bc`, `CKey` at `this+0x48`, load at `0x377a114c`, default `[+0x44]=0` @ `0x377a0ee0` |
| W26: “It is **not** an RCT resource row … it is a SSW/PAS telecoding Coding key” | **corrected at the implementation layer** | The registry/CSV/XML layer is the SSW Coding definition, but the master's PCL client reads the key through `pclKeyReadData`; the master app's RCT must declare it (or the read is refused). The two layers are not alternatives. `get_db_context @ 0x35635d04`: missing row in an existing RCT → `0xfffffc17` (-1001) at `0x8897`; the local-create branch is reached only for the special `0xff` table path, not the master's LDB 0. |
| W26: the ctor sets three sibling defaults: animation 1, scrolling 1, date/time 0 | **confirmed** | `strb r12,[r4,#0xc]` = 1, `strb lr,[r4,#0x28]` = 1, `strb r12,[r4,#0x44]` = 0; only date/time defaults off |
| W26: `TimeGroup::getTime` starts `this[0x45]=1` then overwrites it with the `IInternalApp` getter | **confirmed** | `0x7bb4`, `0x7bc8` (vtable `+0x5c`), `0x7bd0`; `TimeGroup` exits `avail=0 valid=0` in run3 |
| W27: gate is a PCL persistence key read by the master, not a Settings-app value / RCT-only telemetry | **confirmed** | master `CPersistence` app id literal `ovip-sys-hmi-uifwkmasterprocess` (`decomp/master-all.c:804`, string vaddr `0x236ec`); no Settings-app binary contains the key |
| W27: key table entry at `0x32230` = `(0x24020, 0)` | **confirmed with the correct segment delta** | file offset `0x22230` is in the second LOAD (`vaddr-file = 0x10000`), so runtime vaddr `0x32230`; key string at `0x24020`; table entry size 0 = dynamic (the neighbouring `ERG_PSA_…KEYBOARD_STATE` entry is 255) |
| W27: `CSettingsManager::C1` is 1880 B | **corrected** | dynsym size is `0x848` (2120 B); 1880 is the decompiler's truncated `size=` header |
| W27: `CKey::load(bool&)` calls `pclKeyReadData` and requires exactly one byte, nonzero→true | **confirmed** | call `0x3754d78c`, `cmp r0,#1` @ `0x3754d790`, `adds/ne` @ `0x3754d954..0x3754d95c` |
| W27: missing RCT row → -1001 (“resource not in PRCT”) | **confirmed for a present RCT** | `0xfffffc17` return @ `0x8897`; the `hmi-start.sh` “auto-create” comment describes the no-RCT/`0xff` path, not the master's LDB 0 key read |
| W27: local (`storage=0`) writes emit no `PersistenceResChange`; shared (`storage=1`) do | **confirmed** | `persistence_set_data @ 0x35631698`: write, then `if (param_4[4] != 1) return` @ `0x6638`; notification path only for 1/2 |
| W27: seed must run before the master's `CSettingsManager` ctor; a post-start write only helps with `storage=1` | **confirmed** | ctor load is at master construction; listener at `0x377a1228`; notification path above |
| W27: the procedure should be inserted in `hmi-start.sh` after the RCT copy and before `start_master_guarded` | **correct for the diagnostic lane, insufficient for the stock G3 lane** | stock run3 is stock systemd: `units.tsv` has `ovip-sys-hmi-uifwkmasterprocess.service active running`, no `NAC_HMI_START_BEGIN`, and no `NAC_RT_PERSIST_START`; PAS is absent from the recorded `units.tsv`/`procs.tsv` (that list is not exhaustive, but `nac-full-os.target` does not want PAS) (branch `zeron/orch-status-d1` `0f6942a`, `evidence/statusline-2026-12-06/orch-status-d1-run3/`). The stock master starts before any sidecar `hmi-start.sh` seed. A stock-lane `Before=master` unit is required (implemented §4). |
| W26/W27: “pixels” / `valid=1` | **still no-claim** | No run has yet shown `mDateTimeDispKey=true`, `display_type_exit avail=1 valid=1`, or bright clock/temperature pixels. This note does not change that. |

## 4. Implemented opt-in stock-interface fixture

The path is data-only and opt-in; the default stock unit set still runs the
master with no `DateTimeDisp` seed.

| file | role |
|---|---|
| `emulator-rt/guest/assets/rct-master-datetimedisp.itz` (new, sha256 `3360ced0776e469c6eed09da745228c5fe4ef344609677920c984459908006d3`) | valid PCL RCT for `ovip-sys-hmi-uifwkmasterprocess`: the four existing master rows plus `ERG_DSN_BTEL_DATE_TIME_DISP_000` (212-byte `PersistenceConfigurationKey_s`, policy=1, storage=0 local, type=0, permission=0, `max_size=1`, responsible=master). The value is deliberately not stored in the RCT; it is written through the real PCL API. |
| `emulator-rt/guest/datetimedisp-seed.sh` (new, sha256 `7b378cd4308a88c5963f73e8dcb72f7649d30f4f923054b98d357e47a5a61180`) | Copies the RCT to the master's `/Data/mnt-wt|mnt-rd|mnt-c/<app>{,/node,/defaultData,/user/1,/shared_public}` namespaces, waits for/optionally starts the real `pers_admin_svc`, writes `ERG_DSN_BTEL_DATE_TIME_DISP_000\t01` to a RAM file, runs `libNacPclSeed.so` (`pclInitLibrary` + `pclKeyWriteData`), and verifies the seeder's own `NAC_PCL_SEED_DONE … ok=1 fail=0` and `NAC_PCL_SEED_READ … hex=01`. Fail-closed (`exit 0`) with explicit `NAC_DATETIMEDISP_*` markers. No draw, no stock file. |
| `emulator-rt/guest/hmi-start.sh` | New `NAC_RT_DATETIME_DISP=1` block after the RCT copy and before `start_master_guarded`; `NAC_RT_MASTER_EARLY` now skips when the fixture is requested. Covers the diagnostic `app|combined` lane. |
| `emulator-rt/guest/stock-overlay/run/systemd/system/nac-datetimedisp.service` (new, sha256 `e5e2715498fb33a2b3d4e0542dacb364f0bbbdcf16adb8884f6a844461c6bcd1`) | Stock-lane oneshot: `Before=ovip-sys-hmi-uifwkmasterprocess.service`, `After=nac-prepare.service dbus.service`, `Wants/After=pas-daemon.service`, condition-gated on `/run/nac-full/with-datetimedisp` and `/tmp/nac/datetimedisp-seed.sh`, `RemainAfterExit=yes` (keeps a directly-started PAS in the cgroup). |
| `emulator-rt/guest/stock-overlay/run/systemd/system/nac-full-os.target` | `Wants=nac-datetimedisp.service`; the unit itself does nothing unless the condition marker exists. |
| `tools/stock_full_boot.py` | `datetimedisp_marker()` validates `NAC_RT_DATETIME_DISP=0|1` and emits `nac-full/scripts/with-datetimedisp` only for `1`; stage.sh copies `/nac-full/scripts/` to `/run/nac-full/`, so the unit condition is true only for the opt-in build. Also forwards `NAC_RT_GRAB_STATUSLINE=1` into the HMI unit variant when requested (host env does not cross into the guest; without that the pixel readout is a guaranteed no-claim). |
| `tests/test_statusline_datetimedisp.py` (new, 12 tests) | Offline contract: RCT row schema/reproducibility, default asset unchanged, script/ordering/unit/target, opt-in marker, fail-closed markers, no firmware path writes. |

The stock lane's diagnostic `/nac` payload (only present with `--with-display`)
supplies `/tmp/nac/datetimedisp-seed.sh`, `/tmp/nac/libNacPclSeed.so` and
`/tmp/nac/assets/rct-master-datetimedisp.itz`; the unit's second condition
prevents a silent no-op when the payload is absent.

## 5. Temperature is a separate gate — no single “disp” key

W26's temperature section is correct and important, but it does **not** admit a
one-key fixture like the clock:

- `TemperatureGroup::getTemperatureAvailability` (`0x9b64`) reads the
  `ISettings` interface (vtable `+0x60`) and returns `(value == 2)`; only
  `ExtTempAvailability::AVAILABLE` shows the label.
- `uifwk::SettingsImpl::updateExtTemperatureAvailability` (`0x376e5ec8`)
  fills `[this+0x30]` from `SettingsSharedMemory::getExtTemperatureConfig`
  (call `0x376e5ef0`).
- That enum is produced by `CExtTemperature::SM` (`0x377b201c` ctor): it builds
  the PCL keys `ERG_OVIP_AD4_BTEL_T_EXT_000` and
  `ERG_OVIP_HMI_DAT_DG_ICE_WARNING_TEMP`, but its state machine is driven by
  `CSensorFwkProxy::sgnTExtFilt` / `slt_Ch_DAT_LI_EXT_TEMP`, and
  `do_STATE_EXT_TEMP_AVAIL` (`0x377b1a90`) publishes enum 2. A pre-set
  `T_EXT` PCL value alone is **not** proven to start that state machine.
- The status-line mock already publishes sensor id 405 = 185 (18.5 °C) through
  the real sensor-framework names (run3 console lines 1613/1632 etc.), so the
  next temperature observation is the master's `do_STATE_EXT_TEMP_*` /
  `sgnTExtFilt` log, not another PCL row.

No temperature fixture is implemented here; adding one without that runtime
observation would be guessing. The `ERG_DSN_BTEL_DATE_TIME_DISP_000` fixture
only addresses the clock availability gate.

## 6. Offline verification performed

- `python3 -m unittest -v tests.test_statusline_datetimedisp` → **12/12 OK**.
- `python3 -m unittest -v tests.test_rct_fixture tests.test_pcl_fixture_spec`
  → **20/20 OK** (with the read-only `firmware` symlink present; without it the
  pre-existing fixture tests skip/fail on the missing host tree, not on this
  change).
- `python3 -m unittest -v tests.test_master_guard tests.test_resource_install_fixture`
  → **24/24 OK** (one pre-existing skip: `debugfs` unavailable).
- `python3 -m py_compile tools/stock_full_boot.py`; `sh -n` on
  `datetimedisp-seed.sh` and `hmi-start.sh` → OK.
- The fixture is reproduced byte-for-byte at the SQLite row level by
  `tools/make_rct_fixture.py --data ERG_DSN_BTEL_DATE_TIME_DISP_000=01`; the
  committed default `rct-localdb.itz` still has exactly the four original rows
  and no key.

## 7. No-claim boundary (unchanged)

Not claimed here: any runtime effect, `CSettingsManager::ctor
mDateTimeDispKey = true`, `SettingsSharedMemory::getDateTimeDisp : TRUE`,
`display_type_exit avail=1 valid=1`, clock/temperature text, or visible pixels.
No QEMU, no `prepare_rt` build, no stock image build and no gate slot were used.
The statusline run3 frames still show **0** bright pixels in both 0…90 bands
and the capture still says `NO_CLAIM`; this note does not relabel them.

## 8. Next discriminating runtime test

One gated stock-lane run, after exactly two builds (the worker did neither):

1. `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` — packs
   `datetimedisp-seed.sh`, `libNacPclSeed.so` and
   `rct-master-datetimedisp.itz` into the diagnostic payload.
2. `python3 -u tools/stock_full_boot.py --with-display …` without
   `--skip-build` and with `NAC_RT_DATETIME_DISP=1` in the host env, so the
   marker `/run/nac-full/with-datetimedisp` is emitted and the stock image
   includes the new unit. Add `NAC_RT_GRAB_STATUSLINE=1` to the build env if the
   pixel leg is in scope: the build now appends it to the HMI unit variant
   (the guest cannot see the host shell variable otherwise; the data/getter
   markers do not need it).
3. The run command (slot 1/2/3 per the gate; ports shift by 100/slot):

```sh
NAC_RT_DATETIME_DISP=1 \
NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 \
NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 NAC_RT_GRAB_STATUSLINE=1 \
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
sh tools/qemu_gate.sh python3 -u tools/stock_full_boot.py --with-display \
  --stream-port <5555+100*(slot-1)> --timeout 2400 --frame-wait 240 \
  --evidence evidence/statusline-2026-12-06/dt-disp-run1
```

Read these markers in order; each failure has one discriminator:

| expected marker | failure meaning / next observation |
|---|---|
| `NAC_DATETIMEDISP_BEGIN app=ovip-sys-hmi-uifwkmasterprocess` | unit did not run: check `/run/nac-full/with-datetimedisp`, `/tmp/nac/datetimedisp-seed.sh`, `systemctl status nac-datetimedisp` |
| `NAC_DATETIMEDISP_RCT_STAGE … copies>0` | `copies=0`: `/Data` tmpfs missing/read-only; check `NAC_FULLOS_PREPARE_TMPFS path=/Data` |
| `NAC_DATETIMEDISP_PAS … owned=1` | `owned=0`: PAS never owned; inspect `systemctl status pas-daemon`, `/tmp/nac-pas-unit.log`, `/tmp/nac-persadm-datetimedisp.log` |
| `NAC_PCL_SEED_INIT app=… rc=0` | `rc=-36`: PCL IPC/PAS not ready; `rc` other <0: PCL init refused; check app id/RCT |
| `NAC_PCL_SEED_WRITE … key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc>0 ok` | `rc=-1001`: row/app-id mismatch (fixture not in the master namespace); `rc<0` other: RCT policy/size |
| `NAC_PCL_SEED_READ … hex=01` and `NAC_PCL_SEED_DONE … ok=1 fail=0` | readback failed: write landed in another namespace/store; inspect the exact `pclKeyWriteData` rc |
| `NAC_DATETIMEDISP_DONE ok=1` | fixture succeeded at the data layer; proceed |
| master log `CSettingsManager::ctor mDateTimeDispKey = true` (or `SettingsSharedMemory::getDateTimeDisp : TRUE`) | seeder ok but master false: ctor ran before the write, wrong app namespace, or shared-memory block mismatch; re-open W26's SHM map |
| `NAC_RT_TIMEGROUP_PROBE step=display_type_exit … avail=1 valid=1` | getter true but `valid=0`: the gate is not `isDateTimeDisp`; re-open W2's conclusion |
| bright clock text in the 1600…1920 × 0…90 band of a 1920×720 frame | `valid=1` but no pixels: composition/grab, not data; verify `NAC_RT_GRAB_STATUSLINE=1` and the status-bar frame marker |

Temperature is judged separately: if the clock leg is green, the next
temperature observation is the master's `CExtTemperature`/`sgnTExtFilt` log
with the mock's sensor 405; a PCL `T_EXT` write is not assumed sufficient.

## 9. Fail-closed acceptance readout

`tools/statusline_acceptance.py` reads one run directory and reports five
independent stages for each label instead of collapsing them into one verdict:

| stage | clock evidence | temperature evidence |
|---|---|---|
| `seeded` | `NAC_DATETIMEDISP_*` + `NAC_PCL_SEED_*` readback + a successful `NAC_MOCK_STATUSLINE_CLOCK_SET` | `NAC_MOCK_VEHICLE_VALUES` `ext_temp` (id 405), cross-checked against any `NAC_MOCK_VEHICLE_SEND` |
| `master_consumption` | `mDateTimeDispKey` / `getDateTimeDisp` / `isDateTimeDisp` true or false | `do_STATE_EXT_TEMP_AVAIL` / `UNAVAIL`, `getExtTemperatureConfig`, `ExtTempAvailability` |
| `timegroup_validity` | `NAC_RT_TIMEGROUP_PROBE step=*_exit avail/valid`; `reconnect_exit` alone is pre-signal and does not count | no temperature-availability probe exists yet, so this is `NO_CLAIM` unless a future `NAC_RT_TEMPGROUP_PROBE` appears |
| `shared_window_composition` | harness `statusbar_capture`: shared layout + both attach/reparent/visible groups + a frame marker tied to the 1920×720 swap | same shared frame |
| `bright_text_pixels` | text-like bright ink in `1600..1920 × 0..90` of **that** captured frame | text-like bright ink in `0..320 × 0..90` |

`PASS` requires positive evidence, `FAIL` means the evidence explicitly
contradicts the stage, and `NO_CLAIM` means the observation is absent.  The
overall verdict is `ACCEPT` only when all five stages pass for the requested
labels; normal carousel/stream frames are measured for context only and can
never satisfy the pixel stage.

On the current `terra-dt-disp-run1` evidence the readout reports
`seeded=PASS` for both labels (clock anchor 12:14; ext_temp 18.5 °C at id 405),
`master_consumption=NO_CLAIM`, no clock slot exit, no shared-window frame, and
0 bright pixels in both bands of the two real carousel frames — overall
`NO_CLAIM`, blocking at master consumption.  This matches the no-claim note
without upgrading any stage.

Readout (offline, current evidence):

```sh
python3 tools/statusline_acceptance.py \
  evidence/statusline-2026-12-06/terra-dt-disp-run1
```

The next gated observation uses the command in §8 step 3 (slot/port per the
gate) and then the same readout on the new evidence directory.  The readout
does not boot QEMU, build anything or write into `evidence/`.

`vehicle_tested=false`, `installable=false`.
