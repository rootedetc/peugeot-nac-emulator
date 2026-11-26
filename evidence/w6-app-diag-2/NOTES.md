# w6-app-diag-2 — Apps-show live diagnostics round 2 + master RE breakthrough

Apps tile boot with seed/LUC/fake units/`NAC_RT_APP_DIAG=1` (no W1 hook).
App still FAIL (0 px, slots=0). This boot's job was to find any *stock*
callable show path; the answer is now definitive.

## Live D-Bus inventory of the stalled Internet app (recursive walk)

The InternetApplication process owns `com.wifiapp.service.dbus`, its private
`:1.x` connections, and `com.ovip.hmi.internet.InternetDataService`. A
recursive object-tree walk found exactly one real object:
`/WifiAppServiceObj` with interface `com.wifiapp.service.dbus` and the single
method `getAvailability`. **The app exports no show/main-screen method**, so a
direct stock D-Bus call like the four working tiles' domain-show methods does
not exist for it.

## Master RE (full libHMIMasterLib decompile, 1162/2614 functions)

The only writers of the master's `mRequestedAppId` and the only show trigger:

- `ClientBroker::sltMainScreenActive(clientId, QString appId)` (descriptor
  type 1/2 only) -> `HMIMaster::setMainScreenActive(appId)` ->
  `HMIMaster::writeLastUserContext(appId)`, which sets `mRequestedAppId` **only
  after the persistence save succeeds**.
- `HMIMaster::notifyAlive(clientId, QString unit)` (reached from
  `ClientBroker::sltAlive`) compares `mRequestedAppId.indexOf(unit)`; on match
  it stores the unit and calls `startLUCApp()` (immediately when the LUC-delay
  flag is clear, else via the QTimer at 0x4b8) -> `ClientBroker::
  notifyShowMainScreen` -> `sgnShowMainScreen`.
- `ClientBroker::sltLUCEnable()` only calls `startLUCApp()` while its one-shot
  LUC-delay flag is set; it always clears it.

So every path to `sgnShowMainScreen` needs `mRequestedAppId` to already contain
the app's unit — i.e. a working persistence read. No reply-shim can substitute:
the filter is inside the shipped process.

## Factory fallback is now known exactly

The two static fallback QStrings are initialised at library init from compiled
constants (first function of `libHMIMasterLib`):

- `readLastUserContext()` cold fallback: **`ovip-sys-radio-app.service`**
- `fallbackLUC()` factory app: **`ovip-sys-hmi-settings.service`**

With PCL dead (no factory RCT) `mRequestedAppId` becomes the radio unit, so an
Internet/Navigation app can never match. This also explains why a cold emulator
rootfs would try to restore the *radio* LUC app, not the Internet one.

## Where the missing data comes from (vendor script, shipped)

`/usr/bin/run_after_Full_SWL.sh` (shipped) documents the factory provisioning
recipe: `persadmin_tool -c install -p PSA_NAC_WAVE2_ALL_ResourceInstallation.tar.gz`
plus `genivi-pers_4096.ubifs.fsn` flashed to the NAND persistency volume — both
are **USB-key/factory files, not part of the shipped emulator artifacts**.
That is the hard data gap behind `Not RCT available for application
ovip-sys-hmi-uifwkmasterprocess`.

## Conclusion for Apps/Nav

Blocked on vendor-provisioned persistence data. Options: (A) obtain the NAND
persistency image / resource installation tarball; (B) explicitly authorize a
runtime fixture that injects the missing persisted Last-App-Id into the master
memory (documented workaround, not a stock-flow proof). Nothing was faked here.

vehicle_tested=false, installable=false.
