# B8 master-startup pin — AFW loader fault, `NAC_AFW_INIT` contract, and the `org.ovip.uifwk` gate

**Worker:** `zeron/orch-b8-rea-terra` · **Date:** 2026-12-06
· **Mode:** offline, read-only firmware; no QEMU, no `prepare_rt` build, no workers.
**Honesty:** `vehicle_tested=false`, `installable=false`. Nothing here is a runtime
pass. The shipped firmware bytes were not modified.

**One sentence:** the `0x9eac` crash is the emulator shim’s `RTLD_NEXT=-2`
killing AFW, and the master’s permanent “no `org.ovip.uifwk`” state is a
no-retry AND gate waiting for a one-shot ProfileManagement user-change and an
NSM session-sync reply; the roughly-half behaviour is the provider race that
loses one of those one-shot events, not a random master fault.

---

## Verdict (up front)

1. **The `ld-2.18.so+0x9eac` fault is real and is caused by the in-tree AFW
   preload shim, not by the shipped `ApplicationFwkCore`.** `0x9eac` is
   `_dl_lookup_symbol_x+0x94`; the failing handle is `(void *)-2`, and `do_sym`
   turns it into `handle + 0x1d0 = 0x1ce`, which `_dl_lookup_symbol_x`
   dereferences. The only in-tree producer is `emulator-rt/guest-src/nac_afw_init.c`
   before its `RTLD_NEXT` fix. The **tracked prebuilt**
   `emulator-rt/guest/libNacAfwInit.so` is still the pre-fix artifact and still
   passes `-2`; a rebuild is mandatory before any runtime verdict.

2. **`NAC_AFW_INIT` on main `f3665a8` now has the right contract**:
   unset/`""`/`1`/`default`/`on`/`yes`/`true` → load the eight default
   libraries; `0`/`off`/`no`/`false` → disabled; an absolute-path list → custom;
   anything else → log and fall back to the default list. `hmi-start.sh` still
   only passes `1` when `NAC_RT_AFW_NATIVE=1`; the default lane passes `0`.
   The contract is therefore **correct but not the default**, and the tracked
   `.so` does not implement it yet.

3. **The master does not register `org.ovip.uifwk` from `main`.** It registers it
   only from `CUIFwkMasterProcess::sltHMIMasterInitialized` (master VMA
   `0xf6a0`), which is connected to `HMIMaster::sgnHMIMasterInitialized`.
   That signal is emitted by `HMIMaster::notifyHMIMasterInitialized`
   (`libHMIMasterLib.so.1.0.0`, module offset `0x41a08`) only when all three
   bytes at `HMIMaster+0xf5`, `+0xf6`, `+0xf7` satisfy
   `[0xf7] == 0 && [0xf5] != 0 && [0xf6] != 0`. There is **no retry timer and
   no re-emit** after `[0xf7]` is set.

4. **What makes roughly half of boots never own `org.ovip.uifwk`:** the master's
   init is a two-input AND gate fed by **one-shot provider events**:
   * `[0xf5]` — a `ProfileManagement.notifyClient(op=1)` user-change event;
   * `[0xf6]` — a successful NSM `GetSessionState` reply.

   Both are delivered through QtDBus and are never replayed. In the default
   **hmi** lane the ProfileManagement provider is the real `ApplicationFwkCore`
   (the mock has no hmi call site, and even if called it returns
   `NAC_RT_PROFILE_MOCK_AFW_REAL` when `NAC_RT_AEC_DEBUG=0`), and AFW
   survival/extension activation is the race. In **app/combined** lanes the
   provider is `libNacProfileMock.so`, which stores **one** `client_id` and
   sends **one** `op=1`/`op=2` sequence; any other process that registers with
   the mock can overwrite the target, and later registrants never get a notify.
   Either way the master stays alive in `QGuiApplication::exec()` with no
   `RequestName` — exactly the B8 shape (`owned=0`, master present, no request).
   The current B8 probe lane is **hmi/native**, so the AFW/AFW-activation
   mechanism is primary there; the combined lane’s mock-single-client mechanism
   is a separate, equally concrete way to starve the same gate.

5. **Concrete fix hypothesis:** make the ProfileManagement provider
   deterministic and multi-client, and make the AFW shim safe to enable:
   rebuild `libNacAfwInit.so` with `RTLD_NEXT=-1`; exercise the default list with
   `NAC_RT_AFW_NATIVE=1` (and `NAC_AFW_INIT_CTOR=0` for the first A/B); fix
   `libNacProfileMock.so` to keep a `(sender, clientId)` table and emit
   `notifyClient` per client; start that multi-client mock as a bounded
   **fallback** in hmi/native lanes when the real AFW does not own
   `com.ovip.afw.ProfileManagement`.

---

## 1. Artifacts and hashes

Firmware root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`
(the owner’s read-only tree; all hashes re-computed for this note).

| Artifact | Path (under rootfs root) | SHA-256 |
|---|---|---|
| Master binary | `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` |
| `libHMIMasterLib` | `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` |
| User-switch plugin | `usr/lib/ovip/AppFwk/Core/libUserSwitchDetection.so` | `733c713d446e578e38886563831f43f0252c48dfaa9e01e7be9fdb6d50809b55` |
| Real ProfileManager extension | `usr/lib/ovip/AppFwk/Core/private/Extensions/libProfileManager.so` | `5b194abd30c5beea89b421876eae8e669c6e65ea72d5598891e082a5b17adfa8` |
| AFW | `usr/bin/ovip/AppFwk/ApplicationFwkCore` | `bf2fa668b9d8c6e11648b64551a01dc5bf37e921807f2c34fc430430958a0013` |
| Qt5DBus | `usr/lib/libQt5DBus.so.5.5.0` | `b5e0a376e8897f8f77371286448f4f1d5c48cd3341107aa025257af129a2894a` |
| Loader | `lib/ld-2.18.so` | `410c348cc9fe79d0d85ee826711a6497b7d72850d6056f1dbd2d1b0c9654ca70` |
| libc | `lib/libc-2.18.so` | `dfe6371966bc0cb94fdf1531943e423279235743aa670bba7fbfc41a661316cc` |
| libdl | `lib/libdl-2.18.so` | `c3d38f4b7f2a27a27df040cdceaf0cb2341ea7f8b994b792e2db0a6e6b7fbc54` |
| NSM | `usr/bin/NodeStateManager` | `83fd97c0fb1fded87c95ded4938814b8d22ee056b18baba4e98516526c839ce9` |
| NSM state machine | `usr/lib/libNodeStateMachine.so` | `41eb9c22884dfe3bbcfd7da675b7cbb6b1c6076fab5838e3c0357d4769c1e8d9` |

Tracked emulator artifacts (this worktree, not firmware):

| Artifact | SHA-256 | Note |
|---|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319` | **pre-fix**, still `-2` |
| `emulator-rt/guest/libNacProfileMock.so` | `049a9b2e70ae363a2c3b09675a00ea689a55d92da7b47b6438b6e36cd7ff0979` | single-client mock |
| `emulator-rt/guest/libNacStreamBridge.so` | `72c01f282218e34cbd59d69057fdc0d947e8d3a9630acc5e281eff667b5dab45` | carries the DBus trace interposer |

The eight default AFW extensions (all under
`usr/lib/ovip/AppFwk/Core/private/Extensions/`) are listed in
`emulator-rt/guest-src/nac_afw_init.c:116-126`; `libProfileManager.so` is
**entry 6 of 8**. The relevant five hashes:

| Default-list entry | SHA-256 |
|---|---|
| `libPersistenceAccessManagement.so` | `9cf791e1627b44ec24e994ea5f747be2140613319c6a37f840953b5f017e7623` |
| `libDatabaseAccessManagement.so` | `b5f03a34f66f5d10bbb867f4fffe3f86aa39b43383f1837f9f8fbd53f5b0aba2` |
| `libAEC.so` | `9935e7e20561771a4dd6697604ae71e978a6316e83582c90aa70f83ad6cf3991` |
| `libContentBrokerManager.so` | `428a0ea27cb09ef080afcc8161551116b51b606e0194544a49ba94420a8fd6d9` |
| `libProfileManager.so` | `5b194abd30c5beea89b421876eae8e669c6e65ea72d5598891e082a5b17adfa8` |

---

## 2. The `ld-2.18.so+0x9eac` fault, pinned

### 2.1 Faulting function and instruction

`ld-2.18.so` has no `.eh_frame`; its unwind table is `.ARM.exidx`. The entry at
exidx slot `0x34f5eb80` covers **`0x34f49e18 … 0x34f4ae5c`**. The faulting
address is inside that range:

```
ld VMA 0x34f49e18  function start (_dl_lookup_symbol_x, inferred from its
                   dl-lookup.c / _dl_lookup_symbol_x / "symbol lookup error"
                   string group; the function is stripped)
ld VMA 0x34f49ea8  ldr r4, [r11, #-0x68]     ; 4th argument = handle
ld VMA 0x34f49eac  e594c000  ldr r12, [r4]   ; <-- fault, r4 = 0x1ce
ld VMA 0x34f49eb0  e35c0000  cmp r12, #0
```

`[r11,#-0x68]` is written exactly once, at `0x34f49e30`:
`e50b3068 str r3, [r11, #-0x68]` — i.e. the 4th argument `r3` of
`_dl_lookup_symbol_x` is the pointer that is dereferenced.

### 2.2 Why the 4th argument is `0x1ce`

The caller is libc’s `do_sym` (the function symbolised by the build as
`__libc_dlclose`; base `0x34f70000`):

```
libc VMA 0x35074dd8  e3760001  cmn r6, #1        ; handle == -1 (RTLD_NEXT)?
libc VMA 0x35074ddc  0a000023  beq 0x35074e70    ; only -1 gets the NEXT path
libc VMA 0x35074de0  ...                          ; generic: handle is a link_map*
libc VMA 0x35074df0  e2863e1d  add r3, r6, #0x1d0
libc VMA 0x35074e14  e12fff36  blx r6            ; call _rtld_global_ro+0x158
libc VMA 0x35074e18  e1a04000  mov r4, r0        ; crash LR
```

With `r6 = 0xFFFFFFFE` (`(void *)-2`), `r3 = 0x1ce`. `_dl_lookup_symbol_x`
stores `0x1ce` in `[r11,#-0x68]` and executes `ldr r12,[r4]` at `0x9eac`;
the fault address is `0x1ce`. That is exactly the recorded
`NAC_RT_CRASH sig=11 pc=34f49eac … fault=000001ce`, with LR
`0x35074e18 = libc+0x104e18`.

`RTLD_NEXT` in this glibc is **`-1`**, not `-2`: `do_sym` special-cases
`handle == 0` and `handle == -1` (`cmn r6,#1`); every other value is treated as
a `struct link_map *`.

### 2.3 The producer is the in-tree shim, and the tracked binary is stale

`emulator-rt/guest-src/nac_afw_init.c:76` now has:

```c
#define RTLD_NEXT   ((void *)-1l)
```

and the four pass-through hooks resolve their originals only after
`run_registration`:

| Hook | Tracked `.so` symbol / address | Old `-2` encoding |
|---|---|---|
| `QCoreApplication::exec` | `_ZN16QCoreApplication4execEv` @ `0x10ce0` | `e3e00001 mvn r0,#1` @ `0x10d04` |
| `QEventLoop::exec(QFlags<…>)` | `_ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE` @ `0x10fb0` | `mvn r0,#1` @ `0x10fdc` |
| `QCoreApplication::processEvents(flags)` | `…13processEventsE6QFlags…` @ `0x11028` | `mvn r0,#1` @ `0x11050` |
| `QCoreApplication::processEvents(flags,int)` | `…13processEventsE6QFlags…i` @ `0x11090` | `mvn r0,#1` @ `0x110bc` |

`mvn r0,#1` computes `~1 = 0xFFFFFFFE = -2`. The tracked
`libNacAfwInit.so` (`535bdc57…`) is therefore **pre-fix**; the source and
`tests/test_afw_init.py` are fixed, but the runtime image is not until
`prepare_rt` rebuilds it. A boot that still reports `fault=000001ce` after the
source fix is running the stale artifact, not a failed fix.

The master does **not** preload this shim (`hmi-start.sh` gives it only to
`/usr/bin/ovip/AppFwk/ApplicationFwkCore`), and the master executable imports
no `dlsym`/`dlopen`/`dlerror` at all (`nm -D --undefined-only`). The fault is
ApplicationFwkCore’s process, not the master’s.

### 2.4 Why this kills the master’s init downstream

The dead process is the **ProfileManagement provider** in the hmi/native lane.
When AFW dies at its first event-loop call, `com.ovip.afw.ProfileManagement`
has no owner (or loses its owner), the master’s QSF `ProfileManagerConsumer`
never receives `notifyClient`, `HMIMaster+0xf5` never becomes 1, and
`notifyHMIMasterInitialized` never emits `sgnHMIMasterInitialized`. The master
stays alive in `exec()` and never calls `RequestName("org.ovip.uifwk")`.

### 2.5 Relationship to the prior audit

This re-verifies the loader claims in
`notes/re/b8-rtld-next-audit-2026-12-06.md` independently (hash, exidx range,
instruction bytes, libc handle arithmetic) and agrees with its central
correction: the `0x9eac` crash is **ApplicationFwkCore’s**, not the master’s.
The prior audit correctly left “does fixing AFW make the master own the name?”
as no-claim. This note answers that by pinning the master’s own gate (§4) and
the ProfileManagement input that feeds it (§5); it does not claim a runtime
fix.

---

## 3. The `NAC_AFW_INIT` contract on main `f3665a8`

`emulator-rt/guest-src/nac_afw_init_env.h` classifies the value:

| Value | Mode |
|---|---|
| unset / `""` / `1` / `default` / `on` / `yes` / `true` | `NAC_AFW_INIT_DEFAULT` — load the eight default libs |
| `0` / `off` / `no` / `false` | `NAC_AFW_INIT_DISABLED` — do not load |
| starts with `/` | `NAC_AFW_INIT_CUSTOM` — colon-separated absolute paths |
| anything else | `NAC_AFW_INIT_INVALID` — log `NAC_AFW_INIT_BAD_VALUE`, fall back to default |

`hmi-start.sh` computes `nac_afw_init_env=1` and then forces `0` unless
`NAC_RT_AFW_NATIVE=1` (`hmi-start.sh:819-827`). The stock/default lane therefore
still runs with `NAC_AFW_INIT=0`; only an explicit native run exercises the
default list.

`tests/test_afw_init.py` pins the important properties:

* the shim’s `RTLD_NEXT` is exactly `-1`;
* every `RTLD_NEXT` definition under `emulator-rt/guest-src/` is `-1`;
* no hard-coded `dlsym((void *)-2, …)`;
* `NAC_AFW_INIT=1` takes the default-list branch and never `dlopen("1")`;
* the eight default paths are absolute and in dependency order.

**Gaps that matter for the next runtime test:**

1. **Stale tracked `.so`.** As above, `535bdc57…` still encodes `-2`. Rebuild
   and record the new `libNacAfwInit.so` sha256 before interpreting any boot.
2. **The default list is not the default lane.** `NAC_RT_AFW_NATIVE=1` is
   required. e1/e2 did set it in e2, but e2’s runtime still called
   `dlopen("1")` because the parser fix had not reached the image; the default
   list was never exercised.
3. **Constructor timing.** `run_registration` is the shim’s constructor
   (`nac_afw_init.c`, `__attribute__((constructor))`). That runs before the AFW
   process constructs `QCoreApplication`. The eight extensions include
   DBus-registering plugins (`libProfileManager.so` →
   `CProfileManagerWrapper::registerProfileManagementService`), so loading and
   instantiating them before Qt’s application object is a risk the parser fix
   does not address. `NAC_AFW_INIT_CTOR=0` already exists as an escape hatch:
   it skips the ctor and lets the first `QEventLoop::exec`/`processEvents` hook
   run the same list **after** `QCoreApplication` exists.
4. **Loading is not activation.** `init_one` calls `qt_plugin_instance` and the
   `REG_FNS` metatype helpers; it does **not** call the extension’s
   `CProfileManager::onStart`. `registerProfileManagementService` is reached
   from `CProfileManager::onStart` → `startWrapper` signal, not from
   `qt_plugin_instance` alone. The default list may make the plugin object
   exist without making the bus name owned; the next run must check
   `NameHasOwner com.ovip.afw.ProfileManagement`, not only
   `NAC_AFW_INIT_LIB i=6/8`.

---

## 4. The master’s `org.ovip.uifwk` gate, pinned

### 4.1 Call chain (master executable, ET_EXEC at 0x8000)

| VMA | Function | Role |
|---|---|---|
| `0xefa0` | `CUIFwkMasterProcess::main` wrapper | constructs `QGuiApplication` and `CUIFwkMasterProcess` |
| `0x10270` | `CUIFwkMasterProcess::run` | constructs `HMIMaster` and `HMILc`; installs the init-signal connect; calls `FUN_0001360c` (NSM client setup) |
| `0x1360c` | `HMILc` setup | constructs `NSMWrapper` (`FUN_0001be8c`) and calls `NSMWrapper::startNSMClient` |
| `0x1ed34` | `NSMWrapper::startNSMClient` | sync `GetNodeState`; registers `/shutdownclient` + `org.ovip.uifwk.hmilc`; async `RegisterSession` ×2 |
| `0x1d8f0` | `NSMWrapper::sltSessionRegistered` | on `RegisterSession` success, issues `GetSessionState("ProductLcSession",1)` and `GetSessionState("DiagnosisSessionType",1)` |
| `0x1a3a0` | `NSMWrapper::sltGetSessionState` | parses the two replies; on `NsmErrorStatus == 1` emits `sgnNSMSyncFinished(true)`; on any other status logs and returns **without** the signal |
| `0xf6a0` | `CUIFwkMasterProcess::sltHMIMasterInitialized` | `QDBusConnection::registerObject(/Public/Broker)` + `registerService` + `sd_notify(READY=1)`; the name observed on the bus after this slot is `org.ovip.uifwk` (the bare literal is not in the binary; `org.ovip.uifwk.hmilc` and `.shutdownclient` are the literals used by `NSMWrapper`) |

The connect from `HMIMaster::sgnHMIMasterInitialized` to
`CUIFwkMasterProcess::sltHMIMasterInitialized` is installed in `FUN_00010270`
immediately after the `HMIMaster` constructor and `HMILc` construction, before
`FUN_0001360c` (the NSM client start) and before `QGuiApplication::exec`.

### 4.2 The flags (libHMIMasterLib module base 0x37720000)

| Byte | Meaning | Written by | Read by |
|---|---|---|---|
| `HMIMaster+0xf5` | `hmiMasterInitialized` / user change detected | `HMIMaster::onUserChangeDetected` @ module `0x41c9c` (VMA `0x37761c9c`): `strb` at `0x37761ed4`, notify call at `0x37761ed8` | `notifyHMIMasterInitialized` |
| `HMIMaster+0xf6` | `nsmSyncFinished` | `HMIMaster::sltNSMSyncFinished(bool)` @ module `0x41c4c` (VMA `0x37761c4c`) | `notifyHMIMasterInitialized` |
| `HMIMaster+0xf7` | `initialized` latch | `notifyHMIMasterInitialized` after the emit | `notifyHMIMasterInitialized` |

`notifyHMIMasterInitialized` (module `0x41a08`, VMA `0x37761a08`) decompiles to:

```c
if (this[0xf7] == 0 && this[0xf5] != 0 && this[0xf6] != 0) {
    emit sgnHMIMasterInitialized(this);
    this[0xf7] = 1;                 // set after the emit, unconditionally
}
```

There is no timer, no reconnect and no second emit after `[0xf7]` is set.
`onUserChangeDetected` sets `[0xf5] = 1` and calls notify;
`sltNSMSyncFinished` sets `[0xf6] = 1` and calls notify. Whichever event
arrives second completes the gate. If either event is lost, the master never
registers and stays in `QGuiApplication::exec()`.

`HMIMaster::sltNSMSyncFinished` is connected to `HMILc::sgnNSMSyncFinished`
in `FUN_00010270`; `HMILc` forwards `NSMWrapper::sgnNSMSyncFinished`. The
master’s two `GetSessionState` calls are the only producers of that signal
in the master executable (`sltGetSessionState` has the single
`sgnNSMSyncFinished(this,true)` call; the error branch has none).

### 4.3 What a B8 boot looks like in this model

The master has already done all pre-registration work visible on the bus:

* `GetNodeState` (sync, NSM);
* `RequestName org.ovip.uifwk.hmilc` and `RegisterShutdownClient`;
* `RegisterSession` ×2;
* `registerMe` to `com.ovip.afw.ProfileManagement`;
* `GetSessionState` ×2;
* then **no** `RequestName org.ovip.uifwk`.

The most consistent reading is that `[0xf6]` is satisfied (ProductLcSession is
a default NSM session) and `[0xf5]` is missing. The master is not blocked in a
syscall; it is sitting in its normal event loop with the gate open on one side
only.

The alternative (`[0xf5]` set, `[0xf6]` missing) is possible if both
`GetSessionState` replies fail (e.g. the NSM session table is not ready), but
the default `ProductLcSession` makes that less likely; the next observation
below distinguishes the two.

---

## 5. ProfileManagement: the one-shot input and the ~half

### 5.1 The shipped plugin and the real service

`libUserSwitchDetection.so` (sha `733c713d…`) contains
`ProfileManagerConsumer`:

| Function | Module offset | Behaviour |
|---|---|---|
| `ProfileManagerConsumer::registerClient(const qint64&, QObject*)` | `0x169e8` | builds a clientId string from the qint64 (`QString("%1").arg(...)`), connects the `notifyClient(QString,int,int,int)` signal on the system bus, then calls `monitorSeatForUserChange(0)` |
| `ProfileManagerConsumer::monitorSeatForUserChange(int)` | `0x16508` | async `createMethodCall(ProfileManagement, …, "registerMe")` with the clientId and seat |
| `ProfileManagerConsumer::onNotifyClient(QString,int,int,int)` | `0x16414` | **filters by `param_2 == this+0x2c` (the local clientId)**; op 1 → `detectedUser`, op 2 → `synchronizedUser`, op 0 → `stop` |

The real extension is multi-client: `libProfileManager.so` (sha
`5b194abd…`) exports `CProfileManagerWrapper::registerMe(QString,int)` at
`0x10b94`, `CProfileManagerWrapper::notifyClient(QString,int,int,int)` at
`0x173cc`, `CProfileManagerWrapper::onClientDisconnected(QString)` at
`0xd1b0`, and a static `CProfileManagerWrapper::sClientStates` at `0x259f4`.
`registerMe` obtains the caller’s unique bus name with
`QDBusContext::message().service()` and tracks it in that table; the service
can notify each client separately. `registerProfileManagementService` at
`0xc018` owns `com.ovip.afw.ProfileManagement` (object path
`/com/ovip/afw/ProfileManagement/ProfileManagementService`), but it is called
from `CProfileManager::onStart` → `startWrapper`, not from
`qt_plugin_instance`.

### 5.2 The emulator mock is single-client

`emulator-rt/guest-src/nac_profile_mock.c` deliberately implements only the
surface the master’s plugin needs, but it collapses the client table:

```c
static char client_id[128];          // one client only
static int  have_client;
...
if (cstreq(member, "registerMe")) {
    ... parse cid ...
    copy client_id <- cid;           // overwrites any previous client
    have_client = 1;
}
...
if (have_client && notified == 0 && ticks >= 15) {
    send_notify(conn, 1, user);      // uses the *current* client_id
    notified = 1;
} else if (have_client && notified == 1 && ticks >= 45) {
    send_notify(conn, 2, user);
    notified = 2;
}
```

(`nac_profile_mock.c:81`, `:145-155`, `:207-216`; tracked binary sha
`049a9b2e…`.) There is no `dbus_message_get_sender`, no per-client list and no
reset/replay when a new client registers. Consequences:

* If two processes register, the **last registration before the 1.5 s tick**
  becomes the notify target; the first client never receives `op=1`.
* After `notified` reaches 2, a later registrant never receives any notify at
  all.
* `NAC_MASTER_MOCK_OWNER` only checks that the *name* is owned; it cannot see
  which client the mock will notify.

On a combined/AEC-debug boot the sidebar apps start before the master and can
register with the mock first; the master then registers second. Whether the
master or an app is the mock’s current client at the notify tick is a startup
race — the static shape of “roughly half”.

### 5.3 Lane matrix

| Lane | AFW | ProfileManagement provider | Master input risk |
|---|---|---|---|
| default `hmi` | real `ApplicationFwkCore`, `NAC_RT_AFW_NATIVE=0` | real AFW; `start_profile_mock` has no hmi call site, and returns `NAC_RT_PROFILE_MOCK_AFW_REAL` when `NAC_RT_AEC_DEBUG=0` | AFW dies or its `libProfileManager` extension is not activated → no `[0xf5]` |
| `app`/`combined` (`NAC_RT_AEC_DEBUG=1`) | real AFW skipped; AEC debug reply owns `com.ovip.afw.ApplicationExecutionControl` | `libNacProfileMock.so` | single-client/last-registrant race → no `[0xf5]` |
| native AFW (`NAC_RT_AFW_NATIVE=1`) | real AFW + shim default list | real AFW (mock skipped when AEC_DEBUG=0) | AFW loader/`QDBusMessage` fault; ProfileManager `onStart` not proven |

The hmi- and native-AFW rows are why the `ld-2.18.so+0x9eac` and
`NAC_AFW_INIT` questions are part of B8: the AFW is the `[0xf5]` producer.

---

## 6. The second AFW fault: `QDBusMessage::service()+0x8`

In e1/e2 the AFW was dead before the master start (`NAC_MASTER_CENSUS …
appfwk=` empty), and the framework log carried:

```
NAC_RT_CRASH sig=11 pc=3637d858 lr=36376c50 sp=… fault=0000000b
  pc_sym=_ZNK12QDBusMessage7serviceEv+0x8 in /usr/lib/libQt5DBus.so.5
  LR sym=_ZN22QDBusConnectionPrivate18sendWithReplyAsyncERK12QDBusMessageP7QObjectPKcS6_i+0x94
```

With `libQt5DBus` base `0x36340000`:

* `QDBusMessage::service()` symbol VMA `0x3637d850` → module offset **`0x3d850`**;
* crash PC `0x3637d858` → `service()+0x8`;
* `sendWithReplyAsync` VMA `0x36376bbc` → module offset **`0x36bbc`**;
* LR `0x36376c50` → `sendWithReplyAsync+0x94`.

At `service()+0x8` the instructions are:

```
0x3d850  ldr r3, [r1]        ; r1 = this (QDBusMessage*), r3 = d_ptr
0x3d854  ldr r3, [r3, #4]    ; d_ptr->service (QString), r3 = QString d
0x3d858  ldr r2, [r3]        ; <-- fault, r3 = 0xb
```

`fault=0xb` means the message’s `service` QString private pointer was `0xb`:
the `QDBusMessage` was used before it was constructed (or was overwritten).

This is **not explained by the `-2` loader bug** (the old parser’s
`dlopen("1")` failed in e2, so the default list did not run). Both e1 and e2
had `NAC_RT_DBUS_TRACE=1`, which preloads `libNacStreamBridge.so` into AFW and
the master; the bridge’s `QDBusMessage::createMethodCall` interposer is the only
non-stock code on that exact path. Its ARM ABI review is correct (hidden sret
in `r0`, service/path/interface in `r1-r3`, method at `[sp]`), but its fallback
is:

```c
if (!real) real = dlsym(NEXT, "_ZN12QDBusMessage16createMethodCall…");
...
if (real) return real(out, service, path, iface, method);
return 0;                      // sret object left unconstructed
```

If `dlsym(RTLD_NEXT, …)` ever returns null in that process, the caller gets an
unconstructed `QDBusMessage`, and the next `service()` call is exactly this
fault. This is a **hypothesis**, not a proof: the bridge may simply make a
pre-existing stock fault visible. The discriminating test is a native/AFW boot
with `NAC_RT_DBUS_TRACE=0`; if the fault disappears, it is a diagnostic
artifact, not stock AFW.

---

## 7. Concrete fix hypothesis

### P0 — make the AFW lane honest

1. **Rebuild `libNacAfwInit.so`** from main (`RTLD_NEXT=-1`, parser contract)
   and record the new sha256 in the run evidence. The current tracked
   `535bdc57…` is pre-fix and must not be used for a verdict.
2. **First A/B:** `NAC_RT_AFW_NATIVE=1`, `NAC_AFW_INIT=1`,
   `NAC_AFW_INIT_CTOR=0`, `NAC_RT_DBUS_TRACE=0`. This loads the default list
   from the first event-loop hook, after `QCoreApplication` exists, and removes
   the trace bridge. Pass criteria: AFW alive at the master verdict;
   `NAC_AFW_INIT_LIB i=1..8` and `NAC_AFW_INIT_END libs=8`;
   `NameHasOwner com.ovip.afw.ProfileManagement` true; then the master’s
   `RequestName org.ovip.uifwk`.
3. If AFW still dies at `QDBusMessage::service()+0x8` with the bridge off,
   keep the same run but `NAC_AFW_INIT=0`: if it survives, the default-list
   constructor/timing is the trigger; if it still dies, the remaining fault is
   independent of the shim and needs its own trace.

### P0/P1 — make the ProfileManagement provider deterministic

1. **Fix the mock to be multi-client** (emulator-side, no firmware edit):
   * `dbus_message_get_sender(msg)` on `registerMe`;
   * keep a table `(sender, clientId, seat)`;
   * on each new registration, schedule `op=1` (and later `op=2`) for **that**
     client, unicast to its sender (or broadcast with that client’s id);
   * never overwrite another client’s entry; do not gate on one global
     `notified`.
2. **Start the multi-client mock as a bounded fallback in hmi/native lanes**
   when `com.ovip.afw.ProfileManagement` is still unowned after the AFW start
   window. The current `start_profile_mock` intentionally returns
   `NAC_RT_PROFILE_MOCK_AFW_REAL` when `NAC_RT_AEC_DEBUG=0`; that is the right
   default only if the real AFW’s `libProfileManager` actually reaches
   `onStart`.
3. If the real AFW path is preferred, add a guest probe (or a read-only
   interposer) that logs `CProfileManagerWrapper::registerProfileManagementService`
   and `CProfileManager::onStart` returns; do not assume `qt_plugin_instance`
   is enough.

### P2 — workaround only

A preload shim could wrap `HMIMaster::notifyHMIMasterInitialized` and re-emit
when `[0xf5] & [0xf6]` are set but `[0xf7]` is already 1 and
`org.ovip.uifwk` is not owned. That hides the lost-provider event and should
not be the primary fix; it is useful only as a bounded diagnostic to prove the
gate model.

---

## 8. Observations vs inferences vs no-claim

**Observations**

* `ld-2.18.so` function range `0x34f49e18-0x34f4ae5c`; faulting instruction
  `e594c000` at `0x34f49eac`; libc `add r3,r6,#0x1d0` at `0x35074df0`;
  `-2` ⇒ `0x1ce`; fault address `0x1ce`.
* The tracked `libNacAfwInit.so` sha `535bdc57…` encodes `mvn r0,#1` (`-2`) at
  `0x10d04/0x10fdc/0x11050/0x110bc`; the source is `-1`.
* The master executable imports no `dlsym`/`dlopen`/`dlerror`; the shim is
  preloaded only into `ApplicationFwkCore`.
* `NAC_AFW_INIT` header and `hmi-start.sh` have the documented enable/default
  contract; the tracked binary does not implement it.
* `notifyHMIMasterInitialized` emits only on `[0xf7]==0 && [0xf5] && [0xf6]`,
  then sets `[0xf7]=1`; no retry.
* `sltGetSessionState` calls `sgnNSMSyncFinished(true)` only in the
  `NsmErrorStatus == 1` branch.
* The mock has one `client_id` and one `notified` sequence; the real
  `CProfileManagerWrapper` has `sClientStates`, `onClientDisconnected` and a
  per-client `notifyClient`.
* e1/e2 AFW-dead census lines and the `QDBusMessage::service()+0x8` crash
  occurred in runs with `NAC_RT_DBUS_TRACE=1`.

**Inferences**

* The `-2` shim is the cause of the `0x9eac` AFW crash; the master’s stall is
  downstream of the missing ProfileManagement user-change, not the loader
  fault itself.
* The `~half` is a provider/one-shot race (AFW activation in hmi, mock
  last-registrant in combined), not a random hardware or QEMU fault.
* The `QDBusMessage::service()` fault is likely the trace bridge’s unresolved
  `real` fallback, but that is not proven.

**No-claim**

* No runtime pass, no B8 elimination, no AFW-liveness proof with the fixed
  shim.
* The mock multi-client race is static; it needs the `/tmp/nac-profile-mock.log`
  correlation below.
* The exact 50 % figure is the board’s; this note explains a mechanism, not a
  measured rate.
* `vehicle_tested=false`, `installable=false`; no firmware byte was edited.

---

## 9. The one discriminating observation for the qemu-eval worker

Do **not** run another blind retry. Capture, in one gated boot:

1. the rebuilt shim sha256 and the runtime image sha256;
2. `NAC_AFW_INIT_LIB i=1..8` / `NAC_AFW_INIT_END libs=8` and AFW liveness at
   the master verdict;
3. `NameHasOwner com.ovip.afw.ProfileManagement` at master start;
4. `/tmp/nac-profile-mock.log` (or the hmi AFW DLT equivalent) with
   `NAC_MOCK_PROFILE_REGISTER client=…` and
   `NAC_MOCK_PROFILE_NOTIFY op=1 client=…`;
5. the master’s own DLT/log line
   `HMIMaster::notifyHMIMasterInitialized: hmiMasterInitialized = … userChangeDetected = … nsmSyncFinished = …`
   (the shipped debug line), or an equivalent read-only interposer;
6. `NAC_MASTER_WAIT owned=…` and whether a `RequestName` for
   `org.ovip.uifwk` appears.

Decision table:

| Observation | Verdict |
|---|---|
| AFW alive, `ProfileManagement` owned, `NOTIFY client` == master’s register client, `userChangeDetected=true`, `RequestName` appears | AFW path fixed; B8 closes for that lane |
| AFW alive, `userChangeDetected=false`, `nsmSyncFinished=true` | **`[0xf5]` lost** — ProfileManagement client/notify race is the cause |
| AFW alive, `userChangeDetected=true`, `nsmSyncFinished=false` | **`[0xf6]` lost** — NSM `GetSessionState` error path; inspect the NSM reply codes |
| `NOTIFY client` ≠ master’s register client | mock single-client race proven; apply the multi-client fix |
| AFW dead with `pc=34f49eac` | old shim in the image; check the shim sha256, not the source |
| AFW dead with `pc=3637d858` and `DBUS_TRACE=0` | second AFW fault is stock/independent; trace `QDBusMessage` construction |
| AFW dead with `pc=3637d858` and only `DBUS_TRACE=1` | trace-bridge artifact; rerun with the bridge off |

---

## 10. Board correction suggestions (lead-owned; not edited here)

* `notes/STATUS-2026-11-29.md` §7.22 / the current startup row should say the
  **tracked** `libNacAfwInit.so` is still pre-fix; e1/e2 therefore cannot
  validate the `RTLD_NEXT` source fix.
* The B8 description should distinguish the **loader fault** (AFW process) from
  the **master ownership gate** (two one-shot provider events). The loader
  fault is one way to starve the gate; it is not the gate.
* The startup row should record that `NAC_RT_AFW_NATIVE=1` and a rebuilt shim
  are prerequisites for the next native-AFW observation, and that the real
  AFW’s `libProfileManager` must reach `CProfileManager::onStart` for
  `com.ovip.afw.ProfileManagement` to be owned.

---

## Tooling note

Static bytes and instructions were read with GNU/LLVM `objdump`; decompilation
used Ghidra 12.1.4 headless in a temporary project (read-only import, no target
execution). REA’s connected Ghidra provider refused 12.1.4 as older than its
12.2 floor, so the REA MCP was used for its target-free parsers
(`inspect_native_initializers`, `inspect_elf_dependencies`) and the Ghidra
decompiler was driven directly; no REA tool was needed for the final claims.
No QEMU, no `prepare_rt`, no worker, and no firmware byte was touched.
