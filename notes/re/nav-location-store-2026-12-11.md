# Nav `rc=139` at `0x38f8b2cc` — location-store construction and the missing persistence dependency

**Date:** 2026-12-11 · **Lane:** offline static RE consolidation (**no QEMU, no
build, no firmware/QML/binary byte edited**) · **Branch**
`zeron/dec11-wave17-nav-crash`

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below reads already-committed
shipped-tree analysis and committed run consoles; no new runtime claim is made.

**Purpose:** the 2026-12-10/11 boards say "Nav still has a missing stock
persistence dependency around construction of its location store" without a
single note that ties it together. This note consolidates the three prior RE
packages, names the exact function and dependency, and states the concrete
next fix/discriminator.

**Anchors (prior packages, all committed):**

| Anchor | Content |
|---|---|
| `notes/re/nds-rc139-profile-dependency-2026-12-06.md` | fault-site disassembly, holder chain, RTTI, candidate verdicts |
| `notes/re/nav-cpersistence-32-2026-12-07.md` | `-32` = PCL not-initialized; PCL-up alone does NOT clear the crash |
| `notes/re/confstore-abi-2026-12-07.md` | `IConfidentialValueStore` ABI, `0x3823a168` walk-back, real gate `FUN_3823a020` |
| `notes/re/nav-prebus-death-2026-12-07.md` | run4 post-bind state; PCL is linked/initialised pre-name |
| `notes/nav-holder-run-2026-12-07.md` | run3/run4 fixture layout, `+0x38` vptr-vs-mutex conflict |
| `notes/w5-nav-fallback-2026-12-09.md` + `evidence/wave5-nav-fallback-2026-12-09/` | stock reproduction with no shim |

---

## 1. The exact function and instruction

Artifact: `usr/lib/navkit/libNavKit.NDS.so` (W4 `44.07.33.32`, 52,231,676
bytes, sha256 `ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e`),
ELF32 ARM `ET_DYN`, `PT_LOAD #0`: `vaddr = 0x37970000 + file_offset`.

The faulting function is the **`NLocations::CLocationStorage` constructor at
`0x38f8b22c`** (RTTI `0x3a47447c` = `N10NLocations16CLocationStorageE`; bases:
`ILocationStorage` `+0x00`, `TomTom::NavKit::UserProfile::IActiveUserProfileManagerObserver`
**`+0x34`**, `NContainer::CFactoryResetListener` `+0x38`):

```
0x38f8b2a8  str  r5,[r4,#0x40]        ; store dependency arg
0x38f8b2b0  add  r1,r4,#0x34          ; observer sub-object
0x38f8b2c0  str  ip,[r4]              ; primary vptr
0x38f8b2c4  str  r2,[r4,#0x34]
0x38f8b2c8  str  r3,[r4,#0x38]        ; secondary vptr word (at the mutex offset)
0x38f8b2cc  ldr  r14,[r5]             ; <-- observed SIGSEGV PC
0x38f8b2d0  ldr  r12,[r14,#8]
0x38f8b2d4  blx  r12                  ; dep->vtable[+0x08](dep, this+0x34) = register-observer
```

Only `ldr r14,[r5]` can fault at that PC (the next load would report
`0x38f8b2d0`), so **`r5` — the dependency passed to the constructor — is
null/invalid**. The 40-frame backtrace (`bt#2..bt#39` all `0x38f8b2cc`) is an
unwind artifact; the PC is the reliable fact.

## 2. Where the null comes from (exact chain)

Called from the factory `0x38f8b330` → static holder getter `0x37c7cab4` →
holder `NKEServiceHolder<IActiveUserProfileManager>` at `.bss` VA `0x3ab47344`:

| What | VA | Behaviour |
|---|---|---|
| holder vptr | `0x3a428cd0` | `NKEServiceHolder<…IActiveUserProfileManager>` vtable |
| `get()` | `0x37c74a48` | `ldr r0,[r0,#4]; bx lr` — returns `holder+4` |
| `set()` | `0x37c74a50` | `str r1,[r0,#4]; bx lr` — registration writes `holder+4` |

The holder is default-constructed with `holder+4 = 0`; only `set()` writes it.
The crash means **no provider ever called `set()` before the first
`CLocationStorage` construction**. Registering the *name*
(`_INIT_402 @ 0x37bee8f0` → `FUN_3819fd74(…, "ActiveUserProfileManager")`,
literal `0x39f723a4`) does not bind an *instance*.

The provider that would call `set()`, `CActiveUserProfileManager`
(ctor `0x3819d50c`), never gets that far because its key step
`FUN_3824fd04 @ 0x3824fd04` — fetch the 16-byte `"DeviceSpecificAESKey"`
through `IConfidentialValueStore` (get slot `+0x14`, set slot `+0x10`), else
generate a random key and persist it — **fails against the only shipped store
implementation**:

| Null-store method | VA | Returns |
|---|---|---|
| `set` (`+0x10`) | `0x3822740c` | `0` (failure) |
| `get` (`+0x14`) | `0x38227414` | `0xffffffff` (−1) |
| `remove` (`+0x0c`) | `0x38227404` | no-op |

`CNullConfidentialValueStore` (typeinfo `0x3a446a1c`, vtable `0x3a446cd0`) is
the bound store in **all three** shipped users of the interface (`NavKitApp`,
`libConnector.so`, `libMapViewer2.so`) — there is **no non-null shipped
implementation anywhere in the W4 `usr/` tree**
(`confstore-abi-2026-12-07.md` §0.3). So `FUN_3824fd04` returns `0`, the
manager's encryption-key precondition fails (throw literal
`Could not obtain device specific encryption key!`, VA `0x39f722fc`; logged as
`CANNOT OBTAIN ENCRYPTION KEY … STORING PERSONAL DATA IS NOT AVAILABLE!`,
`0x39f72330`), no manager registers, and the later `CLocationStorage`
constructor dereferences the null holder.

**That is the "missing stock persistence dependency": not a directory, not a
D-Bus name, not a map file — the 16-byte `DeviceSpecificAESKey` round-trip
through an `IConfidentialValueStore` that can actually persist, upstream of
`CLocationStorage`.**

## 3. What the persistence noise is NOT

- `CPersistenceSetting … Error -32` and `CPersistence::CPersistence(): unable
  to initialize persistence library` are emitted **only by `/usr/bin/GenKit`**
  (string literal `0x68ab90`, unique in `usr/`), *after* NavKitApp already
  died. `-32` = `0xffffffe0` = `pclCheckDataAccess()` "PCL not initialized"
  (`decomp/pcl-rct.c:430–477`), a D-Bus-reachability/init problem, not a
  filesystem problem.
- **`-32` is not the gate.** `zeron/orch-spec-nav-persist` @ `nav-persist-run2`
  had `NAC_RT_PCL_SPY pclInitLibrary app=navkit rc=0`, `app=genkit rc=0`,
  zero `-32` lines — and NavKitApp **still** died at `0x38f8b2cc`.
- `/run/navkit` absence and the mapviewer/mapdata/safetylocation D-Bus names
  are not the dereferenced dependency either: the holder getter is a pure
  in-process static, and the map-service calls complete *before* the crash
  (`nds-rc139-…md` §5–6; the staged owner-map `ROOT.NDS` run reproduced the
  same `rc=139`).

## 4. Runtime state (committed runs)

| Run | Condition | Result |
|---|---|---|
| `nav-persist-run2` (`zeron/orch-spec-nav-persist`) | PCL fully up (`pclInitLibrary rc=0` both apps) | still `rc=139` at `0x38f8b2cc` ⇒ persistence-up alone is not the lever |
| run4 (`evidence/nav-2026-12-07/run4/`) | `NAC_RT_NAV_HOLDER_BIND=1` fixture bound **through the shipped setter** (`BIND ok=1`, `FIXTURE … mutex_roundtrip=0`) | `SIX_NAV_CRASH_38F8B2CC=0` — the site is *bypassable*; NavKitApp no longer crashed, death moved (UTF-16 `NavigationApp` `rc=139`) |
| run5wd / wave5 fallback 6c (`evidence/wave5-nav-fallback-2026-12-09/`) | **no holder shim**, stock lane, slot 6 | `NAC_RT_CRASH sig=11 comm=NavKitApp … pc=38f8b2cc … /usr/lib/navkit/libNavKit.NDS.so (base 0x37970000)`, 40/40 frames, `SIX_NAV_CRASH_38F8B2CC=38`, `SIX_NAV_CRASH_3823A168=0`; `NavigationApp` separately `pc=38c2986c` `_ZN20CMapUpdateController26requestMapVisibilityStatusEv+0xc8` in `libNavigationAppLogicLib.so.1` (sha `656c5469…`) |

So: the `0x38f8b2cc` fault is **stock behaviour** (reproduces with no shim),
and a bound manager fixture clears it (run4) — but the run4-style stub is a
**labelled diagnostic stand-in** (`get rc=16` is fabricated; stock `get rc=-1`),
not the fix, per `confstore-abi-2026-12-07.md` TL;DR.

## 5. Can it be satisfied emulator-side? (no shipped-byte edits)

Three mechanisms already in the tree, in priority order:

1. **Keep the persistence stack up (cheap, correct, but insufficient alone).**
   `emulator-rt/guest/hmi-start.sh:815–823` starts `pers_admin_svc` +
   `ssw_pers_cache_svc` (`NAC_RT_PERSIST=1`) and `NAC_RT_APP_SERVICES=1`
   covers the rest; `decomp/pcl-all.c`/`decomp/pcl-rct.c` are the PCL
   reference. Run2 proved this removes `-32` noise but not the crash.
2. **PCL-seed the key through the real client (unproven, likely wrong layer).**
   `emulator-rt/guest/services.d/17-pcl-fixture.sh` +
   `tools/pcl_fixture_spec.py` + `libNacPclSeed.so` can write an
   `ERG_OVIP_*` key via `pclKeyWriteData` (the ICE-mode fixture is the
   template). A `DeviceSpecificAESKey` seed would be a data fixture, not a
   byte edit — **but** the consumer `FUN_3824fd04` reads through the
   in-process `IConfidentialValueStore`, whose only shipped implementation is
   the Null store; there is no shipped evidence it reads PCL keys in
   NavKitApp's process. A PCL seed is a cheap discriminator *only if* run
   together with (3)'s probe; expect `get rc=-1` unchanged.
3. **Satisfy the store + manager contract via the existing holder-bind shim
   (the workable lever).** `emulator-rt/guest/nac-tile-apps.sh:615–625`
   (`NAC_RT_NAV_HOLDER_BIND=1`, `NAC_NAV_HOLDER_LOG=/tmp/nav-holder.log`)
   binds through the shipped setter `0x37c74a50` only. Contract values
   (`confstore-abi-2026-12-07.md` TL;DR + `nav-holder-run-2026-12-07.md` §11.4
   layout): store `get→16`, `set→0`; `FUN_3824fd04→1`; manager `+0x08`
   register-observer stores `r1` and returns `0`; five vptr slots
   (`+0x00/+0x04/+0x34/+0x3c/+0x44`) = fixture vptr; **`+0x38` = a real
   `pthread_mutex_init`'d mutex, written after every other fixture write**
   (the ctor itself clobbers `+0x38` with a vptr word — see §6). Must stay
   labelled `EMULATOR FIXTURE` in the run's evidence.

## 6. Concrete next fix / discriminator

**Fix:** re-run the holder-bind lane with the run4 fixture layout (§5.3),
which already binds and passes the mutex roundtrip, and this time capture the
post-bind consumer state: `SIX_NAV_CRASH_38F8B2CC` must be `0`, and the
`OBSERVER_PROBE obs=… match_self34=1` line must show the ctor registered
`this+0x34` (`= self+0x08`) — direct evidence the location store constructed.

**Discriminator (what the next crash tells us):**

- Crash moves to `0x3823a168` region ⇒ the known `+0x38` vptr-vs-mutex
  conflict (ctor writes a vptr at the manager-mutex offset); the real gate is
  `FUN_3823a020 @ 0x3823a174` (test-and-set `this+0x1c`, poll `this+0x18`) and
  it must return **non-zero** — a fixture whose polled object reports nothing
  new throws at `0x3823a184..0x3823a1e8` (`confstore-abi-…md` §2).
- New PC ⇒ map it per the standing rule (`nav-holder-run-2026-12-07.md` §7):
  disassemble `pc−0x10..pc+0x10` from `libNavKit.NDS.so` (base `0x37970000`).
- The `NavigationApp` death at
  `CMapUpdateController::requestMapVisibilityStatus+0xc8` (`libNavigationAppLogicLib.so.1`,
  base not yet printed — resolve the load base from process maps first) is a
  **separate downstream crash**; treat it after NavKitApp survives.

**Explicitly not levers:** starting PCL alone (run2 falsified), staging map
content (owner-map run falsified), providing `/run/navkit` (no file I/O on the
fault path), and any shipped-byte edit (forbidden).

## 7. Observations vs inferences

- **Observed (shipped bytes / committed consoles):** every address in §1–§4,
  including the faulting instruction, the holder get/set VAs, the Null-store
  method VAs, and the run4/wave5 run markers.
- **Inferred:** that `FUN_3824fd04`'s failure is why no manager registers
  (the ctor-throw reading of `0x3819d50c`; the inline-vs-throw detail differs
  between the two RE packages — `nav-cpersistence-32-…md` §0.4 says inline,
  non-fatal — but both agree the manager never calls `set()`).
- **Unknown:** whether `IConfidentialValueStore` in NavKitApp ever reads PCL
  keys in any shipped configuration (§5.2); the `+0x38` conflict resolution
  (§6) is decided by the next gated run, not here.
