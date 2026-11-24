# RE-HANDSHAKE-FIX — why `libNacRegReply.so` never saw `onRegisterApplication`,
# why MediaApp exited, the verified reply body, and the fix now in the tree

Scope of this round: `emulator-rt/guest-src/nac_afw_init.c`,
`emulator-rt/guest-src/nac_regreply.c`, `notes/RE-HANDSHAKE-FIX.md`.
No QEMU was run, no build that writes `emulator-rt/guest/*.so` was run, no
`tools/prepare_rt.py` was run, no shell script was edited, and nothing under
`firmware/`, `repos/`, `patched/`, `payload-menu/` was written. Both C files
were checked with `clang -fsyntax-only -Wall -Wextra` (exit 0, only the
expected "builtin requires header" warning from the -nostdlib pattern).
`zig` is not installed on this host, so `zig cc -fsyntax-only` was not used.

Prior notes: `notes/RE-REGDONE.md` (handshake), `RE-CALLERREF.md` /
`RE-CALLERREF2.md` (CallerReference red herring), `REAL-APPS.md` §3g/§3h,
`RE-APPSHOW.md` (app-show chain), `RE-HMIAFKW.md` (NSM/master).

---

## 0. TL;DR / verdict

There are **two independent root causes**, both now addressed:

1. **The helper never saw the message** (r12/r13/r14: no `REGREPLY SENT`):
   `MATCH_RULE` had `destination='com.ovip.afw.ApplicationExecutionControl'` but
   **no `eavesdrop='true'`**. A UNICAST method_call is routed by dbus-daemon
   only to the connection owning that well-known name; match rules are applied
   only to messages that would otherwise reach the connection. A third-party
   helper therefore receives nothing. `eavesdrop='true'` (dbus >= 1.5.6) is
   required and **is permitted** by the shipped session.conf. FIXED in
   `nac_regreply.c`.

2. **MediaApp exited with code 0 after exactly 2 GL frames** (r12/r13/r14):
   the real AFW delayed reply to `onRegisterApplication(ssss)` never arrived,
   because the AEC sqlite DB never became ready. The **deeper** reason (lead's
   independent finding) is that `libNacAfwInit.so`'s
   `QCoreApplication::exec()` interposer **never fires** in
   `ApplicationFwkCore` — every boot's only line is
   `NAC_AFW_INIT loaded (deferred to exec)` (r12:400, r13:400, r14:400), and
   `libNacStreamBridge.so` does **not** define
   `_ZN16QCoreApplication4execEv` (so this is not symbol shadowing). The stock
   extension `qt_plugin_instance` ctors therefore never ran, so
   `libDatabaseAccessManagement.so::CDatabaseAccessManager::initializeDatabase()`
   / `generateAECTables()` never ran, `aec.db.sqlite` was never created,
   `CApplicationManager::onDatabaseReady(bool)` never set the ready flag, and
   `CallerReference::send()` (libAEC @0x2320c -> @0x14e58) never sent the
   reply. FIXED (primary path) in `nac_afw_init.c`: registration now runs in
   `__attribute__((constructor))`, loads **all 8** extensions, in dependency
   order.

**Honest viability verdict.** The **native path is primary**: if the 8
extension objects are constructed, the real AFW opens `/tmp/aec.db.sqlite`
(tmpfs, writable; `libqsqlite.so` IS shipped) and sends the reply **from its
own connection**, which satisfies the daemon's reply-tracking check. **The
bus-side forged reply is a fallback and is viable on this session bus too**
(section 4 explains why), but it can only be delivered thanks to session.conf's
`eavesdrop="true"` allow rules; on a system bus policy it would be denied. If
neither works, the app-side LD_PRELOAD fallback (section 6) or making the AEC
DB writable (another agent's lane) is required.

---

## 1. Root cause 1 — the missing `eavesdrop='true'` (verified)

### 1.1 Shipped bus configuration (READ ONLY, never modified)

`hmi-start.sh:6,16`:
```sh
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
dbus-daemon --session --fork --address="$DBUS_SYSTEM_BUS_ADDRESS"
```
There is **one** `--session` daemon used as both system and session bus. No
`--config-file` is passed, so `dbus-daemon --session` loads the compiled-in
default `/etc/dbus-1/session.conf`. `DBUS_SYSTEM_BUS_ADDRESS` is exported
globally; `DBUS_SESSION_BUS_ADDRESS` is only set per-process for a few services
(`hmi-start.sh:60,69,73`). The helper uses
`dbus_bus_get(DBUS_BUS_SYSTEM, ...)`, which reads `DBUS_SYSTEM_BUS_ADDRESS`
and therefore reaches the **same daemon** as the app — wrong-bus is ruled out.

`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/etc/dbus-1/session.conf`
lines 29-36:
```xml
<policy context="default">
  <allow send_destination="*" eavesdrop="true"/>
  <allow eavesdrop="true"/>
  <allow own="*"/>
</policy>
```
`session.d/` is **empty**. `system.d` is a symlink -> `system.d.open`, whose
`punch.conf` also has `<allow send_destination="*" eavesdrop="true"/>`,
`<allow eavesdrop="true"/>`, `<allow own="*"/>`. `system.conf`'s
`<deny send_type="method_call"/>` and
`<allow send_requested_reply="true" send_type="method_return"/>` (lines 44-73)
**do not apply** because session.conf is the active config.

`strings -a usr/bin/dbus-daemon`:
- `libdbus 1.8.20` (lib `libdbus-1.so.3.8.13`)
- `eavesdrop='%s' is invalid, it should be 'true' or 'false'`
- `%s, %d matched rules; type="%s", sender="%s" ... requested_reply="%d" destination="%s"`
- `send_requested_reply`, `receive_requested_reply`
- `Message has the same reply serial as a currently-outstanding existing method call`,
  `The maximum number of pending replies per connection has been reached`
- **zero** strings containing `monitor` / `BecomeMonitor` / `Monitoring`
  (count 0) — see section 5.

`strings -a usr/lib/libdbus-1.so.3.8.13` confirms `dbus_bus_get`,
`dbus_bus_get_private`, `dbus_bus_add_match`, `dbus_error_*`,
`dbus_connection_send_with_reply_and_block` all exported.

D-Bus spec rev 0.18 (2011-07-29): "define eavesdropping, unicast, broadcast;
add eavesdrop match keyword". So `eavesdrop='true'` is supported by 1.8.20 and
permitted by session.conf. [spec](https://dbus.freedesktop.org/doc/dbus-specification.html)

### 1.2 Why the old rule matched nothing

`bus/dispatch.c` (dbus-1.8 branch, verified):
```c
addressed_recipient = bus_service_get_primary_owners_connection (service);
...
if (!bus_dispatch_matches (transaction, connection, addressed_recipient, message, &error))
```
`bus_dispatch_matches()` first dispatches to `addressed_recipient`, **then** to
"others who look interested in this message" via
`bus_matchmaker_get_recipients(matchmaker, connections, sender,
addressed_recipient, message, &recipients)`. `bus/signals.c`'s matchmaker only
returns a connection for a unicast message when the match rule carries
`eavesdrop=true`. `bus/policy.c::bus_client_policy_check_can_receive()` computes
`eavesdropping = (addressed_recipient != proposed_recipient) && dest != NULL`
and skips allow rules unless `rule->d.receive.eavesdrop` is true.

Concretely: the app's call is
`dest=com.ovip.afw.ApplicationExecutionControl` (owned by
`ApplicationFwkCore`). It is delivered to that owner and to **no one else**.
The helper's `destination=...` rule (no `eavesdrop`) is never consulted.

### 1.3 Other candidate causes — ruled out / status

- **Wrong bus (system vs session)**: ruled out. Both helper and app use
  `DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket`; one daemon.
  `dbus_bus_get(DBUS_BUS_SYSTEM, ...)` is correct.
- **Eavesdrop not permitted**: ruled out. session.conf lines 31-33 explicitly
  allow it, and session.d/ is empty (no override).
- **Match-rule parse failure ignored**: the old code called
  `dbus_bus_add_match(conn, MATCH_RULE, 0)` with a NULL DBusError, so a parse
  or policy refusal was invisible. **Fixed**: both rules now pass a real
  `DBusError`, and `REGREPLY_NO_EAVESDROP err=<error.name>` is printed on
  refusal. (Parse failure would have been
  `org.freedesktop.DBus.Error.MatchRuleInvalid`.)
- **Helper killed before the app registers**: ruled out. r13:791
  `NAC_RT_REGREPLY_ARMED`, r13:793 `cREGREPLY armed secs=900 ...` (constructor
  ran, bus connect + add_match returned), and the app's
  `onRegisterApplication` is at r13:410 and r13:889 — i.e. the helper was alive
  across both. `NAC_REGREPLY_SECS=900` >> the ~3 min app watchdog.
- **App's call on a different bus**: ruled out. `NAC_DBUS_CALL` traces are
  emitted by `libNacStreamBridge.so` from `QDBusMessage::createMethodCall`
  inside the app/framework processes, which all inherit
  `DBUS_SYSTEM_BUS_ADDRESS`.
- **A real second bug in the old code (also fixed)**:
  `append_reply_body()` passed the **same** `DBusMessageIter*` as both the
  `iter` (parent) and `sub` arguments of `dbus_message_iter_open_container()`
  / `close_container()` (old lines 103-115). That clobbers the parent
  iterator state and can make the reply body fail to build even if the message
  is seen. The new code uses three separate, oversized, pointer-aligned
  iterator slots.

---

## 2. Root cause 2 — why MediaApp exits (r12/r13/r14 console analysis)

Evidence (`evidence/r12/console-exit.log`, `evidence/r13/console-exit.log`,
`evidence/r14/console-exit.log`; line numbers from r13 unless noted):

| marker | r12 | r13 | r14 | meaning |
|---|---|---|---|---|
| `NAC_AFW_INIT loaded (deferred to exec)` | 400 | 400 | 400 | ctor fired, exec hook did NOT |
| `onRegisterApplication` (1st) | 410 | 410 | 410 | app starts AFW registration |
| `NAC_RT_REGREPLY_ARMED` | — | 791 | 790 | helper armed |
| `REGREPLY armed secs=900 rule=onRegisterApplication` | — | 793 (`cREGREPLY…`) | 793 | helper constructor ran |
| lifecycle probe `LC_BEGIN`..`LC_END`, `SENT …sltMainScreenActive`, `LC_MAIN` | 831-877 | 834-882 | ~ | **probe**, not the app |
| `onRegisterApplication` (2nd) | 879 | 889 | 890 | app/framework re-issue |
| `NAC_RT_GLDIAG swap#0`, `swap#1` | 958,963 | 969,974 | 972,977 | only 2 GL frames |
| `NAC_RT_STREAM_CONNECTED` | 960 | 971 | ~ | stream bridge connected |
| `sltInitializationDone` | 976 | 976 | ~ | sent regardless of AFW reply |
| `sltStopSession` / `deallocateBroker` (x2) | 966-972 | 977-983 | ~ | teardown |
| `onUnregisterApplication` | 976 | 987 | 990 | AFW unregister |
| `NAC_RT_APP_EXIT=0` | 979 | 990 | 993 | clean exit code 0 |
| `DLT_DUMP_BEGIN / ERROR: connect() failed! / DLT_DUMP_END` | 982-984 | 993-995 | ~ | **no app DLT log captured** |

`evidence/r13/live.ppm` is 100% black (0 nonblack of 1,382,400 pixels).

**Is the exit caused by the missing reply, or by something else?**
**By the missing reply.** The observed tail is exactly the
`HMIMasterClientLib::disconnectFromService()` teardown documented in
`RE-REGDONE.md` §1.2/§4: `sltStopSession(v)`, `deallocateBroker(v)`, AFW
`onUnregisterApplication(y)`, then exit. The app parks in its event loop
(`poll_schedule_timeout`) waiting for the `callWithCallback` reply; when the
watchdog (~3 min) fires it tears down. Corroborating facts:

- **No `sgnShowMainScreen` appears anywhere** in r12/r13/r14. That signal is
  the master's "show your main QML" (`RE-APPSHOW.md` §0, `RE-REGDONE.md` §3,
  `ClientBroker::notifyShowMainScreen` @0x37787fe0). It is **not the exit
  trigger** — it is a downstream symptom: without `onRegistrationFinished`
  the app never reaches `sltRegistrationDone`/`onRegistrationDone`, so there
  is no main screen to show. The `sltMainScreenActive` at r13:836 is emitted by
  `nac-lifecycle-probe.sh` (`LC_MAIN`), **not** by MediaApp.
- **No `onRegistrationDone` / `MA - CMediaMain::onRegistrationDone` /
  `Registration failed`** appears in the console (the DLT stream is empty:
  `ERROR: connect() failed!`), so the app-side `CControlService::
  onRegistrationFinished(uint64, SApplicationContext)` (libControlService
  @0x6e80) was never invoked. This is consistent with no reply arriving.
- The app **did** create a 1920x720 pbuffer and swapped 2 frames
  (`NAC_RT_HOOK_eglSwapBuffers`, `swap#0`, `swap#1`) — i.e. Qt/QML reached
  the point of an initial (blank) window. It is not a missing-service crash or
  a GL failure; it is a lifecycle teardown.
- The two `onRegisterApplication` calls (r13:410 and r13:889) are both
  unanswered. No `REGREPLY SENT` and no AFW `applicationIdAvailable` follow.

**Why the AFW reply never comes (chain, from `RE-REGDONE.md` §4 and the lead's
RE):** `CApplicationControlService::onRegisterApplication` (libAEC @0x1da60)
constructs a `CallerReference` (`setDelayedReply(true)` @0x15b0c) and emits the
Qt signal `registerApplication(metadata, CallerReference)` @0x1db3c, connected
(setupConnections #20) to `CApplicationManager::onRegisteredApplication`
@0x22d04. That slot builds the reply
(`QVariant(quint64 appId)` @0x231a8, `QVariant(SApplicationContext)` @0x231f0)
and calls `CallerReference::send()` @0x2320c. But the slot runs on
`CApplicationManager`'s own QThread, started in
`CApplicationExecutionControl::onStart()` only after the extension supervisor
finishes; `libDatabaseAccessManagement.so` must first run
`CDatabaseAccessManager::initializeDatabase()` / `generateAECTables()` and
`onDatabaseReady` sets the ready flag `[this+0x1cc]` @0x20b18. In our lane the
extension `qt_plugin_instance` ctors never ran (see §3), so the DB never
initialized and `send()` was never reached.

---

## 3. Fix A (PRIMARY) — `nac_afw_init.c`

`emulator-rt/guest/hmi-start.sh:95-103` preloads `/tmp/nac/libNacAfwInit.so`
into `/usr/bin/ovip/AppFwk/ApplicationFwkCore` (default on,
`NAC_RT_AFW_INIT=0` disables). `libNacStreamBridge.so` does **not** define
`_ZN16QCoreApplication4execEv`; only `libNacAfwInit.so` does, so the missing
markers are not shadowing. `ApplicationFwkCore` apparently drives a
`QEventLoop`/custom loop (the bridge interposes
`QCoreApplication::sendPostedEvents`).

Changes:

1. `run_registration()` is now called **directly from
   `__attribute__((constructor))`** as the primary trigger, and from the
   hooks as idempotent fallbacks (`registration_done`). `QMetaType::
   registerNormalizedType`, `QMetaType::registerNormalizedTypedef` and
   `qDBusRegisterMetaType` do **not** require a `QCoreApplication` instance —
   the old "defer to exec()" comment was wrong and is why r12/r13/r14 only
   ever printed one line.
2. Hooks kept/added (all idempotent):
   - `_ZN16QCoreApplication4execEv` (kept),
   - `_ZN10QEventLoop4execE6QFlagsINS_16ProcessEventsFlagEE` (new),
   - `_ZN16QCoreApplication13processEventsE6QFlagsINS_16ProcessEventsFlagEE` and
     the `(flags,int)` overload (new).
   **Deliberately NOT** hooking `QCoreApplication::sendPostedEvents` —
   `libNacStreamBridge.so` already interposes it (4 occurrences in its string
   table); hooking it would be a preload-order conflict.
3. `DEFAULT_LIBS` now has **all 8** shipped extensions (all 8 export
   `qt_plugin_instance`, verified). Dependency order:
   `libPersistenceAccessManagement.so`, `libDatabaseAccessManagement.so`,
   `libAEC.so`, `libContentBrokerManager.so`,
   `libAppExecControlBackendPlugin.so`, `libProfileManager.so`,
   `libResetManager.so`, `libSEMAppFwExtention.so`.
   `libDatabaseAccessManagement.so` strings confirm
   `CDatabaseAccessManager::initializeDatabase()`, `generateAECTables()`,
   `aec.db.sqlite`, `/tmp/aec.db.sqlite` recovery path,
   `onFilePathRead(): PATH:`, `databasePathAvailable(QString)`.
   `libAEC.so` strings confirm `CDatabaseHandler::onDatabasePathAvailable`,
   `CApplicationManager::onDatabaseReady: Could not register the AEC D-Bus
   service!`, `CApplicationExecutionControl:IDatabaseAccessManagement
   dependency failed`. `libqsqlite.so` is shipped at
   `usr/lib/qt5/plugins/sqldrivers/libqsqlite.so`. `/tmp` is tmpfs and
   writable in the RAM-only lane — **no NAND/eMMC/SWL writes**.
4. `REG_FNS` gained `_Z28registerProfileMgmtMetaTypesv` (exported by
   `libProfileManager.so`; `libResetManager.so` also exports
   `registerApplicationControlServiceTypes`). Verified exports:
   libAEC -> `_Z38registerApplicationControlServiceTypesv`,
   `_Z41registerApplicationManagementServiceTypesv`;
   libContentBrokerManager -> `_Z30registerContentBrokerMetaTypesv`,
   `_Z31registerControlServiceMetaTypesv`.
5. Loud per-lib markers (see §7) including `NAC_AFW_INIT_INST i=N/8 ... inst=0x…`
   for every lib and `NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=<0|1>
   tmp_writable=<0|1>`.

Env added: `NAC_AFW_INIT_CTOR=0` (skip ctor path, use hooks only);
`NAC_AFW_INIT=0` still disables; `NAC_AFW_INIT="a:b:..."` still overrides the
list. **Residual risk**: constructing Qt plugin `QObject`s before
`QCoreApplication` exists may misbehave; the ctor path logs every step
(`NAC_AFW_INIT_DLOPEN_OK/FAIL`, `NAC_AFW_INIT_INST`, `NAC_AFW_INIT_REGTYPE`,
`NAC_AFW_INIT_LIB_DONE`) so a crash is localised, and
`NAC_AFW_INIT_CTOR=0` is the escape hatch.

---

## 4. Fix B (FALLBACK) — `nac_regreply.c` and the reply-tracking nuance

### 4.1 What changed

- Both match rules now carry **`eavesdrop='true'`**; a secondary broad rule
  (no `destination`) is added. Both are installed with a real `DBusError`;
  `REGREPLY_ADDRULE_OK` / `REGREPLY_NO_EAVESDROP err=...` /
  `REGREPLY_ADDRULE_FAIL err=...` are printed.
- **Every** popped message is logged:
  `REGREPLY_MSG <tag> type=<n> member=... sender=... dest=... iface=... sig=... serial=...`.
- `REGREPLY_MATCH` on a hit, and `REGREPLY SENT to=... reply_serial=<n> out=<n>
  sig=<c> appid=<n> answered=<n>` on success. `dbus_connection_flush()` is
  now called right after `dbus_connection_send()`.
- `REGREPLY_NO_BUS`, `REGREPLY_NEW_RETURN_FAILED`, `REGREPLY_APPEND_FAILED`,
  `REGREPLY_SEND_FAILED`, `REGREPLY_OBSERVE_ONLY`, `REGREPLY_DONE` added.
- Separate `DBusMessageIter` slots (bug fix, §1.3).
- `NAC_REGREPLY_APPID` (default 1, forced non-zero), `NAC_REGREPLY_SIG`
  (`y|t`, default `t`), `NAC_REGREPLY_SEND` (default 1, set 0 for
  observe-only), `NAC_REGREPLY_MONITOR` (default 1).

### 4.2 Does dbus 1.8 drop a third-party forged method_return? (honest answer)

Verified against the **dbus-1.8 branch** source (all fetched read-only):
- `bus/bus.c::bus_context_check_security_policy()`:
  ```c
  requested_reply = bus_connections_check_reply (
      bus_connection_get_connections (sender), transaction,
      sender, addressed_recipient, message, &error2);   /* sender = helper */
  ...
  if (type == DBUS_MESSAGE_TYPE_METHOD_CALL && sender &&
      addressed_recipient && addressed_recipient == proposed_recipient &&
      !bus_connections_expect_reply (...,
          will_get_reply = sender /* app */,
          will_send_reply = addressed_recipient /* AEC OWNER */,
          message, error)) ...
  ```
- `bus/connection.c::BusPendingReply { will_get_reply; will_send_reply;
  reply_serial; }` and
  ```c
  if (pending->reply_serial == reply_serial &&
      pending->will_get_reply == receiving_reply &&
      pending->will_send_reply == sending_reply)  /* EXACT POINTER EQUALITY */
  ```
  So `check_reply()` returns FALSE for our helper's connection (it is not the
  AEC owner).
- **But that does NOT drop the message.** `check_reply()`'s return value only
  becomes `requested_reply`. In `bus/policy.c::
  bus_client_policy_check_can_send()` the allow rule is skipped for an
  unrequested reply **only when**
  `!requested_reply && rule->allow && rule->d.send.requested_reply &&
  !rule->d.send.eavesdrop`. session.conf's
  `<allow send_destination="*" eavesdrop="true"/>` has `eavesdrop=TRUE`, so the
  rule is **not** skipped and `allowed = TRUE`. The receive-side
  `<allow eavesdrop="true"/>` behaves the same. `bus/dispatch.c::
  send_one_message()` then calls `bus_transaction_send()` and the reply IS
  delivered to the app.

**Conclusion:** on THIS session bus a third-party forged reply **is
deliverable**, even though it is not a "requested reply". On `system.conf` it
would be denied (`<allow send_requested_reply="true"
send_type="method_return"/>` with no eavesdrop). Residual: because
`check_reply()` does not unlink the pending reply, the daemon may emit a late
`org.freedesktop.DBus.Error.NoReply` at `reply_timeout`; harmless once QtDBus
already consumed our reply. The native AFW reply (fix A) avoids all of this.

QtDBus `callWithCallback` matches a reply by `reply_serial` on the app's own
connection; `dbus_message_new_method_return()` sets DESTINATION = the call's
SENDER and REPLY_SERIAL = the call's serial, and the daemon sets SENDER. No
manual destination/sender work is needed. `REGREPLY_REPLY_TRACKING` is printed
at arm time so the console records this reasoning.

---

## 5. Layer (b) — `BecomeMonitor`: attempted but unavailable here

`org.freedesktop.DBus.Monitoring.BecomeMonitor` was added in **D-Bus spec rev
0.26 (2015-02-19)** ("add privileged BecomeMonitor method") and eavesdropping
was "formally deprecate[d] in favour of BecomeMonitor" in rev 0.31 (2017).
The shipped daemon is **libdbus 1.8.20** (2014) and has **zero** `monitor`
strings. Therefore `try_become_monitor()` is implemented (private
`dbus_bus_get_private` connection, `BecomeMonitor(as)` method call,
`dbus_connection_send_with_reply_and_block`) but is expected to fail with
`org.freedesktop.DBus.Error.UnknownMethod`; it prints
`REGREPLY_MONITOR_FAIL err=...`. Monitors cannot send messages, so the monitor
connection is **receive-only** and all replies go out on the normal shared
connection. If a newer daemon is ever used, `REGREPLY_MONITOR_OK` appears and
the monitor connection is also polled.

---

## 6. Layer (c) — alternatives that avoid eavesdropping entirely (documented, not coded here)

Outside this round's write scope; documented so the lead can assign them.

**(c1) App-side LD_PRELOAD (most robust bus-independent fallback).** Interpose
`dbus_connection_send_with_reply` and
`dbus_connection_send_with_reply_and_block` **inside the MediaApp process**.
Detect `dbus_message_get_member(msg) == "onRegisterApplication"` (and the AEC
destination/interface), and instead of forwarding to the daemon, complete the
`DBusPendingCall`/reply **locally** with a `dbus_message_new_method_return()`
carrying the verified body (§8). This bypasses the bus daemon completely, so
neither `eavesdrop` nor `bus_connections_check_reply` can interfere.

Which QtDBus call style the app uses: `RE-REGDONE.md` §1.1 shows
`CControlService::registerApplication` calls
`QDBusConnection::callWithCallback(msg, this, member, errorSlot, timeout=-1)`
@0x7cf4 — **asynchronous**. QtDBus `callWithCallback`/`asyncCall` maps to
`dbus_connection_send_with_reply` (returns a `DBusPendingCall`), whereas a
blocking `QDBusInterface::call(..., QDBus::Block)` maps to
`dbus_connection_send_with_reply_and_block`. So the **primary hook is
`dbus_connection_send_with_reply`**; hook `..._and_block` too for completeness.
Note `libNacStreamBridge.so` is already preloaded into MediaApp
(`rt-start.sh:225`) and already interposes QtDBus `createMethodCall` logging,
so a separate small `.so` (or a new hook inside that library — another agent's
scope) is needed; do **not** put it in `nac_regreply.c`, which is loaded into a
`busybox sleep`, not the app.

**(c2) Make the AEC sqlite DB writable (best of all; another agent's lane).**
If `aec.db.sqlite` can be created/populated (or the persistence层's
`databasePathAvailable(QString)` redirected to a writable tmpfs path), the real
AFW reaches `onDatabaseReady` and `CallerReference::send()` replies **natively
from the genuine AEC connection**, which satisfies reply tracking and needs no
forged reply, no eavesdropping and no app-side interposition. `nac_afw_init.c`
fix A is the first step toward this (all 8 extension ctors + `/tmp/aec.db.sqlite`
recovery path). This path also leaves the "REAL OS emulation" property intact.

---

## 7. Verified reply body signature

**Stock signature = `t((i)(i)ay)`.** NOT `y((i)(i)ay)`, NOT `(y((i)(i)ay))`.

Evidence (all from shipped firmware, read-only):

1. `nm -D`/strings of `libControlService.so` and `libAEC.so`:
   ```
   _ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE
   _ZN15IControlService22applicationIdAvailableEy
   _ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE
   _ZN19CApplicationManager22applicationIdAvailableEyRKN26NApplicationControlService19SApplicationContextE15CallerReference
   ```
   Itanium ABI `y` = **`unsigned long long`** (uint64). The C++
   `ApplicationId` is 64-bit. `toApplicationId(QVariant)` (libAEC @0x1f9b0)
   calls `QVariant::toLongLong()` (PLT @0x12238) — a 64-bit conversion.
2. AFW reply builder, `decomp/regdone/ann.libAEC.onReg-0x23000-0x23300.asm`
   lines 105-131:
   ```
   231a8: bl 0x12d78 <_ZN8QVariantC1Ey@plt>        ; QVariant(unsigned long long)
   231b8: bl 0x125e0 <_ZN12QDBusMessagelsERK8QVariant@plt>
   231f0: bl 0x12460 <_ZN8QVariantC1EiPKvj@plt>      ; QVariant(typeId,&ctx,flags)
   231fc: bl 0x125e0 <_ZN12QDBusMessagelsERK8QVariant@plt>
   2320c: bl 0x12cac <_ZN15CallerReference4sendEv@plt>
   ```
   QtDBus marshals `QVariant(ULongLong)` as D-Bus **`t` (UINT64)**. The
   `SApplicationContext` QVariant marshals via the registered stream operator.
3. `decomp/regdone/dis.libAEC.full.asm` @ `0x1f748`
   `_ZlsR13QDBusArgumentRKN26NApplicationControlService19SApplicationContextE`:
   `beginStructure` (outer), `beginStructure` + `<<int` + `endStructure`
   (`(i)`), again `beginStructure` + `<<int` + `endStructure` (`(i)`),
   `<<QByteArray` (`ay`), `endStructure` (outer) ->
   **`((i)(i)ay)`**. The demarshaller @0x1f7e8 mirrors it.
4. There is **no enclosing struct**: the callback slot is
   `1onRegistrationFinished(NApplicationControlService::ApplicationId,
   NApplicationControlService::SApplicationContext)` (2 parameters), so the
   reply has 2 top-level arguments. `(y((i)(i)ay))` would be 1 argument and
   would fail QtDBus demarshalling.

**Reconciliation with `notes/RE-REGDONE.md`.** That note states
`y((i)(i)ay)` at lines 28, 92, 179, 286 and says "uint64 appId = 1" at line
286 — internally inconsistent (D-Bus `y` is a BYTE, not uint64). The leading
`y` is a conflation of the **Itanium mangling `y` (ulonglong)** with the
**D-Bus type code `y` (BYTE)**. The shipped binaries show the AFW sends `t`.
Note also that QtDBus `callWithCallback` demarshals each argument into a
`QVariant` and converts to the slot parameter type, so **both `t` and `y` are
accepted** (`QVariant(ulonglong)` or `QVariant(uchar)` -> `unsigned long
long`). `NAC_REGREPLY_SIG=y|t` is therefore provided; **default `t`** matches
what the AFW actually sends. Body values: `appId = 1` (must be != 0, or
`CControlService::onRegistrationFinished` takes `errorDetected(3)`),
`SApplicationContext = ((int32:0)(int32:0) ay:"")`.

`dbus_message_new_method_return()` supplies DESTINATION and REPLY_SERIAL; the
daemon supplies SENDER. No explicit sender/destination is required, and QtDBus
expects the reply on the **same connection** that placed the call — which is
exactly what routing by destination + reply_serial gives.

---

## 8. Expected console markers in the NEXT QEMU boot

`nac_afw_init.c` (primary — MUST appear, proving the ctor path fired):
```
NAC_AFW_INIT_CTOR_BEGIN
NAC_AFW_INIT_BEGIN trigger=constructor
NAC_AFW_INIT_LIB i=1/8 path=/usr/lib/ovip/AppFwk/Core/private/Extensions/libPersistenceAccessManagement.so
NAC_AFW_INIT_DLOPEN_OK i=1 handle=0x...
NAC_AFW_INIT_INST i=1/8 lib=... inst=0x... CallerReference 0 -> N
NAC_AFW_INIT_LIB_DONE i=1/8 CallerReference=N
... (8 libs, i=1..8, with NAC_AFW_INIT_INST for each) ...
NAC_AFW_INIT_REGTYPE i=3 fn=_Z38registerApplicationControlServiceTypesv -> CallerReference=N
NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=1 tmp_writable=1
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_AFW_INIT_CTOR_END
```
(`NAC_AFW_INIT_DLOPEN_FAIL` / `NAC_AFW_INIT_INST_MISSING` would be failures.)

`nac_regreply.c` (fallback — arm + observation):
```
NAC_RT_REGREPLY_ARMED
REGREPLY_ADDRULE_OK rule=primary eavesdrop=true
REGREPLY_ADDRULE_OK rule=broad eavesdrop=true
REGREPLY_MONITOR_FAIL err=org.freedesktop.DBus.Error.UnknownMethod (1.8.20 has no BecomeMonitor; ...)
REGREPLY_ARMED secs=900 appid=1 sig=t eavesdrop=1 send=1 monitor=FAIL
REGREPLY_REPLY_TRACKING dbus1.8 check_reply requires will_send_reply==AEC-owner; ...
REGREPLY_MSG shared type=1 member=onRegisterApplication sender=:1.x dest=com.ovip.afw.ApplicationExecutionControl ... serial=N
REGREPLY_MATCH member=onRegisterApplication sender=:1.x dest=... serial=N sig=t
REGREPLY SENT to=:1.x reply_serial=N out=M sig=t appid=1 answered=1
REGREPLY_DONE answered=1 seen=K waited_ticks=...
```
`REGREPLY_NO_EAVESDROP err=...` would mean the bus refused the rule (unexpected
here). `REGREPLY_NO_BUS` would mean wrong bus.

**Proof that the fix worked (what the lead must verify):**
1. `NAC_AFW_INIT_INST i=1/8 … i=8/8` all present (extension ctors ran), and
   `NAC_AFW_INIT_AEC_DB … present=1` (real AEC DB on tmpfs).
2. The app logs `MA - CMediaMain::onRegistrationDone() applicationID = 1`
   / `CControlService:onRegistrationFinished` (DLT capture currently fails
   with `ERROR: connect() failed!` — see residual unknowns).
3. `NAC_DBUS_CALL … method=onUnregisterApplication` **absent**, and
   `NAC_RT_APP_EXIT=0` **absent** / app process stays alive.
4. `NAC_RT_GLDIAG swap#` counters **sustained > 10** (r12/r13/r14 stopped at
   `swap#1`), and `sgnShowMainScreen` appears (master shows the app).
5. `live.ppm` has **nonblack pixels > 0** (r13 = 0 / 1,382,400).
6. If fix A fully works, the real AFW replies natively and
   `REGREPLY SENT` may legitimately be **absent** (the helper would still see
   the eavesdropped call via `REGREPLY_MSG` but the app is already satisfied);
   in that case the absence of `onUnregisterApplication` + sustained swaps is
   the success criterion, not `REGREPLY SENT`.

---

## 9. Residual unknowns / honest limits

- **Unverified at runtime**: no QEMU boot was run in this round. Whether
  constructing Qt plugin `QObject`s inside `__attribute__((constructor))`
  (before `QCoreApplication`) is safe on this Qt 5.5.0 / eglibc 2.18 image is
  unproven; `NAC_AFW_INIT_CTOR=0` provides an A/B escape hatch.
- Loading all 8 extensions may not by itself make `onDatabaseReady` fire:
  the persistence layer may still need a writable path signal
  (`databasePathAvailable(QString)`), a populated manifest DB, or the
  extension supervisor's normal `loadExtensions()` ordering. The
  `NAC_AFW_INIT_AEC_DB … present=` marker is the definitive check.
- The app's DLT log is empty in every boot (`DLT_DUMP_BEGIN` /
  `ERROR: connect() failed!`), so `onRegistrationFinished` /
  `onRegistrationDone` / `Registration failed` cannot be confirmed from the
  console. Another agent may need to fix `dlt-receive`.
- `t` vs `y`: `t` is what the AFW's `QVariant(unsigned long long)` produces,
  but QtDBus's loose QVariant conversion means `y` also works. If the next boot
  shows the reply delivered but `onCallError`, flip `NAC_REGREPLY_SIG=y`.
- Late `org.freedesktop.DBus.Error.NoReply` from the unlinked pending reply
  (§4.2) is possible but considered harmless.
- `BecomeMonitor` is genuinely absent in libdbus 1.8.20; layer (b) is a
  forward-compatibility stub only.
- `nac_regreply.c` is loaded into `/bin/busybox sleep 1000` (rt-start.sh:208),
  **not** into MediaApp. The app-side interposition fallback (§6 c1) therefore
  needs a different `.so` / different preload line and is out of this round's
  scope.
- Nothing here is vehicle-tested; all guest state is RAM/tmpfs/bind-mount only,
  consistent with `snapshot=on`.
