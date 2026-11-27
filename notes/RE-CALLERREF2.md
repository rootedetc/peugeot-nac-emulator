# RE-CALLERREF2 — libAEC.so CallerReference registration: exact call sequences and guards

Target: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so`
(ARM32 ELF, stripped; all addresses are link-time vaddrs).

Method: host Apple-LLVM `objdump -d --start-address=.. --stop-address=..` + `nm -D -S` + `strings -a` +
`decomp/afw-callerref/elf32.py` (GOT/section/reloc resolver). Raw dumps saved under
`decomp/afw-callerref/dis.*.asm`; dynsym lists in `decomp/afw-callerref/libAEC.dynsym.{defined,undef}.txt`.
GOT base for the ctor is `r5 = 0x4c6f8` (= `.got`); GOT slots resolved via `.rel.dyn` GLOB_DAT entries.

---

## Q1 — `CApplicationExecutionControl::CApplicationExecutionControl` @0x198dc (size 0x27c): guards and call order

**Answer: there is NO early return and NO singleton guard and NO qApp/`QCoreApplication::instance()` check in the ctor.
The ctor runs straight through to the CallerReference registration.** `libAEC.so` imports **zero** `QCoreApplication`/`qApp`
symbols (checked `nm -D -u`: no match), so no code in this library can even test qApp.

Exact BL sequence (dump: `decomp/afw-callerref/dis.ctor-0x198dc.asm`):

| call site | BL target (PLT) | resolved callee | args |
|---|---|---|---|
| 0x19918 | 0x12778 | `QObject::QObject(QObject*)` (`_ZN7QObjectC2EPS_`) | parent=0 |
| 0x19944 | 0x12a54 | `CApplicationManagementService::C1(QObject*)` → local **0x13748** | parent=0 (member @this+0x10) |
| 0x19954 | 0x123ac | `CApplicationControlService::C1(QObject*)` → local **0x1d89c** | parent=0 (member @this+0x20) |
| 0x19964 | 0x12b80 | `CPolicyManager::C1(CApplicationExecutionControl const&)` → **0x2835c** | this (member @this+0x2c) |
| 0x19978 | 0x12d90 | `CApplicationManager::C1(CApplicationExecutionControl&, CPolicyManager&)` → **0x26124** | (member @this+0x60) |
| 0x19988 | 0x11df4 | `QThread::QThread(QObject*)` | parent=0 (member @this+0x248) |
| 0x1999a0–0x199b8 | — | **DLT log-level check only**: `AEC_DLT_CONTEXT` (GOT 0x4ce24) → `[ctx+8]` byte; if `> 3` → 0x19a74 `dlt_user_log_write_start/string/finish`. Gates only a log write, **not** registration. | |
| 0x199c8 | — | `r1 = pc + 0x20b54 = 0x3a524` → string **"CallerReference"** (verified by read: `CallerReference\0`) | |
| 0x199cc | 0x12acc | `QMetaObject::normalizedType(char const*)` (`_ZN11QMetaObject14normalizedTypeEPKc`) | r0=sret QByteArray (sp+16), r1=0x3a524 |
| 0x199f8 | 0x1261c | **`QMetaType::registerNormalizedType(QByteArray const&, void(*)(void*), void*(*)(void*,void const*), int, QFlags<TypeFlag>, QMetaObject const*)`** — mangled `_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject` (6-arg overload; impl in libQt5Core.so.5.5.0 @ **0x35ea41f4**) | r0=&QByteArray, r1=`&QMetaTypeFunctionHelper<CallerReference,true>::Destruct` **@0x19e88** (GOT 0x4ce00), r2=`&…::Construct` **@0x1baec** (GOT 0x4cd94), r3=**24** (size 0x18), [sp]=**3** (flags), [sp+4]=**0** (metaObject = **nullptr**) |
| 0x19a14 | 0x12220 | `QArrayData::deallocate` (cleanup of the QByteArray) | |
| 0x19a1c | 0x12d84 | `CApplicationExecutionControl::initializeExecutionControl()` → local **0x195e0** | this |

So the "CallerReference" name string @0x3a524 goes to `QMetaObject::normalizedType` (call 0x199cc), and the resulting
QByteArray is passed as arg1 to `QMetaType::registerNormalizedType` (call 0x199f8) — **not** to
`qRegisterMetaType<CallerReference>` and **not** with `&CallerReference::staticMetaObject` (that slot is nullptr here;
`staticMetaObject` is @0x4c520). This is a plain `qRegisterMetaType`-style name registration: name→id, size 24,
flags 3, Construct/Destruct helpers. **No D-Bus marshall operators are registered for CallerReference here** (see Q4).

**The singleton guard is NOT in the ctor — it is in `qt_plugin_instance` @0x32f80** (dump `dis.qt_plugin_instance-0x32f80.asm`):

```
32fa8: ands r7, r0, #1        ; guard word & 1
32fb0: beq  0x33004           ; -> __cxa_guard_acquire
33008: bl   __cxa_guard_acquire   (PLT 0x12c58)
3300c: cmp  r0, #0 ; beq 0x32fb4  ; someone else is constructing -> return existing
33018/3301c: str r7, [r6,#4/#8] ; store "constructing" state
33020: bl   __cxa_guard_release
33038: bl   __aeabi_atexit    ; dtor for the static
33040: mov  r0, #600          ; sizeof(CApplicationExecutionControl)
33044: bl   _Znwj             ; operator new(600)
3304c: bl   CApplicationExecutionControl::C1Ev  (PLT 0x12478 -> 0x198dc)
```

i.e. `qt_plugin_instance` = `__cxa_guard`-protected one-time `new CApplicationExecutionControl()` (600 bytes) +
`QtSharedPointer::ExternalRefCountData::getAndRef` (0x3305c). No qApp check there either.

The member ctors run their own registration: `CApplicationControlService::C1` @0x1d89c calls
`registerApplicationControlServiceTypes()` as its first action (BL 0x1d8e0 → PLT 0x1228c → **0x1f9fc**, dump
`dis.ctrlSvcCtor-0x1d89c.asm`); `CApplicationManagementService::C1` @0x13748 calls
`registerApplicationManagementServiceTypes()` (PLT 0x12d30 → **0x1dfb8**).

---

## Q2 — `registerApplicationControlServiceTypes` @0x1f9fc (size 0x2e8, "sz 744"): everything it registers

Dump: `decomp/afw-callerref/dis.regACS-0x1f9fc.asm`. Name strings resolved from pc-relative refs:

| call site | call | type name string (addr) |
|---|---|---|
| 0x1fa28 | `QMetaObject::normalizedType` | `"NApplicationControlService::ApplicationId"` @0x3b270 |
| 0x1fa34 | `QMetaType::registerNormalizedTypedef(QByteArray const&, int)` | typedef → **id 5** (`mov r1,#5`; QMetaType::ULongLong = quint64) |
| 0x1fa64, 0x1fa90 | `qRegisterMetaType<NApplicationControlService::EApplicationState>(int, char const*, …)` (impl **0x203b8**) ×2 | `"…::EApplicationState"` @0x3ae40 |
| 0x1faac | `QDBusMetaType::registerMarshallOperators(int, marshall, demarshall)` | EApplicationState (fn ptrs = local helper blocks in 0x1fee0–0x20110) |
| 0x1fac0, 0x1faec | `qRegisterMetaType<…::EStartupMode>` (impl **0x20510**) ×2 | @0x3b1d4 |
| 0x1fb08 | `registerMarshallOperators` | EStartupMode |
| 0x1fb1c, 0x1fb48 | `qRegisterMetaType<…::SApplicationContext>` (impl **0x20668**) ×2 | @0x3b200 |
| 0x1fb64 | `registerMarshallOperators` | SApplicationContext |
| 0x1fb78, 0x1fba4 | `qRegisterMetaType<…::SApplicationMetadata>` (impl **0x207c0**) ×2 | @0x3ae70 |
| 0x1fbc0 | `registerMarshallOperators` | SApplicationMetadata |
| 0x1fbd4, 0x1fc00 | `qRegisterMetaType<…::EApplicationControlServiceErrors>` (impl **0x20918**) ×2 | @0x3b230 |
| 0x1fc1c | `registerMarshallOperators` | EApplicationControlServiceErrors |

**CallerReference is NOT in this list** — no `_Z17qRegisterMetaTypeI15CallerReference…` and no
`qRegisterNormalizedMetaType` with the CallerReference name exists in libAEC (dynsym grep confirms: the only
CallerReference symbols are ctor/dtor/send/vtable/staticMetaObject + the two `QMetaTypeFunctionHelper` instances).

**`qDBusRegisterMetaType` is never called by name**, but the identical effect is produced inline: each type gets
`qRegisterMetaType<T>(name)` twice (once for the named registration, once inside the inlined `qDBusRegisterMetaType<T>`)
followed by `QDBusMetaType::registerMarshallOperators(id, marshall, demarshall)` — exactly what
`qDBusRegisterMetaType<T>()` expands to. So QtDBus marshalling IS registered for the 5 service types + the
ApplicationId typedef, **but not for CallerReference**.

For completeness, `registerApplicationManagementServiceTypes` @0x1dfb8 (dump `dis.regAMS-0x1dfb8.asm`) registers:
typedef `"NApplicationManagementService::ApplicationList"` @0x3b194 → `qRegisterNormalizedMetaType<QList<quint64>>`
(impl **0x1e7cc**) + marshall ops; `"QList<qint32>"` @0x3b1c4 → `qRegisterNormalizedMetaType<QList<int>>` (**0x1eb5c**,
called again at 0x1e210 after rebuilding the name via `QMetaType::typeName/strlen/QByteArray::append/endsWith`) +
marshall ops; `"…::EApplicationManagementServiceErrors"` @0x3aea4 → `qRegisterMetaType<…>` (impl **0x1e674**) ×2 +
marshall ops.

---

## Q3 — does calling `qt_plugin_instance` from an LD_PRELOAD ctor before main (no QCoreApplication) register anything?

**Evidence says the QMetaType registration is NOT qApp-gated and DOES take effect pre-main.** Guards actually present:

1. `qt_plugin_instance` @0x32f80: only the `__cxa_guard_acquire/release` singleton guard quoted in Q1
   (`ands r7,r0,#1; beq → 0x33004 → bl __cxa_guard_acquire`; `new(600)` + ctor at 0x33040–0x3304c). No qApp test.
2. The ctor @0x198dc: no early return; the only pre-registration branch is the DLT log-level byte check
   (0x199a8: `ldr r0,[r5,0x72c]` → `AEC_DLT_CONTEXT`, `ldr r2,[r0,#8]; cmp r2,#0; beq skip; ldrsb r7,[r2]; cmp r7,#3; bgt log`)
   which gates only a `dlt_user_log_write_*` call.
3. `libAEC.so` dynsym imports contain **no** `QCoreApplication::*`/`qApp` symbol at all (`nm -D -u` grep empty), so the
   plugin/ctor code cannot branch on qApp.
4. libQt5Core `QMetaType::registerNormalizedType` (6-arg) @0x35ea41f4 (dump
   `dis.Qt5Core.registerNormalizedType.asm`): its only calls are QByteArray/QVector/QReadWriteLock/
   `QMetaType::typeFlags`/`sizeOf` and two `QMessageLogger::fatal` ODR checks —
   `"QMetaType::registerType: Binary compatibility break. Type flags for type '%s' [%i] don't match…"` (@0x36016388)
   and `"…Size mismatch for type '%s' [%i]…"` (@0x36016188). **No `QCoreApplication::self()`/`instance()` call.**
   The registry is a process-global vector + `QReadWriteLock` + `__cxa_guard` (QGlobalStatic-style), created on first
   use regardless of qApp.
5. libQt5DBus `QDBusMetaType::registerMarshallOperators` @0x363a8e88: only `QReadWriteLock` + `QVector<QDBusCustomTypeInfo>`
   writes + `__cxa_guard` — no qApp dependency. `QDBusConnection::systemBus()` @0x363662b8 likewise has no qApp fatal —
   it is `__cxa_guard`-protected lazy `new QDBusConnectionManager` (QDaemonThread + `moveToThread` + `QThread::start`),
   which works pre-main.

**Conclusion:** the guard/condition you asked about does not exist in the registration path — there is no
`if (!QCoreApplication::instance())` anywhere in `qt_plugin_instance`/ctor/`registerNormalizedType`/`registerMarshallOperators`.
An LD_PRELOAD ctor that dlopens libAEC and calls `qt_plugin_instance` pre-main **does** execute the ctor and **does**
register `CallerReference` (name→id) plus all regACS/regAMS types in the process-global registries. The `__cxa_guard`
also makes the later `QPluginLoader::instance()` in `ApplicationFwkCore` return the same singleton (idempotent).

What *is* qApp/thread-sensitive in the chain is only the D-Bus side (`initializeExecutionControl` @0x195e0:
`QDBusConnection::systemBus()` @0x19634/0x1968c → `registerObject(path,…)` @0x1965c/0x196b4 → `setupConnections` @0x197bc →
`moveToThread` ×2 @0x1981c/0x19828), and the relay itself requires the signal to be emitted in the adaptor object's
thread (`"QtDBus: cannot relay signals from parent %s(%p "%s") unless they are emitted in the object's thread…"`,
libQt5DBus .rodata). None of these gate the QMetaType name registration.

---

## Q4 — what D-Bus signature does CallerReference need / have?

**It has none.** Rootfs-wide grep: no `qDBusMarshallHelper<CallerReference>`, no
`operator<<(QDBusArgument&, CallerReference const&)` (`_ZlsR13QDBusArgumentRK15CallerReference`) or `operator>>`
anywhere under `usr/` — the only CallerReference symbols are in libAEC.so (ctor/dtor/send/vtable/staticMetaObject/
QMetaTypeFunctionHelper). CallerReference is a QObject wrapping the incoming D-Bus call
(ctor @0x15a34 uses `QDBusContext::calledFromDBus/message/connection`; log strings `"CallerReference: a dbus call."`,
`"CallerReference:: not a dbus call!"`, DLT context `"CLRF"`).

Why that matters — the relay gate in libQt5DBus.so.5.5.0:

- `qDBusParametersForMethod(QList<QByteArray>…, …)` @0x3639f5a0 (dump `dis.Qt5DBus.qDBusParametersForMethod.asm`),
  per parameter: `QMetaType::type(QByteArray)` @0x3639f778 — if 0 → error; else
  `QDBusMetaType::typeToSignature(type)` @0x3639f78c — if 0 → error. The error text
  `"Type not registered with QtDBus in parameter list: "` is at .rodata **0x363bdf30** (file off 0x7df30), referenced at
  **0x3639fd6c**; the outer message `"QDBusAbstractAdaptor: Cannot relay signal %s::%s: %s"` is at **0x363bd100**
  (file off 0x7d100).
- `QDBusMetaType::typeToSignature(int)` @0x363aaec0 (dump `dis.Qt5DBus.typeToSignature.asm`): types 1..37 → builtin
  jump table; user types → `customTypes` QVector indexed by type id: `cmp r5, [vec+4]; bge → return 0` (0x363ab100/0x363ab104);
  if `signature` cached (not null) → return it (0x363ab12c); else `ldr r3,[entry+4]` (marshall fn);
  **`cmp r3,#0; beq 0x363ab2f8 → mov r4,#0 → return 0`** (0x363ab338–0x363ab340); only if marshall != 0 does it call
  `QDBusArgumentPrivate::createSignature(type)` @0x363ab358 (impl 0x363a0684, which marshalls a dummy via
  `QDBusMetaType::marshall` to capture the signature).
  → **A user type without `registerMarshallOperators` can never get a signature: `typeToSignature` returns 0.**
- `QDBusMetaType::registerMarshallOperators` @0x363a8e88 only stores {marshall, demarshall} into
  `QVector<QDBusCustomTypeInfo>` under a write lock (verified: no metaObject/qApp logic), so it does not auto-derive
  `'o'` for QObject-derived types.

Since the ctor registers CallerReference only via `QMetaType::registerNormalizedType` (and with metaObject=nullptr,
so `QMetaType::metaObjectForType(id)` is also null), `typeToSignature(CallerReference_id)` hits the
`marshall == 0 → return 0` branch. Hence the signal emit `CApplicationControlService::registerApplication(SApplicationMetadata const&, CallerReference)` @0x34288
(dump `dis.signal-regApp-0x34288.asm` — just builds argv {0, &metadata, &callerRef} and calls
`QMetaObject::activate(this, &staticMetaObject, 1, argv)` @0x342c4, PLT 0x11c8c) **cannot be relayed by QtDBus**:
`QDBusAdaptorConnector::relay` @0x363905a8 → `qDBusParametersForMethod(QMetaMethod,…)` @0x363624d4 → error →
`Cannot relay signal CApplicationControlService::registerApplication: Type not registered with QtDBus in parameter list: CallerReference`.

**Signature CallerReference needs:** as a QObject-derived D-Bus-call handle it would marshall as a single object
path **`o`** (the caller's path, i.e. `arg << QDBusObjectPath(...)`), or a custom struct — whichever
`operator<<`/`operator>>` pair is registered. None exists in the firmware, so any marshall operators must be
supplied externally (guest script) via `QDBusMetaType::registerMarshallOperators`.

---

## Minimal call sequence to register CallerReference with QtDBus (symbols)

```c
// in the AFW process (ApplicationFwkCore), after dlopen("…/Extensions/libAEC.so") and qt_plugin_instance():
// 1) name -> QMetaType id  (this is exactly what ctor @0x198dc does at 0x199cc/0x199f8):
QByteArray norm = QMetaObject::normalizedType("CallerReference");          // _ZN11QMetaObject14normalizedTypeEPKc  (libQt5Core)
int id = QMetaType::registerNormalizedType(                                 // _ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject  (libQt5Core @0x35ea41f4)
        norm,
        &QtMetaTypePrivate::QMetaTypeFunctionHelper<CallerReference,true>::Destruct,   // libAEC @0x19e88
        &QtMetaTypePrivate::QMetaTypeFunctionHelper<CallerReference,true>::Construct,  // libAEC @0x1baec
        24 /*size*/, (QMetaType::TypeFlags)3, nullptr /*metaObject*/);
// 2) the missing QtDBus half — marshall operators (pick signature "o" = QDBusObjectPath, or a struct):
QDBusMetaType::registerMarshallOperators(                                   // _ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE  (libQt5DBus @0x363a8e88)
        id, &myMarshallCallerReference /*arg << QDBusObjectPath(...) or beginStructure…*/,
        &myDemarshallCallerReference);
// equivalent one-liner if operator<</>> for CallerReference are defined: qDBusRegisterMetaType<CallerReference>();
```

Calling **`qt_plugin_instance` at `QCoreApplication::exec()` time (after qApp exists) is sufficient for step 1**
(it is exactly what the real boot does via `QPluginLoader::instance()` in `ApplicationFwkCore`, and it is
idempotent thanks to the `__cxa_guard` in `qt_plugin_instance` @0x32f80 — a pre-main LD_PRELOAD call and the
later plugin-loader call return the same singleton). But step 1 **alone is not sufficient for the D-Bus relay**
of the by-value `CallerReference` parameter: `QDBusMetaType::typeToSignature` requires
`registerMarshallOperators` (marshall != 0) for the type id, otherwise it returns 0 and the relay aborts with
"Type not registered with QtDBus in parameter list: CallerReference". So a guest script that only calls
`qt_plugin_instance` (whenever) fixes `QMetaType::type("CallerReference")` but must additionally register
marshall operators (step 2, signature `o`/struct) to make `CApplicationControlService::registerApplication`
actually relay over D-Bus.

---

## Evidence index (libAEC.so vaddrs unless noted)

- `qt_plugin_instance` 0x32f80 (guard: 0x32fa8/0x33008/0x33020/0x33040–0x3304c); `qt_plugin_query_metadata` 0x32f30
- ctor `CApplicationExecutionControl::C1/C2` 0x198dc (size 0x27c): BLs 0x19918 QObject, 0x19944 MgmtSvc→0x13748,
  0x19954 CtrlSvc→0x1d89c, 0x19964 Policy→0x2835c, 0x19978 AppManager→0x26124, 0x19988 QThread,
  0x199cc `QMetaObject::normalizedType("CallerReference"@0x3a524)`, 0x199f8 `QMetaType::registerNormalizedType`
  (Destruct 0x19e88 via GOT 0x4ce00, Construct 0x1baec via GOT 0x4cd94, size=24, flags=3, metaObject=0),
  0x19a1c `initializeExecutionControl`→0x195e0
- `CApplicationControlService::C1` 0x1d89c: BL 0x1d8e0 → `registerApplicationControlServiceTypes` 0x1f9fc
- `registerApplicationControlServiceTypes` 0x1f9fc (0x2e8): typedef ApplicationId→5 (0x1fa28/0x1fa34), then
  EApplicationState / EStartupMode / SApplicationContext / SApplicationMetadata / EApplicationControlServiceErrors,
  each `qRegisterMetaType<T>` ×2 + `QDBusMetaType::registerMarshallOperators` (0x1faac/0x1fb08/0x1fb64/0x1fbc0/0x1fc1c);
  local marshall helper blocks 0x1fee0–0x20110 (beginStructure/ls/endStructure). **No CallerReference.**
- `registerApplicationManagementServiceTypes` 0x1dfb8 (0x4c0): ApplicationList typedef → QList<quint64> (0x1e7cc),
  QList<int> (0x1eb5c), EApplicationManagementServiceErrors (0x1e674), each + marshall ops
- signal `CApplicationControlService::registerApplication(SApplicationMetadata const&, CallerReference)` 0x34288:
  only `QMetaObject::activate` @0x342c4
- `CallerReference::C1(ICommunicationChannel&)` 0x15a34; `send()` 0x14e58; vtable 0x4c4e8; `staticMetaObject` 0x4c520;
  `_ZTS15CallerReference` 0x40610; helper Destruct 0x19e88 / Construct 0x1baec
- libQt5Core.so.5.5.0: `QMetaType::registerNormalizedType` 6-arg **0x35ea41f4** (no qApp call; ODR qFatals @0x36016388/0x36016188);
  `QCoreApplication::self` data symbol 0x360c2970
- libQt5DBus.so.5.5.0: `QDBusMetaType::typeToSignature` **0x363aaec0** (marshall!=0 gate at 0x363ab338–0x363ab340);
  `QDBusMetaType::registerMarshallOperators` **0x363a8e88**; `qDBusParametersForMethod(QList<QByteArray>…)` **0x3639f5a0**
  (QMetaType::type @0x3639f778, typeToSignature @0x3639f78c, error-string ref 0x3639fd6c);
  `QDBusAdaptorConnector::relay` 0x363905a8; `QDBusConnection::systemBus` 0x363662b8 (no qApp fatal);
  error strings: `"Type not registered with QtDBus in parameter list: "` .rodata 0x363bdf30 (file 0x7df30),
  `"QDBusAbstractAdaptor: Cannot relay signal %s::%s: %s"` 0x363bd100 (file 0x7d100)
- Dumps: `decomp/afw-callerref/dis.ctor-0x198dc.asm`, `dis.qt_plugin_instance-0x32f80.asm`,
  `dis.ctrlSvcCtor-0x1d89c.asm`, `dis.regACS-0x1f9fc.asm`, `dis.regAMS-0x1dfb8.asm`,
  `dis.initExecCtrl-0x195e0.asm`, `dis.signal-regApp-0x34288.asm`, `dis.callerRefCtor-0x15a34.asm`,
  `dis.Qt5Core.registerNormalizedType.asm`, `dis.Qt5DBus.typeToSignature.asm`,
  `dis.Qt5DBus.qDBusParametersForMethod.asm`, `dis.Qt5DBus.createSignature.asm`, `dis.Qt5DBus.relay.asm`,
  `dis.Qt5DBus.connMgrCtor.asm`; syms `libAEC.dynsym.defined.txt` / `libAEC.dynsym.undef.txt`
