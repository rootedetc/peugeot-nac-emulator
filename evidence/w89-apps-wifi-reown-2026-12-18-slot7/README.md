# W89 Wave 2C Objective 2 — WiFi proxy gate re-own discriminator (Slot 7, 2026-12-18)

Gated run: `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7` via `sh tools/qemu_gate.sh`,
`snapshot=on`; rootfs-sd.img sha256 `6c83c8b1…387d` identical before/after
(`rootfs-sha256.before.txt` / `rootfs-sha256.after.txt`); no slot-7 lock or
QEMU process left (`slot7-lock-after.txt`, `slot7-qemu-after.txt`).
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
Env: `run.sh` (W88 run A base + `NAC_WIFI_MOCK_REOWN=1`).

## Question

W88 run A proved InternetApplication runs
`CWifiManagerService::initializeWifiProxyService()` (libAfwWifiFrameworkService.so)
while the NAC_WIFI_MOCK owner held `com.contiautomotive.WIFI.MgrService` from
boot, yet the mock received **0** method calls and no `sltServiceRegistered`
DLT line exists. Why?

## Static root cause (shipped binaries)

Shipped `libQt5DBus.so.5.5.0` `QDBusConnectionPrivate::watchService()`
only `connectSignal()`s a `NameOwnerChanged` match — it never queries the
current owner, so a name owned BEFORE the app's `CWifiManagerService` ctor
ran never produces `serviceRegistered`. Chain: watcher →
`sltServiceRegistered` → `IWifiManagerService::sgnServiceRegistered` →
app-side receiver → `getStatus()`. On the car `wifimgr` starts after the
HMI, so the transition exists there; in the emulator the mock owned the
name from boot, so no transition ever occurred.

## Discriminator and result

`NAC_WIFI_MOCK_REOWN=1` (41-wifi-mock.sh): wait until the app owns
`com.ovip.hmi.internet.InternetDataService`, then kill + relaunch the mock
once — a real NameOwnerChanged transition.

Console markers (console-full.log.gz):
`NAC_WIFI_MOCK_REOWN=waiting app_owned_after=220s` → `kill pid=4277` →
`relaunch pid=5595` → `done`; the relaunched mock re-acquired the name
(second `NAC_WIFI_MOCK_NAME_OWNED` in `guest-logs/nac-wifi-mock.log`).

**Watcher-level root cause CONFIRMED live** — first time ever, the shipped
app logged both transitions (`app-logs/nac-dlt-apps-drive.log`):

- `void CWifiManagerService::sltServiceUnregistered(QString) service
  "com.contiautomotive.WIFI.MgrService" has been unregistered`
- `void CWifiManagerService::sltServiceRegistered(QString) service
  "com.contiautomotive.WIFI.MgrService" has been registered`

(W88 run A: neither line exists.)

**But a second gate remains**: the mock log still shows only the two
`NAME_OWNED` lines — **zero** `NAC_WIFI_MOCK_CALL` lines, no
`sltGetStatusReplyReceived` in the DLT export. Even after
`sltServiceRegistered` ran and `sgnServiceRegistered` was emitted, the app
issued no `GetStatus`/method call to the mock. The next discriminator is
the app-side receiver of `sgnServiceRegistered` (InternetApplication
contains `2sgnServiceRegistered(QString )` + `1sltServiceRegistered(QString)`):
which object connects it, and what does that receiver gate `getStatus()` on
(HMI state, LUC connection — `InternetHMIMain … Connecting to LUC` appears
in the same capture — feature availability, or app context)?
`InternetDBusServer::sltWiFiAvailabilityChanged(TRUE)` /
`sltWiFiStateChanged(1)` still fire from the app's own logic, independent
of any MgrService call.

Honest claims: (1) the Qt5.5 watcher transition gate is real and was the
reason W88 saw zero calls with a boot-time owner; (2) removing that gate is
NOT sufficient to make the app call the mock — a downstream gate exists and
is now precisely located between `sgnServiceRegistered` emission and
`getStatus()`.
