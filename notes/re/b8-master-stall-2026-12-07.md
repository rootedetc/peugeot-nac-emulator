# B8 root cause — who owns the `[0xf5]`/`[0xf6]` gate, why AFW-native variant A does not cover it, and the two opt-in shims that measure it

**Lane:** `zeron/fleet-b8-rootcause` (worktree `fleet-b8-rootcause`).
**Mode:** OFFLINE ONLY — RE (`objdump`/`capstone`, sha256-pinned) + shim design
and offline build/test. **No QEMU was started**, no gate lock, no `prepare_rt`
build, no firmware/QML/binary byte edited.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing below is a runtime pass. Every shim is
**UNVERIFIED in the guest** until the lead's gated A/B run produces the markers
in §7. The trampoline arithmetic is verified **by execution in Unicorn** (§5.3,
`tests/test_master_gate_probe.py`), which is *not* the QEMU guest.

**One sentence:** the master's `org.ovip.uifwk` gate is fed by exactly three
byte-writers inside `libHMIMasterLib.so.1.0.0` (`[0xf5]` ←
`HMIMaster::onUserChangeDetected`, `[0xf6]` ← `HMIMaster::sltNSMSyncFinished`,
`[0xf7]` ← `notifyHMIMasterInitialized` itself), `[0xf5]` is reached only
through the QSF plugin `ProfileManagerConsumer::onNotifyClient` of
`libUserSwitchDetection.so`, and the emulator's single-client ProfileManagement
stub can silently aim or consume that one `notifyClient` under another
process's id — which is a mechanism for the ~half rate that AFW-native variant A
does not touch, because variant A only changes who loads AFW, not who receives
`notifyClient`.

---

## 0. Verdict card

| # | claim | status | pin |
|---|---|---|---|
| **C1** | The gate emits only when `[0xf7]==0 && [0xf5]!=0 && [0xf6]!=0`, then sets `[0xf7]=1` unconditionally; **no retry, no timer** | **proven** (instructions read) | `libHMIMasterLib.so.1.0.0` `0af842e0…`, fn `0x37761a08`, branch `0x37761b54–0x37761b64`, latch `strb r5,[r4,#0xf7]` @ `0x37761bf4`, emit call `bl 0x3775a634` @ `0x37761bf0` |
| **C2** | `[0xf5]` has exactly **one** writer in the whole library: `HMIMaster::onUserChangeDetected`, byte `strb r5,[r4,#0xf5]` @ `0x37761ed4` | **proven** (exhaustive `strb`/`str` sweep of `.text`/`.plt`/`.init`) | writer set is exactly `{0xf5×1, 0xf6×1, 0xf7×2}` — see §2.2 |
| **C3** | `HMIMaster::onUserChangeDetected` has **no caller inside the library**; it is an exported slot (`STB_GLOBAL STT_FUNC`) referenced only from `_ZTV9HMIMaster` (`0x377f0430`, slot at `0x377f047c`) | **proven** | `.rel.dyn` `0x377f047c → _ZN9HMIMaster20onUserChangeDetected…`; `libHMIMasterLib` has **zero** `bl` sites to it |
| **C4** | The only producer of that slot is the **QSF plugin** `ProfileManagerConsumer` in `libUserSwitchDetection.so`, from `onNotifyClient` op`==1` → `detectedUser` → `userSwitchDetected` | **proven** (dispatch read) | `libUserSwitchDetection.so` `733c713d…`: `onNotifyClient` `0x6414`, op compare `0x6458–0x646c`, `detectedUser` `0x6094` (`bl …userSwitchDetected@plt` @ `0x6180`) |
| **C5** | That slot **drops any `notifyClient` whose first argument is not its own client id**, and the client id is the `QString::number(qint64)` of the id passed to `registerClient` | **proven** | `onNotifyClient`: `mov r0,r1; add r1,r5,#44; bl QString::operator==` @ `0x6434–0x644c`, `beq` @ `0x6454`; `registerClient` `0x69e8` → `QString::arg(y…)` @ `0x6a88` |
| **C6** | The consumer **never looks at the D-Bus sender**: neither `dbus_message_get_sender` nor `dlopen`/`dlsym` is imported by the plugin | **proven** | no `.rel.plt`/`.rel.dyn` entry for `dbus_message_get_sender`, `dlsym`, `dlopen` in `libUserSwitchDetection.so` |
| **C7** | The emulator's ProfileManagement stub is **single-client**: one `client_id`, one `notified` counter, one `op=1`, one `op=2`, never replayed | **proven** (source + tracked binary) | `emulator-rt/guest-src/nac_profile_mock.c`: `static char client_id[128]` (overwritten on every `registerMe`), `if (have_client && notified == 0 && ticks >= 15)` / `notified == 1 && ticks >= 45` |
| **C8** | AFW-native variant A (`f3665a8`, 10/10 owned) changes **who loads the AFW extension list**, not who receives `notifyClient`; in the witness/AEC-debug lane the real AFW is **not started at all** | **proven** (code path) | `hmi-start.sh`: `nac_aec_debug=1` for `combined`/`app` when `NAC_RT_AEC_DEBUG=1` ⇒ `NAC_RT_AFW_SKIPPED`; `start_profile_mock` returns `NAC_RT_PROFILE_MOCK_AFW_REAL` only when `NAC_RT_AEC_DEBUG=0` |
| **C9** | In the **stall** shape the master *does* reach `registerMe`, and a `notifyClient` is known to have been emitted **before** a later `registerMe` | **observed** | stall traces (run7/8/8-a2, hw-app-5): `method=registerMe`=1, `confirm`=0; `evidence/cloud-20261125-settings2/console-stuck-master-wait.log:542-544` shows `NOTIFY op=1`, `NOTIFY op=2`, then `REGISTER client=1` |
| **C10** | `confirm` is the **master's own** `ProfileManagerConsumer` outgoing call (so its absence is a *consequence* of the missing notify, not a missing service) | **observed, high confidence** | string `"when calling confirm"` (`0xa538`) next to `registerMe` (`0xa65c`)/`unregisterMe` (`0xa444`) in **`libUserSwitchDetection.so`**, the plugin that loads inside the master; `confirm@plt` is used only by the master-side plugin |

**No-claim:** no shim of this package has run in a guest; the `[0xf5]`-vs-`[0xf6]`
split of any *specific* historical stall has not been measured (the observer in
§5 is what measures it); the ~50 % rate is the board's figure and is not
re-measured here.

---

## 1. Artifacts and hashes (re-computed for this note)

Read-only firmware root `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

| Artifact | SHA-256 | role |
|---|---|---|
| `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` | **owns the gate** (`notifyHMIMasterInitialized`, the two producers) |
| `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` | consumer of the signal (`sltHMIMasterInitialized` `0xf6a0`, `registerObject` @ `0xf7a8`, `registerService` @ `0xf88c`) |
| `usr/lib/ovip/AppFwk/Core/libUserSwitchDetection.so` | `733c713d446e578e38886563831f43f0252c48dfaa9e01e7be9fdb6d50809b55` | QSF plugin: `registerMe` → **the only slot that can set `[0xf5]`** |
| `usr/lib/ovip/AppFwk/Core/libBaseClasses.so` | `dab54fea958d3856cea7b1965cdeee392ebeaff533b7aded17b4265141dd6570` | `ApplicationLifecyclePrivate::loadUserSwitchDetection` (QSF lookup of `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` v`1.1`) |
| `usr/lib/ovip/AppFwk/Core/private/Extensions/libProfileManager.so` | `5b194abd30c5beea89b421876eae8e669c6e65ea72d5598891e082a5b17adfa8` | the **real** multi-client provider (`sClientStates`, per-client `notifyClient`) |
| `usr/bin/ovip/AppFwk/ApplicationFwkCore` | `bf2fa668b9d8c6e11648b64551a01dc5bf37e921807f2c34fc430430958a0013` | the process that would host `libProfileManager` |

Disassembly was produced with `/usr/bin/objdump -d` (Apple LLVM 21) and
cross-checked with `capstone 5.0.7` from the repo venv. **Both agree on every
word quoted below.** (Capstone's linear sweep desynchronises mid-`.text`;
objdump follows `.ARM.exidx` and is authoritative for the addresses quoted.)

---

## 2. The gate, pinned at instruction level

### 2.1 The decision

`HMIMaster::notifyHMIMasterInitialized` (`0x37761a08`, ARM, **not** Thumb):

```
0x37761a08  ldr  r3,[pc,#0x200]      ; pool 0x8f7b8
0x37761a0c  ldr  r2,[pc,#0x200]      ; pool 0x16d8
0x37761a10  add  r3,pc,r3            ; → 0x377f0f3c (GOT)
0x37761a14  ldr  ip,[pc,#0x1fc]      ; pool 0x70d5c
...
0x37761a80  ldrb lr,[r4,#0xf7]       ; f7  (this = r4)
0x37761ab0  bne  0x37761b98          ; if f7 != 0 → skip "initialized =" text
0x37761ac4  ldrb lr,[r4,#0xf5]       ; f5
0x37761b08  ldrb lr,[r4,#0xf6]       ; f6
0x37761b3c  mov  r0,r5
0x37761b40  bl   0x3775cd88          ; (qDebug flush before the branch)
0x37761b44  ldrb r6,[r4,#0xf7]
0x37761b48  cmp  r6,#0
0x37761b4c  bne  0x37761b68          ; f7 != 0  → return
0x37761b50  ldrb r0,[r4,#0xf5]
0x37761b54  cmp  r0,#0
0x37761b58  beq  0x37761b68          ; f5 == 0  → return
0x37761b5c  ldrb r1,[r4,#0xf6]
0x37761b60  cmp  r1,#0
0x37761b64  bne  0x37761ba4          ; -> EMIT
0x37761b68  ... return
0x37761ba4  ...                      ; build/emit sgnHMIMasterInitialized
0x37761bf0  bl   0x3775a634          ; emit  (sgnHMIMasterInitialized)
0x37761bf4  strb r5,[r4,#0xf7]       ; latch f7 = 1  (unconditional)
```

So: **`emit := (!f7 && f5 && f6)`, then `f7 = 1` always.** There is no timer,
no re-arm, no second emit path. This is the B8 model of
`notes/re/b8-master-startup-pin-2026-12-06.md` §4, re-verified here at the
instruction level and extended with the writer set (§2.2).

### 2.2 The writer set — exhaustive

Sweeping every `strb`/`str` in `.text`, `.plt` and `.init` of the pinned
library for displacement `0xf5/0xf6/0xf7`:

| site | instruction | meaning |
|---|---|---|
| `0x37766240` | `strb r10,[r4,#0xf5]` (`r10=0`) | `HMIMaster` **constructor** initialises it |
| `0x37766244` | `strb r10,[r4,#0xf6]` (`r10=0`) | constructor |
| `0x37766254` | `strb r10,[r4,#0xf7]` (`r10=0`) | constructor |
| `0x37761ed4` | `strb r5,[r4,#0xf5]` (`r5=1`) | **`HMIMaster::onUserChangeDetected`** `0x37761c9c` — the only `[0xf5]=1` |
| `0x37761c68` | `strb r2,[r0,#0xf6]` (`r2=1`) | **`HMIMaster::sltNSMSyncFinished(bool)`** `0x37761c4c` — the only `[0xf6]=1` |
| `0x37761bf4` | `strb r5,[r4,#0xf7]` (`r5=1`) | inside the gate itself |

`onUserChangeDetected` sets `[0xf5]` at `0x37761ed4` and calls
`notifyHMIMasterInitialized` **two instructions later** (`bl` @ `0x37761ed8`) —
i.e. the producer notifies the gate itself, so producer ordering cannot lose
the emit *for that reason*; it can only lose it by never running.

`sltNSMSyncFinished(bool)` ignores its argument and sets `[0xf6]` at
`0x37761c68` before tail-calling the gate (`b 0x3775c2d8` @ `0x37761c8c`).
**It writes `[0xf6]` on every call, whatever the value.** The "only
`sgnNSMSyncFinished(true)`" refinement of the older B8 pin
(`sltGetSessionState` `0x1a3a0` emits the Lc signal on `NsmErrorStatus == 1`) is
therefore about `HMILc`, not about this byte: an explicit `false` still sets it.

### 2.3 Who can call `onUserChangeDetected` — the chain

| step | artifact | evidence |
|---|---|---|
| 1 | `ApplicationLifecyclePrivate::loadUserSwitchDetection` | `libBaseClasses.so` `0x36c28f6c`: `ServiceManager` + `QServiceFilter::setInterface("com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface", "1.1")` (strings `0x36c2dfd4`, `0x36c2e014`) |
| 2 | that plugin is `libUserSwitchDetection.so`; it registers with ProfileManagement | `ProfileManagerConsumer::registerClient` `0x69e8`: builds the id, connects `notifyClient(QString,int,int,int)` (`0x6b14` `QDBusConnection::connect`), then `monitorSeatForUserChange` |
| 3 | ProfileManagement answers with a signal | `notifyClient` on `com.ovip.afw.ProfileManagement` / `/com/ovip/afw/ProfileManagement/ProfileManagementService` / `…ProfileManagementServiceInterface` (strings `0xa38c`, `0xa858`, `0xa894`) |
| 4 | the plugin filters on **its own client id** | `onNotifyClient` `0x6414`: `QString::operator==(msgClientId, this+44)` @ `0x6444–0x644c`; **`beq` @ `0x6454` → non-matching ids are dropped silently** |
| 5 | op dispatch | `r6==1 → detectedUser(seat,user)` @ `0x6488`; `r6==2 → synchronizedUser` @ `0x64d4`; `r6==0 → stop` @ `0x64b0` |
| 6 | `detectedUser` raises the local signal | `0x6180 bl …userSwitchDetected@plt` |
| 7 | `UserSwitchDetectionService` (same .so, `IUSerSwitchDetection`) delivers to the master, which reaches `HMIMaster::onUserChangeDetected` through its vtable slot | `0x377f047c` (`.rel.dyn`) → `[0xf5]=1` @ `0x37761ed4` |
| 8 | `[0xf6]`: `NSMWrapper::sltGetSessionState` → `HMILc` → `HMIMaster::sltNSMSyncFinished` (connected in `FUN_00010270`) | B8 pin §4.1/§4.2, re-checked: `HMIMaster::sltNSMSyncFinished` is imported by the master (`.rel.dyn 0x32d1c`) |

**The id is positional.** `registerClient` builds it with
`QString::arg(qint64)`, so the usual ids are one character: `"1"`. Seat and user
are the *second* and *third* elements of the payload — they are not used by the
filter. The D-Bus **sender is never inspected** (C6), so a sender-first
signature such as `(si i i)` would be silently dropped by this consumer.

---

## 3. What "confirm=0" means

The stall traces (run7, run8, run8-a2, hw-app-5) all cut at the same place:

```
GetNodeState → RequestName(org.ovip.uifwk.hmilc) → RegisterShutdownClient
→ RegisterSession ×2 → registerMe(ProfileManagement) → GetSessionState ×2
→ SetSessionState → [stall]
```

`confirm` is **not** a missing service and **not** a call the master fails to
make; it is the master-side `ProfileManagerConsumer`'s own acknowledgment,
sent only from `confirmUserDetection()` (`0x4bcc` — it is the function that
`b`ranches to `…userDetectionConfirmation@plt` at `0x4c04`), reached from
`detectedUser`. Therefore:

> **`registerMe` present + `confirm` absent ⇒ the plugin registered but no
> `notifyClient` with a matching client id and `op==1` reached it.**

That is precisely the gate input `[0xf5]`. In the same traces `[0xf6]`'s
producer ran (`GetSessionState ×2` before the cut, and the arg-ignoring write at
`0x37761c68`), so the **observed** stall shape is `[0xf5]`-starved. Whether a
given stalled boot was `[0xf5]`- or `[0xf6]`-starved is **not** measured today;
§5's observer is what makes it measurable per boot.

**Why the notify can be lost — the two single-client failure modes (C7):**

1. **Redirected.** The stub's `client_id` is overwritten by *any* later
   `registerMe`; if another process (an HMI/AEK client, a sidebar app's own
   `UserSwitchDetection` plugin, a re-registration) registers between the
   master's `registerMe` and the ~1.5 s tick, `notifyClient` is aimed at the
   **other** id and the master's `onNotifyClient` drops it at `0x6454`.
2. **Already spent.** After `notified` reaches 2, the stub never notifies again
   — a client that registers later gets **nothing**. The preserved evidence
   `evidence/cloud-20261125-settings2/console-stuck-master-wait.log:542-544`
   shows exactly this shape (`NOTIFY op=1`, `NOTIFY op=2`, then `REGISTER`), in
   a session whose `org.ovip.uifwk` was not owned.

---

## 4. Why AFW-native variant A does not cover it

Variant A (`f3665a8`, rebuilt `libNacAfwInit.so` `d0245bdd…`, 10/10 owned) made
the AFW process survive and load its eight extensions, one of which
(`libProfileManager.so`) is the **real** multi-client provider. That is the
right fix **for the lane where the real AFW runs** (default `hmi` lane,
`NAC_RT_AEC_DEBUG=0`). It cannot cover the stalling witness lanes, for three
independent, code-level reasons:

1. **The real AFW is not running there.** In `combined`/`app` with
   `NAC_RT_AEC_DEBUG=1`, `hmi-start.sh` arms the debug AEC reply service and
   prints `NAC_RT_AFW_SKIPPED (AEC debug service owns the name;
   NAC_RT_AEC_DEBUG=1)`. Further evidence that the AFW process is absent or
   transient at master start: `NAC_MASTER_CENSUS` reports an **empty**
   `appfwk=` field in **42 of the 55** census lines recorded under `evidence/`
   (reproduce: `grep -rh NAC_MASTER_CENSUS evidence/ | sed 's/.*appfwk=//' |
   tr -d '\r' | cut -c1-6 | sort | uniq -c`). Nothing in variant A starts a
   provider in that lane — `start_profile_mock` explicitly returns
   `NAC_RT_PROFILE_MOCK_AFW_REAL` *only* when `NAC_RT_AEC_DEBUG=0`.
2. **Different gate.** Variant A's subject is the loader fault
   (`ld-2.18.so+0x9eac`, `RTLD_NEXT=-2`) and the AFW extension list. The gate in
   §2 is inside `libHMIMasterLib`, keyed on three bytes written by the master's
   own slots; nothing in the AFW loader path writes them. A fixed AFW changes
   *who could* call `registerMe`/`notifyClient`, not *whether the one
   `notifyClient` reaches the right id*.
3. **Loading is not activation** (B8 pin §3 gap 4). Even if AFW is alive,
   `com.ovip.afw.ProfileManagement` is only owned after
   `CProfileManager::onStart` → `startWrapper` →
   `registerProfileManagementService`; `qt_plugin_instance` alone does not own
   it. Variant A proves the extensions load (`NAC_AFW_INIT_LIB i=1..8`), not
   that the AFW took the name before the master's `registerMe`.

**Conclusion:** variant A and the stall are two different gates that share one
victim. The 10/10 result is correct and does not contradict the ~half-rate
stall; it rules out the loader fault as *the* B8 cause in the lane where AFW
runs.

---

## 5. The two shims (opt-in, default OFF, both built and tested offline here)

Design rules held: emulator-side only, under `emulator-rt/guest-src/`, no
shipped byte edited, every marker says what it is, nothing runs unless its
`NAC_RT_*` knob is `1`.

### 5.1 `libNacMasterGateProbe.so` — the *measurement* (this is the B8 answer)

`emulator-rt/guest-src/nac_master_gate_probe.c`,
`build_master_gate_probe.sh` (built here: **6552 bytes**, zero exported
symbols).

* Loaded into `UIFwkMasterProcess` only, through the **existing** opt-in path
  `NAC_MASTER_PRELOAD` (`hmi-start.sh` `master_preload_env`, guarded by
  `NAC_MASTER_GUARD=1` + `start_master_native`).
* Finds the live library base from `/proc/self/maps` (first `r-xp` mapping of
  `libHMIMasterLib`), verifies **8 pinned instruction words**, then redirects
  the first word of `notifyHMIMasterInitialized` into a trampoline.
* The trampoline logs, reads-only, then hands `r2/r3/ip` to `fn+16` **exactly**
  as the shipped prologue would (§5.3 proves this by execution).
* It **never** writes `[0xf5]/[0xf6]/[0xf7]`, never emits the signal, never
  owns a name, never answers a D-Bus call. A `strb` into those displacements is
  rejected by a test that disassembles the **built** `.so`.

Markers (per call of the gate):

```
NAC_MASTER_GATE_READY pid=… base=0x37720000 off=0x41a08 mode=lib
NAC_MASTER_GATE_OPCODES ok=1 n=8/8
NAC_MASTER_GATE_ARMED stub=0x… fn=0x37761a08 r3=0x377f0f3c
NAC_MASTER_GATE_BEGIN n=1 pid=… t=…
NAC_MASTER_GATE_THIS this=0x… f5=0 f6=1 f7=0 f95=… f250=… f4d2=… state=waiting_f5
NAC_MASTER_GATE_PATCH_REFUSED reason=<no_maps|byte_mismatch|install rc=…>
```

`state` is derived from the printed bytes: `fired` (about to emit),
`waiting_f5` (**`[0xf5]` lost** — the ProfileManagement notify), `waiting_f6`
(**`[0xf6]` lost** — the NSM session sync), `waiting_both`, `latch_held`
(gate already consumed). **This is the discriminator the board has been missing:**
one stall boot now names which half of the AND was lost, in the master's own
log, with no inference.

Note: the master's *shipped* debug line `HMIMaster::notifyHMIMasterInitialized:
… userChangeDetected = … nsmSyncFinished = …` exists as a string
(`0x377d2e58/0x377d2e80/0x377d2e98/0x377d2eb0`) but is **0 hits in every
evidence console** we hold — it does not reach the guard log. The observer
substitutes for exactly that line.

### 5.2 `libNacProfileProviderMulti.so` — the *candidate fix*

`emulator-rt/guest-src/nac_profile_provider_multi.c`,
`build_profile_provider_multi.sh` (built here: **9608 bytes**), started by the
new opt-in hook `emulator-rt/guest/services.d/45-profile-provider-multi.sh`
(`NAC_RT_PROFILE_PROVIDER_MULTI=1`).

What it does differently from `libNacProfileMock.so` (C7):

| | single-client stub | this provider |
|---|---|---|
| client table | one `client_id` | `(id, seat, sender)` × 8 |
| schedule | one `op=1` @~1.5 s, one `op=2` @~4.5 s, **global** | **per client**, anchored to that client's own `registerMe` |
| late registrant | gets nothing forever | gets its own pair |
| second registrant before the tick | steals the target | both are notified with their own ids |

It is a **labelled stand-in** (`standin=1` in `NAC_PROFILE_MULTI_READY`), owns
`com.ovip.afw.ProfileManagement` (and the `…ProfileManagementService` sibling
alias, as the stub does), answers `registerMe`/`unregisterMe` with an empty
success reply, and refuses (`NAC_PROFILE_MULTI_NAME_BUSY`) when the real AFW
already owns the name. It never touches the master, never writes persistence,
never owns `org.ovip.uifwk`.

Markers: `NAC_PROFILE_MULTI_{READY,NAME_OWNED,NAME_BUSY,REGISTER,DUP,NOTIFY,
UNREGISTER}` in `/tmp/nac-profile-multi.log`.

**Why this is a *candidate*, not a proven fix:** it can only help if the lost
input is `[0xf5]` (§3 says the observed shape is, but no boot has been measured
with §5.1). If a stall shows `state=waiting_f6`, this shim is irrelevant and the
NSM session-sync leg is the target.

### 5.3 The trampoline, proven by execution (not by argument)

`tests/test_master_gate_probe.py` (5 tests) builds the shipped prologue **and**
the exact instruction sequence the C shim emits, runs both paths in a Unicorn
ARM32 CPU, and asserts the register state at `fn+16` is identical:

```
unpatched: r2=0x16d8 r3=0x377f0f3c ip=0x70d5c r4=0x3abc0000 sp=… stored=0x5a5a0000
patched  : r2=0x16d8 r3=0x377f0f3c ip=0x70d5c r4=0x3abc0000 sp=… stored=0x5a5a0000
           probe_this=0x3abc0000            → EQUIVALENT
```

The test also decodes the pinned library (so a firmware change fails loudly),
and disassembles the **built** `.so` to prove no store into `0xf5/0xf6/0xf7`.
This caught two real design bugs during the work:
* the literal pool address of the third `ldr` is `fn+20+0x1fc`, **not**
  `fn+16+0x1fc` (an off-by-one-instruction would have fed `ip` a wrong word);
* a 24-bit ARM `b` reaches only ±32 MiB, so an unreachable stub must be
  **refused** (`install() → -4`), not patched in.

`python3 -m unittest tests.test_master_gate_probe` → **5/5 OK** (with the built
`.so` present, the object-code test runs instead of skipping).

---

## 6. What the lead must wire (not done here — other workers own those files)

The shims are inert until these one-line plumbing changes are in the image.
They are listed, not applied, because `tools/qemu_rt3.py`, `hmi-start.sh` and
the mock-forwarding prefix are shared files and were mid-flight this wave.

| # | file | change | why |
|---|---|---|---|
| **P1** | `tools/qemu_rt3.py` | add `'MASTER_GATE'` to the `NAC_RT_*` forward list (§ the `'MASTER_SVC_WAIT_SECS'` line) and `'PROFILE_MULTI_OP1_MS'`, `'PROFILE_MULTI_OP2_MS'`, `'PROFILE_MULTI_USER'` | without the forward the knob never reaches the guest — the exact class of bug that made run7/8 inert (`notes/exttemp-run9-2026-12-07.md` §1.2/§3) |
| **P2** | `tools/prepare_rt.py` + `tools/qemu_rt3.py` payload list | build `build_master_gate_probe.sh` and `build_profile_provider_multi.sh` into the initrd (`/tmp/nac/libNacMasterGateProbe.so`, `/tmp/nac/libNacProfileProviderMulti.so`) | they are not in the image otherwise |
| **P3** | the run line | control: `NAC_MASTER_GUARD=1 NAC_MASTER_PRELOAD=/tmp/nac/libNacMasterGateProbe.so NAC_RT_MASTER_GATE=1`; shim arm adds `NAC_RT_PROFILE_PROVIDER_MULTI=1 NAC_RT_PROFILE_MOCK=0` | gate observer is independent of the provider experiment |
| **P4** | note (not a code change) | the single-client stub's log `/tmp/nac-profile-mock.log` is **not** preserved in any evidence; a witness that copies it (like it already copies `/tmp/nac-hmi-master.log`) would have made the 2026-11-25 observation routine | evidence gap |

**A trap to know:** in `NAC_RT_AEC_DEBUG=1` lanes the master is started by the
**same** `start_master_guarded` → `start_master_native` path, so `P3` works
there; in a lane where `NAC_MASTER_GUARD=0` is set, `NAC_MASTER_PRELOAD` is
**silently ignored** (`master_preload_env` is only called from
`start_master_native`). The verify run must show
`NAC_MASTER_PRELOAD path=…` **and** `NAC_MASTER_GATE_READY` in the master log.

---

## 7. The A/B plan and the exact accept markers

All runs: witness lane, one at a time, `NAC_QEMU_SLOTS=10
NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M`,
`SIX_EVIDENCE=/tmp/b8-<arm>-<n>`. **No run is claimed by this note.**

### A/B (3 boots per arm is the minimum to say anything about a ~half rate)

| arm | knobs added to the lane baseline | question |
|---|---|---|
| **C** (control) | `NAC_RT_MASTER_GATE=1`, `NAC_MASTER_PRELOAD=…/libNacMasterGateProbe.so` | *which input is lost* (measure-only; **must not** change the rate) |
| **S** (shim) | C + `NAC_RT_PROFILE_PROVIDER_MULTI=1 NAC_RT_PROFILE_MOCK=0` | does a deterministic multi-client `[0xf5]` remove the stall? |

Run C ×3 first. If all three own (`owned=1`), the lane is not stalling and S
proves nothing that boot — repeat until a stall is observed in C, *then* run S.
If C stalls, its `NAC_MASTER_GATE_THIS … state=` line already answers §3 for
that boot.

### Accept / reject markers (verbatim greps)

```sh
R=/tmp/b8-<arm>-<n>; L=$R/console-final-end.log; M=/tmp/b8-<arm>-<n>/master-stderr.attempt1.log
# 1. observer armed (else the arm measured NOTHING - stop)
grep -a 'NAC_MASTER_PRELOAD path=' "$L"
grep -aE 'NAC_MASTER_GATE_(READY|OPCODES|ARMED)' "$L" "$M"
grep -ac 'NAC_MASTER_GATE_PATCH_REFUSED' "$L" "$M"     # must be 0

# 2. the gate verdict for the boot
grep -a 'NAC_MASTER_GATE_THIS' "$L" "$M"
#   owned  boot -> state=fired     (and NAC_MASTER_WAIT owned=1)
#   stall  boot -> state=waiting_f5  => [0xf5] lost  (ProfileManagement notify)
#              or state=waiting_f6  => [0xf6] lost  (NSM session sync)
#              or state=waiting_both
#   no line at all + owned=1 -> the gate never ran; different problem, say so

# 3. the provider arm only
grep -aE 'NAC_PROFILE_MULTI_(READY|NAME_OWNED|REGISTER|NOTIFY)' "$L" /tmp/nac-profile-multi.log
#   accept the shim as ENGAGED: NAME_OWNED + >=1 REGISTER + >=1 NOTIFY op=1
#   NOTIFY client == REGISTER client for every master-side client

# 4. outcome (existing markers, unchanged)
grep -aE 'NAC_MASTER_(START|WAIT|START_FAILED)' "$L"   # owned=1 vs START_FAILED
```

**Decision table (fill in; do not pre-claim):**

| C arm | S arm | reading |
|---|---|---|
| all `owned=1` | n/a | lane was healthy; **no statement** about the shim; repeat |
| stall, `waiting_f5` | `owned=1` ×3 | multi-client `[0xf5]` **is** the B8 cause for this lane |
| stall, `waiting_f5` | still stalls, `waiting_f5` | the notify reaches the plugin but not `[0xf5]` ⇒ next: user-switch **service** leg (§2.3 step 7), not the provider |
| stall, `waiting_f6` | any | the provider is irrelevant; the NSM session-sync leg is the target |
| stall, no `NAC_MASTER_GATE_*` in master log | n/a | observer never loaded (P1–P3); arm is **inert**, rerun |

---

## 8. What this package did vs did not do

**Done (offline):**
* re-pinned the gate at instruction level in `libHMIMasterLib.so.1.0.0`
  (`0af842e0…`) and proved the **writer set** is exactly
  `{f5×1, f6×1, f7×2}` plus the constructor (§2.2);
* pinned the **only** producer chain of `[0xf5]` to the QSF plugin
  `ProfileManagerConsumer` of `libUserSwitchDetection.so` (`733c713d…`),
  including its **positional client-id filter** (`0x6454`) and the fact that it
  never reads the sender (§2.3);
* showed `confirm` is the master-side plugin's own ack, so `confirm=0` means
  "registered, never notified" — not a missing service (§3);
* showed why AFW-native variant A cannot cover it in the AEC-debug lanes
  (`NAC_RT_AFW_SKIPPED`, `appfwk=` empty in 42/52 consoles) (§4);
* designed, **built and offline-tested** two opt-in shims and their hooks
  (§5), including a Unicorn execution test of the trampoline arithmetic that
  caught two real bugs;
* listed the exact plumbing the lead must add (§6) and the exact A/B plan,
  markers and decision table (§7).

**Not done / no-claim:**
* **No QEMU, no run, no frame, no D-Bus reply.** Every shim verdict is
  UNVERIFIED until §7 produces its markers.
* The `[0xf5]` vs `[0xf6]` split of any **historical** stall is not claimed;
  §5.1 measures it going forward.
* The ~50 % rate is the board's figure; this package adds no measurement.
* The rest of `HMIMaster::onUserChangeDetected` (the calls to
  `CUnitsLanguage::onUserChangeDetected`, `CLanguageMaster::onUserChangeDetected`,
  `AmbianceManager::onCurrentUserChanged`, `CWidgetSettingsManager`,
  `ApplicationLifecycle::confirmUserChange`) is **not** analysed here.
* `NAC_MASTER_PRELOAD` is inert when `NAC_MASTER_GUARD=0`; not changed.
* P1–P4 (§6) are **not applied** — they touch shared files other workers own.

**Honesty restated:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware, QML or shipped binary byte was
edited; both shims are emulator-side, opt-in, documented.
