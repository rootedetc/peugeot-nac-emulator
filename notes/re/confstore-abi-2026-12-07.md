# `IConfidentialValueStore` ABI and the real gate at `libNavKit.NDS.so+0x3823a168`

**Date:** 2026-12-07 · **Package:** nav crash discriminator U1/U2 (offline static RE;
**no QEMU, no build, no guest run from this package**) ·
**Branch:** `zeron/fleet-re-confstore`

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below is read-only byte/disassembly
analysis of shipped artifacts plus already-committed consoles. No firmware, NAND,
eMMC, SWL, QML, map or binary byte was written or modified. Every runtime value in
this note is a **prediction to be tested** by the lead's gated slot-4 run, never a
run result.

**Supersedes:** §4 and §6 item 3 of
[`nav-cpersistence-32-2026-12-07.md`](nav-cpersistence-32-2026-12-07.md). That note
read `0x3823a168` as "a state-check/error-raising path driven by an all-zero
fixture". **That reading is wrong** — see §2. Everything else in that note
(`-32` = PCL not-initialized, `-32` does not gate the manager) stands and is
re-confirmed here.

**TL;DR for the lead's slot-4 run (exact values to try first):**

| Probe target | Return the first run should use | Why |
|---|---|---|
| store `get(key,buf,16)` (vtable `+0x14`) | **`16`** | `FUN_3824fd04` only skips the random-key branch on `== 16` |
| store `set(key,buf,16)` (vtable `+0x10`) | **`0`** | `cmp r0,#0; beq ok` |
| `FUN_3824fd04` overall | **`1`** | `0` ⇒ ctor throws `Could not obtain…` |
| manager `+0x08` (register observer) | **store `r1`, return `0`** | it is a setter, not a query |
| manager `+0x00/+0x04/+0x34/+0x3c/+0x44` | **fixture vptr in all five** | ctor writes/uses five sub-object vptrs |
| manager `+0x38` | **a real `pthread_mutex_init`'d mutex** | else `pthread_mutex_lock` faults at `0x3823a168` |

**And the single most important negative expectation:** with the *shipped* Null
store the factory returns **`get = -1`** and **`fd04_rc = 0`**. So a run that
reports `get rc=-1` and `fd04_rc=0` is *the stock behaviour*, not a regression —
and **`get rc=16` is the fabricated stand-in**, which must be labelled as such in
that run's evidence.

---

## 0. Headline (three findings, each falsifiable)

1. **`0x3823a168` is not an error path.** It is `cmp r0,#0` immediately after a
   normal `pthread_mutex_lock(this+0x38)`, and `bne` there goes to
   `std::__throw_system_error` (`0x3823a2b8` → `_ZSt20__throw_system_errori@plt`).
   The function then calls `FUN_3823a020` and, only if *that* returns **0**, builds
   and throws the string exception at `0x3823a184..0x3823a1e8`. So the fault PC
   being `0x3823a168` is the **post-lock instruction**, i.e. the fault happened
   *inside or returning from* `pthread_mutex_lock`, not in a fixture-driven state
   check. §2 gives the full — and much narrower — truth.

2. **The gate the all-zero fixture breaks is `FUN_3823a020`, not the store
   interface.** `FUN_3823a020` test-and-sets a one-byte flag at `this+0x1c` (via
   `FUN_38239638`) and then polls the object at `*(this+0x18)`. It returns **1
   only when the flag was clear *and* that object had something to report**, and
   **0 otherwise**. The `0x3823a144` body throws unless it returns **non-zero**,
   i.e. it is a **"did this object report anything new?" single-shot check**, not
   an interface check. Full contract in §3.

3. **`IConfidentialValueStore`'s real shipped provider is the Null store too.**
   All three shipped users of the interface (`NavKitApp`, `libConnector.so`,
   `libMapViewer2.so`) register `ConcreteServiceHolder<IConfidentialValueStore,
   CNullConfidentialValueStore>`. There is **no shipped non-null implementation
   of the store** anywhere in the W4 `usr/` tree. So U4's answer is: on this
   firmware the store *is* the null object, and `FUN_3824fd04` therefore always
   takes its "generate a random key, set() it, return 1" branch — which is a
   **deliberate, non-fatal** path. §4 gives the full ABI; §5 answers U2.

---

## 1. Artifacts and addresses (every claim is pinned to these)

| Artifact | Bytes | SHA-256 | Link base |
|---|---|---|---|
| `usr/lib/navkit/libNavKit.NDS.so` | 52,231,676 | `ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e` | ELF32 ET_DYN, `PT_LOAD#0` `vaddr 0x37970000` ↔ `file_off 0` |
| `usr/lib/navkit/libConnector.so` | 9,054,748 | `e369d4146f8d324248ce25accafcd408274625ba633324e007398bd3dd8fd9d4` | ELF32 ET_DYN, `PT_LOAD#0` `vaddr 0x39070000` ↔ `file_off 0` |
| `usr/bin/NavKitApp` | 2,757,452 | `aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac32887573df` | ELF32 ET_DYN (typeinfo/registration strings only) |
| `usr/lib/navkit/libMapViewer2.so` | — | — | ELF32 ET_DYN (typeinfo/registration strings only) |
| `usr/bin/GenKit` | 7,737,272 | `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790` | ELF32 ET_EXEC, `PT_LOAD#0` `vaddr 0x8000` ↔ `file_off 0` |

**Tooling used (host-only, reproducible):**

```
objdump -d --start-address=<S> --stop-address=<E> --no-show-raw-insn \
  firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/navkit/libNavKit.NDS.so
```

`objdump --version` = *Apple LLVM version 21.0.0*. It decodes `elf32-littlearm`
and resolves this library's PLT names correctly, with two caveats recorded so
nobody re-derives them:

* **Symbol attribution is wrong across the whole `.text`.** Every instruction in
  `0x3823a…` is printed under `_ZNSt14_Function_base13_Base_managerIPFSsRKSsN…`,
  and `0x3824fd04` under `_ZN16CDRMRsaEncryptorD0Ev`. The library's `.symtab` is
  stripped/minimal; only `@plt` names are trustworthy. **Ignore the symbol names;
  trust addresses + PLT names.**
* **`ldr rX,[pc,#imm] @ 0x…` annotations are +8-biased in this objdump.** The
  correction used here: the pool word sits at the annotated address, and the
  target is `(annotated_address) + 8 + poolword` — *not*
  `instruction_address + 8 + poolword`. Applying the standard ARM rule to the
  annotation silently produces garbage (e.g. `0x1dc2d2ec` instead of
  `0x3a493b48`). The appendix script encodes the working rule.
* **REA could not be used:** `procedure_pseudo_code` failed with
  `provider_unavailable` / `unsupported_version` — installed Ghidra is
  `12.1.4_PUBLIC`, REA requires ≥ `12.2`. `open_binary` did work and confirmed the
  SHA-256 above. **No REA decompilation is claimed anywhere in this note.**

---

## 2. What is *actually* at `0x3823a168` (walk-back, instruction by instruction)

Function body `0x3823a144..0x3823a2f4`, ARM, `push {r4,r5,r6,r7,r8,lr}` at
`0x3823a144` (`0xe92d41f0` — verified as a raw word, and it is *not* a
mid-function entry point):

```
3823a144  push  {r4,r5,r6,r7,r8,lr}
3823a148  mov   r4, r0                     ; r4 = this
3823a14c  add   r3, pc, r3                 ; r3 = &PAL-chunk
3823a150  add   r6, r0, #56                ; r6 = &this->mutex          (this+0x38)
3823a154  ldr   r7, [r3, r2]               ; r7 = <PAL-init flag>  (0 => no locking)
3823a158  cmp   r7, #0
3823a15c  beq   0x3823a170                 ; flag==0 -> skip the lock entirely
3823a160  mov   r0, r6
3823a164  bl    pthread_mutex_lock@plt
3823a168  cmp   r0, #0                     ; <-- REPORTED FAULT PC
3823a16c  bne   0x3823a2b8                 ; lock failed -> __throw_system_error
3823a170  mov   r0, r4
3823a174  bl    FUN_3823a020               ; <-- THE REAL GATE
3823a178  cmp   r0, #0
3823a17c  bne   0x3823a220                 ; non-zero -> NORMAL path
3823a180  mov   r5, #1                     ; r5 = 1 (return value, error case)
3823a184  ldr   r1, [r4, #0x54]             ; ---- exception construction ----
3823a188  cmp   r1, #0
3823a18c  beq   0x3823a1ec                 ; std::string empty -> fall through
3823a190  ldr   r8, [pc,#0x15c]  @0x3823a2f4
3823a194  mov   r0, #16
3823a198  bl    __cxa_allocate_exception@plt
3823a19c  mov   r5, r0
3823a1a0  add   r1, r4, #92                ; r1 = &this->msg (this+0x5c)
3823a1a4  add   r2, pc, r8                 ; r2 = &typeinfo-ish base
3823a1a8  add   r0, r0, #12
3823a1ac  add   r12, r2, #8
3823a1b0  str   r12, [r5]                  ; exc->vptr = &<offset table>+8
3823a1b4  ldr   r3, [r4, #0x54]            ; exc->code   = this->code   (this+0x54)
3823a1b8  str   r3, [r5, #4]
3823a1bc  ldr   r4, [r4, #0x58]            ; exc->when   = this->when   (this+0x58)
3823a1c0  str   r4, [r5, #8]
3823a1c4  bl    _ZNSsC1ERKSs@plt           ; exc->msg = this->msg  (copy ctor)
3823a1c8  ...
3823a1e8  bl    __cxa_throw@plt

3823a220  dmb   sy                          ; ---- NORMAL path ----
3823a224  ldrb  r0, [r4, #0x60]             ; this+0x60 = "already published" byte
3823a228  dmb   sy
3823a22c  cmp   r0, #0
3823a230  bne   0x3823a24c
3823a234  ldr   r0, [r4, #0x10]             ; this+0x10 = a file descriptor
3823a238  bl    FUN_38236cf4               ; write(fd,"x",1)  -> "flush/poke"
3823a23c  cmp   r0, #0
3823a240  bne   0x3823a260                 ; !0 (incl. EAGAIN) -> continue
3823a244  mov   r5, #0                     ; 0 -> ALSO throw at 0x3823a184
```

### 2.1 The compared value and its expected success value

* **At `0x3823a168` the compared value is the return of
  `pthread_mutex_lock`**, and the code expects **`0 == success`** — standard
  POSIX. A non-zero value there is a *lock failure*, routed to
  `_ZSt20__throw_system_errori` at `0x3823a2b8`, **not** to the string exception.
  *Therefore `0x3823a168` itself has no fixture-dependent expectation at all.*
* **The fixture-dependent comparison is one function later, at `0x3823a178`**, on
  `FUN_3823a020(this)`, and it expects **non-zero**.
* A third comparison at `0x3823a23c` (`FUN_38236cf4(this+0x10)`) also expects
  non-zero; `FUN_38236cf4` is `write@plt(fd, "\1", 1)` with `rc==1` → 1, and on
  `rc!=1` it returns `1` iff `errno == EAGAIN`, else `0`.

### 2.2 So why does the observed crash land on `0x3823a168`?

The committed console (`zeron/orch-d7-nav-cpersist` @ `nav-holder-run4`,
`console-final-end.log:1149`) shows

```
bt#2  libpthread.so.0(pthread_mutex_lock+0x8)
bt#3  libNavKit.NDS.so() [0x3823a168]
```

`0x3823a168` is the instruction **immediately after** the `bl` at `0x3823a164`.
A frame named `0x3823a168` is therefore the *return address* of a fault that
happened **inside** `pthread_mutex_lock` — the classic signature of
`pthread_mutex_lock` being handed a **bogus mutex address** (it dereferences
`mutex->__data.__kind`/`__lock` and faults at `+0x8` of its own body). So the
question reduces to: *what was in `r0` at `0x3823a160`?* — i.e. what was `this+0x38`?

* **(A) The `this` pointer is a fixture, not a module object.** The bind shim
  (`emulator-rt/guest-src/nac_nav_holder_bind.c`) `calloc`s a 96-byte object and
  installs it as the *manager* via the shipped setter. If the code at
  `0x3823a144` is later invoked *on that manager*, then `this+0x38` falls inside
  the `calloc`'d block, which the shim never initialised as a `pthread_mutex_t`
  (it only sets word `+0x00` = vptr; words `+0x04…` stay zero). A zero
  `pthread_mutex_t` is *usually* accepted by glibc (type `0` = normal mutex), but
  the 96-byte allocation means `this+0x38` is word 14 — still inside the block —
  and the shim's `fixture_vt` is a **static 24-word array**; if `this` were the
  fixture's vptr target rather than the object, arithmetic goes anywhere.
  **This mechanism is plausible but not proven.**
* **(B) `this` is a real object whose `+0x10`/`+0x18` never got wired** because
  the previous fixture's slot `+8` (register) returned 0 instead of storing. Then
  the fault would land *later* (`0x3823a238` calling a null `this+0x10`), or
  surface as an uncaught C++ throw — **not** at `pthread_mutex_lock`.

**Honest verdict (this package):** the static code makes `0x3823a168` a
**mutex-address fault**, so *whichever* fixture object ends up in the `this` role
did not have a valid `pthread_mutex_t` at `+0x38`. That is a **fixture-object-shape
defect**, and it is *not* fixable by tuning return values — it needs the fixture to
either (i) never be passed as `this` to this function, or (ii) be laid out with a
real, `pthread_mutex_init`'d mutex at `+0x38` **and** the observer stored at `+0x08`.

**What is nonetheless solid:** word `+0x08` of the manager interface is the
*register observer* entry that the ctor calls at `0x3819d6b8`; it must **store
`r1`**, not return a value. An all-`return 0` stub there is structurally wrong
regardless of the crash. → **U1's slot-`+0x08` semantics answered; the store slot
ABI is §4; the exact `this` identity stays U1a (§8).**

---

## 3. `FUN_3823a020` — the actual gate (full contract)

```
3823a020  str  lr,[sp,#-4]!
3823a024  sub  sp,sp,#12
3823a028  mov  r1,#0
3823a02c  add  r2,sp,#8
3823a030  add  r0,r0,#24                  ; r0 = this+0x18
3823a034  strb r1,[r2,#-8]!               ; out-byte \0 on the stack
3823a038  mov  r2,sp
3823a03c  bl   FUN_38239638               ; test-and-set
3823a040  cmp  r0,#0
3823a044  ldrbne r0,[sp]                  ; if set succeeded: r0 = old flag
3823a048  eorne r0,r0,#1                  ; ... inverted
3823a04c  add  sp,sp,#12
3823a050  ldr  pc,[sp],#4
```

`FUN_38239638` (`0x38239638..0x38239690`) is an `ldrexb/strexb` test-and-set:
`r4 = p+4` (called with `p = this+0x18`, so the flag byte is **`this+0x1c`**),
`r5 = old byte`, then store `1`:

```
38239648  ldrexb r5,[r4] ; 3823964c strexb r12,#1 ; retry until r12==0
38239658  tst    r5,#255
38239660  beq    0x3823966c
38239664  mov    r0,#0 ; pop            ; old byte != 0  =>  return 0
3823966c  strb   r5,[r2]                 ; *out = old byte (0)
38239670  ldr    r0,[r0]                 ; r0 = *(this+0x18) = the pollable object
38239674  bl     FUN_38236b48(r0,r1,r2) ; poll() wait-for-data on vtable +0xc
3823967c  strexb r2,r5                   ; restore the flag to its old value
38239690  pop    {r3,r4,r5,pc}           ; returns FUN_38236b48's value
```

**Success contract:** `FUN_38239638` returns **0** when the flag was already set,
and otherwise **restores the flag** and returns whatever `FUN_38236b48` (the
`poll()`-based "is the object reporting?" helper) returned: **1 when ready**,
**0 when the poll timed out**.

`FUN_3823a020` wraps that as: `r0 = (set_returned_nonzero) ? (old_byte ^ 1) : 0`.

* If the flag was already `1` → `FUN_38239638` returns 0 → `FUN_3823a020`
  **returns 0** (the `ldrbne`/`eorne` are skipped).
* If the flag was clear → `FUN_38239638` returns `FUN_38236b48(...)`; when that is
  non-zero, `FUN_3823a020` returns `old_byte ^ 1` = **1** (old byte 0); when it is
  zero, `FUN_3823a020` **returns 0**.

**So `FUN_3823a020` returns 1 only if the flag was clear *and* the object had
something to report.** It is a **"did this object report anything new?"
single-shot check**, not a service-availability or interface check.


> **Consequence for the probe design:** binding a *working store* does not change
> `FUN_3823a020`'s verdict. What changes it is **which object `this` is** and
> whether `this+0x1c` starts clear and whether the pollable object reports. That is why the observation plan in §6 logs
> `this`, not just slot indices.

---

## 4. `IConfidentialValueStore` ABI (U1 — complete)

### 4.1 Who owns / implements it (shipped, exhaustive grep over W4 `usr/`)

`grep -rla 'ConfidentialValueStore' usr/` returns exactly four files. All four
register the **same** empty implementation:

| Binary | Registration string found |
|---|---|
| `usr/bin/NavKitApp` | `…ConcreteServiceHolderIN7NNavKit11NAdaptation23IConfidentialValueStoreEN17NSystemAndControl11NAdaptation27CNullConfidentialValueStoreEEE` (`file 0x1fddf4`) |
| `usr/lib/navkit/libConnector.so` | same at `vaddr 0x3980b026` |
| `usr/lib/navkit/libMapViewer2.so` | same at `file 0xe78724` |
| `usr/lib/navkit/libNavKit.NDS.so` | declares the interface + `CNull…` typeinfo only (no non-null impl) |

**There is no non-null `IConfidentialValueStore` implementation in this firmware.**
The Null object is *the* shipped provider, and `IConfidentialValueStore` is therefore
effectively a **capability stub** in the reverse direction (the "no confidential
store on this HU" state).

### 4.2 The C++ vtable (authoritative ABI)

`CNullConfidentialValueStore` typeinfo `0x3a446a1c`; **vtable `0x3a43ecd0`**
(`vaddr`, `libNavKit.NDS.so` `ff996fbe…50e`):

| Slot | VA | Body (verified words) | Meaning |
|---|---|---|---|
| `+0x00` | `0x382273ec` | `ldr r3,[pc,#0xc]; add r1,pc,r3; add r2,r1,#8; str r2,[r0]; bx lr` | ctor (sets vptr) |
| `+0x04` | `0x38227c68` | ctor+`_ZdlPv@plt` | deleting ctor (`D0`) |
| `+0x08` | `0x38227404` | `bx lr` | **dtor (`D1`)** — returns *r0 unchanged* |
| `+0x0c` | `0x38227408` | `bx lr` | **dtor (`D2`)** — returns *r0 unchanged* |
| `+0x10` | `0x3822740c` | `mov r0,#0; bx lr` | **`set()` → always 0** |
| `+0x14` | `0x38227414` | `mvn r0,#0; bx lr` | **`get()` → always `0xffffffff` (−1)** |
| `+0x18` | `0x00000000` | null | end of C++ slots |
| `+0x1c` | `0x3a446a28` | meta-object | reflection registration record |
| `+0x20` | `0x3822741c` | ctor-like | (secondary vtable / dtor thunk) |
| `+0x24` | `0x38227c90` | ctor+`_ZdlPv@plt` | (secondary deleting ctor) |

> The `reflection meta-object` at `0x3a446a10` is a **different** 12-byte-record
> table (`{name_ptr=0x39f78d78, vtable=0x3a446a10, 0x35445728}` repeated per
> class). Do not confuse it with the C++ vtable — the earlier note's
> `vtable 0x3a446cd0` is the *meta* record, which is why its "24 slots" reading
> was wrong. **The C++ vtable has 6 real slots; there is no 24-slot object here.**

### 4.3 Signature and return conventions per slot (as called by `FUN_3824fd04`)

Call sites in `FUN_3824fd04` (`0x3824fd04`, `libNavKit.NDS.so` `ff996fbe…50e`):

```
3824fd40  bl   0x3823b4d4        ; r0 = &<static holder>  (process-local .bss 0x3ab6a270)
3824fd44  bl   0x382288f8        ; r0 = the reflection "get instance" object (.bss 0x3ab69e04)
3824fd48  mov  r7, r0
3824fd50  bl   0x3823b4d4
3824fd58  ldr  r2, [r0]
3824fd68  ldr  r12,[r2, #0x18]   ; holder vtable +0x18 = interface-name lookup
3824fd6c  blx  r12               ;   r0=holder, r1="PN7NNavKit11NAdaptation23IConfidentialValueStoreE"
3824fd70  ldr  r3, [r7]
3824fd78  ldr  r7, [r3, #0x8]    ; +0x08 = "get instance"
3824fd7c  blx  r7                ;   r0 = store instance
3824fd80  ldr  r12,[r0]
3824fd88  mov  r2, r6            ;   r2 = 16-byte destination buffer
3824fd8c  mov  r3, #16
3824fd84  mov  r1, r8            ;   r1 = "DeviceSpecificAESKey"
3824fd94  ldr  r12,[r12,#0x14]   ; store vtable +0x14 = get
3824fd98  blx  r12
3824fd9c  cmp  r0, #16           ; MUST EQUAL 16 == "key present"
3824fda0  beq  0x3824fde8        ; -> mark initialised, return 1

3824fda4..dc0  random32() x4 into the same 16-byte buffer
3824fdc4  ldr  r12,[r7]          ; store vtable
3824fddc  blx  r12               ; +0x10 = set
3824fdd8  ldr  r12,[r12,#0x10]   ; (set slot)
3824fde0  cmp  r0, #0            ; MUST BE 0 == success
3824fde4  beq  0x3824fdfc        ; -> return 0   <-- plain return
3824fde8  ldrb/strb: [g+0x30] = 1 ; mark the module key-initialised
3824fdf4  ...
3824fd20  if (out) { *out = &vt(g+0x38); return 1 }
3824fe00  mov r0,#1; bx lr      ; (also the `r5 == 0` case)
```

**Exact contract:**

| Call | Signature (ARM AAPCS) | Success return | Notes |
|---|---|---|---|
| C++ dtor `+0x08` / `+0x0c` | `void (this)` | *n/a* | returns `r0` unchanged in the Null impl — harmless |
| **`get` = `+0x14`** | `int get(this, const char *key, void *buf, int len)` | **`16` exactly** (bytes written) | any other value → generate a random key |
| **`set` = `+0x10`** | `int set(this, const char *key, const void *buf, int len)` | **`0`** | Null impl always returns 0 ⇒ **cb `set()` always "succeeds"** |

**Out-params:** `get` writes the key bytes to `*buf` (16 bytes) and returns the
byte count. `set` returns a status where **0 = ok**.

> **Bottom line for the earlier fixture:** the *store* half of the previous
> fixture was **already contract-correct**. The Null store returns `get = −1`
> (≠16) → the random branch → `set = 0` → `cmp r0,#0` → `beq` → **return 0**.
> That path is *not* an exception and *not* a crash; it is the shipped "no
> confidential store ⇒ make up a key" behaviour. Re-read §2 for the actual fault.

### 4.4 Helper functions on this path (so the plan can log them)

| VA | Behaviour (verified) |
|---|---|
| `0x3823b4d4` | `__cxa_guard`-protected accessor returning `&<static holder>` at **`.bss VA 0x3ab6a270`** — process-local, **no D-Bus traffic** |
| `0x382288f8` | same pattern, returns `0x3ab69e04 + 48` — the reflection "get instance" singleton |
| `0x38239638` | `ldrexb/strexb` test-and-set; **1 = acquired this call, 0 = already set** |
| `0x38239694` | same test-and-set, ignores the result (fire-and-forget set) |
| `0x38236b48` | `poll()` on `*(void**)p` with vtable slot `+0xc`; returns 1 when ready |
| `0x38236cf4` | `write@plt(fd, "\1", 1)`; returns 1 when `rc==1` or `errno==EAGAIN`, else 0 |

---

## 5. U2 — does the real manager need more than the AES key?

**Static answer: the ctor's happy path needs exactly one thing — a non-zero
`FUN_3824fd04` — plus a callable observer-registration slot. It does not read a
personal-network DB or `org.genivi.profile_mgmt_ctrl` in this constructor.**

Evidence, `CActiveUserProfileManager` ctor `0x3819d50c` (`ff996fbe…50e`):

```
3819d544  str  r2,[r4,#0x28] ; 3819d548 str r2,[r4,#0x2c]   ; list init
3819d55c..3819d570  zero this+0x04..+0x30
3819d574  str  r1,[r6],#52                  ; this+0x34 = &vtable(+8)
3819d578  bl   FUN_381b6704                 ; std::string / small ctor
3819d584  add  r9, r4, #60
3819d58c  bl   FUN_381b803c                 ; second member ctor
3819d5b4..3819d5c4  set this+0x00, +0x34, +0x3c, +0x44 vptrs (multiple-inheritance)
3819d5c8  bl   _ZNSsC1ERKSs@plt
3819d5d8  str  r12,[r0,#-0x40]!             ; this+0x4c = 0 (the manager handle)
3819d5dc  bl   FUN_3824fd04                 ; <-- THE ONLY EXTERNAL KEY FETCH
3819d5e0  cmp  r0,#0
3819d5e4  beq  0x3819d810                  ; ==0 -> throw "Could not obtain ..."
```

and on the **success** branch:

```
3819d644  bl   _Znwj@plt  ; new(84)         ; the manager sub-object
3819d65c  bl   0x38c9d134                   ; its ctor, args = (this+0x30, this+0x40, this+0x48)
3819d660..3819d678  invoke this+0x48 with op=3 (a std::function deleter, guarded)
3819d6a8  ldr  r0,[r4,#0x4c]
3819d6b4  ldr  r8,[r2,#0x8]                 ; vtable slot +0x08 of the NEW object
3819d6b8  blx  r8                           ; r1 = this+68 (+0x44) = register observer
3819d6c4  ldr  r6,[r7]
3819d6c8  cmp  r4,r6  ...  then epilogue
```

`0x38c9d134` is a pure in-memory `std::function`/list construction
(`__cxa_bad_function_call` is its only throw: `0x38c9d1e0`). **Nothing in the ctor
opens a DB, calls D-Bus, or reads `profile_mgmt_ctrl`.** The only failure throw on
the happy path is `_ZSt25__throw_bad_function_callv` when the `std::function`
member at `this+0x48` is empty — which is **always the case here**, because
`this+0x48` is freshly built by `0x38c9d134` (`str r2,[r4,#0x48]`/`+0x4c`) and
`r3 = this+0x30` passes the std::string list.

**The one thing the ctor does need from *outside*:** the object returned at
`0x3819d6a8` must have a **real vtable slot `+0x08` = "register observer"**, and
that is exactly what the previous fixture replaced with `return 0`. **That is
U2's answer and mechanism (A)'s root cause in one.**

**Therefore U2 = "no, not for the ctor"**, with one caveat: the *manager* the ctor
installs must be a real object with a working `+0x08`. The personal-network DB /
`org.genivi.profile_mgmt_ctrl` questions remain open **for later stages** (after
registration succeeds) and are **not** pre-conditions of `0x3819d50c`.

---

## 6. Concrete observation plan for the slot-4 run (seeded from this ABI)

Two parts, independently useful. **Both are diagnostics, not fixes**; neither
asserts a working manager.

### Part 1 — the exact measurements the console must carry

| # | Slot / address | What to log | Success value |
|---|---|---|---|
| 1 | `CNullConfidentialValueStore` vtable `0x3a43ecd0+0x14` | `get(key,len,rc,first8bytes)` | `rc == 16` |
| 2 | same, `+0x10` | `set(key,len,rc)` | `rc == 0` |
| 3 | `FUN_3824fd04` return (`0x3819d5dc`+) | `fd04_rc` | **`1`** (0 ⇒ `Could not obtain…`) |
| 4 | `FUN_3823a020` return (`0x3823a178`) | `gate_rc`, plus `this`, `this+0x1c` before/after | **non-zero**, and the *first* time only |
| 5 | `0x3823a144` entry, once | `this` pointer, its `[this+0x0]` vptr, and whether `this` is inside a `[heap]`/`calloc` region | `this` must be a **shipped** object (its vptr must match a `libNavKit.NDS.so` `.data.rel.ro` address) |
| 6 | manager object at `0x3819d6a8` | its vptr, and slot `+0x08` (`register`) | non-null, inside the module |

**The decisive marker lines for the witness grep** (already the shapes the
existing shim emits; adding `4` and `5`):

```
NAC_NAV_HOLDER MANAGER before=0x… state=real          # real manager registered (the goal)
NAC_NAV_HOLDER MANAGER state=real                      # (same line, loose grep)
NAC_NAV_PERS_STORE get key=DeviceSpecificAESKey len=16 rc=16
NAC_NAV_PERS_STORE set key=DeviceSpecificAESKey len=16 rc=0
NAC_NAV_PERS_KEY fd04_rc=1
NAC_NAV_PERS_GATE site=0x3823a178 this=0x… rc=1 first=1
NAC_NAV_PERS_GATE this_bad=1 reason=not_module_object vptr=0x… this=0x…
```

**Fail-closed reads:**

* `fd04_rc=0` ⇒ the store leg failed (should be impossible with the Null store;
  if seen, the registry is not resolving — log `#1`/`#2`, not the manager).
* `rc=16` on `#1` is **not expected from the shipped Null store** (it returns −1).
  Seeing 16 means something *else* answered, which is itself the discovery.
* `this_bad=1` on `#5` tells us whether the manager fixture was used as a real
  object — i.e. whether the §2.2 (A) shape defect is the one to fix.
* `lock_fail=1` on a `pthread_mutex_lock` exit code (non-zero, not a fault) would
  instead implicate the mutex *contents* (EINVAL/EDEADLK) — a different fix.

### Part 2 — the minimal contract-faithful fixture (candidate, **UNVERIFIED**)

The change to `emulator-rt/guest-src/nac_nav_holder_bind.c` that this analysis
implies. **None of it is built, packed or run.** It is what the code says a
faithful stand-in must look like:

* **Do not** use one `return 0` stub for all 24 words.
* Word `+0x00` = vptr. Word `+0x04` = second base vptr (the class inherits more than
  once — the ctor writes four vptrs at `this+0x00/+0x34/+0x3c/+0x44`). A fixture
  that only fills `+0x00` leaves `+0x34/+0x3c/+0x44` zero, so *any* call through
  those sub-objects faults. **Fill all four with the fixture vptr.**
* **`+0x08` (register observer) must STORE, not return**: `*(void**)(self+0x08) = r1; return 0;`
  — under AAPCS this is a void-ish call; the ctor does not test `r0` afterwards
  (`0x3819d6b8` is followed directly by epilogue bookkeeping, no `cmp r0,#0`).
* **Give the fixture a real mutex at `+0x38`**: `pthread_mutex_init(self+0x38, 0)`
  and reserve at least `+0x38..+0x58` for it. Without this, any use of the fixture
  as `this` reproduces the observed `pthread_mutex_lock` SIGSEGV (§2.2).
* **`+0x0c..+0x14` = dtor/dtor/dtor**: `return r0;` and never `free()` self, so a
  later `delete` cannot corrupt the heap.
* **`+0x18` and later = 0** so a stray virtual call is an obvious null-fault
  instead of silently returning 0.
* Keep the fixture **out of the `this` role** wherever possible: if the function at
  `0x3823a144` receives the manager, the run should log it (`#5`) and **refuse to
  bind** rather than proceed (`NAC_NAV_PERS_GATE this_bad=1`).

The rationale, stated once: reaching `0x3823a178` with a *live* `this` cannot
legitimately produce the string throw unless the object reported nothing new;
and reaching `0x3823a168` at all means the mutex address was bad. Both are
object-shape problems, which `#5` (and the mutex init above) name directly.

---

## 7. Corrected model of the nav blocker (replaces §4/§6.3 of the prior note)

| Step | What happens | Evidence |
|---|---|---|
| 1 | `CActiveUserProfileManager` ctor `0x3819d50c` builds its members, then calls `FUN_3824fd04` | disassembly above |
| 2 | `FUN_3824fd04` reads the **Null** store (the only shipped impl) ⇒ `get=−1` ⇒ random key ⇒ `set=0` ⇒ **returns 0** | §4.3 + §4.1 |
| 3 | `0x3819d5e0 cmp r0,#0 / beq 0x3819d810` ⇒ **throws `Could not obtain device specific encryption key!`** | `0x3819d5e4` |
| 4 | the throw is caught at `0x3819d750` (`cmp r1,#1`) → `__cxa_begin_catch` → logs "storing personal data is not available" → allocates a **fallback** 56-byte manager at `0x3819d788` and installs it at `this+0x4c` | `0x3819d758..0x3819d804` |
| 5 | the manager handle is set to a **degraded** object, so the offboard holder stays as it was; the *unbound* run then dies at `0x38f8b2cc` | prior note §3.2 |
| 6 | the **bound-fixture** run dies earlier, at `0x3823a168`: a bad mutex address in the `this` role (§2.2) | §2.2 |

**This means there are two independent blockers and the earlier note merged
them:** the AES-key path legitimately *fails* on stock firmware (step 2–3), and
the fallback manager is *deliberately degraded* (step 4). A fixture that returns
`16` from `get()` would skip straight to `0x3824fde8` (`[g+0x30]=1`) and return
**1** — which is the *only* way to make the ctor take its non-throwing path — but
that is a **fabricated service value**, so it must be labelled exactly that in any
run: `UNVERIFIED stand-in; not the shipped Null store's behaviour`.

---

## 8. What this package did **not** settle (no-claim, with next discriminator)

| # | Open question | Why it stayed open | Next discriminator |
|---|---|---|---|
| U1a | Which exact object `this` is at `0x3823a144` | `0x3823a144` has **no** `BL` caller and **no** literal/data reference anywhere in the file (full scan of every 4-byte word, both `+0` and `+1` encodings, and no `R_ARM_RELATIVE` to it in the first 3 reloc pages). It is reached only through a vtable slot built by an initialiser this package did not locate. | Slot-4 run, log `#5` (`this`, its vptr, map region). |
| U1b | Whether `FUN_3823a020` returns 1 or 0 on the observed run | static only; the flag lives at `this+0x1c` and the pollable object at `*(this+0x18)`, of an object whose identity is U1a | same run, marker `NAC_NAV_PERS_GATE rc=…`, and one repeat call to show the latch flips. |
| U2b | Whether the *degraded* fallback manager (step 4) is enough for the holder | requires a run | after U1a/U1b, grep for `NAC_NAV_HOLDER MANAGER state=real` vs `state=null` **before** the bind. |
| U4 | `org.genivi.profile_mgmt_ctrl` / personal-network DB once registration works | out of scope of this ctor (§5) | later package, once `MANAGER state=real` is observed. |

**Explicit no-claim:** this package makes **no** claim that any nav screen can be
produced, that the profile manager can be made *real* rather than *degraded*, or
that `installable` is anything other than `false`.

---

## 9. Safety / integrity

| item | value |
|---|---|
| QEMU runs from this package | **none** (offline package) |
| shipped firmware writes | none (read-only `open(...,'rb')` + `objdump -d`) |
| shipped QML / binary bytes edited | none |
| `vehicle_tested` / `installable` / `installability_verified` | `false` / `false` / `false` |
| REA decompilation claimed | **no** (provider unavailable; `objdump` only) |

---

## Appendix — reproduction (host-only, read-only, ~5 s)

```sh
cd /Users/marko/Documents/peugeot
FW=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
W="$FW/usr/lib/navkit/libNavKit.NDS.so"

shasum -a 256 "$W"
# ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e

# --- §2: the fault site and the real gate -------------------------------------
objdump -d --start-address=0x3823a144 --stop-address=0x3823a2f4 --no-show-raw-insn "$W"
#   0x3823a168  cmp r0,#0   / 0x3823a16c bne 0x3823a2b8 (__throw_system_error)
#   0x3823a174  bl  0x3823a020 / 0x3823a178 cmp r0,#0 / 0x3823a17c bne 0x3823a220

objdump -d --start-address=0x3823a020 --stop-address=0x3823a054 --no-show-raw-insn "$W"
objdump -d --start-address=0x38239638 --stop-address=0x38239690 --no-show-raw-insn "$W"

# --- §4: the store ABI --------------------------------------------------------
# C++ vtable of CNullConfidentialValueStore (vaddr 0x3a43ecd0)
python3 - "$W" <<'PY'
import struct,sys
d=open(sys.argv[1],'rb').read(); base=0x37970000
rd=lambda a: struct.unpack_from('<I',d,a-base)[0]
for i in range(7): print('+0x%02x'%(4*i), hex(rd(0x3a43ecd0+4*i)))
PY
#   +0x10 -> 0x3822740c = "mov r0,#0; bx lr"      (set  -> 0)
#   +0x14 -> 0x38227414 = "mvn r0,#0; bx lr"      (get  -> -1)
objdump -d --start-address=0x3822740c --stop-address=0x3822741c --no-show-raw-insn "$W"

# --- §4.1: who implements it (exhaustive) -------------------------------------
grep -rla 'ConfidentialValueStore' "$FW/usr"
#   4 files; all register ConcreteServiceHolder<…, CNullConfidentialValueStore>

# --- §5: the ctor is in-memory only -------------------------------------------
objdump -d --start-address=0x3819d50c --stop-address=0x3819d6d4 --no-show-raw-insn "$W"
objdump -d --start-address=0x38c9d134 --stop-address=0x38c9d1e4 --no-show-raw-insn "$W"

# --- literal-pool helper (objdump annotations here are +8-biased) -------------
python3 - "$W" <<'PY'
import struct,sys
d=open(sys.argv[1],'rb').read(); base=0x37970000
rd=lambda a: struct.unpack_from('<I',d,a-base)[0]
def target(annotated):           # annotated == "@ 0x…" from objdump
    return (annotated + 8 + rd(annotated)) & 0xffffffff
for a in (0x3823a2ec,0x3823a2f0,0x3823a2f4,0x3823a2f8,0x3823a2fc):
    print(hex(a),'->',hex(target(a)))
# 0x3823a2ec -> 0x3a493b48  (PAL chunk)   0x3823a2f0 -> 0x3823c998
# 0x3823a2f4 -> 0x3a428ae8   0x3823a2f8 -> 0x3a447f98   0x3823a2fc -> 0x38239b70
PY

# --- calibration: string vaddrs used above ------------------------------------
python3 - "$W" <<'PY'
import sys
d=open(sys.argv[1],'rb').read(); base=0x37970000
for s in (b'DeviceSpecificAESKey',
          b'PN7NNavKit11NAdaptation23IConfidentialValueStoreE',
          b'Could not obtain device specific encryption key!'):
    print(hex(base+d.find(s)), s[:48])
PY
#   0x39f7c348 / 0x39f78d08 / 0x39f722fc
```
