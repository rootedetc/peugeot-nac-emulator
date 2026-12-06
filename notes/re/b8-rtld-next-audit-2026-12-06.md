# B8 RTLD_NEXT audit — proven for the ApplicationFwkCore crash, not for the master

**Worker:** offline review/fix (`zeron/orch-b8-fix-terra`) · **Date:** 2026-12-06
· **Mode:** OFFLINE (no QEMU, no gate slot, no `prepare_rt` build, no workers).
**Honesty:** `vehicle_tested=false`, `installable=false`. Nothing here is a runtime
pass; the shipped firmware bytes are untouched.

---

## Verdict (up front)

The two reviewed notes are **correct about the loader fault** and **correct about the
in-tree `-2` producer**, but the step from "the loader fault is `dlsym(-2)`" to "this is
the master's crash / B8's root cause" is **not proven**:

* **Proven:** `ld-2.18.so+0x9eac` is `_dl_lookup_symbol_x+0x94`; the caller is libc
  `do_sym`; the handle is `0xFFFFFFFE = (void *)-2`; the only in-tree producer of that
  value is `emulator-rt/guest-src/nac_afw_init.c`
  (`#define RTLD_NEXT ((void *)-2l)` before this fix), and the built shim really
  passes `-2` to `dlsym`.
* **Proven (new in this audit):** the observed `pc=34f49eac` lines are
  **ApplicationFwkCore's**, not the master's. The line is captured *inside*
  `/tmp/nac-hmi-framework.log` (`NAC_RT_AFW_LOG_BEGIN … NAC_RT_AFW_LOG_END`), and the
  master's own stderr tail contains only the observer lines. The master does not
  preload this shim.
* **Not proven:** that this bug is the **master's** crash or the cause of
  `org.ovip.uifwk` never being owned. The clean B8 reproduction (probe-a1 attempt 2)
  shows the master disappearing **without any `34f49eac` line**. B8 remains
  "reproduced, not eliminated"; the board's "B8 root cause" wording is stronger than
  the evidence.
* **Fix still justified:** the bug kills ApplicationFwkCore on every boot that runs
  the interposers and contaminates B8 evidence. It is an emulator-side defect
  independent of whether it is B8's cause.

Reviewed commits (both docs-only, both based on `9cbd9d5`):

| commit | note | disposition |
|---|---|---|
| `8cfb2db` (`zeron/orch-re-b8-pc`) | `notes/re/b8-loader-fault-2026-12-06.md` | loader/static claims verified; process attribution correctly labelled no-claim in §"No-claim", but the "almost certainly emulator-shim-induced" inference is not attribution |
| `dd07b31` (`zeron/orch-re-b8-r4`) | `notes/re/b8-loader-r4-2026-12-06.md` | loader/static claims verified; its final line correctly says B8's loader signature is "explained but not attributed" |

---

## 1. Static verification (independent of the notes)

Firmware root (read-only):
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

| claim | verification |
|---|---|
| artifact hashes | `ld-2.18.so` `410c348c…54ca70`, `libc-2.18.so` `dfe63719…1316cc`, `libdl-2.18.so` `c3d38f4b…6b7fbc54`, `UIFwkMasterProcess` `cbb706ec…41ee5f4` — all re-hashed and match |
| `0x34f49eac` is in `0x34f49e18 … 0x34f4ae5c` | `.ARM.exidx` bounds re-read; the function references `dl-lookup.c` / `_dl_lookup_symbol_x` / `symbol lookup error` strings; `_rtld_global_ro+0x158` (`ld` file off `0x1fee8`) holds `0x34f49e18` |
| faulting instruction | bytes at `ld` off `0x9eac`: `e594c000` = `ldr r12,[r4]`; `[r11,#-0x68]` is written once at `0x34f49e30` from the 4th argument `r3` |
| caller | `libc` off `0x104e18` = `e1a04000` (`mov r4,r0`), the instruction after `blx r6` at `0x104e14`; the branch structure is `handle==0` → `0x35074ed4`, `handle==-1` (`cmn r6,#1` at `0x104dd8`) → `0x35074e70`, else generic `map = handle`; generic branch computes `add r3,r6,#0x1d0` at `0x104df0` |
| handle arithmetic | `r4 = 0x1ce = 0xFFFFFFFE + 0x1d0` ⇒ `handle = (void *)-2`; LR `0x35074e18` uniquely selects the generic branch |
| only in-tree `-2` | `grep` over `emulator-rt/guest-src/`: `nac_afw_init.c` is the only `RTLD_NEXT ((void *)-2…)`; `nac_home_trace.c`, `nac_runup_hold.c`, `nac_master_stall_timing.c` use `-1` |
| built shim encodes `-2` | tracked `emulator-rt/guest/libNacAfwInit.so` sha256 `535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319`; `objdump`: `e3e00001 mvn r0,#1` immediately before `bl dlsym@plt` at `0x10d04` (`QCoreApplication::exec`), `0x10fdc` (`QEventLoop::exec`), `0x11050`/`0x110bc` (`processEvents`) |
| master cannot be the `-2` caller in this run | `UIFwkMasterProcess` imports neither `dlsym` nor `dlopen`; `libHMIUtils.so.1.0.0` imports none; `libHMIMasterLib.so.1.0.0` has one `dlsym` at `0x3777e47c` whose handle comes from `dlopen` at `0x3777e440` and is NULL-checked at `0x3777e464`/`0x3777e468` |
| preload scope | `hmi-start.sh` gives `libNacAfwInit.so` only to `/usr/bin/ovip/AppFwk/ApplicationFwkCore`; the master path uses `NAC_MASTER_PRELOAD` (stall timing/dump observers) and never names this shim |

Both notes' loader sections are therefore sound. The weak link is **process
attribution**, which both notes flag as no-claim but the board summary dropped.

---

## 2. Runtime evidence: the crash line belongs to ApplicationFwkCore

The crash reporter in `libNacStreamBridge.so` prints no pid/comm, so the log channel is
the discriminator. `hmi-start.sh` writes ApplicationFwkCore's stderr to
`/tmp/nac-hmi-framework.log` and streams it to the console; it writes the master's
stderr to `/tmp/nac-hmi-master.log`, which (with `NAC_RT_HMI_TAIL=0`) is only printed
by the liveness watch as a 4-line tail.

**2026-12-06 probe-a1** (`origin/zeron/orch-b8-stall`, commit `01bdd2e`,
`evidence/master-stall-2026-12-06/probe-a1/guest-console.log`, lines 610–617):

```
NAC_RT_AFW_LOG_BEGIN
NAC_AFW_INIT_CTOR_BEGIN
NAC_AFW_INIT_DISABLED trigger=constructor
NAC_AFW_INIT_CTOR_END
NAC_RT_BRIDGE_LOADED
NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 sp=74935aa8 fault=000001ce ...
NAC_RT_CRASH_LR in /lib/libc.so.6 (base 0x34f70000)
NAC_RT_AFW_LOG_END
```

`NAC_RT_AFW_LOG_BEGIN/END` is `tail -n 200 /tmp/nac-hmi-framework.log`
(`hmi-start.sh` `nac_aec_dump`). The crash line is **inside the framework log**, i.e.
ApplicationFwkCore's own stderr.

The same run's master tail (lines 511–515) is:

```
NAC_MASTER_WATCH_TAIL name=UIFwkMasterProcess pid=834
NAC_MASTER_DUMP_READY pid=834
NAC_MASTER_TIMING_READY pid=834
NAC_RT_CRASH sig=11 pc=76f50628 ... pc in /tmp/nac/libNacMasterStallDump.so
NAC_RT_CRASH_LR in /tmp/nac/libNacMasterStallDump.so
```

The master's only crash in attempt 1 is the **observer's** `signal()`-handler bug at
`libNacMasterStallDump.so+0x10628` (fixed on the branch by `01bdd2e`), not the loader
fault. Attempt 2's master dies with no crash line in its own log at all
(`NAC_MASTER_DUMP_EARLY gone pid=1328`, `NAC_MASTER_MAPS_GONE pid=1328 after=3s`,
`NAC_MASTER_WAIT owned=0`).

**2026-12-04 probe-a1**
(`evidence/master-stall-2026-12-04/probe-a1/guest-console.log`, lines 499–506) shows
the same structure: `NAC_RT_AFW_LOG_BEGIN` → ctor → `NAC_RT_BRIDGE_LOADED` →
`pc=34f49eac` → `NAC_RT_AFW_LOG_END`.

**2026-11-29/30** runs show the crash immediately after the
`NAC_AFW_INIT_CTOR_BEGIN`/`NAC_RT_BRIDGE_LOADED` pair. Across the tracked evidence, the
boots that report `NAC_RT_AFW_SKIPPED` (AEC debug service stands in, real
ApplicationFwkCore is **not** started) contain **zero** `34f49eac` lines.

This is log-channel attribution, not a register-tagged pid proof, but the framework log
is process-private and the dumps show the line came from that file. Two independent
consequences follow:

1. The master did not produce those lines in these runs; it does not preload the
   shim and has no in-tree `-2` producer.
2. The RTLD_NEXT hypothesis **is proven for the ApplicationFwkCore crash**, and only
   for it.

The master is started after ApplicationFwkCore (`hmi-start.sh` start order), so an AFW
death *could* still be upstream of the master's init. That causal step is **not
observed** here: the clean attempt-2 master death has no crash signature and no
logged failed call, and the master's known init dependencies are the
ProfileManagement/ResourcesResetManager/sensor mocks, not the real AFW process.

---

## 3. Why `NAC_AFW_INIT=0` did not prevent the crash

`hmi-start.sh` defaults `NAC_RT_AFW_NATIVE=0`, which sets `NAC_AFW_INIT=0`. That only
makes the **constructor** return early (`NAC_AFW_INIT_DISABLED`). The four exported
interposers are still preloaded; the first `QEventLoop::exec` (or `processEvents`) in
ApplicationFwkCore still calls `dlsym(-2)` and faults. This is exactly the observed
order: `NAC_AFW_INIT_DISABLED` … then `pc=34f49eac`. The opt-in
`NAC_RT_AFW_NATIVE=1` path also uses the same interposers, so it was exposed too.

---

## 4. Fix implemented (emulator-side only)

`emulator-rt/guest-src/nac_afw_init.c`:

```c
/* glibc armhf RTLD_NEXT is (void *)-1 (libc-2.18.so do_sym: `cmn r6,#1`).
 * -2 is NOT a sentinel: do_sym treats it as a `struct link_map *` and
 * _dl_lookup_symbol_x faults on `handle + 0x1d0` (ld-2.18.so+0x9eac,
 * fault 0x1ce). ... */
#define RTLD_NEXT   ((void *)-1l)
```

No shipped firmware/QML/binary byte was edited. Offline tests added in
`tests/test_afw_init.py`:

* `RTLD_NEXT` in the shim is exactly `-1`;
* every `RTLD_NEXT` definition in `emulator-rt/guest-src/` (`.c`/`.h`) is `-1` — the
  regression class, not just this file;
* no hard-coded `dlsym((void *)-2, …)`;
* all four hooks still resolve through `dlsym(RTLD_NEXT, …)` with the existing
  null guards;
* the build still links the guest `libdl.so.2`/`libc.so.6`, and the shim is still
  preloaded into ApplicationFwkCore only (never the master).

**Build status (important):** this lane did **not** run `prepare_rt` (offline rule).
The tracked `emulator-rt/guest/libNacAfwInit.so` and
`emulator-rt/build/afw_init.o` are still the pre-fix `-2` artifacts
(sha256 `535bdc57…`). A rebuild is required before any runtime check; the first boot
must record the new shim sha256. Until then, a repeated `34f49eac` is the old artifact,
not a failed fix.

---

## 5. Observations vs inferences vs no-claim

**Observations:** the static loader chain and the `-2` producer above; the crash line
appears inside the ApplicationFwkCore log in two independent runs; the master tail
contains only the observer crash; the master binary imports no `dlsym`/`dlopen`; the
built shim passes `-2`; boots without real ApplicationFwkCore have no `34f49eac`.

**Inferences:** the AFW crash is caused by its preloaded shim (only producer, exact
call path); the AFW death may be upstream of the master's init (plausible, not observed).

**No-claim:** per-crash pid/comm for the historical probe-a1 lines (reporter version
lacks them); whether fixing this makes `org.ovip.uifwk` owned; whether the master's
attempt-2 death is a crash or a clean exit; B8 elimination; any runtime behaviour of
the new constant.

---

## 6. Next discriminating runtime observation

One gated boot on a master-stalling window, with the **rebuilt** initrd (record the new
`libNacAfwInit.so` sha256) and the interposer actually exercised:

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=0 NAC_RT_CRASH_PRELOAD=1 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative A --evidence evidence/master-stall-2026-12-06/probe-a3 --timeout 1200
```

`NAC_RT_AEC_DEBUG=0` is required for the real ApplicationFwkCore to start (the probe's
`LANE_ENV` `setdefault`s it to 1 when the caller does not set it). Keep
`NAC_RT_AFW_NATIVE=0`: the known-blocking 8-extension ctor stays off, but the shim's
interposers are still preloaded (that is exactly how the crash happened), so the first
`QEventLoop::exec` exercises the fixed `RTLD_NEXT`. `NAC_RT_CRASH_PRELOAD=1` adds
`libNacCrash.so`'s `comm=/pid=` reporter to app processes where the lane wires it; if
the AFW start does not get it, the framework log channel is still sufficient for the
AFW verdict, and a one-line probe preload would make the pid explicit.

Decision table:

| observation | verdict |
|---|---|
| framework log: no `pc=34f49eac` after the fixed shim, AFW still alive at the master verdict | **RTLD_NEXT fix works for the AFW crash** |
| same, and `NAC_MASTER_WAIT owned=1` | AFW crash was causal (or at least sufficient); B8 closes with this fix |
| AFW survives, master still `owned=0` | B8 is **independent** of the RTLD_NEXT bug; next = fixed `sigaction` `MS_DUMP_ONE` (branch `zeron/orch-b8-stall` `01bdd2e`) to capture the master's real pc/wchan, plus pid/comm-tagged crash reporting |
| `34f49eac` still present | check the initrd actually contains the rebuilt shim (sha256) before drawing any conclusion |

---

## 7. Board correction requested (lead-owned; not edited here)

`notes/STATUS-2026-11-29.md` §7.17 currently says:

> B8 root cause: `ld-2.18.so+0x9eac` is `_dl_lookup_symbol_x` on `dlsym(handle=-2)` — an
> in-tree `nac_afw_init` `RTLD_NEXT` bug, not a poll-block

Recommended reading after this audit:

> The `34f49eac` loader crash is proven to be **ApplicationFwkCore** faulting on the
> in-tree `nac_afw_init` `RTLD_NEXT=-2` bug. Whether that AFW crash is the **master's**
> stall/crash cause (B8) is **unproven**; the clean B8 reproduction has no such crash
> line, and the master never preloads the shim.

The fix is still worth landing and testing first, because it removes a real AFW-killing
defect and un-contaminates the B8 probe; the boot above decides the causal link.

