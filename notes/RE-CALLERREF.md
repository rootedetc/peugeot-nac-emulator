# RE-CALLERREF: why `CApplicationControlService::registerApplication(...,CallerReference)` cannot be relayed in the QEMU lane, and how the real boot registers `CallerReference`

Firmware: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (ARM32, ELF, stripped).
All addresses below are **link-time vaddrs** of the named file. Tooling used: host `nm -D`, `strings -a`,
plus a small python ELF32/ARM BL-scanner written for this task at `decomp/afw-callerref/elf32.py`
(REA/Hopper refused the target with `cleanup_incomplete` on this macOS host, Ghidra not configured,
so static host tools were used per the fallback instruction).

## 1. Who owns what (grep `CallerReference` / `CApplicationControlService` over usr/lib+usr/bin)

| File | Role |
|---|---|
| `usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so` | owns class `CallerReference`, the adaptor `CApplicationControlService`, the plugin root `CApplicationExecutionControl`, and the registration functions |
| `usr/lib/ovip/AppFwk/Core/private/Extensions/libContentBrokerManager.so` | also defines `CallerReference` symbols + content-broker type registration |
| `usr/lib/ovip/AppFwk/Core/libControlService.so` | **client-side** lib (linked by apps via HmiAfwkBase): `CControlService::registerApplication` |
| `usr/bin/ovip/AppFwk/ApplicationFwkCore` | the AFW daemon; loads the Extensions dir via `QPluginLoader` |

`ApplicationFwkCore` itself contains **no** `CallerReference` string and imports none of the
register functions — it only dlopens the extension libs.

## 2. The D-Bus surface and the registerApplication handshake

Strings in `libAEC.so` / `libControlService.so`:

- bus name: `com.ovip.afw.ApplicationExecutionControl`
- object paths: `/com/ovip/afw/ApplicationExecutionControl/ControlService`
  (iface `com.ovip.afw.ControlService.ControlServiceInterface`, adaptor class `CApplicationControlService`)
  and `/com/ovip/afw/ApplicationExecutionControl/ManagementService`
  (iface `com.ovip.afw.ManagementService.ManagementServiceInterface`)
- client strings in `libControlService.so` (file offs): `com.ovip.afw.ControlService.ControlServiceInterface` @0xc204,
  `com.ovip.afw.ApplicationExecutionControl` @0xc280, `/com/ovip/afw/ApplicationExecutionControl/ControlService` @0xc8c0.

Flow (all addresses in `libAEC.so` unless noted):

1. Client: `libControlService.so` `CControlService::registerApplication(SApplicationMetadata const&)` @ **0x7b60**
   builds `QDBusMessage::createMethodCall("com.ovip.afw.ApplicationExecutionControl",
   "/com/ovip/afw/ApplicationExecutionControl/ControlService",
   "com.ovip.afw.ControlService.ControlServiceInterface", "registerApplication")`
   (BLs at 0x7c58–0x7cf4: `QVariant(int,const uint*)`, `QList<QVariant>::append`,
   `QString::fromAscii_helper`, `QDBusMessage::createMethodCall`, `setArguments`, `callWithCallback`).
   The client side registers its own metatypes from func ~0x7e40 →
   `registerApplicationControlServiceTypes()` @ **0x9528** (in libControlService.so), so **the app needs no fix**.
2. Server: slot `CApplicationControlService::onRegisterApplication(SApplicationMetadata const&, quint64, SApplicationContext&)` @ **0x1da60**
   constructs a `CallerReference` from the incoming message's `ICommunicationChannel`
   (BL `CallerReference::CallerReference(ICommunicationChannel&)` @0x1dac4 → **0x15a34**)
   then calls the signal `CApplicationControlService::registerApplication(SApplicationMetadata const&, CallerReference)` @ **0x34288**,
   which just does `QMetaObject::activate` (BLs at 0x342c4/0x3432c/0x34394).
3. Relay: `QMetaObject::activate` → `QDBusAdaptorConnector::relay` (libQt5DBus.so.5.5.0) →
   `qDBusParametersForMethod(QMetaMethod,...)` @ **0x3639fe6c** → `qDBusParametersForMethod(QList<QByteArray>,...)` @ **0x3639f5a0**,
   which per parameter calls `QMetaType::type(name)` (BL 0x3639f6a4/0x3639f778) and
   `QDBusMetaType::typeToSignature(type)` (BL 0x3639f6dc/0x3639f78c). If the type name is unknown
   or has no D-Bus signature it returns -1 and relay prints
   `QDBusAbstractAdaptor: Cannot relay signal %s::%s: %s` (string @ file off 0x7d100 in
   `usr/lib/libQt5DBus.so.5.5.0`) with `Type not registered with QtDBus in parameter list: ` (@0x7df30).
   → **In the AFW process, `QMetaType::type("CallerReference")` is UnknownType (or has no D-Bus
   signature) at relay time. That is the whole bug.**
4. `SApplicationMetadata` marshals as a D-Bus struct of **4 QStrings** (`(ssss)`):
   `operator<<(QDBusArgument&, SApplicationMetadata const&)` @ **0x1f898** =
   `beginStructure`, 4× `QDBusArgument::operator<<(QString const&)`, `endStructure`.
5. The app then blocks waiting for registration completion:
   `MediaApp` binary contains `MA - CMediaMain::onRegistrationDone() applicationID = ` and
   `onRegistrationDone`; `libHmiAfwkBase.so.1` exports `HmiAfwkBase::emitRegistrationDone(quint64)`.

## 3. Where `CallerReference` gets registered in the real boot

Registration is **not** in any static initializer; it is a side effect of plugin instantiation:

- `ApplicationFwkCore` `main` @ **0xb544** → init @0xcd6c → ExtensionsSupervisor start @ **0xe2b0**
  → `loadExtensions` @ **0xdde8**: `QDir("/usr/lib/ovip/AppFwk/Core/private/Extensions")`
  (string in binary), `entryInfoList`, `QLibrary::isLibrary`, then per file the loader func @ **0xda40**:
  `QPluginLoader::QPluginLoader`, `setFileName`, **`QPluginLoader::instance()`** (PLT stub 0xb124, call @0xda90);
  on null it logs `errorString()` + `" is an invalid extension and was unloaded"` and calls `unload()` @0xdad4.
- `libAEC.so`: `qt_plugin_instance` @ **0x32f80** (also `qt_plugin_query_metadata` @0x32f30; `.qtmetadata` present)
  → singleton-guarded (`__cxa_guard_acquire`) `new CApplicationExecutionControl()` →
  ctor @ **0x198dc**, which:
  - constructs `CApplicationManagementService` @0x13748 → calls `registerApplicationManagementServiceTypes()` @ **0x1dfb8**
    (qDBusRegisterMetaType for `QList<quint64>`, `QList<int>`, `EApplicationManagementServiceErrors`);
  - constructs `CApplicationControlService` @ **0x1d89c** → calls `registerApplicationControlServiceTypes()` @ **0x1f9fc**
    (qRegisterMetaType + `QDBusMetaType::registerMarshallOperators` for `EApplicationState`, `EStartupMode`,
    `SApplicationContext`, `SApplicationMetadata`, `EApplicationControlServiceErrors`; helpers
    `qDBusMarshallHelper<SApplicationMetadata>` @0x20328 / `qDBusDemarshallHelper<...>` @0x20370, struct marshallers @0x1f898/0x1f924);
  - then itself calls `QMetaObject::normalizedType("CallerReference")` (BL 0x199cc; name string @ **0x3a524**)
    + `QMetaType::registerNormalizedType(...)` (BL 0x199f8) with size `0x18`, flags `3`, and
    `&CallerReference::staticMetaObject` (@ **0x4c520**), using
    `QMetaTypeFunctionHelper<CallerReference,1>::Destruct` @ **0x19e88** / `Construct` @ **0x1baec**.
    **This is the `qRegisterMetaType<CallerReference>("CallerReference")` that makes the relay check pass.**
  - then `initializeExecutionControl()` @ **0x195e0**: `QDBusConnection::systemBus().registerObject(...)` twice
    (BLs 0x19634–0x196b4) for the two `/com/ovip/afw/ApplicationExecutionControl/...` paths, then `setupConnections`.
- `libContentBrokerManager.so`: `qt_plugin_instance` @ **0x1b0a0** → `CContentBrokerManager` ctor @0x12f54 →
  `CContentBrokerCommunicationHandler` ctor @ **0xcd90** → `registerContentBrokerMetaTypes()` @ **0x1501c**
  (`EContentBrokerRetCode`, `SAction`, `QList<SAction>`, `EActionStatus`);
  `registerControlServiceMetaTypes()` @ **0x14f44** registers typedef `NApplicationControlService::ApplicationId` → quint64
  (id 5) with `qDBusMarshallHelper<quint64>`/`qDBusDemarshallHelper<quint64>`.
- Note: **no** `qDBusMarshallHelper<CallerReference>` / `QMetaTypeId<CallerReference>` symbol exists anywhere in
  the rootfs (`grep -r` over usr). `CallerReference` is a QObject-derived type (`_ZTV15CallerReference` @0x4c4e8,
  `staticMetaObject` @0x4c520, `_ZTS15CallerReference` @0x40610, `send()` @0x14e58); the ctor registers it by
  value with the QMetaObject + flags=3, which is what lets QtDBus treat the signal parameter as an
  object-path-style QObject reference. So **QMetaType name registration is the missing piece**, exactly what
  the error text says.

## 4. Root cause in the QEMU lane

`ApplicationFwkCore` does map the extension libs (`/proc/<pid>/maps` showed libAEC.so etc.), i.e. the
supervisor's `loadExtensions` ran. But the relay error proves that at relay time the process's QMetaType
registry has no `"CallerReference"` entry, i.e. the `qt_plugin_instance` → `CApplicationExecutionControl`
ctor chain did **not** complete its registration in this lane (e.g. `QPluginLoader::instance()` returned
null / metadata verification failed and the supervisor took the "invalid extension" branch, or the app's
`registerApplication` call raced ahead of extension init). The D-Bus object/adaptor exists, so the slot runs,
but the adaptor signal `registerApplication(SApplicationMetadata, CallerReference)` cannot be relayed, the
registration-complete path never fires, and MediaApp parks in `CMediaMain::onRegistrationDone()`
(`/proc/pid/wchan = poll_schedule_timeout`), which matches REAL-APPS.md §2/§3c item 5.

## 5. Fix recipe (minimal, faithful to the real boot)

**Process to patch: `ApplicationFwkCore` only** (start it with an added `LD_PRELOAD`, e.g. in
`emulator-rt/guest/hmi-start.sh` `start_native framework ...` line). The app side needs nothing
(`libControlService.so` registers its own types).

Preferred: an LD_PRELOAD constructor that dlopens the already-present extension lib and calls its
exported plugin entry point — this runs the exact ctor chain the car runs (singleton-guarded, so the
supervisor's later `QPluginLoader::instance()` returns the same object; harmless if it already ran):

```c
/* libNacAfwTypeFix.so — build: arm-linux-gnueabihf-gcc -shared -fPIC -o libNacAfwTypeFix.so nac_afw_typefix.c -ldl */
#include <dlfcn.h>
#include <stdio.h>
typedef void *(*plugin_fn)(void);
__attribute__((constructor)) static void nac_afw_typefix_init(void) {
    static const char *libs[] = {
        "/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so",
        "/usr/lib/ovip/AppFwk/Core/private/Extensions/libContentBrokerManager.so",
    };
    for (unsigned i = 0; i < sizeof(libs)/sizeof(libs[0]); i++) {
        void *h = dlopen(libs[i], RTLD_NOW | RTLD_GLOBAL | RTLD_NOLOAD); /* already mapped by supervisor */
        if (!h) h = dlopen(libs[i], RTLD_NOW | RTLD_GLOBAL);             /* force it otherwise */
        if (!h) { fprintf(stderr, "NAC_AFW_FIX: dlopen(%s): %s\n", libs[i], dlerror()); continue; }
        plugin_fn inst = (plugin_fn)dlsym(h, "qt_plugin_instance");     /* C export, unmangled */
        if (inst) { void *o = inst(); fprintf(stderr, "NAC_AFW_FIX: %s qt_plugin_instance -> %p\n", libs[i], o); }
    }
}
```

This alone registers `CallerReference` (ctor @0x198dc) plus all control-service types
(`registerApplicationControlServiceTypes` @0x1f9fc via `CApplicationControlService` ctor @0x1d89c).

Granular alternative (if you don't want full plugin instantiation): call the exported registration
functions and replicate the ctor's CallerReference QMetaType registration via dlsym'd symbols:

```c
typedef void (*vfn)(void);
void (*regACS)(void) = dlsym(h, "_Z38registerApplicationControlServiceTypesv");   /* libAEC 0x1f9fc */
void (*regAMS)(void) = dlsym(h, "_Z41registerApplicationManagementServiceTypesv");  /* libAEC 0x1dfb8 */
/* CallerReference: QMetaType::registerNormalizedType(QByteArray("CallerReference"),
   &QMetaTypeFunctionHelper<CallerReference,1>::Destruct,   // _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructEPv  (0x19e88)
   &QMetaTypeFunctionHelper<CallerReference,1>::Construct,  // ...9ConstructEPvPKv (0x1baec)
   0, 0, 0x18 /*size*/, 3 /*flags*/, &CallerReference::staticMetaObject); // _ZN15CallerReference16staticMetaObjectE (0x4c520)
   via QMetaObject::normalizedType @ _ZN11QMetaObject14normalizedTypeEPKc and
       QMetaType::registerNormalizedType @ _ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject
   (both in libQt5Core; note normalizedType returns QByteArray by value => hidden sret pointer on ARM EABI) */
```

Also worth doing in the same lane: call `qt_plugin_instance` on
`libAppExecControlBackendPlugin.so` (0x12668) so the back-end plugin is instantiated too.

**Verification:** re-run the `NAC_RT_MODE=app` lane; `/tmp/nac-hmi-framework.log` must stop containing
`Cannot relay signal CApplicationControlService::registerApplication`, and the app should log
`MA - CMediaMain::onRegistrationDone() applicationID = ...` and leave `poll_schedule_timeout`.

## 6. Evidence index (addresses are link-time vaddrs)

- libAEC.so: `qt_plugin_instance` 0x32f80; `CApplicationExecutionControl::CApplicationExecutionControl` 0x198dc
  (normalizedType("CallerReference") BL 0x199cc, registerNormalizedType BL 0x199f8, name str @0x3a524);
  `initializeExecutionControl` 0x195e0 (registerObject BLs 0x1965c/0x196b4);
  `CApplicationControlService::CApplicationControlService` 0x1d89c (BL 0x1d8e0 → registerApplicationControlServiceTypes);
  `registerApplicationControlServiceTypes` 0x1f9fc; `registerApplicationManagementServiceTypes` 0x1dfb8;
  `CApplicationControlService::onRegisterApplication` 0x1da60 (CallerReference ctor BL 0x1dac4, signal call BL 0x1db3c);
  `CApplicationControlService::registerApplication` (signal) 0x34288 (QMetaObject::activate 0x342c4);
  `CallerReference` ctor 0x15a34, `send` 0x14e58, vtable 0x4c4e8, staticMetaObject 0x4c520,
  helper Destruct 0x19e88 / Construct 0x1baec; `operator<< SApplicationMetadata` 0x1f898 (4×QString struct).
- libContentBrokerManager.so: `qt_plugin_instance` 0x1b0a0; `CContentBrokerManager` ctor 0x12f54;
  `CContentBrokerCommunicationHandler` ctor 0xcd90 (BL 0xcdd4 → registerContentBrokerMetaTypes 0x1501c);
  `registerControlServiceMetaTypes` 0x14f44 (ApplicationId typedef → quint64 + marshall ops).
- libControlService.so (client): `CControlService::registerApplication` 0x7b60;
  `registerApplicationControlServiceTypes` 0x9528 (called from func ~0x7e40 @call 0x7fb4);
  strings: iface @0xc204, bus @0xc280, path @0xc8c0.
- ApplicationFwkCore: `main` 0xb544; supervisor start 0xe2b0 → loadExtensions 0xdde8 → loader 0xda40
  (`QPluginLoader::instance` PLT 0xb124, call 0xda90); extensions dir string
  `/usr/lib/ovip/AppFwk/Core/private/Extensions`; log strings `ExtensionsSupervisor: Loaded library`,
  `is an invalid extension and was unloaded`, `Extension name`.
- libQt5DBus.so.5.5.0: relay chain `QDBusAdaptorConnector::relay` →
  `qDBusParametersForMethod` 0x3639fe6c / 0x3639f5a0 (`QMetaType::type` + `QDBusMetaType::typeToSignature` per param);
  `QDBusConnectionPrivate::relaySignal` 0x3636cfa0; error strings file-off 0x7d100 (`Cannot relay signal %s::%s: %s`)
  and 0x7df30 (`Type not registered with QtDBus in parameter list: `).
- MediaApp: string `MA - CMediaMain::onRegistrationDone() applicationID = ` (blocks there in the QEMU lane).
