# Nav holder-bind run — slot-4 plan (U1a: which object is `this` at `0x3823a144`)

**Date:** 2026-12-07 · **Package:** nav holder-bind run prep (**OFFLINE build +
unit tests; no QEMU from this package**) · **Branch:** `zeron/fleet-nav-holder-run`
· **Base:** `zeron/fleet-re-confstore` @ `56548aa0`

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a run result; every expected
value below is a **prediction** that only the gated slot-4 run can confirm.
No firmware/NAND/eMMC/SWL/QML/binary byte was written or edited by this
package.

**Anchors:** [`re/confstore-abi-2026-12-07.md`](re/confstore-abi-2026-12-07.md)
(ABI, the gate, §6 plan) supersedes §4/§6.3 of
[`re/nav-cpersistence-32-2026-12-07.md`](re/nav-cpersistence-32-2026-12-07.md).
The board owns GO decisions; this note only says what to run and how to read it.

---

## 0. TL;DR for the lead

* One command (§3) runs the *contract-faithful* holder fixture + (opt-in) gate
  trace on slot 4. It builds nothing and starts no QEMU outside
  `tools/qemu_gate.sh`.
* **Pass** = `NAC_NAV_HOLDER MANAGER state=real` **and** the crash PC has
  moved off `0x3823a168`.
* **Still `0x3823a168` with `this_bad=1`** = the object in the `this` role is
  still not a shipped object (U1a still open, but now *named*).
* The **stock-behaviour control** (expected, not a failure) is
  `store get rc=-1` + `fd04_rc=0` with no store fixture bound. A run showing
  `get rc=16` / `fd04_rc=1` is running a **fabricated** store stand-in and
  every evidence line for it must say so.

---

## 1. What this package changed (all offline, all opt-in)

| File | Change |
|---|---|
| `emulator-rt/guest-src/nac_nav_holder_bind.c` | **rewritten.** The one-`return 0`-for-24-words fixture is gone. The stand-in is now an object SHAPE per the ABI note §6 Part 2: vptr at `+0x00/+0x04/+0x34/+0x3c/+0x44`, **`+0x08` = register-observer that STORES r1 and returns 0**, dtor thunks at `+0x0c/+0x10` that never free, a **real `pthread_mutex_init`'d mutex**, and every unimplemented vtable word left **NULL** so a stray virtual call faults loudly instead of answering 0. It binds only through the shipped setter and requires the shipped getter to read the fixture back. New markers (`NULSTORE`, `SHAPE`, `FIXTURE`, `MANAGER_DETAIL`, `SLOT8`) and an opt-in gate/key-function trace (§2). |
| `emulator-rt/guest-src/nac_nav_holder_trace.S` | new: the A32 trampoline the trace redirects into (two fixed entries: gate, key function). |
| `emulator-rt/guest-src/build_nav_holder_bind.sh` | builds both objects, `-fvisibility=hidden` + a `nm -D` check so the preload **cannot interpose on libc**, pins the guest `pthread_mutex_t` size (24), and greps the new markers. |
| `emulator-rt/guest/nac-tile-diag-env.sh`, `nac-tile-apps.sh` | `NAC_RT_NAV_HOLDER_TRACE=pers\|fd04\|both` travels the same one-key-list path as `NAC_RT_NAV_HOLDER_BIND`; launch word list unchanged when off. |
| `tools/qemu_rt3.py` | allow-lists `NAV_HOLDER_TRACE` (and the `NAC_RT_NAV_HOLDER_` prefix already keeps it off the 1015-byte entry line). |
| `emulator-rt/guest/nac-evidence.sh` | nav lane now emits `SIX_NAV_PERS` (the `NAC_NAV_PERS_*` markers) and `SIX_NAV_CRASH_3823A168=<count>`. |
| `tools/six_tile_witness.py` | `nav_holder_observation()` adds `manager_real`, `this_bad`, `gate_rc_first`, `fd04_rc`, `crash_counts` and an explicit `verdict` string (§4 wording), keeping `crash_0x38f8b2cc_count` for older readouts. |
| `tests/test_nav_holder_run.py` (replaces `tests/test_nav_holder_bind.py`), `tests/nav_gate_trace_harness.c`, `tests/nav_holder_maps_harness.c` | 18 offline tests: wiring, host build of the real guest source, decoder checked **against the firmware image**, fixture-shape guards, marker/verdict wording, build hygiene. |

### 1.1 The fixture layout, stated once (advisor-facing)

```
+0x00 vptr        +0x04 vptr        +0x08 STORE r1 (observer), ret 0
+0x0c dtor (bx lr)  +0x10 dtor (bx lr)   +0x18..+0x30 NULL
+0x34 vptr word   +0x3e vptr word   +0x44 vptr word (its high half is +0x46,
                                                    inside the mutex region)
+0x40 pthread_mutex_t (24 B, glibc 2.18)   +0x58..+0x67 zero
```

The mutex sits at **`+0x40`, not `+0x38`**: the ctor writes 32-bit vptr words
at `+0x34`, `+0x3c` and `+0x44`, so a 24-byte mutex at `+0x38` would contain
`+0x3c` and `+0x44`. The `0x3823a144` body uses its own `this+0x38`; that
address is inside the fixture whenever the fixture is used as that `this`,
which is exactly the `this_bad=1` case this run is designed to name.

---

## 2. The trace, and why it is a redirection rather than an edit

`NAC_RT_NAV_HOLDER_TRACE=pers` (or `fd04`, or `both`) makes the preload, once
the shipped base checks pass:

1. read the **first two words** of `0x3823a144` (and/or `0x3824fd04`) and
   refuse unless they equal the pinned shipped words
   (`0xe92d41f0` push / `0xe1a04000` or `0xe1a05000` mov);
2. make that page writable **in this process only** (`mprotect`; the page is
   copy-on-write and the firmware image is opened read-only);
3. write **one** word: `bl <trampoline>` (the word at `+4` stays untouched);
4. restore the shipped word on unload and log `TRACE_BYE ... restored=N`.

* **Gate** (`site=0x3823a144`): logs `this`, `this_vt`, the maps region of
  `this`, the vptr class (shipped / fixture / heap), and `this_bad=1` when
  `this` is not a shipped object (note §6 #5). The gate's guard word
  (`this+0x18`, loaded by the arm/ldr at `0x3823a154`) decides whether the
  shipped body would lock: if it is 0 the trace does **not** lock (it only
  reports whether `this+FX_MUTEX` round-trips as a mutex) and logs
  `lock rc=skip guard=0`; otherwise it calls the site's **own** lock target
  (the `bl` at `0x3823a164`, read from the image) and logs its real rc. Then
  it runs `FUN_3823a020` through a **private copy** whose single inner `bl`
  still points at the real test-and-set, and logs
  `site=0x3823a178 ... rc=.. first=1` (note §6 #4).
* **Key function** (`site=0x3824fd04`): re-enters the body at `+4` (a `bl`
  from the trace; `0x3824fd08 mov r5,r0` needs the original r0) and logs the
  verdict `NAC_NAV_PERS_KEY fd04_rc=..` (note §6 #3). "Call it one extra
  time", never "invent its value".
* **Store `get`/`set` answers (§6 #1/#2)** are read from the store's own
  implementation because the re-entered key function calls it normally; the
  trace does not simulate calls into the store.

`tests/nav_gate_trace_harness.c` decodes those words **from the pinned
firmware image** and asserts the shim's assumptions hold; a mismatching build
refuses the trace (`TRACE pers=refused reason=prologue_mismatch`) and the run
falls back to observation-only. Known limits: the guard word comes from the
body's `r3` (an incoming PAL object), so the trace can only read it from
`this+0x18`; and the `NAC_NAV_PERS_KEY out=` field is reported as `0` because
the tracer does not touch the caller's r1.

---

## 3. The one command (slot 4)

Run **only after the lead's `GO slot=4`**. `prepare_rt` must have baked the
rebuilt preload; verify with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
inside the build window (2 slots), then:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh NAC_RT_OWNER_MAP=1 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAV_HOLDER_BIND=1 \
NAC_RT_NAV_HOLDER_TRACE=pers \
SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-07/nav-holder-run1 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Notes on the command:

* **slot 4** pins the port window (`tools/qemu_slots.py` shifts by
  100 × (slot − 1); slots 4+ only work after main `53adc13`).
* `--run-dir`/`SIX_EVIDENCE` must be an **absolute** path, and keep it short
  (`/tmp`): the QMP socket path has a < 104-byte limit.
* `NAC_RT_NAV_HOLDER_TRACE=pers` is the gate trace. Use `both` to add the key
  function (it re-runs `FUN_3824fd04` once per call — acceptable, but `pers`
  first is the cheaper discriminator).
* Do **not** bind a store fixture in this run: the control behaviour below is
  the shipped Null store's. If the lead also wants the fabricated-store
  variant, run it as a **separate** run with its own evidence dir, and label
  it.
* Leave no QEMU behind; the gate releases the slot on exit.

---

## 4. Decisive readouts (fail-closed)

| # | Marker | Meaning |
|---|---|---|
| 1 | `NAC_NAV_HOLDER BASE bias=.. holder=0x3ab47344 getter=.. setter=..` | the live base/holder resolved and passed the opcode checks |
| 2 | `NAC_NAV_HOLDER NULSTORE set=0xe3a00000 set4=0xe12fff1e get=0xe3e00000 get4=0xe12fff1e shipped=1` | the guest build is the pinned one and the Null store is present ⇒ **stock behaviour expected** |
| 3 | `NAC_NAV_HOLDER SHAPE size=0x68 mutex_off=0x40 mutex_size=0x18 in_object=1` + `FIXTURE ... mutex_roundtrip=0 slot08_store=1` | the stand-in really has a usable mutex and a storing `+0x08` |
| 4 | `NAC_NAV_HOLDER BIND via=shipped_setter ... after=.. getter=.. ok=1` | the shipped setter bound it **and** the shipped getter returns it |
| 5 | `NAC_NAV_HOLDER TRACE pers=armed reason=ok` | the trace was placed (anything else = fail-closed, run stays observational) |
| 6 | `NAC_NAV_PERS_GATE site=0x3823a144 this=.. this_vt=.. reg=.. vt=..` | **U1a's answer**: what `this` is (§6 #5) |
| 7 | `NAC_NAV_PERS_GATE this_bad=1 reason=not_module_object vptr=.. this=..` | `this` is not a shipped object — the shape defect, named |
| 8 | `NAC_NAV_PERS_GATE lock rc=skip guard=0` / `lock rc=0 guard=1` | whether the shipped body would have locked, and what the lock said |
| 9 | `NAC_NAV_PERS_GATE site=0x3823a178 this=.. rc=.. first=1` | **U1b**: the real gate's verdict, first time only |
| 10 | `NAC_NAV_HOLDER MANAGER state=real` | **the goal marker** (manager registered by shipped code, not a fixture) |
| 11 | `SIX_NAV_CRASH_38F8B2CC=<n>` and `SIX_NAV_CRASH_3823A168=<n>` | where the crash is now |
| 12 | `NAC_NAV_PERS_STORE get key=DeviceSpecificAESKey len=16 rc=-1` / `set ... rc=0` / `NAC_NAV_PERS_KEY fd04_rc=0` | **stock behaviour control** (see below) |

### 4.1 Verdict wording (use exactly)

* **Gate passed** — `NAC_NAV_HOLDER MANAGER state=real` **and**
  `SIX_NAV_CRASH_3823A168=0` (crash PC moved away from `0x3823a168`).
  *What it proves:* the contract-faithful stand-in let the profile manager
  register. *What it does not prove:* a navigation screen, a real profile/key
  contract, or that the store is real.
* **U1a still open** — `SIX_NAV_CRASH_3823A168>0` **with** `this_bad=1`:
  mutex-object identity is still wrong; the object in the `this` role is not a
  shipped object. Next: use `NAC_NAV_PERS_GATE this=.. this_vt=.. reg=..` to
  name the object (fixture? heap?) instead of re-tuning returns.
* **U1a still open (object shipped)** — trace `armed` (#5) and
  `SIX_NAV_CRASH_3823A168>0` **without** `this_bad=1`: the object IS a shipped
  object and its `this+0x38` mutex is still unusable — a shipped-object
  defect, a different fix (read `lock rc=..` / `mutex_roundtrip=..`).
* **Inconclusive** — `SIX_NAV_CRASH_3823A168>0` with `TRACE pers=refused`:
  say which `reason=` refused; the run was observation-only.
* **No-claim** — no gate markers at all: say so, with the console path; do not
  infer anything about nav.

### 4.2 Stock-behaviour control (expected, not a pass)

With the **shipped Null store** and no store fixture bound, the correct,
non-fatal behaviour is `get rc=-1` (the Null `get` is `mvn r0,#0`) and
`NAC_NAV_PERS_KEY fd04_rc=0` (random-key branch → `set=0` → plain return).
That is the **control**: it says the store leg is stock.

A run that reports `get rc=16` and/or `fd04_rc=1` is running the
**fabricated** `IConfidentialValueStore` stand-in (`zeron/orch-nav-confstore`)
and must label those lines as such — `UNVERIFIED stand-in; not the shipped
Null store's behaviour` — in the same evidence file. `NULSTORE ... shipped=1`
(#2) is how the console proves which case it was in.

---

## 5. What this package deliberately did **not** do

* **No QEMU** (offline prep). Every runtime number above is a prediction.
* **No store fixture.** `get=16` cannot be produced by this package; the ABI
  note is explicit that only a fabricated store returns it.
* **No claim** that the fixture's own methods are the real manager's: they are
  a shape plus a log. `MANAGER state=real` only ever comes from the shipped
  getter returning a non-fixture object whose vptr is inside `libNavKit`.
* **No claim** that the trace is a fix; it observes. Its placement is a
  one-word, restored, in-process redirection, labelled in every marker line.

## 6. Offline verification actually run (this package)

```
python3 -m unittest tests.test_nav_holder_run            # 18/18 OK (x10, stable)
python3 -m unittest tests.test_nav_* tests.test_qemu_slots  # 103/103 OK
tests/nav_gate_trace_harness.c against the pinned image -> HARNESS PASS
tests/nav_holder_maps_harness.c -> lines=122 bias=0x10000000 (page-crossing)
sh emulator-rt/guest-src/build_nav_holder_bind.sh -> libNacNavHolderBind.so 21224 B,
    dynamic symbols: none defined (hidden), no libc interposition
```

`safety: vehicle_tested=false, installable=false, installability_verified=false`.
