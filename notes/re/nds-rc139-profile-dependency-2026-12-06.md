# RE verdict — `libNavKit.NDS.so+0x38f8b2cc` (VA) rc=139: the killer is the null `IActiveUserProfileManager`

**Date:** 2026-12-06 · **Worker:** sole lead assignment (offline static RE;
**no QEMU, no build, no workers**) · **Branch:** `zeron/orch-nav-rea-terra`
**Scope:** answer the lead's question — at the shipped-nav SIGSEGV, *which*
dependency actually kills it (`IActiveUserProfileManager`, the
mapviewer/mapdata/safetylocation D-Bus names, `/run/navkit`, or a
`ROOT.NDS` open) — and what the shipped stack expects after FDT outcome C.

**Honesty invariants:** `vehicle_tested=false`, `installable=false`. No firmware,
NAND/eMMC, SWL, QML or map byte was written or modified. The owner map tar was
opened read-only; its bytes were **not** extracted into the repo and are **not**
committed. Observations, inferences and unknowns are separated in §9.

**Inputs (read-only):**

| Input | Bytes | SHA-256 |
|---|---|---|
| W4 `44.07.33.32` `usr/lib/navkit/libNavKit.NDS.so` | 52,231,676 | `ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e` |
| `usr/lib/navkit/libConnector.so` | 9,054,748 | `e369d4146f8d324248ce25accafcd408274625ba633324e007398bd3dd8fd9d4` |
| `usr/bin/NavKitApp` | 2,757,452 | `aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac32887573df` |
| `usr/bin/GenKit` | 7,737,272 | `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790` |
| Owner map tar `/Users/marko/Downloads/PSA_map-eur_21.0.0-r0-NAC_EUR_WAVE4.tar` | 19,021,742,080 | `27e14a904c13a1fa698007629150e70d53e84f401af3fb5ef81b8fc5fb8e6580` |
| Staged `map/ROOT.NDS` (hardlink of U-MAP `PRODUCT.NDS`) | 28,672 | `1b85ebc811dfe1cac1197d60a0e7795633bb4e746d46ab49b158e2a2cbd75b25` |

Run evidence cited below is the already-committed W16 map run on
`zeron/orch-nav-fdt` (`80d87cd`),
`evidence/nav-2026-12-06/orch-nav-fdt-run2-mapw4-attempt2/`.

---

## 1. The faulting instruction and the object being constructed

`libNavKit.NDS.so` is ELF32 ARM, `ET_DYN`, `PT_LOAD #0` maps
`vaddr = 0x37970000 + file_offset` (filesz `0x2a90a08`); the RW segment starts
at `vaddr 0x3a408df0`, `file_offset 0x2a90df0`.

```
0x38f8b22c  push {r4,r5,r6,lr}        ; NLocations::CLocationStorage ctor
0x38f8b230  mov  r4,r0
...
0x38f8b26c  mov  r5,r1                ; r5 = dependency argument
0x38f8b2a8  str  r5,[r4,#0x40]        ; store dependency
0x38f8b2ac  add  r14,pc,<0x3a474410>  ; secondary vtable for this+0x34
0x38f8b2b8  ...
0x38f8b2cc  ldr  r14,[r5]             ; <-- observed SIGSEGV, faulting PC
0x38f8b2d0  ldr  r12,[r14,#8]         ; virtual slot +8
0x38f8b2d4  blx  r12                  ; dep->vtable[2](dep, this+0x34)
```

The signal-context PC is `0x38f8b2cc`; only `ldr r14,[r5]` can fault at that
PC (the next load would report `0x38f8b2d0`). So **`r5` is invalid — the
dependency passed to the constructor is null/invalid**, not the observer
registration call and not a map-file error. The repeated `bt#2..bt#39` frames
are an unwind artifact; the fault PC itself is the reliable fact.

## 2. What the constructor is registering (RTTI proof)

The constructor installs `NLocations::CLocationStorage`'s primary vtable at
`this+0` and the secondary vtables at `this+0x34`/`this+0x38`, then hands
`this+0x34` to the dependency's virtual slot `+8`.

The class RTTI at `0x3a47447c` (`N10NLocations16CLocationStorageE`) is a
three-base `__vmi_class_type_info` (base count at `0x3a474488`, descriptors from
`0x3a47448c`):

| Base typeinfo | Name | Offset |
|---|---|---|
| `0x3a4742c8` | `N10NLocations16ILocationStorageE` | `+0x00` |
| `0x3a4742b8` | `N6TomTom6NavKit11UserProfile33IActiveUserProfileManagerObserverE` | **`+0x34`** |
| `0x3a444c2c` | `N10NContainer21CFactoryResetListenerE` | `+0x38` |

So the dependency is the **user-profile manager**: the constructor registers
the `IActiveUserProfileManagerObserver` sub-object with it. That eliminates the
"`ILocationStorage` service" reading of this edge; the storage object is what is
being *constructed*, the profile manager is the *dependency*.

## 3. Where the null comes from — the exact holder

The factory and holder getter are one small chain (Ghidra 12.1.4 headless,
read-only project in `/tmp`):

```
0x38f8b330  FUN_38f8b330(this):
0x38f8b338    bl  0x3823b4d4            ; global runtime getter (side effect)
0x38f8b33c    bl  0x37c7cab4            ; -> &static holder at 0x3ab47344
0x38f8b340    ldr r3,[r0]               ; r3 = holder->vptr = 0x3a428cd0
0x38f8b344    ldr r1,[r3]               ; slot0 = 0x37c74a48
0x38f8b348    blx r1                    ; dep = get() = [holder+4]
0x38f8b354    bl  0x38f8b22c            ; CLocationStorage ctor(this, dep)
```

`0x37c7cab4` is the guard-protected static holder getter:

```c
if (!guard) { __cxa_guard_acquire(&guard); holder.vptr = &vtable_0x3a428cd0; ... }
return &holder;                    // holder VA 0x3ab47344
```

| What | VA | Content |
|---|---|---|
| holder object | `0x3ab47344` | module `.bss`, first word = vptr |
| holder vptr | `0x3a428cd0` | `NKEServiceHolder<…IActiveUserProfileManager>` vtable |
| holder typeinfo | `0x3a428108` | `N9NRemoting20IServiceRegistration16NKEServiceHolderIN6TomTom6NavKit11UserProfile25IActiveUserProfileManagerEEE` |
| **get()** | `0x37c74a48` | `ldr r0,[r0,#4]; bx lr` — returns `holder+4` |
| **set()** | `0x37c74a50` | `str r1,[r0,#4]; bx lr` — registration writes `holder+4` |

The holder is default-constructed with `holder+4 = 0`; only the setter writes
it. The crash is therefore consistent with **no provider having stored a valid
service pointer before the first `ILocationStorage`/`CLocationStorage`
resolution** (strong inference: the holder word was 0/never set). The service name is also
registered at static-init time: `_INIT_402 @ 0x37bee8f0` calls
`FUN_3819fd74(&DAT_3ab698d4, "ActiveUserProfileManager")` at `0x37beea94`
(name literal `0x39f723a4`). Registering the *name* does not bind an
*instance*.

## 4. Why the shipped path leaves it null: the device-specific AES key

`NLocations` is not the only consumer. The shipped concrete implementation of
that interface is `CActiveUserProfileManager` (the object the engine constructs
to serve it). Its constructor is `FUN_3819d50c @ 0x3819d50c` (typeinfo
`0x3a4447bc`, primary vtable `0x3a4446f0`). It does, in order:

1. install the manager vptrs and copy the global profile store path
   (`DAT_3ab698ec`),
2. call `FUN_3824fd04 @ 0x3824fd04` to obtain the **device-specific AES key**,
3. if that returns 0, throw `runtime_error("Could not obtain device specific
   encryption key!")` (literal VA `0x39f722fc`).

`FUN_3824fd04` reads/writes the key through the platform adaptation service
`IConfidentialValueStore` (mangled name literal `0x39f78d08`):

```c
store = getService("PN7NNavKit11NAdaptation23IConfidentialValueStoreE");
n = store->vtable[+0x14](store, "DeviceSpecificAESKey", buf, 16);   // get
if (n != 16) {
    buf = 4 x random32();                                            // 0x39d526c4
    rc = store->vtable[+0x10](store, "DeviceSpecificAESKey", buf, 16); // set
    if (rc == 0) return 0;                                           // <-- failure
}
return 1;
```

The shipped fallback implementation is
`N17NSystemAndControl11NAdaptation27CNullConfidentialValueStoreE`
(typeinfo `0x3a446a1c`, vtable `0x3a446cd0`). Its methods are the negative
fixtures:

| Null-store method | VA | Returns |
|---|---|---|
| `set` (slot `+0x10`) | `0x3822740c` | `0` |
| `get` (slot `+0x14`) | `0x38227414` | `0xffffffff` |

Therefore, with the null store bound, `FUN_3824fd04` **always returns 0**
(get ≠ 16, set = 0) and the constructor's failure path throws; the same
constructor also carries the diagnostic
`CANNOT OBTAIN ENCRYPTION KEY … STORING PERSONAL DATA IS NOT AVAILABLE!`
(literal `0x39f72330`, referenced from `0x3819d6f4`), so the failure is handled
and **no `IActiveUserProfileManager` is registered**. The later
`CLocationStorage` constructor then dereferences the null holder and dies at
`0x38f8b2cc`.

**This is the causal chain the lead asked for**, and it explains why FDT outcome
C alone is not enough: the factory-data tree supplies device *information*; it
does not supply a persistent confidential value store, and the key deliberately
cannot be generated into a store that refuses writes.

## 5. What the run shows after FDT outcome C (ordering, verbatim)

From the W16 map run (`NAC_RT_NAV_FDT=1`, `NAC_RT_OWNER_MAP=1`,
`NAV_STACK_ALL=1`, slot-clean; `console-final.log`):

| Line/block | Marker |
|---|---|
| 565 | `NAC_FDT_FIXTURE_STAGED … sha256=938369b8148da895053c78deb4656a2daa7a1d86cff4b7a499366240a291de70` |
| 730 | `NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=e15a08496603ad93e70f3839fbb9978bb5a5f7a855710a790684024d137fca8c` |
| 783 | `NAC_TILE_APP_LAUNCH tile=nav pid=3806 … bin=/usr/bin/ovip/Nav/NavigationApp` |
| 797 | `NAC_TILE_APP_EXIT tile=nav rc=139 secs=101` (retry: `rc=139 secs=64`, line 863) |
| 1124–1130 | `SIX_NAV_FDT` → `0 0 0 1` = **outcome C**; `COvipDeviceInformation` ctor reached |
| 910–917 | D-Bus calls in this order: navigationcore `Session.CreateSession` → **mapviewer `Session.CreateSession`** → **safetylocation `GetSafetyLocationInfo`** → TrafficIncidents → **mapdata `GetMapData`** → navigationcore `MapMatchedPosition.GetPosition/GetAddress` |
| 1081–1083 | `CRASH DETECTED with signal 11`, `bt#2 libNavKit.NDS.so() [0x38f8b2cc]` |
| 1049–1051 | `NO_NAVKIT_SOCKET`; `ls /run/navkit`/`/tmp/navkit` → no such file |
| 456 | `NAC_RT_APP_SERVICES_SKIPPED` (the guest's `app_services` block did not run) |
| GenKit block | `CPersistence::CPersistence(): unable to initialize persistence library`; `CPersistencePaths::CreatePath … error: -32`; `CPersistenceSetting … Error -32` |

The important ordering fact: **the mapviewer/mapdata/safetylocation calls happen
before the crash and do not abort the app.** The crash follows the
`MapMatchedPosition.GetPosition/GetAddress` calls; the faulting code is the
location-storage constructor that needs the profile manager (inference from the
crash site and the RTTI, not a runtime frame). The run is therefore not a
"missing map service" abort.

## 6. Candidate-by-candidate verdict

| Candidate | Verdict | Evidence |
|---|---|---|
| **`IActiveUserProfileManager`** | **KILLER (direct)** | `0x38f8b22c` stores the dependency at `[this+0x40]`; `0x38f8b2cc` loads `[r5]`; `r5` comes from `NKEServiceHolder<IActiveUserProfileManager>::get()` (`0x37c74a48`), which returns `[0x3ab47344+4]`, null until `set()` (`0x37c74a50`). RTTI at `0x3a47447c` proves `IActiveUserProfileManagerObserver` at `+0x34`. |
| mapviewer / mapdata / safetylocation D-Bus names | **Not the killer** (needed later for content) | The calls are made before the crash (`console-final.log` 911–915) and return without abort; the crash is after `GetPosition/GetAddress` (916–917). On the car these names are GenKit-owned (`usr/share/dbus-1/system-services/*` in the W18 note), so they are map-content services, not the profile gate. |
| `/run/navkit` | **Not the dereferenced dependency** (transport symptom) | Nothing on the `0x38f8b22c`/`0x38f8b330` path opens or stats `/run/navkit`; the holder getter is a pure in-process static. The directory is absent, and the provider helper never bound, but that explains *why no provider set the holder*, not the SIGSEGV itself. |
| `ROOT.NDS` open | **Not the killer** | The canonical owner tree was staged read-only (`NAC_OWNER_MAP_READY … manifest_sha256=e15a0849…`) and the same `rc=139` occurred (101 s / 64 s). The constructor path performs no file I/O; the map open is downstream. The staged `ROOT.NDS` is a hardlink of the 28,672-byte `ZV-zlib` `PRODUCT.NDS`; no payload file is literally named `ROOT.NDS`, so the layout hypothesis remains unverified — but it cannot explain this fault. |

A mapviewer/mapdata/safetylocation error can still be an **upstream trigger**
(an error path that reaches the location-storage construction), but the
dereference is the profile holder; the fix must fill that holder regardless.
For contrast, the earlier run with unowned `MapMatchedPosition` died as an
uncaught D-Bus `ServiceUnknown` (`rc=134`); this run has the navcore mock and
dies later at `rc=139` — the two failure classes are distinct.

**What the shipped stack expects after FDT outcome C:** device info parsed →
navigationcore/map D-Bus stack up → **a persistent `IConfidentialValueStore`
that can return/persist the 16-byte `DeviceSpecificAESKey`** → the active
`IActiveUserProfileManager` registers itself (the holder setter) → only then
`NLocations::CLocationStorage` can register its observer → then the NDS
`PRODUCT.NDS`/`ROOT.NDS` content path. The lane has the first two and the map,
but not the store, so step three never happens.

## 7. Targeted fix (in priority order)

1. **Fix the persistence stack (stock-faithful).** The guest's
   `app_services` block logged `NAC_RT_APP_SERVICES_SKIPPED`, so
   `pers_admin_svc` and `ssw_pers_cache_svc` were never started
   (`emulator-rt/guest/hmi-start.sh:744–755`). Start them before
   NavKitApp/GenKit (or run the lane in a mode that calls `app_services`), with
   the `/Data/mnt-wt` + `/Data/mnt-rd` staging already present. This should let
   `CPersistence` initialize, the real `IConfidentialValueStore`
   (PCL keystore backend: `usr/lib/libpcl-keystore-plugin.so.2.0.2`, sha256
   `f541a7b67ee7e57c2a3ffee65e64b5271710ea3d88697bc27eb57ce5834b3803`)
   persist `DeviceSpecificAESKey`, and `CActiveUserProfileManager` register.
2. **If the persistence daemons cannot run in the lane**, provide a test-double
   `IConfidentialValueStore` through the same adaptation/reflection path: `get`
   returns exactly 16 bytes for `"DeviceSpecificAESKey"`, `set` accepts 16
   bytes. This is a data fixture, not a shipped-byte edit; label the key as a
   fixture. This is the minimal way to test the rest of the nav stack without
   waiting for PCL.
3. **Diagnostic only, do not ship:** force the holder field through the shipped
   setter (`0x37c74a50`, holder `0x3ab47344+4`) or preload a stub. This proves
   the chain (the `0x38f8b2cc` fault disappears) but bypasses the profile/key
   contract; it is not the fix.

**Verification for the next run:** the `0x38f8b2cc` SIGSEGV must be gone; the
next expected diagnostics are NDS/product-database lines (`ROOT.NDS`,
`PRODUCT.NDS`, `versionTable`/`productDbTable`) or the map services — i.e. the
crash moves *forward*, not sideways. Capture `r5` at `0x38f8b2cc` (or the
`[0x3ab47344+4]` word before the ctor) to confirm the holder is non-null.

## 8. Why the owner map is still the right long-term asset

The map archive is the correct canonical source for map *content*: 10 `.ttpkg`
(2× `U-MAP.EUR.NDS-21.0.0`, 8× `U-mMAPPUR.PIN.NAV.EUR.MIX.NDS-21.0.1`), each a
131-byte `CS-V1.0` header + embedded tar, with real `PRODUCT.NDS`/`DTM.NDS`/`BB_*.NDS`
`ZV-zlib` databases. It is simply **not the gate for the profile crash**. Keep it
staged read-only for the post-fix content test; do not spend another run trying
to make `ROOT.NDS` clear `rc=139`.

## 9. Observations vs inferences vs unknowns

**Observed (shipped bytes, reproducible):**
- Hashes in the header; `vaddr = 0x37970000 + file_offset` for `PT_LOAD #0`.
- Instruction `0x38f8b2cc ldr r14,[r5]` and the ctor/factory/holder chain
  (`0x38f8b22c`, `0x38f8b330`, `0x37c7cab4`, `0x38f8b360`).
- Holder vtable `0x3a428cd0`, typeinfo `0x3a428108`, `get` `0x37c74a48`,
  `set` `0x37c74a50`; holder `.bss` VA `0x3ab47344`.
- RTTI bases of `CLocationStorage` (`0x3a47447c`): `IActiveUserProfileManagerObserver`
  at `+0x34`.
- `CActiveUserProfileManager` ctor `0x3819d50c` and key function `0x3824fd04`;
  null store typeinfo/vtable `0x3a446a1c`/`0x3a446cd0`; null `get` returns
  `-1`, null `set` returns 0.
- Run markers and ordering in §5 (the console is committed evidence on
  `zeron/orch-nav-fdt`).

**Inferred (strong, not directly observed at runtime):**
- The holder word `[0x3ab47344+4]` was 0 at the fault (the PC selects
  `ldr r14,[r5]`; no setter success is visible anywhere in the run).
- The null store was the bound `IConfidentialValueStore` in this boot; the
  `CPersistence` error -32 and the skipped persistence services corroborate it,
  but the store object was not dumped.
- The key-failure throw/log happened before the crash; the console's engine log
  is truncated/DLT-less, so the exact line is not in evidence.

**Unknown / no-claim:**
- Whether a real `IConfidentialValueStore` is enough by itself, or whether the
  active manager also needs a PCL `PersonalNetwork` DB; the ctor path proves the
  key requirement but not the rest of the manager's initialization.
- The exact reflection endpoint semantics of `uds:///run/navkit;3000` versus the
  lane's `uds:///run/navkit` (the app's main only uses the value as a
  single-instance lock suffix; the NRemoting parser is a separate path).
- Whether the owner map's `ROOT.NDS` hardlink layout is accepted by the NDS
  pager (no `openat` observation; that layout question is independent of this
  crash).

## Appendix — reproduction (host-only, read-only)

```sh
FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
SO=$FW/usr/lib/navkit/libNavKit.NDS.so
shasum -a 256 "$SO" \
  "$FW/usr/lib/navkit/libConnector.so" "$FW/usr/bin/NavKitApp" "$FW/usr/bin/GenKit"
objdump -d --start-address=0x38f8b22c --stop-address=0x38f8b2e0 "$SO"
objdump -d --start-address=0x38f8b330 --stop-address=0x38f8b360 "$SO"
objdump -d --start-address=0x37c7cab4 --stop-address=0x37c7cb18 "$SO"
objdump -d --start-address=0x3824fd04 --stop-address=0x3824fe00 "$SO"
# data words (second LOAD): file_off = 0x2a90df0 + (VA - 0x3a408df0)
python3 - <<'PY'
import struct
p='<path>/libNavKit.NDS.so'; base=0x37970000
d=open(p,'rb').read()
def w(va): return struct.unpack_from('<I',d,va-base)[0]
for va in (0x3a428cd0,0x3a428108,0x3a47447c,0x3a474488,0x3a446cd0):
    print(hex(va), hex(w(va)))
PY
```

Ghidra 12.1.4 headless was used directly because the connected REA server's
Ghidra binding rejected that installed version (`unsupported_version`, accepted
>= 12.2); project files live under `/tmp/nav-rea/`, not in the repo. No REA
native evidence ID is claimed for the decompilation; the byte/VA facts above are
reproducible with the commands in this appendix.
