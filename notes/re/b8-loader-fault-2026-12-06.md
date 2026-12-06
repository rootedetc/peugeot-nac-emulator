# B8 loader fault — `ld-2.18.so+0x9eac` is `_dl_lookup_symbol_x` on `dlsym(handle = (void*)-2)`

**Worker:** W24 (`zeron/orch-re-b8-pc`) · **Date:** 2026-12-06 · **Mode:** offline static RE
(no QEMU, no gate, no runtime, no `prepare_rt`) · **Branch base:** `9cbd9d5`

**Artifacts (SHA-256, verified by REA `open_binary` and `shasum`):**

| artifact | SHA-256 | link vaddr / base |
|---|---|---|
| `lib/ld-2.18.so` (== `ld-linux-armhf.so.3`) | `410c348cc9fe79d0d85ee826711a6497b7d72850d6056f1dbd2d1b0c9654ca70` | LOAD1 off `0x0` → vaddr `0x34f40000` |
| `lib/libc-2.18.so` (== `libc.so.6`) | `dfe6371966bc0cb94fdf1531943e423279235743aa670bba7fbfc41a661316cc` | LOAD1 off `0x0` → vaddr `0x34f70000` |
| `lib/libdl-2.18.so` (== `libdl.so.2`) | `c3d38f4b7f2a27a27df040cdceaf0cb2341ea7f8b994b792e2db0a6e6b7fbc54` | text `0x3513xxxx` |
| shim `emulator-rt/guest/libNacAfwInit.so` (worktree build) | `535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319` | text `0x10xxx` |
| shim source `emulator-rt/guest-src/nac_afw_init.c` | `b7e9b20e4ac8131bb41986a1f4cf56d4e5e83a54675e66d22057810b99e2e526` | — |

Root paths are relative to
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

---

## Verdict (up front)

The `sig=11 pc=0x34f49eac` in `ld-2.18.so` is **not** a relocation-type/struct walk and
**not** a shipped-loader defect. It is the top of `_dl_lookup_symbol_x`
(`elf/dl-lookup.c`), at the loop-condition dereference `*scope` of its 4th argument
`symbol_scope[]`. The argument is `0x1ce`, so the function faults on its very first
memory read.

The 4th argument is `map->l_local_scope` = `map + 0x1d0`, therefore **`map` =
`handle` = `0xFFFFFFFE` = `(void *)-2`**. The call is `dlsym()`/`dlvsym()` →
libdl `dlsym` → libc `_dl_sym`/`_dl_vsym` → libc `do_sym` → `GLRO(dl_lookup_symbol_x)`.
So the "symbol being resolved" is whatever name the caller passed, but the fault is
caused entirely by the **invalid dlsym handle `-2`**, before any symbol-table or
relocation work.

**Decisive in-tree match:** `emulator-rt/guest-src/nac_afw_init.c:66` defines
`#define RTLD_NEXT ((void *)-2l)`. glibc's `RTLD_NEXT` is `(void *)-1`, and this
loader's own code proves it (`cmn r6,#1` at libc `0x35074dd8`). The built
`libNacAfwInit.so` emits `mvn r0,#1` (= `0xFFFFFFFE`) immediately before
`bl dlsym@plt` in `_ZN16QCoreApplication4execEv` (`0x10d04`→`0x10d0c`) and
`_ZN10QEventLoop4execE…` (`0x10fdc`→`0x10fe4`). That shim is `LD_PRELOAD`ed into
**ApplicationFwkCore** by `emulator-rt/guest/hmi-start.sh`. The fault is therefore
almost certainly **emulator-shim-induced**, not a property of the shipped firmware.

---

## Evidence: the crash signature

From `origin/zeron/orch-b8-stall`:
`evidence/master-stall-2026-12-06/probe-a1/guest-console.log`

```
line 501: NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 sp=74935aa8 fault=000001ce pc in /lib/ld-linux-armhf.so.3 (base 0x34f40000)
line 502: NAC_RT_CRASH_LR in /lib/libc.so.6 (base 0x34f70000)
line 521: NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 sp=74935aa8 fault=000001ce ...
line 615: NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 sp=74935aa8 fault=000001ce ...
```

The crash reporter is `emulator-rt/guest-src/nac_stream_bridge.c:69-100`. It reads the
**kernel** `struct sigcontext` (mcontext at ucontext+20): `u[21]=arm_sp`,
`u[22]=arm_lr`, `u[23]=arm_pc`, `u[25]=fault_address`. Those offsets are internally
consistent (sp⇒84, lr⇒88, pc⇒92, fault⇒100 bytes), so `pc/lr/sp/fault` are the real
registers. It prints **no pid/comm**, so per-crash process attribution stays no-claim.

At the fault: `pc=0x34f49eac`, `r4=0x1ce` (the fault address), `SP=0x74935aa8`,
`LR=0x35074e18`. PC and SP/fault are identical across the three reports; ASLR is off in
the lane, so identical stacks are expected.

---

## Step 1 — PC → function

`0x34f49eac − 0x34f40000 = 0x9eac` (LOAD1 `off 0 == vaddr 0x34f40000`).
`.ARM.exidx` (VMA `0x34f5ea50`, entry `@0x34f5eb80`, prel31) gives the containing
function: **`0x34f49e18 … 0x34f4ae5c`** (size `0x1044`). PC is `+0x94`.

`ld-2.18.so` is stripped, but the function identifies itself through its rodata
references (PC-relative literal pools resolved in Python):

* `0x34f5cfe4` = `"dl-lookup.c"` — used at `0x34f4a22c`, `0x34f4ac34`
* `0x34f5d284` = `"_dl_lookup_symbol_x"` — used at `0x34f4a230`, `0x34f4ac3c`
* `0x34f5d110` = `" not defined in file "`, `0x34f5d144` = `"relocation error"`,
  `0x34f5d158` = `"symbol lookup error"`, `0x34f5d298` = `"undefined symbol: "`
* assert strings `"version == ((void *)0) || (flags & ~(DL_LOOKUP_ADD_DEPENDENCY | DL_LOOKUP_GSCOPE_LOCK)) == 0"`
  (`0x34f5d098`) and the sym_val debug strings.

These are exactly the strings of `_dl_lookup_symbol_x` in glibc 2.18 `elf/dl-lookup.c`.
The adjacent function **`0x34f49568 … 0x34f49e18`** is `do_lookup_x`; it is called only
from `0x34f49e18` (4 call sites: `0x34f49f28`, `0x34f4a040`, `0x34f4a9dc`, `0x34f4acd8`).

## Step 2 — the faulting instruction and its argument

```
34f49e9c: ldr r2, [r11,#0x10]   ; arg8 = skip_map
34f49ea0: cmp r2, #0
34f49ea4: bne 0x34f4a1d4        ; if (skip_map != NULL) goto while(*scope ...)
34f49ea8: ldr r4, [r11,#-0x68]  ; r4 = arg4 = symbol_scope   (saved from r3 at 0x34f49e30)
34f49eac: ldr r12, [r4]         ; r12 = symbol_scope[0]      <-- SIGSEGV (r4 = 0x1ce)
34f49eb0: cmp r12, #0
```

This is the `for (…; *scope != NULL; …)` loop condition of `_dl_lookup_symbol_x`
(glibc 2.18):

```c
lookup_t _dl_lookup_symbol_x (const char *undef_name, struct link_map *undef_map,
                              const ElfW(Sym) **ref,
                              struct r_scope_elem *symbol_scope[],   /* <-- arg4 */
                              const struct r_found_version *version,
                              int type_class, int flags, struct link_map *skip_map)
{
  const uint_fast32_t new_hash = dl_new_hash (undef_name);   /* djb2 loop @0x34f49e48 */
  ...
  size_t i = 0;
  if (__builtin_expect (skip_map != NULL, 0))
    while ((*scope)->r_list[i] != skip_map) ++i;
  for (size_t start = i; *scope != NULL; start = 0, ++scope)   /* <-- fault here */
```

`[r11,#-0x68]` is written only once (at `0x34f49e30`, from `r3`), never overwritten, so
`r4` at the fault is exactly the 4th argument. It is `0x1ce`.

**It walks no relocation and no symbol table.** `do_lookup_x` (which iterates
`scope->r_list[]` and hashes the name) is never entered; the first dereference of
`symbol_scope` faults.

## Step 3 — who called `_dl_lookup_symbol_x`, and with what

`LR = 0x35074e18`. In `libc-2.18.so` (base `0x34f70000`) that is file/vaddr offset
`0x104e18`; `objdump` locates it at `0x35074e14: blx r6` + 4. The code is glibc's
`do_sym()` from `elf/dl-sym.c`, compiled into libc and reachable as the
`GLIBC_PRIVATE` `_dl_sym` / `_dl_vsym`:

```
35074df0: add r3, r6, #0x1d0     ; arg4 = map->l_local_scope  (r6 = map)
35074df4: mov r0, r8             ; arg1 = name
35074df8: ldr r10, [r12, r9]     ; r10 = _rtld_global_ro
35074dfc: sub r2, r11, #72       ; arg3 = &ref
35074e08: ldr r6, [r10,#0x158]   ; r6 = GLRO(dl_lookup_symbol_x)
35074e14: blx r6                 ; <-- LR = 0x35074e18
```

`_rtld_global_ro` is at ld `0x34f67d90`; field `+0x158` = `0x34f67ee8` is a
`R_ARM_RELATIVE` slot (`.rel.dyn`) whose addend is **`0x34f49e18`** — i.e. the address
of `_dl_lookup_symbol_x`. So `blx r6` really calls the faulting function.

`do_sym` is the `else` branch (glibc source):

```c
else {                                  /* handle not RTLD_DEFAULT(0), not RTLD_NEXT */
  struct link_map *map = handle;
  result = GLRO(dl_lookup_symbol_x) (name, map, &ref, map->l_local_scope, vers, 0,
                                     flags, NULL);
}
```

and the disassembly confirms `arg4 = handle + 0x1d0` (`l_local_scope` inline array).
Therefore:

```
0x1ce = handle + 0x1d0   ⇒   handle = 0xFFFFFFFE = (void *)-2
```

`RTLD_NEXT` in this glibc is `-1`: `do_sym` compares `cmn r6,#1` at `0x35074dd8`, and
`0x35074e70` is its dedicated RTLD_NEXT path (LR would be `0x35074ecc`). RTLD_DEFAULT
(`0`) would give LR `0x35074f1c`. `LR=0x35074e18` is uniquely the **generic
`map = handle`** path, so `handle = -2` is the only value consistent with both LR and
`r4`.

## Step 4 — the call chain and the in-tree producer of `-2`

```
caller (libdl/libdl-2.18.so)                 dlsym            @0x35130e78
  → dlsym_doit                               @0x35130e60   (bl _dl_sym@plt)
    → libc _dl_sym                           @0x350752bc   (libc-2.18.so, GLIBC_PRIVATE)
      → libc do_sym                          @0x35074d94   (elf/dl-sym.c)
        → GLRO(dl_lookup_symbol_x)           @0x34f49e18   (ld-2.18.so)
          → SIGSEGV ld+0x9eac                (`*scope`, scope = handle+0x1d0)
```

`libdl-2.18.so` `dlsym` (`0x35130e78`) stores `handle/name` and calls
`_dlerror_run(dlsym_doit, …)`; `dlsym_doit` (`0x35130e60`) does
`bl _dl_sym@plt`. `_dl_sym`/`_dl_vsym` are imported `GLIBC_PRIVATE` from libc
(`objdump -T libdl`: `_dl_sym`, `_dl_vsym` UND).

**The only in-tree producer of handle `0xFFFFFFFE` is our own shim:**

`emulator-rt/guest-src/nac_afw_init.c:66`

```c
#define RTLD_NEXT   ((void *)-2l)     /* BUG: glibc RTLD_NEXT is (void *)-1 */
```

and it calls `dlsym(RTLD_NEXT, …)` at lines 252, 264, 278, 288 (the
`QCoreApplication::exec`, `QEventLoop::exec`, `QCoreApplication::processEvents`
interposers). The built artifact confirms the encoding (`mvn r0, #1` = `0xFFFFFFFE`):

```
libNacAfwInit.so (sha256 535bdc57…), objdump:
_ZN16QCoreApplication4execEv:
  10d04: e3e00001  mvn r0, #1
  10d0c: eb0001ff  bl dlsym@plt
_ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE:
  10fdc: e3e00001  mvn r0, #1
  10fe4: eb000149  bl dlsym@plt
```

`emulator-rt/guest/hmi-start.sh` launches **ApplicationFwkCore** with
`env NAC_AFW_INIT=… LD_PRELOAD=/tmp/nac/libNacAfwInit.so …`; since the shim defines
those Qt symbols, ApplicationFwkCore's event loop binds to the interposer, which
`dlsym`s `RTLD_NEXT` = `-2` and crashes in the loader exactly as observed. The AFW log
block in `probe-a1` shows `NAC_RT_AFW_INIT_DISABLED` / `NAC_RT_BRIDGE_LOADED` immediately
before one of the `pc=34f49eac` lines — consistent with the interposer firing on the
first `QEventLoop::exec`.

---

## Observations vs inferences vs no-claim

**Observations (static, reproducible):**

1. PC `0x34f49eac` is `ldr r12,[r4]` at `_dl_lookup_symbol_x+0x94`, `r4 = arg4`.
2. `arg4 = 0x1ce` (fault address = `r4`; the slot `[r11,#-0x68]` is written once).
3. The reached path is `skip_map == NULL` and the loop-condition dereference.
4. `LR 0x35074e18` is the return from `blx r6` at libc `0x35074e14` inside `do_sym`.
5. On that call, `arg4 = handle + 0x1d0`; `0x1ce − 0x1d0 = 0xFFFFFFFE`.
6. The loader's own RTLD_NEXT path compares against `-1` (`cmn r6,#1`), so `-2` is
   not RTLD_NEXT.
7. `_rtld_global_ro+0x158` holds `0x34f49e18` (`_dl_lookup_symbol_x`), confirming the
   indirect call target.
8. `nac_afw_init.c` uses `RTLD_NEXT = -2`; the built `libNacAfwInit.so` emits
   `mvn r0,#1` before `dlsym@plt` in the Qt interposers; it is preloaded into
   ApplicationFwkCore.

**Inferences (labelled):**

* The probe-a1 `pc=34f49eac` reports are most likely **ApplicationFwkCore** dying in
  the `libNacAfwInit.so` interposer, not the master process.
* Consequently B8's "master never owns `org.ovip.uifwk`" may be **downstream** of
  ApplicationFwkCore crashing (a prerequisite for AFW/profile management), rather
  than a defect inside the master. This needs the observation below.

**No-claim:**

* Per-crash **process attribution**: the stream-bridge handler prints no pid/comm, and
  `probe-a1` shares one stderr, so which of `UIFwkMasterProcess` (pid 834/1328) or
  `ApplicationFwkCore` (pid 628) produced each line is unproven.
* Whether the master itself ever executes a `dlsym(-2)` path (its preload in
  `probe-a1` is only `libNacMasterStallTiming.so:libNacMasterStallDump.so`; it does
  **not** get `libNacAfwInit.so`).
* The exact lookup symbol name at the fault (it is in `r0`/`r5` but not captured).

---

## Exact next observation (single most discriminating)

**Fix-experiment (preferred, one line):** change
`emulator-rt/guest-src/nac_afw_init.c:66` to
`#define RTLD_NEXT ((void *)-1l)`, rebuild only `libNacAfwInit.so`
(`tools/prepare_rt.py` path), and take **one gated B8 boot**. If
`NAC_RT_CRASH … pc=34f49eac` disappears and ApplicationFwkCore stays alive, the
shim-to-loader chain is proven end-to-end; then re-check whether the master owns
`org.ovip.uifwk`.

**Zero-behaviour-change alternative:** extend the crash reporter
(`nac_stream_bridge.c` or `nac_crash.c`) to also print `comm`, `pid`, and
`r0`/`r5`/`r8` from the kernel sigcontext (`u[8]`, `u[13]`, `u[16]`; `r0` is
`undef_name`, a valid C string). One boot then yields both the crashing process and
the exact `dlsym` name; `_ZN10QEventLoop4execE…` / `_ZN16QCoreApplication4execEv`
would confirm the shim interposer without changing behaviour.

Both are runtime actions and do **not** belong to this offline lane; the orchestrator
should hand them to a gated runtime worker.

---

## Method / tooling note (REA blocker)

Per `GOALS.md` §5.6 the first choice was REA. `tools.rea.open_binary` bound the target
and returned the artifact SHA-256 (`410c348c…`), but every analysis backend was
unavailable on this host:

* `ghidra` — installed `12.1.4`; REA requires `>= 12.2` (`unsupported_version`)
* `hopper` — launcher missing
* `ida` / `kuna` — not configured
* `inspect_binary_layout` — pwntools profile runs only on Linux x64 (host is darwin/arm64)

Following the "record the blocker and switch method" rule, the analysis used:
Apple LLVM `objdump` (ARM ELF), a Python ELF / `.ARM.exidx` (prel31) / relocation
reader, and the upstream glibc 2.18 `elf/dl-lookup.c` + `elf/dl-sym.c` sources only as
a **reference for the known source shape** (the binary evidence — string refs, exidx
bounds, instruction encodings, `R_ARM_RELATIVE` addend `0x34f49e18` — is self-contained).

No firmware/NAND/eMMC/SWL bytes were written, no binary bytes edited or committed. All
findings above are text plus SHA-256 and addresses.
