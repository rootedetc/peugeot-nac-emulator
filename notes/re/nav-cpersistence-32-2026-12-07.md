# `CPersistence error -32` — who emits it, what -32 is, and whether it gates the nav profile manager

**Date:** 2026-12-07 · **Package:** priority 4 (`fleet-re-nav-cpersist`, offline static
prep; **no QEMU run from this package**) · **Branch:** `zeron/fleet-re-nav-cpersist`

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware, NAND/eMMC, SWL, QML or map byte was
written or modified. Everything below reads shipped trees read-only plus the
already-committed run consoles on the prior `zeron/*` evidence branches. No
runtime claim is made by this package; the runtime verdict belongs to the lead's
gated run.

---

## 0. Headline (what changed in the story)

The board carries "`CPersistence error -32` fires before the real nav profile
manager ctor is reached". Statically and from the committed consoles that is
**two different runs collapsed into one statement**:

1. **`-32` is real, but it is emitted by `GenKit`, not by `NavKitApp`.** The
   literal `unable to initialize persistence library` exists in exactly one
   shipped binary of the W4 tree: `/usr/bin/GenKit`
   (sha256 `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790`;
   no other file under `usr/` contains it). In the committed console it appears
   inside the `SIX_NAV_GENKIT` block, **after** NavKitApp has already died
   (`console-final.log:1137` on `zeron/orch-nav-fdt` @ `orch-nav-fdt-run2-mapw4-attempt2`;
   `:1241` on `zeron/orch-d7-nav-cpersist` @ `nav-holder-run4`).
2. **`-32` is PCL's "not initialized" error**, not a filesystem/partition/permission
   error (no `EACCES`/`ENOENT`/`EROFS` reading fits). `libpersistence_client_library.so.7`
   returns `0xffffffe0` from `pclCheckDataAccess()` when its init counter is 0;
   `pclFileCreatePath()` forwards that verbatim, and `CPersistence::CreatePath`
   prints it as `error: -32`. Root cause is the PCL init step failing *upstream*,
   which in this lane is a **D-Bus reachability** problem, not a missing path.
3. **Clearing `-32` does not, by itself, let NavKitApp reach its profile
   manager.** There is a committed run where persistence is fully up —
   `NAC_PCL_SPY pclInitLibrary app=navkit rc=0`, `app=genkit rc=0`,
   `CPersistence: persistence library initialized`,
   `CreatePath … Created path: /Data/mnt-wt/genkit/node/Fuel/dynamic_poi.sqlite` —
   and **zero** `unable to initialize persistence library` lines, yet NavKitApp
   still dies at `0x38f8b2cc` (`zeron/orch-spec-nav-persist` @ `nav-persist-run2`,
   `console-final.log:2024–2035` vs. crash at `:1959–1965`).
4. The real gate is the **`IConfidentialValueStore` service holder**, exactly as
   the earlier verdict said — and its failure mode is *not* a throw that aborts
   the run. `FUN_3824fd04` (the key fetcher) is **inline**: it stores the
   service vtable, the random 16-byte key and a `state` byte directly into
   module statics and **never throws**. So "fix persistence so the ctor is
   reached" is the wrong lever; the ctor is reached either way and quietly
   returns a degraded manager (or crashes later at `0x3823a168` when a labelled
   stand-in is force-bound).

**Minimal emulator-side fix recommended:** keep the persistence stack up (cheap,
removes `-32` and all `CPersistenceSetting Error -32` noise, and is what a stock
boot does) **and** satisfy the store contract with a *guard-consistent* labelled
fixture using the existing `NAC_RT_NAV_HOLDER_BIND` shim, **after** fixing the
`0x3823a168` holder-getter problem (see §6). Do **not** expect either alone to
produce a nav screen.

---

## 1. Artifacts and addresses (every claim is pinned to these)

| Artifact | Bytes | SHA-256 | Link base |
|---|---|---|---|
| `usr/bin/GenKit` | 7,737,272 | `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790` | ELF32 ET_EXEC, `PT_LOAD#0` `vaddr 0x8000` ↔ `file_off 0` |
| `usr/lib/navkit/libNavKit.NDS.so` | 52,231,676 | `ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e` | ELF32 ET_DYN, `PT_LOAD#0` `vaddr 0x37970000` ↔ `file_off 0` |
| `usr/lib/libpersistence_client_library.so.7.3.10` (decomp source of §3) | — | — | link base `0x35623000` (`decomp/pcl-all.c`, `decomp/pcl-rct.c`) |
| Staged `map/ROOT.NDS` | 28,672 | `1b85ebc811dfe1cac1197d60a0e7795633bb4e746d46ab49b158e2a2cbd75b25` | owner share `~/nac-owner-map-w4/share/map/ROOT.NDS` |

REA inventory (this package, read-only `open_binary`): `libNavKit.NDS.so` →
`ff996fbe…50e`, `GenKit` → `3d58c6ad…790`. REA's disassembler provider refused in
this offline package (`provider_unavailable`), so the disassembly evidence below is
reproduced with the host `objdump`/byte reads exactly as the appendix shows; no
REA decompilation is claimed.

### 1.1 Where the `-32` strings live

```
GenKit  file off 0x682b90 / vaddr 0x68ab90 : "unable to initialize persistence library "
GenKit  file off 0x682bbc / vaddr 0x68abbc : "persistence library initialized"
GenKit  file off 0x682ce8 / vaddr 0x68ace8 : "Failed to create path, error: %"
```

`grep -rl` over the whole W4 `usr/` tree returns **only** `/usr/bin/GenKit`. The
strings are reached with `movw/movt` (not a literal pool), which is why a naive
word scan finds no reference — `objdump` output for the region is not produced by
the host toolchain's section list (see appendix), so the caller site is pinned by
the run console rather than by decompilation.

Console evidence (verbatim, GenKit pid 3064):

```
WARNING: Logger used but not initialized PersistentSettings @ (null) : 0
CPersistence::CPersistence(): unable to initialize persistence library
std::string CPersistencePaths::CreatePath(const string&): Failed to create path, error: -32   (x3)
CPersistenceSetting::CPersistenceSetting(...): Error -32 when registering callback for key 0 (ERG_OVIP_SUID)
```
— `zeron/orch-d7-nav-cpersist:evidence/nav-2026-12-06/nav-holder-run4/console-final.log:1236–1262`

That block sits under `SIX_NAV_GENKIT` (`:1225`), i.e. **GenKit**, after
`NAC_TILE_NAV_STACK launch=GenKit` (`:782`) and after the NavKitApp crash
(`:1142`, `:1149`).

---

## 2. What `-32` means in the persistence stack

The client library is PCL (`libpersistence_client_library.so.7.3.10`). Its
decompilation is already in the repo; the relevant functions are:

| Function | Link VA | Behaviour |
|---|---|---|
| `pclCheckDataAccess` | `0x35636540` | returns `0xffffffe0` (**-32**) when the global init counter `_DAT_6ac9a598 == 0`; `0xfffffffa` (-6) when the app has no RCT; `0xfffffffe` (-2) when data access is locked; `0` otherwise. Literal: `"pclCheckDataAccess: PCL not initialized."` |
| `pclFileCreatePath` | `0x3562dac8` | `iVar2 = pclCheckDataAccess(); if (iVar2 < 0) { … "Check for preconditions failed. Error code :" … return iVar2; }` |
| `pclLifecycleSet` | `0x35624850` | same `-0x20` when `_DAT_6ac9a598 == 0` (`"pclLifecycleSet => PCL not initialized."`) |
| `pclDeinitLibrary` | `0x356243e8` | `-0x20` when the counter is < 2 |
| `get_pcl_error_from_pccl` | `0x35635420` | maps PCL's internal `-0x410001` → `-0x20`, `-0x410006/-7` → `-7` ("key not found") |

Sources: `decomp/pcl-rct.c:430–477` (`pclCheckDataAccess`), `decomp/pcl-all.c:4713–4830`
(`pclFileCreatePath`), `decomp/pcl-all.c:378–470` (`pclLifecycleSet`),
`decomp/pcl-all.c:8517–8560` (`get_pcl_error_from_pccl`).

So `-32` is **not** `errno`. It is PCL's own "not initialized" status. The
filesystem/path layer is never reached — which is why `-32` also appears on keys
(`ERG_OVIP_SUID`, …) and not only on file paths: every PCL entry point fails the
same precondition check. Two symptoms in the console follow from this:

* `Error -32 when registering callback for key 0` / `when getting size of key 0`
  — `pclKeyRegisterNotifyOnChange` / `pclKeyGetSize` also start with
  `pclCheckDataAccess()` (`decomp/pcl-all.c:1862`, `:1235`).
* `Error -7` (not `-32`) is what a **working** PCL returns for a key that has no
  row (`key not found`), which is exactly what `nav-persist-run2` shows for the
  same keys (§4). That is a useful runtime discriminator: `-32` = PCL down,
  `-7` = PCL up but the RCT row/key is empty.

### 2.1 Why PCL's counter is 0 here (the upstream failure)

`pclInitLibrary(app, shutdown)` is the only thing that raises the counter. In
the lane it fails *before* the counter is incremented, and the failure is
already root-caused in the repo history:

* PCL registers with the real Persistence Administration daemon
  (`org.genivi.persistence.admin`) through GDBus. If GDBus cannot reach the
  system bus, `persIpcRegisterToPAS` fails and `pclInitLibrary` returns
  `-0x24`, so the counter stays 0 and **every** later PCL call returns `-32`.
  Historical runtime proof (`notes/HANDOVER-DELTA-2026-11-27.md`, "Continuation
  block 4"): `the nav-stack env -i launch lacked DBUS_SYSTEM_BUS_ADDRESS …
  persIpcRegisterToPAS rc=-0x14ffff → pclInitLibrary rc=-0x24 (-36) → PCL init
  counter 0 → every PCL call -32`; after the fix `pclInitLibrary app=genkit rc=0`,
  `persistence library initialized`, `CreatePath` ok ×3.
* The daemon side matters too. `hmi-start.sh:729–755` starts
  `pers_admin_svc` + `ssw_pers_cache_svc` **only** inside `app_services`, and
  the nav lanes ran with `NAC_RT_APP_SERVICES` unset, printing
  `NAC_RT_APP_SERVICES_SKIPPED` (`nav-holder-run4:463`, `nav-confstore-run1/2/3`,
  `nav-holder-run1/3`). No PAS ⇒ the PCL D-Bus registration has nothing to talk
  to ⇒ same `-32`.

Lane state check (this package, read-only):

```
emulator-rt/guest/nac-tile-apps.sh:623–651   both nav-engine launch branches already pass DBUS_SYSTEM_BUS_ADDRESS=$DBUS_SYSTEM_BUS_ADDRESS
emulator-rt/guest/hmi-start.sh:731           [ "${NAC_RT_APP_SERVICES:-0}" = "1" ] || { echo NAC_RT_APP_SERVICES_SKIPPED; return 0; }
emulator-rt/guest/hmi-start.sh:744–755       persadm / perscache started only inside that gate (also gated by NAC_RT_PERSIST, default 1)
```

**Conclusion for §2:** `-32` = "PCL not initialized" = the PAS/D-Bus leg of
`pclInitLibrary` failed. In the emulator it is a **service-setup** problem
(daemon not started and/or bus address not reaching the process), *not* a
missing partition, path or permission. The `EACCES`-style readings are ruled out
by both the error value and the fact the identical keys return `-7` once PCL is up.

---

## 3. Does `-32` gate the nav profile manager? (static answer: no)

### 3.1 The manager ctor and its key fetch

`CActiveUserProfileManager` ctor `0x3819d50c` calls the key fetcher once:

```
0x3819d5dc  bl  0x3824fd04            ; FUN_3824fd04(&key /*sp+0x18*/)
0x3819d5e0  cmp r0, #0
0x3819d5e4  beq 0x3819d810            ; "Could not obtain device specific encryption key!" (runtime_error)
```

`FUN_3824fd04` (`0x3824fd04`) is **not** a throwing helper. Its two internal
branches are:

```
0x3824fd14..3c  fast path: if (state byte [g+0x30] != 0) -> *out = &vt(+0x38) ; return 1
0x3824fd40..98  slow path:
                 get store via 0x3823b4d4 (guard'd holder getter) + 0x382288f8
                 vtable[+0x18] : service-name lookup ("PN7NNavKit11NAdaptation23IConfidentialValueStoreE" @ 0x39f78d08)
                 vtable[+0x08] : get instance
                 vtable[+0x14] : get("DeviceSpecificAESKey", buf, 16)      ; 0x3824fd94
                 cmp r0, #16 ; beq done
0x3824fda4..c0  else: 4 x random32() into buf                               ; 0x39d526c4
                 vtable[+0x10] : set("DeviceSpecificAESKey", buf, 16)      ; 0x3824fddc
0x3824fde0      cmp r0, #0 ; beq 0x3824fdfc (return 0)   <-- null-storage case
0x3824fdfc      pop {…, pc}            ; plain return, no exception
```

Both `vtable[+0x14]` (get) and `vtable[+0x10]` (set) are **copied from the
service instance's own vtable into module statics** before they are used
(`0x3824fd6c`/`0x3824fd84`/`0x3824fdd0`, stores `0x3824fda8`/`0x3824fdb0`/
`0x3824fdb4`/`0x3824fdb8`), and the success byte `[g+0x30]` is set at
`0x3824fdf4`. Nothing on this path can throw except the guard-protected holder
construction itself.

The negative fixture is still the shipped `CNullConfidentialValueStore`
(typeinfo `0x3a446a1c`, vtable `0x3a446cd0`; `get` slot `+0x14` = `0x38227414`
returns `0xffffffff`, `set` slot `+0x10` = `0x3822740c` returns `0`) — so with
nothing bound, `FUN_3824fd04` takes `get != 16 → set == 0 → return 0`.

### 3.2 Consequence

`-32` has **no syntactic or control-flow edge** to the manager: the key fetch
reads a *service* (`IConfidentialValueStore` via the reflection registry), never
PCL. Where the two are coupled is *policy*: on a stock unit the store is the
PCL keystore backend, so if PCL is down the store is absent and the ctor's own
catch path logs `CANNOT OBTAIN ENCRYPTION KEY … STORING PERSONAL DATA IS NOT
AVAILABLE!` and continues without a manager. The `CLocationStorage` observer
registration then dereferences a null `NKEServiceHolder<IActiveUserProfileManager>`
and faults at `0x38f8b2cc` — which is the already-merged verdict
(`notes/re/nds-rc139-profile-dependency-2026-12-06.md` §3–§4).

**Therefore: "fix `-32` so the ctor is reached" is not a valid causal model.**
The correct one is: "satisfy the `IConfidentialValueStore` contract so the ctor
yields a *usable* manager and the holder gets set".

### 3.3 Runtime corroboration already in the repo (read-only)

`zeron/orch-spec-nav-persist` @ `nav-persist-run2` is the counter-experiment:

```
:2022–2025  NAC_PCL_SPY g_dbus_connection_new_for_address_sync addr=unix:path=/run/dbus/system_bus_socket …
            NAC_PCL_SPY persIpcRegisterToPAS app=genkit rc=0
            NAC_PCL_SPY pclInitLibrary app=genkit rc=0 (0x0)
:2026–2035  CPersistence::CPersistence(): persistence library initialized
            CPersistencePaths::CreatePath … Created path: /Data/mnt-wt/genkit/node/{Fuel,EMI,Parking}/dynamic_poi.sqlite
:2037…      Error -37 / Error -7   (no -32 anywhere in the file)
:1946/2298  NAC_PCL_SPY pclInitLibrary app=navkit rc=0 (0x0)
:1959–1965  CRASH DETECTED with signal 11 … bt#2 libNavKit.NDS.so() [0x38f8b2cc]
```

`grep -c "unable to initialize persistence library" = 0`. Persistence was up,
the profile manager still never registered, the crash did not move. A separate
confirmation that `-32` is *not* the crash gate comes from the `-37/-7` variant:
those runs also crash at `0x38f8b2cc`.

---

## 4. The `0x3823a168` crash (new, from the holder bind)

> **Superseded 2026-12-07** by
> [`confstore-abi-2026-12-07.md`](confstore-abi-2026-12-07.md) §2–§4. `0x3823a168`
> is `cmp r0,#0` right after a normal `pthread_mutex_lock(this+0x38)`; the fault
> is a **bad mutex address**, not an "invalid state" branch. The store ABI is now
> fully recovered (get `+0x14`→16, set `+0x10`→0) and the shipped provider is
> `CNullConfidentialValueStore` in all four binaries that mention it. Keep the
> text below as the record of what was believed before.

Only one committed run reached it: `zeron/orch-d7-nav-cpersist` @ `nav-holder-run4`,
`NAC_NAV_HOLDER BIND … ok=1` (`console-final.log:1200`), `SIX_NAV_CRASH_38F8B2CC=0`,
fault at `0x3823a168` (`console-final-end.log:1149`:

```
bt#2 libpthread.so.0(pthread_mutex_lock+0x8)
bt#3.. libNavKit.NDS.so() [0x3823a168]
```

Static reading of the site:

```
0x3823a144  push {r4-r8,lr}
0x3823a148  mov  r4, r0
0x3823a150  add  r6, r0, #0x38
0x3823a154  ldr  r7, [r3, r2]        ; global flag word (gated path; may be 0 -> skip lock)
0x3823a158  cmp  r7, #0 ; beq 0x3823a170
0x3823a160  mov  r0, r6 ; bl pthread_mutex_lock@plt   (r0 = this+0x38)
0x3823a168  cmp  r0, #0              ; <-- reported frame
```

Two readings are live and **neither is proven**:

* (a) the very next thing this function does is build a `std::string`/exception
  (`0x3823a184` `ldr r1,[r4,#0x54]`, `__cxa_allocate_exception` at `0x3823a198`,
  `SsC1ERKSs` at `0x3823a1c4`) — i.e. it is a **state-check / error-raising**
  path. A `return 0` stub (`fixture_stub` returns 0 for all 24 slots) drives it
  straight into the "invalid state" branch, and the "corrupt/unwound" frames
  (`Backtrace corrupt (40 frames reported)`) are consistent with an exception
  thrown *through* the observer callback with no handler;
* (b) the unwind frames show `pthread_mutex_lock+0x8`, which can also be
  reported when the faulting address is inside mmap'd stub code, i.e. the
  caller (this function) was **called through a stale/garbage vtable** — the run
  note's own reading ("pthread_mutex_lock on an invalid object").

Either way the message is the same: **a fixture whose every method returns 0 is
not a contract-faithful stand-in**, and that is what the next runtime step must
fix (see §6 item 3).

---

## 5. `ROOT.NDS` layout the map data needs

Literature + bytes (read-only):

| Fact | Evidence |
|---|---|
| Engine literals: `"ROOT.NDS"` @ `0x39f53e20`, `"/ROOT.NDS"` @ `0x3a1d418c`, `"/ROOT.NDS' does not exist."` @ `0x3a207bac`, `"Failed to open ROOT.NDS due to invalid permissions"` @ `0x3a207bf8`, `"Failed to open ROOT.NDS %s: %s"` @ `0x3a207cb0`, `"Failed to open product: %s due to invalid permissions"` @ `0x3a207c50`, `"Failed to open read-only PRODUCT.NDS"` @ `0x3a207c88` | byte scan of `libNavKit.NDS.so` (`ff996fbe…`) |
| The map layer is **SQLite-backed NDS Classic**: `SELECT productId,ndsDbSupplierId,internalName,baselineMapId,productGroupId,productTypeMask,versionId,isDirty,uri,copyright FROM productDbTable …` @ `0x3a207ad0`; `versionTable(versionId,creationDateTime)` @ file off `0x2866848`; `urBuildingBlockVersionTable ⋈ buildingBlockTable` @ file off `0x28971ac` | same library; `notes/re/nds-map-2026-11-28.md` §"Map and QML contract" |
| GenKit map base is `/media/nav/map`; POIs at `/media/nav/map/current/POIs`; updates at `/media/nav/mapupdates` | `etc/navkit/deauville-genkit-config.xml` sha256 `3a3d9783…b26b9`, lines 14/22/25/34/40 |
| Stock mount: `media-nav.mount*` → `ext4, ro` on `/dev/mmcblk1p4` (NAND-eMMC) / `/dev/mmcblk1p8` (eMMC-only) | `etc/systemd/system/media-nav.mount_{NAND-eMMC,eMMC-only}` lines 7–10 |

**Layout the staged owner tree actually has** (`~/nac-owner-map-w4/share/map`,
built by `build_image.sh`; the guest sees it at `/media/nav/map` via the
read-only bind in `emulator-rt/guest/nac-owner-map.sh:56–66`):

```
map/ROOT.NDS                             28672 B  1b85ebc8…5b25   (ZV-zlib)
map/current -> DATA/00000028/00026918/00075636
map/DATA/00000028/
    00011846/00000407/{ROOT.NDS, PRODUCT.NDS, UR_3/DTM.NDS}
    00024361/00000437/UR_116/O3D.NDS
    00026918/00075636/{ROOT.NDS, PRODUCT.NUC, 00000000/00000001/UR_001xx/BB_0000x.NDS, …}
```

So the answer to "what layout does the map data need" is:

1. **A root `ROOT.NDS` at `/media/nav/map/ROOT.NDS`** — that is what the
   `"Failed to open ROOT.NDS …"` diagnostics and the `/ROOT.NDS` literals open.
   Note the staged `map/ROOT.NDS` is a **hardlink of the 28,672-byte placeholder
   `PRODUCT.NDS`** (`1b85ebc8…`), *not* an engine-generated index — this is why
   `notes/re/nds-rc139-profile-dependency-2026-12-06.md` §4 calls the layout
   "unverified".
2. **The real datasets under `map/DATA/<productId>/<baselineMapId>/<…>`** with
   `PRODUCT.NDS` / `PRODUCT.NUC` + per-update-region `BB_*.NDS`/`DTM.NDS`/
   `O3D.NDS` files, and `map/current` resolving into the product tree (GenKit
   reads `/media/nav/map/current/POIs`). The staged tree has both product
   families (`…00000407` = `U-MAP…NDS-21.0.0`, `…00075636` = the
   `U-mMAPPUR…NDS-21.0.1` product family), which matches an installed device
   tree rather than an update archive.
3. **Read-only** (`ro` bind; matches the stock `ext4, ro` mount).
4. **Unproven:** whether the engine accepts the *installed* tree layout
   (`DATA/<pid>/<bmid>/…`) directly or expects a `ROOT.NDS`-indexed
   `productDbTable` whose `uri` column points at those directories. The literals
   show the index query and the per-file opens; no committed run has observed an
   `openat` of either after a successful profile-manager registration. This
   cannot be settled before §3's holder contract is satisfied, because the
   engine dies earlier.

---

## 6. Minimal emulator-side fix (candidate spec — **UNVERIFIED**)

Ordered by cost; each step is independently testable and none touches a shipped
byte.

1. **Keep the persistence stack up in the nav lane** (kills `-32` and its
   follow-on noise):
   `NAC_RT_APP_SERVICES=1` (and leave `NAC_RT_PERSIST=1` default) so
   `hmi-start.sh` starts `pers_admin_svc` + `ssw_pers_cache_svc` before the nav
   engines; the launcher already passes `DBUS_SYSTEM_BUS_ADDRESS` in both
   `env -i` branches (`nac-tile-apps.sh:623–651`).
   *Expected markers:* `NAC_RT_PERSIST_START persadm`, `NAC_RT_PERSIST_START
   perscache`, no `NAC_RT_APP_SERVICES_SKIPPED`, `pclInitLibrary app=genkit rc=0`,
   `CPersistence: persistence library initialized`.
   *Not a fix for the crash* (§3.3, `nav-persist-run2`).
   *Cheaper alternative:* `NAC_RT_PERSIST=1` alone does nothing unless
   `app_services` runs — that is why every `-32` console also carries
   `NAC_RT_APP_SERVICES_SKIPPED`.
2. **Seed the nav RCT rows** — already `NAC_RT_SEED_RCT_NAV=1`; with PCL up the
   keys report `-7` (key not found) instead of `-32`, which is the honest
   "empty but working store" state.
3. **Replace the all-zero fixture with a contract-faithful labelled stand-in**
   (this is the actual gate). Requirements derived from `FUN_3824fd04` and the
   `0x3823a168` site:
   * `IConfidentialValueStore::get("DeviceSpecificAESKey", buf, 16)` must return
     **exactly 16** (and fill `buf`), so the key path completes without the
     random-generate branch;
   * `set("DeviceSpecificAESKey", buf, 16)` must return **0**;
   * every other slot (esp. the slot invoked from the observer-registration
     path that reaches `0x3823a168`) must return a **non-zero success** value —
     the current stub returns 0 and drives the error/exception path. Until the
     slot's ABI is recovered (a genuine unknown, §7 U1), the shim must at least
     **log the slot index and return value per call** so the run itself names
     the contract instead of guessing.
4. **Bind the store, not (only) the manager.** The confstore runs show the store
   holder (`0x38229e3c`-family static, `state=changed` at
   `nav-confstore-run3:855`) briefly binding and then being **replaced**
   (`nav-confstore-run2/3` notes). The holder bind that *worked* is the manager
   one (`NAC_RT_NAV_HOLDER_BIND=1`, `ok=1`, `state=fake`). Keep that, and bind
   the store through the same already-validated `/proc/self/maps` resolver
   rather than the earlier registry-default path.
5. **Do not chase `ROOT.NDS` or `/Data/mnt-*` paths for this crash** (§5): the
   map is read after the configuration layer, and the three `CreatePath`
   targets already succeed the moment PCL is up.

### 6.1 Draft shim / env spec — **UNVERIFIED, do not cite as evidence**

`emulator-rt/guest-src/nac_nav_pers_probe.c` (draft, not built, not packed, not
run) is a *diagnostic* preload that answers "which store/manager slot is being
called and with what" — it does **not** pretend to be a working store. The
minimal env to try first (adds nothing new to the guest):

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_APP_SERVICES=1 \
NAC_RT_NAV_HOLDER_BIND=1 \
NAC_RT_STAT_SPY=1 \
SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-07/nav-cpersist-run1 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
NAC_RT_OWNER_MAP=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

`NAC_RT_APP_SERVICES` is already in the `tools/qemu_rt3.py` whitelist (line
1310), so no host-side knob needs adding.

**Pass/fail readout for that run** (falsifiable):

| Expected marker | Meaning |
|---|---|
| `NAC_RT_PERSIST_START persadm` / `perscache`, **no** `NAC_RT_APP_SERVICES_SKIPPED` | persistence alive |
| `NAC_PCL_SPY pclInitLibrary app=navkit rc=0` **and** `app=genkit rc=0` | `-32` gone in both processes |
| `0` occurrences of `unable to initialize persistence library`, `0` of `error: -32` | `-32` gone |
| `NAC_PCL_SPY … Error -7` for the nav RCT keys | store up, rows empty (expected) |
| `SIX_NAV_CRASH_38F8B2CC=0` **and** crash at a *different* PC (or none) | crash moved forward, not sideways |
| `NAC_NAV_HOLDER MANAGER state=real` | **the goal** — the real manager registered itself |

If the run reaches the last row, §5's `ROOT.NDS` question becomes the next
step and is then answerable from the same console (`openat` on
`/media/nav/map/ROOT.NDS`, `productDbTable` reads).

---

## 7. Observations vs inferences vs unknowns

**Observed (reproducible from shipped bytes + committed consoles):**

* `libNavKit.NDS.so` `ff996fbe…50e`, `GenKit` `3d58c6ad…790`; `PT_LOAD#0`
  `vaddr 0x37970000` / `0x8000` ↔ file offset 0.
* The `-32` literals exist only in `GenKit` (`0x68ab90`, `0x68abbc`, `0x68ace8`)
  and the console block carries GenKit pid 3064 under `SIX_NAV_GENKIT`.
* `pclCheckDataAccess` returns `0xffffffe0` (= -32) iff the PCL init counter is
  0; `pclFileCreatePath` forwards it (`decomp/pcl-rct.c:430–477`,
  `decomp/pcl-all.c:4760–4806`).
* `CActiveUserProfileManager` ctor `0x3819d50c` calls `FUN_3824fd04` at
  `0x3819d5dc` and branches on `== 0`; `runtime_error` message
  `"Could not obtain device specific encryption key!"` at `0x39f722fc`.
* `FUN_3824fd04` calls store slots `+0x14` (get, expects 16) and `+0x10`
  (set, expects 0) and returns without throwing.
* `0x3823a168` follows `pthread_mutex_lock(this+0x38)` and immediately precedes
  an exception-construction block.
* `map/ROOT.NDS` = `1b85ebc8…5b25`, 28,672 bytes, hardlink of the placeholder
  `PRODUCT.NDS`; `map/current` → `DATA/00000028/00026918/00075636`.
* `nav-persist-run2` has PCL rc=0 in both processes, CPersistence initialised,
  zero `-32` lines, and still dies at `0x38f8b2cc`.

**Inferred (strong, not directly observed):**

* The `0x3823a168` fault is caused by the all-zero fixture (slot semantics
  violated), not by persistence.
* Binding a *real* store would let `FUN_3824fd04` return 1, and the ctor would
  then proceed to build the manager — but only if the manager's own
  post-key initialisation needs no additional service (U2).

**Unknown / no-claim (next discriminators):**

* **U1** — the ABI of the store/manager slot that reaches `0x3823a168`: index,
  argument layout, and success value. Only a run that logs slot index + args
  can settle it (the draft probe is designed for exactly this).
* **U2** — whether `CActiveUserProfileManager` needs more than the AES key
  (e.g. a personal-network DB, or the framework's `org.genivi.profile_mgmt_ctrl`
  path — the lane starts `UserProfileManager` for that name at
  `emulator-rt/guest/hmi-start.sh:763–768`, and `CProfileConfiguration` is a
  Settings-side symbol, `libsettingsapi.so.1.0.0` / `libSettingsHMILib.so.1.0.0`,
  not a NavKit one). Not proven either way.
* **U3** — whether the engine wants the installed `DATA/<pid>/<bmid>/…` layout
  directly or a `ROOT.NDS`-indexed `productDbTable` with `uri` columns; and
  whether the 28,672-byte hardlinked placeholder `ROOT.NDS` is accepted at all.
* **U4** — who should provide the *real* store on a stock unit (the PCL keystore
  plugin `libpcl-keystore-plugin.so.2.0.2`) and whether it registers itself
  independently of `app_services`.

---

## 8. Safety / integrity

| item | value |
|---|---|
| QEMU runs from this package | **none** (offline package) |
| shipped firmware writes | none (read-only reads only) |
| owner map share | read-only reads (`~/nac-owner-map-w4/share`, `1b85ebc8…` for `ROOT.NDS`) |
| `vehicle_tested` / `installable` / `installability_verified` | `false` / `false` / `false` |

## Appendix — reproduction (host-only, read-only)

```sh
FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
shasum -a 256 "$FW/usr/bin/GenKit" "$FW/usr/lib/navkit/libNavKit.NDS.so"
grep -rl -a "unable to initialize persistence library" "$FW/usr"   # -> only GenKit

# GenKit is ET_EXEC: vaddr = file_off + 0x8000
python3 - <<'PY'
d=open('/…/usr/bin/GenKit','rb').read()
for s in (b'unable to initialize persistence library', b'persistence library initialized',
          b'Failed to create path, error: %'):
    i=d.find(s); print(hex(i), hex(i+0x8000), s)
PY

# libNavKit.NDS.so is ET_DYN at 0x37970000
python3 - <<'PY'
d=open('/…/usr/lib/navkit/libNavKit.NDS.so','rb').read(); base=0x37970000
for s in (b'/ROOT.NDS', b'Failed to open ROOT.NDS %s: %s', b'Could not obtain device specific encryption key!',
          b'PN7NNavKit11NAdaptation23IConfidentialValueStoreE'):
    i=d.find(s); print(hex(i), hex(base+i), s)
PY

# the site and the key fetcher
objdump -d --start-address=0x3823a144 --stop-address=0x3823a1d0 "$FW/usr/lib/navkit/libNavKit.NDS.so"
objdump -d --start-address=0x3824fd04 --stop-address=0x3824fe00 "$FW/usr/lib/navkit/libNavKit.NDS.so"
objdump -d --start-address=0x3819d50c --stop-address=0x3819d650 "$FW/usr/lib/navkit/libNavKit.NDS.so"

# the -32 semantics (repo decompilation of libpersistence_client_library.so.7.3.10)
sed -n '430,477p' decomp/pcl-rct.c        # pclCheckDataAccess -> 0xffffffe0
sed -n '4760,4810p' decomp/pcl-all.c      # pclFileCreatePath forwards it
sed -n '8517,8560p' decomp/pcl-all.c      # get_pcl_error_from_pccl

# committed consoles (read-only)
git show zeron/orch-d7-nav-cpersist:evidence/nav-2026-12-06/nav-holder-run4/console-final.log | sed -n '1195,1245p'
git show zeron/orch-spec-nav-persist:evidence/nav-2026-12-06/nav-persist-run2/console-final.log | sed -n '2010,2040p'
```
