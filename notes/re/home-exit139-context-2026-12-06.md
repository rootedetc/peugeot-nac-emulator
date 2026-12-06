# HOME post-emit `exit 139` — execution context, fault candidates, and the one-boot PC/LR capture (2026-12-06)

**Lane:** `zeron/orch-re-home-139ctx` (W23) · **Scope:** offline static RE of the shipped
44.07.33.32 rootfs + review of W1's committed run evidence. **No QEMU was started by this
lane** (no gate slot, no `prepare_rt`, no runtime run). **Honesty:** `vehicle_tested=false`,
`installable=false`. Nothing here was run on a car; nothing is flashable. Runtime lines are
quoted from W1's committed evidence and labelled with their source file.

**Why this note exists.** W1 run2 (`evidence/home-2026-12-06/orch-home12-run2/`, commit
`ffae737` on `zeron/orch-home12`) proved the stock dispatch and the B2 run-up clear, then
the combined HMI died with `NAC_RT_COMBINED_EXIT=139` before any counted `requestShow`.
W1's run3 was consumed by B8 (master never owned on both boots, commit `846d5cf`) and W1 is
at its 2-retry cap. This note therefore has to make the **next single boot** discriminating.

**Methods note (REA).** The REA native analysis providers cannot bind an ARM ELF on this
host: `inspect_binary_layout` is rejected (`pwntools` profile is Linux-x64 only), Ghidra is
`unsupported_version`, Hopper/IDA are not configured. `inspect_with_objdump` works with the
installed Apple/Xcode `objdump` (llvm-objdump 21.0.0) only through the operations whose GNU
flags it accepts. Retained REA evidence used here:

| REA evidence | covers |
|---|---|
| `ev_d5e7d427334fbc532ed4ba6b78837f7bb0a4d5cb0732be5981d572253d624036` (view `ev_b054084d5117465549686a50b242ec122093b96b8bfcc6addd65433904948fff`) | full disassembly, `libHMIUtils.so.1.0.0` |
| `ev_eb8870adf8443e98e11750cd2f95b7da09059fdff6d6f507aae7172df6fd4e57` (view `ev_225c71e77c1c658b87e78c2d6f5457ff1e3e434643c2bf668c97aed353fb2767`) | full disassembly, `libHmiAfwkService.so.1.0.0` |
| `ev_fba62fcd968632418afcc0ccbe98576131501939b871321ca996869a760e8349` (view `ev_93435b5a679110781c1c25976e5acc3938c2562f088ed53c16d8744c6893e9f5`) | full disassembly, `HMIInternalApplication` |

Full `disassemble_all` for `libHMIInternalApplication`, `libHmiScreenManager`,
`libHmiCommon` and `libQt5DBus` exceeds the 10 MiB MCP response budget; those claims below
are from direct `llvm-objdump` runs on the same bytes (sha256 pinned) and are reproducible
with the exact `--start-address/--stop-address` pairs given.

---

## 0. Verdict (up front)

1. **The `139` is the combined HMI child, not the master.** `rt-start.sh` launches
   `/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication` with
   `>/tmp/nac-combined-hmi.log 2>&1` and `wait $combined_pids; echo NAC_RT_COMBINED_EXIT=$?`
   (`emulator-rt/guest/rt-start.sh:613-617, 728-730`). In run2 apps were on-demand
   (`NAC_RT_COMBINED_APPS_COUNT=0`), so the `wait` set is the HMI alone
   (`console-final.log:882,1236,2458`). The master kept iterating its filter loop **after**
   `emit_entry`/`emit_words` (`console-final.log:2264-2266` then the next registration), so
   the master is not the crashing context.
2. **After the emit the HMI runs one synchronous chain on its GUI (main) thread:**
   QtDBus dispatch → `ClientBrokerProxy::sgnInputCmdReceived` → `uifwk::CommandManagerImpl::
   sltInputCmdReceived` (demarshal of ClientId/SOutputLine/SExtraParam + ClientId match) →
   `CommandManagerImpl::inputCmdReceived` (emits the local
   `uifwk::ICommandManager::sgnInputCmdReceived`) → `CCarouselHandler::
   sltInputCommandReceived` (`ScreenManager::restartTimer` → gate byte `+0x54` →
   `getHmiCommand()` → `ScreenManager::requestShow` for `0x20`) →
   `ZoneManagementUser::requestShow` → `requestShowPriv`. `Screen::updateAutoCloseTimer`
   arms a `QTimer` as the only deferred work on this path.
3. **Observation narrows the fault to *before* `ScreenManager::requestShow`.** The HMI log
   contains no `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`, while the
   same log proves the bridge's `requestShow` interposer is live (it logs
   `ONOFF_0017_ModuleIsCharging.qml`, `LWHDScreenUILogicZ5.qml`,
   `RWHDScreenUILogicZ5.qml`; `console-final-end.log:4405-4526`). If the crash is in the
   dispatched chain at all, it is in the bus demarshal, the client slot, the local emit, or
   `CCarouselHandler::sltInputCommandReceived` at/before `restartTimer`.
4. **Static analysis cannot pick among those three.** The discriminating datum is the HMI
   fault **PC/LR**, which the run2 handler did not produce (see §2). It can be produced with
   `libNacCrash.so` preloaded into the HMI — **but `NAC_RT_CRASH_PRELOAD=1` currently never
   reaches the HMI**, and a non-minimal bridge rebuild alone would also *not* capture it
   (§4). The exact fix and one-boot command are §5.
5. **The run2 evidence also carries one uncontrolled variable**: the guest HMI ran with
   `NAC_RT_STATUSLINE_FORCE` active (`NAC_RT_STATUSLINE_FORCE api=… time=1 temp=1` ×4;
   `console-final-end.log:4361,4386,4432,4498`) although the recorded W1 command does not set
   it. Run4 must pin it to `0`.

---

## 1. Artifacts (shipped 44.07.33.32 rootfs, read-only)

| artifact (under `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`) | sha256 |
|---|---|
| `usr/bin/ovip/HMIInternalApplication/HMIInternalApplication` | `d2d02748b5e54bd6adac6ce6fb5e27bd954f0958cb37cf6a6d9137232ef5d9df` |
| `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0` | `aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6` |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` |
| `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0` | `b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607` |
| `usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1.0.0` | `2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8` |
| `usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0` | `61ae34c1db657799595cf057ce6b6d1bbbea3e6be1fc2b2382d2ae7dd807fd04` |
| `usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0` | `c39051c79f12341fa387b40da2f516ffb798df21eea35303ee65bb6f5ca96d25` |
| `usr/lib/libQt5DBus.so.5.5.0` | `b5e0a376e8897f8f77371286448f4f1d5c48cd3341107aa025257af129a2894a` |
| `usr/lib/libQt5Core.so.5.5.0` | `a08bccc1aaafe761036a6bdd2aa5b18c1f1e12a104138e08246bfb9d0b4d67fd` |

All libraries are linked at their non-PIE VMA (`libHMIInternalApplication` .text
`0x378fa4f4`, `libHmiScreenManager` .text `0x37738fd8`, `libHmiAfwkService` .text
`0x376e1798`, `libHmiCommon` .text `0x37588734`, `libHMIUtils` .text `0x37547154`), which is
why the guest absolute addresses in the run logs can be used directly as `vaddr`. File
offsets below are from the ELF `PT_LOAD` mapping.

---

## 2. What run2's `139` actually printed (observation)

`HMIInternalApplication` calls `uifwk::utils::installBacktracer()` at `0xb384`
(file offset `0x3384`) **before** it constructs `CHMIInternalApplicationMain`
(`new` at `0xb3d4`, ctor `0xb3e0`) and therefore before `QGuiApplication`. That function
(`libHMIUtils.so.1.0.0` `installBacktracer` `0x37552e54–0x37553128`, file
`0x12e54–0x13128`) installs its own `SIGSEGV` handler through `signal(11, …)`
(the `case 11` block at `0x375530b4` sets `r0=11`, `bl signal@plt` at `0x375530c4`, tests
the canary, and `b raise@plt` at `0x375530e8`). The handler body at `0x37552e9c` does:

```
0x37552ec8  bl backtrace@plt
0x37552ecc  mov r2,#2            ; fd = stderr
0x37552ed0  mov r1,r0            ; n
0x37552ed4  mov r0,r5            ; buffer
0x37552ed8  bl backtrace_symbols_fd@plt
```

So the stock handler prints a self-backtrace and exits. Run2's three lines

```
/usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1[0x37552ecc]
/usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1[0x375530cc]
/lib/libc.so.6(__default_sa_restorer_v2+0x0)[0x34f9fdb0]
Segmentation fault
```

(`console-final-end.log:4522-4525`) resolve as: `0x37552ecc` = the return address inside the
handler after `backtrace()`; `0x375530cc` = inside the same `installBacktracer` (the
SIGSEGV arm/setup block); `0x34f9fdb0` = libc's signal restorer. **No fault PC, LR, thread
or fault address is present.** The trailing "Segmentation fault" is the guest shell's
message, not the process's. This is why run2 cannot name the fault site.

Correlation (not causation) across W1 runs:

| run | dispatch | HMI 139 | HMI log tail |
|---|---|---|---|
| `orch-home12-run1-attempt2` | `filter_ret cmd=36 flag=0 ret=1` + probe `flag=1 ret=1` | yes (`console-interrupted.log:2491`) | not captured (witness SIGINT) |
| `orch-home12-run2` | same two dispatches (`console-final.log:2418,2599`) | yes (`:2458`) | stock backtracer frames only |
| `mac-home-probe3`, `mac-home-ssw3` (2026-11-30) | every `filter_ret … ret=0` | no | — |

Both crashing runs used `NAC_HOME_PROBE=1`, i.e. **two** `sgnInputCmdReceived` emissions per
press (the bus watcher saw two:
`console-final.log:3530-3531,3954-3955`). **No run has yet had exactly one dispatch.**

---

## 3. The chain after the emit, with addresses

### 3.1 Master side (context only)

`CommandManager::triggerFilters` emits the registered output line `SOutputLine(hmi=0x20,
app=0, uid=0xb2)` through `CommandManager::sgnInputCmdReceived` → `HMIMaster::
sltInputCmdReceived` → `ClientBroker::inputCmdReceived` →
`org.ovip.uifwk.clientbroker.sgnInputCmdReceived` (3 `QDBusVariant` args). Full trace and
addresses: `notes/re/home-emit-2026-12-04.md` (lane `zeron/orch-home-emit`) and W1's run2
`console-final.log:2264-2266`. The emit calls `ClientBroker::inputCmdReceived`
asynchronously; the master then returns to iterating its `SCommandLine` array (observed:
the next registration is filtered after `emit_words`), which is consistent with the master
surviving the HMI death.

### 3.2 D-Bus delivery: which thread, and why the slot is on the GUI thread

- Bus names (exact): service `org.ovip.uifwk`, path `/Public/Broker`, interface
  `org.ovip.uifwk.clientbroker`, member `sgnInputCmdReceived`, three `QDBusVariant`
  arguments (runtime: `console-final.log:3530`; strings in `libHmiCommon.so.1.0.0`
  `0x375bd868`/`0x375bd878`/`0x375bd8f4` and `0x375822a9`, file `0x4d868/0x4d878/0x4d8f4`,
  `0x122a9`).
- `ClientBrokerProxy` (a `QDBusAbstractInterface`) is constructed at
  `libHmiCommon` `0x3759ae68` (file `0x2ae68`) and calls only the
  `QDBusAbstractInterface(QString,QString,char const*,QDBusConnection const&,QObject*)`
  base ctor (`0x3759ae9c`). The remote-signal subscription is made by
  `QDBusAbstractInterface::connectNotify` (`libQt5DBus` `0x3638033c`, file `0x4033c`) when
  the first `QObject::connect` on the proxy signal runs, i.e.
  `QDBusConnectionPrivate::connectSignal` (`libQt5DBus` `0x3636ec34`, file `0x2ec34`).
- `uifwk::CommandManagerImpl::CommandManagerImpl` (`libHmiAfwkService` `0x376f59d4`, file
  `0x259d4`) connects **`ClientBrokerProxy::sgnInputCmdReceived` → `uifwk::
  CommandManagerImpl::sltInputCmdReceived` with `Qt::AutoConnection`**. The two
  `QObject::connectImpl` calls in the ctor pass the connection type from the stack; the
  first (signal pointer = `0x375b3658` = `ClientBrokerProxy::sgnInputCmdReceived`,
  slot = `0x376f5f5c`, slot object `0x376f8398`) has `type = 0` (Qt::AutoConnection,
  `str lr(=0),[sp,#8]` at `0x376f5aac`); the second (`QObject::destroyed`-shaped imported
  signal `0x35ebb36c` → `sltProxyDestroyed` `0x376f58cc`) has `type = 1`
  (Qt::DirectConnection, `stmib sp,{r12,lr(=1)}` at `0x376f5b40`). The impl object itself is
  created by `HmiAfwkService::createInstance` (`0x376e324c` call site), i.e. on the HMI main
  thread after `QGuiApplication` is up.
- QtDBus receives and dispatches on the `QDBusConnectionManager` thread
  (`QDBusConnectionManager::run` `0x36364970`, file `0x24970`; `doDispatch`
  `0x3636c0f8`; `handleSignal` `0x3637184c`; `activateSignal` `0x363717cc`, file `0x317cc`).
  `activateSignal` calls `prepareReply` (`0x3636f778`, file `0x2f778`); a queued delivery
  constructs a `QMetaCallEvent` (`0x3636f99c`) and `postEventToThread` (`0x3636e578`) is
  used by `activateSignal` at `0x36371820` for the non-direct return. With AutoConnection
  and the receiver in the main thread, the slot is therefore a **queued meta-call executed
  by the GUI event loop** (`QMetaObject::activate` `libQt5Core` `0x35ebb2e4`/`0x35ebb314`). *Inference
  (not runtime-observed): the direct branch is taken only if the delivery already runs in
  the receiver's thread; either way the slot body runs on the GUI thread, because the proxy
  and the `CommandManagerImpl` are both main-thread objects.*

### 3.3 Client slot: `uifwk::CommandManagerImpl::sltInputCmdReceived`

`0x376f5f5c` (file `0x25f5c`), straight-line:

1. `QVariant::convert(userType)` + `QDBusArgument` around arg1, then
   `ClientIdentification::operator>>` (`libHmiCommon` `0x37590fcc`) →
   `ClientId` (`0x376f601c`).
2. `ClientId::match(this+0xc)` (`0x376f6038`); mismatch returns at `0x376f6180`.
3. `SOutputLine` ctor + `operator>>(QDBusArgument const&, InputEvents::OutputLine&)`
   (`libHmiCommon` `0x37591034`, file `0x31034`): `beginStructure`, nested `ClientId`
   (a QString), then four ints at struct `+8,+4,+0xc,+0x10`, `endStructure`.
4. `SExtraParam` ctor + `operator>>` (PLT `0x376e0e2c`;
   `qDBusDemarshallHelper<SExtraParam>` `libHmiCommon` `0x37595258`).
5. `CommandManagerImpl::inputCmdReceived(out, extra)` (`0x376f617c`).

### 3.4 Local emit and carousel slot

`CommandManagerImpl::inputCmdReceived` (`0x376f5bcc`, file `0x25bcc`) logs via QLogger and
emits the local signal at `0x376f5de8`:
`bl _ZN5uifwk15ICommandManager19sgnInputCmdReceivedE…@plt` (the signal function itself is
`0x376fdf94`). The carousel connects that signal to its own slot in
`CCarouselHandler::sltCommandManagerInterfaceChanged` (`0x3790e2f4`): `connectImpl` at
`0x3790e45c` with sender = `GenericServiceClient::getInterface()` (`0x3790e320/0x3790e324`),
signal = `0x376fdf94` (`ICommandManager::sgnInputCmdReceived`, table value at
`0x3794ca00+0xacc`), receiver = `this`, slot = `0x3790ca04`
(`CCarouselHandler::sltInputCommandReceived`), slot object `0x37911584`, and
**type = 0 (AutoConnection)** (`str r7(=0),[sp,#8]` at `0x3790e448`). Since both objects are
in the HMI main thread this is a direct call. The slot itself
(`libHMIInternalApplication` `0x3790ca04`, file `0x2ca04`) is:

```
0x3790cb38  ldr r1,[r4,#0x10]        ; ScreenID* returned by registerScreen
0x3790cb3c  ldr r0,[r4,#0xc]         ; ScreenManager*
0x3790cb40  bl  ScreenManager::restartTimer(ScreenID*)      ; ALWAYS, before the gate
0x3790cb44  ldrb r1,[r4,#0x54]       ; HOME gate
0x3790cb48  cmp r1,#0
0x3790cb4c  bne 0x3790cbc4           ; gate open -> getHmiCommand()
...
0x3790cdc4  bl  ScreenManager::requestShow(ScreenID*)        ; hmiCommand == 0x20
```

(`ScreenID*` at `+0x10` is filled from `ScreenManager::registerScreen` at
`0x3790eefc/0x3790ef04` and `0x3791008c/0x37910094`.) The gate byte `+0x54` is **0 in the
constructor** (`strb r1(=0),[r4,#0x54]` at `0x3790ed38`), set to **1** only by
`onEnterUserOnState` (`0x3790d2f0`, `strb r8(=1)` at `0x3790d3b0`) and back to **0** by
`onEnterVisualOffState` (`0x3790d1b8`, `strb r8(=0)` at `0x3790d278`).

### 3.5 What runs inside the two calls (all on the calling thread)

- `ScreenManager::restartTimer(ScreenID*)` — `libHmiScreenManager` `0x377565e0`
  (file `0x365e0`): `ScreenContainer::findScreen(manager->impl+40, id)`; on a hit
  `Screen::enableAutoCloseTimer(true)` (`0x3774ed04`) → `Screen::updateAutoCloseTimer()`
  (`0x3774deb4`) which manipulates the screen's `QTimer` (`QTimer::stop` at `0x3774df08`,
  `QTimer::start` at `0x3774e84c`). This is the only timer/deferred work the emit arms
  directly; the later `Screen::sltAutoCloseTimeoutExpired` (`0x3774a840`) is not on this
  stack.
- `ScreenManager::requestShow(ScreenID*)` — `0x37756714` (file `0x36714`): dereferences
  `manager->impl` (`+0xc8` check), logs through `QLogger` with a `thread_id`, then
  `ZoneManagementUser::requestShow(id)` (`0x37745ccc`, file `0x25ccc`) →
  `requestShowPriv(screen,id,zone)` (`0x3773bc2c`). No `postEvent`/`invokeMethod` was
  observed in the traced prologues; the screen/zone/QML show work is synchronous on this
  thread. `requestShow` is entered through the bridge's PLT interposer
  (`nac_hmi_trace.h:378`), which prints its line **before** calling the real function.

### 3.6 Thread summary (HMI process)

| thread | what runs |
|---|---|
| **main / GUI** (tid == pid) | `QGuiApplication` loop; all `ClientBrokerProxy`/`CommandManagerImpl`/`CCarouselHandler`/`ScreenManager` objects; the queued slot and everything it calls; `restartTimer`/`QTimer`; `requestShow`; QML screen work. `QSG_RENDER_LOOP=basic` (launch env, `rt-start.sh:586`) keeps scene-graph rendering on this thread too. |
| QDBusConnectionManager | bus socket read (`socketRead` `0x36370ac0`), `doDispatch`, `handleSignal`, `activateSignal`/`prepareReply`; it only *posts* to the GUI thread for an AutoConnection receiver. |
| bridge input thread | `pthread_create(input_thread)` at library load (`nac_stream_bridge.c` `init_stream_thread`); it queues NACI mouse events and delivers them via `QWindowSystemInterface::handleMouseEvent` on the GUI thread. Not on the emit path. |

---

## 4. Which of those could fault, and why the existing capture cannot say

**Observations**

- O1: the HMI was alive and rendering until shortly before the `139`: the last HMI-log line
  is a real render (`NAC_HMI_TRACE render window=0x16fe9c8 … nonblack=950`) and the app had
  `pixels=4316` (`B1-B2-VERDICT.md`).
- O2: `ScreenManager::requestShow` **was not entered for the HOME press** (no
  `requestShow name=MenuPopup_GeneralMenuLogic.qml`), while the same interposer is proven
  live in the same HMI log for other screens (see §0.3).
- O3: the D-Bus watcher saw the `sgnInputCmdReceived` signal(s) on the bus
  (`console-final.log:3530-3531`) — emission is proven, HMI *receipt* is not.
- O4: the stock backtracer owned the `SIGSEGV` handler at crash time (frames are inside
  `installBacktracer`, §2), i.e. neither the bridge reporter nor a crash preload was
  effective in the HMI.
- O5: run2's HMI env carried `NAC_RT_STATUSLINE_FORCE` (unrecorded; §0.5).

**Candidates (ranked; each with the PC that would name it)**

| # | context | would show as | state |
|---|---|---|---|
| C1 | QtDBus delivery/demarshal on the manager thread (`activateSignal`/`prepareReply`/`deliverCall`) | `pc_sym` in `libQt5DBus`/`libQt5Core`, `tid != pid` | open; a non-direct delivery is normal, so this is only reachable if the *direct* branch ran on another thread or the message bytes are malformed |
| C2 | client slot `sltInputCmdReceived` (`0x376f5f5c`): `QVariant::convert` / `ClientId::operator>>` / `ClientId::match` / `OutputLine::operator>>` (0x37591034) / `SExtraParam` demarshal | `pc_sym` in `libHmiAfwkService` or `libHmiCommon`; `tid == pid` | **open — strongest** (runs immediately, is the HMI-side consumer of the emitted `SOutputLine`/`SExtraParam`, and its `ClientId`/`QString` demarshal is the only place on this path that reads a wire length) |
| C3 | local emit / slot-object dispatch (`0x376f5de8`, `QMetaObject::activate`, `0x376f8398`) | `pc_sym` in `libHmiAfwkService`/`libQt5Core` | open |
| C4 | carousel slot before `requestShow`: `ScreenManager::restartTimer` → `Screen::enableAutoCloseTimer` → `updateAutoCloseTimer` → `QTimer` | `pc_sym` in `libHmiScreenManager`/`libQt5Core` | open; pre-gate, runs on every dispatched command |
| C5 | carousel gate path: the `getHmiCommand()` call (PLT `0x378f8d90`) on the demarshalled `SOutputLine`, or the `+0x54` read | `pc_sym` in `libHMIInternalApplication` | open but small (both are a vtable/int read) |
| C6 | `requestShow` internals (`requestShowPriv`/zone/`QML`/`QTimer`) | `pc_sym` in `libHmiScreenManager` or Qt; a `NAC_HMI_TRACE requestShow name=…` line would precede it | **practically excluded** by O2 (the interposer prints before the real call; only a fault *inside* `hmi_trace_show`'s `ScreenID::getName` on a dangling id would evade this) |
| C7 | unrelated HMI instability (fonts/QML/EGL) at the same moment | any PC; no dependence on dispatch | possible; the correlation is not causation |

**Inferences (not observed)**

- I1: with AutoConnection the client slot body runs on the main/GUI thread (tid == pid).
- I2: if C1 were the fault, the crash tid would differ from the pid (the manager thread).
- I3: C6 is excluded unless the `ScreenID*` handed to `requestShow` is dangling (then the
  interposer's `getName` faults before its print).

**Why the existing probes cannot split C1–C5**

- `NAC_RT_MINIMAL=1` compiles the *bridge's* reporter out, but that is irrelevant: the
  bridge installs its `SIGSEGV` handler only in its constructor (`nac_stream_bridge.c:102-116`)
  and never re-arms it at `eglCreateWindowSurface` (`:263-280`), so `installBacktracer()`
  (called later, at exe `0xb384`) replaces it. **A non-minimal bridge rebuild alone would
  still print the stock self-backtrace — the B1-B2 verdict's step 2 alternative is not
  sufficient as written.**
- `NAC_RT_CRASH_PRELOAD=1` is applied only to app children: `rt-start.sh:472-473` (single
  app lane) and `guest/nac-tile-apps.sh:758-759`; the HMI lanes use `hmi_preload()`
  (`rt-start.sh:90-108`), which returns only `libNacRunupHold`/`libNacStatuslineForce`/
  `libNacStreamBridge`. The combined HMI therefore never got `libNacCrash.so` (no
  `NAC_RT_CRASH_HANDLER_ARMED` in run2).
- `NAC_RT_DBUS_TRACE` traces only `QDBusMessage::createMethodCall` (outbound calls,
  `nac_stream_bridge.c:2401`), not incoming signals — it cannot prove HMI receipt.

---

## 5. The exact crash capture (design) and the one-boot command

`libNacCrash.so` is the right probe because it **re-installs its handler after every
`eglCreateWindowSurface`** (`guest-src/nac_crash.c:227-235`), i.e. after `installBacktracer`
and after libGAL's handler; its handler prints the fault `pc/lr/sp/fp/fault` with
`dladdr` symbols (`nac_crash.c:115-190`) and `_exit(128+sig)`. It is built unconditionally
by `tools/prepare_rt.py:645-675` and packed at `/tmp/nac/libNacCrash.so`.

### 5.1 Required: preload it into the HMI (guest overlay change)

`emulator-rt/guest/rt-start.sh`, `hmi_preload()` (lines 90-108). Add the crash lib in front
of the bridge, keeping the existing `runup`/`statusline` order:

```sh
hmi_preload() {
    runup=
    ...
    crash=
    if [ "${NAC_RT_CRASH_PRELOAD:-0}" = "1" ] && [ -e /tmp/nac/libNacCrash.so ]; then
        crash=/tmp/nac/libNacCrash.so:
        echo "NAC_RT_HMI_CRASH_PRELOAD=1" >&2
    fi
    if [ "${NAC_RT_STATUSLINE_FORCE:-0}" = "1" ] && [ -e /tmp/nac/libNacStatuslineForce.so ]; then
        echo "NAC_RT_STATUSLINE_FORCE_PRELOAD=1" >&2
        printf '%s' "${crash}${runup}/tmp/nac/libNacStatuslineForce.so:$BRIDGE_SO"
    else
        printf '%s' "${crash}${runup}$BRIDGE_SO"
    fi
}
```

Why this order: the first definition of `eglCreateWindowSurface` in `LD_PRELOAD` wins; the
crash lib's hook chains to `RTLD_NEXT` (the bridge) and re-arms after the surface exists.
The bridge's own reporter remains a harmless second handler that is never installed last.

Optionally enable the HMI crash library in all lanes with `NAC_RT_CRASH_PRELOAD=1` from the
gate command (no new host knob is needed).

### 5.2 Recommended: make the report name the thread

Add a Linux `gettid` to `emulator-rt/guest-src/nac_crash.c` so the report answers
GUI-vs-D-Bus-thread without a second boot. Minimal edit:

```c
extern long syscall(long, ...);          /* ARM EABI: __NR_gettid = 224 */
...
long tid = syscall(224);
n = snprintf(buf, sizeof(buf),
             "NAC_RT_CRASH sig=%d comm=%s pid=%s ppid=%s tid=%ld "
             "pc=%08lx lr=%08lx sp=%08lx fp=%08lx fault=%08lx", ...);
```

`tid == pid` ⇒ main/GUI thread; `tid != pid` ⇒ a pool/manager thread. This is the cheapest
way to distinguish C1 from C2–C5.

### 5.3 Recommended: place two HMI-side markers (extends the existing opt-in shim)

In `emulator-rt/guest-src/nac_home_trace.c` (already preloaded into the HMI by
`hmi_trace_preload()` when `NAC_HOME_TRACE=1`):

1. interpose `_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE`
   and print `NAC_HOME_TRACE hmi_sig_in cmd=%d` before calling the real signal. The call is
   a PLT call at `libHmiAfwkService` `0x376f5de8`, so the interposer binds.
2. interpose `_ZN5uifwk7screens13ScreenManager12restartTimerEPNS0_8ScreenIDE` and print
   `NAC_HOME_TRACE hmi_restart_timer` before calling the real function. The call is a PLT
   call at `libHMIInternalApplication` `0x3790cb40`, so the interposer binds.

`requestShow` needs no new hook: the bridge's `NAC_HMI_TRACE requestShow name=…` interposer
(`nac_hmi_trace.h:378`) is proven live in run2 and runs before the real call.

### 5.4 Where the lines land

- Crash report and both shim markers go to the HMI's **stderr**, redirected to
  `/tmp/nac-combined-hmi.log` (`rt-start.sh:616`).
- The witness dumps the last 60 HMI-log lines at the end of the run into
  `console-final-end.log` between `SIX_HMILOG` and `SIX_HMILOG_END`
  (run2: `:4405-4526`).
- Expected crash line: `NAC_RT_CRASH sig=11 comm=HMIInternalApplication pid=<hmi> ppid=…
  tid=… pc=… lr=… sp=… fp=… fault=…` followed by `NAC_RT_CRASH pc_sym=… in <lib>` and
  `NAC_RT_CRASH_LR …` and up to 12 `NAC_RT_CRASH_STACK` lines. The process still exits
  139, so the witness fail-closed logic is unchanged; **no** shell "Segmentation fault"
  line is expected when the handler runs (it `_exit`s).
- Grep: `grep -aE 'NAC_RT_CRASH|NAC_HOME_TRACE hmi_(sig_in|restart_timer)|NAC_HMI_TRACE requestShow' evidence/.../console-final*.log`

### 5.5 Run4 (the next single boot; run3 is spent on B8)

Sequence: apply 5.1 (+5.2/5.3 if time), commit the guest overlay, `sh tools/check_host.sh`,
then rebuild the payload **before** the boot (`python3 tools/prepare_rt.py`, not during a
3-guest window; the rebuild is mandatory because `rt-start.sh` and `nac_home_trace.c` are
packed into `rt.cpio.gz`), then one gated boot:

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<granted> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 \
SIX_TILES=apps SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=2 \
NAC_HOME_HKS=1 NAC_HOME_SSW=1,0x24,5 \
SIX_EVIDENCE=$PWD/evidence/home-2026-12-06/orch-home12-run4 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Deliberate controls vs run2: `NAC_HOME_PROBE` **off** (one stock dispatch; the leg-1
flag=1 probe is already proven twice), `NAC_RT_STATUSLINE_FORCE=0` (kill the unrecorded
variable), crash preload **on**, everything else identical (same app tile, same slot class,
same `NAC_RT_SMP=1`, same retries). Keep `NAC_HOME_SSW=1,0x24,5` + `NAC_HOME_HKS=1` — that
is the proven single stock dispatch (broker path, `filter_ret cmd=36 flag=0 ret=1` +
`emit_words out=20000000,…`); the faithful 5-byte `/dev/vuc_key` frame is a *separate*
follow-up (W22/lane `orch-re-home-ssw5`), not a variable to add to the crash boot.

**Decision table (fail-closed)**

| run4 observation | verdict |
|---|---|
| `NAC_RT_CRASH_HANDLER_ARMED comm=HMIInternalApplication` + `NAC_RT_CRASH … pc_sym` in `libHmiAfwkService`/`libHmiCommon`; `tid==pid`; no `hmi_sig_in` | fault is C1/C2 (bus demarshal → client slot) before the local emit |
| `hmi_sig_in` present, no `hmi_restart_timer`, crash in a slot object / libHmiAfwkService | C3 (local signal/slot dispatch) |
| `hmi_sig_in` + `hmi_restart_timer` present, no HOME `requestShow`, crash in `libHmiScreenManager`/Qt | C4 (`restartTimer` → auto-close timer) |
| HOME `requestShow` present, crash after it | C6 (`requestShow` internals) — new fact, no prior run reached it |
| crash `tid != pid`, pc in `libQt5DBus` | C1 on the D-Bus manager thread (would contradict the AutoConnection reading and is itself the finding) |
| one dispatch, no `139`, counted `SIX_HMI_HOME_COUNT` rises + fresh carousel frame | the probe's **second** dispatch was the trigger; B1/G2/D3 close on the stock path |
| one dispatch, no `139`, no HOME | dispatch is clean but the carousel gate/state path drops it; probe gate/`requestShow` next |
| `139` with no HOME dispatch / no master (B8) | unrelated HMI instability or B8; label no-claim and re-run once |

---

## 6. No-claim items (explicit)

- **No causation** between the emit and the `139`; run2 is correlation only.
- **No fault function, thread, or gate value** is established from run2.
- **HMI receipt of the bus signal is not proven** (only emission; O3).
- **Whether the second (probe) dispatch caused it** is unknown; run4 removes it.
- **`/dev/vuc_key` writability / the faithful 5-byte ingress** is out of scope here
  (`orch-re-home-ssw5` lane).
- **C6 exclusion is practical, not absolute** (dangling-`ScreenID` case I3).
- No QEMU, gate slot, `prepare_rt` or runtime action was taken by this lane; no firmware,
  QML or binary byte was modified. `vehicle_tested=false`, `installable=false`.

---

## 7. The single next observation

One gated boot of §5.5 on a master-owning host, read as:

```
NAC_RT_CRASH_HANDLER_ARMED comm=HMIInternalApplication        # proves the preload won
NAC_RT_CRASH sig=11 comm=HMIInternalApplication pid=… tid=… pc=… lr=… fault=…
NAC_RT_CRASH pc_sym=…                                          # names C1–C5
NAC_HOME_TRACE hmi_sig_in / hmi_restart_timer                  # localises the segment
NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml  # present only if C6
```

The `pc_sym` + `tid` + the two markers turn the parent blocker from "HMI exits 139 after
the emit" into a named function in one boot, without needing a second dispatch.
