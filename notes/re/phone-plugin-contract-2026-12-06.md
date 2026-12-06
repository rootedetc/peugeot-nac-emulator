# Phone plugin contract — static pins, 2026-12-06

Status: **static contract + offline tests only. No QEMU run, no frame, no
vehicle.** `vehicle_tested=false`, `installable=false`.

## Why this note exists

The phone tile already renders the **real** no-phone screen. With nothing
changed, `emulator-rt/guest/nac-tile-apps.sh` starts `/usr/bin/hfc` and
`/usr/bin/TelephonyService`, then the shipped `/usr/bin/ovip/Conn/PhoneApplication`.
The shipped Bluetooth plugin `/usr/bin/PhonePluginBtWrapper` is **not** started,
so TelephonyService has no plugin to aggregate and `PHONE_0004` always takes the
`PHONE_0004DisconnectedContentArea.qml` branch. Evidence: `evidence/r32`,
`evidence/final-phone` (11,904 px, "Bluetooth search" / "No phone connected").

The missing provider is the plugin boundary, not the app or the telephony
service:

```
PhoneApplication (shipped)
  -> libAfwPhoneFrameworkService (QSF proxies, shipped)
  -> com.contiautomotive.TelephonyService /com/contiautomotive/TelephonyService/TSObject (shipped)
  -> com.contiautomotive.PhonePlugin_BT /com/contiautomotive/PhonePlugin_BT/PPObject
```

`/usr/bin/PhonePluginBtWrapper` owns that plugin name on the car. A data-only
stand-in (`emulator-rt/guest-src/nac_phone_mock.c`) owns it instead, only when
`NAC_TILE_PHONE_MODE=paired|no-phone`. It never replaces PhoneApplication,
TelephonyService or hfc and paints nothing.

## Pinned artifacts

| Artifact | SHA-256 |
|---|---|
| `usr/bin/TelephonyService` | `3c730667ba1b0517663ec51fcda75393e1889285ae92e1cc10a137aa1d873682` |
| `usr/bin/PhonePluginBtWrapper` | `45f8e4d9bd21c016f00a68c655ed8759b4a52d0e12ad10af6bef7704c97932c8` |
| `usr/bin/hfc` | `1052c9c6f2966ddbdab1a6d67dc86e8f676b3d27516a1cb90163f87f395713ad` |
| `usr/bin/ovip/Conn/PhoneApplication` | `9b1017c67fef4195a5c74ac678dc5038441738a101a53b5310e7548440919074` |
| `usr/share/dbus-1/system-services/com.contiautomotive.PhonePlugin_BT.service` | `0fa98afdbd57c43a3930e99f97a798bf0054c65b35f40dfb7d4b1fcaedf7662e` |

The contract is re-parsed from the GDBus metadata in `TelephonyService` (client
proxy view) and `PhonePluginBtWrapper` (provider skeleton view) by
`tools/phone_service_contract.py`; the test skips when the read-only firmware
tree is not staged. It is not a transcription of an XML file: the interface
structs (`GDBusInterfaceInfo` → methods/signals → args) are walked directly.

## Contract

Bus `com.contiautomotive.PhonePlugin_BT`; object path
`/com/contiautomotive/PhonePlugin_BT/PPObject`. The stand-in answers exactly
these shipped interfaces:

| Interface | Members |
|---|---|
| `com.contiautomotive.PhonePlugin.Plugin` | `SetActivation(b)->(ii)`, `GetActivation()->b`, `GetDeviceConnection()->i`, `GetPhoneType()->i`, `GetPhoneName()->s`, `GetSupportedServices()->u`, `GetLastUnsolicitedError()->i`, `GetMacAddress()->s`; signals `ActivationChanged(i)`, `DeviceConnectionChanged(i)`, `SupportedServicesChanged(u)`, `LastUnsolicitedErrorChanged(i)`, `MacAddressChanged(s)` |
| `com.contiautomotive.PhonePlugin.Phone` | `GetBattery()->i`, `GetSubscriber()->(is)`, `GetModel()->s`, `GetIMEI()->s`, `GetManufacturer()->s`, `GetSWVersion()->s`, `GetServiceAvailability()->i`, `GetRoamingStatus()->i`, `GetSignalStrength()->i`, `GetOperatorName()->s`, `GetCountryCode()->q`, `SetVoiceRecognition(b)->(ii)`; matching `*Changed` signals |
| `com.contiautomotive.PhonePlugin.Audio` | gain/ECNR/handsfree setters + getters, `SetAudioActive(b)->(ii)` |
| `com.contiautomotive.PhonePlugin.BasicCall` | `Dial(s)`, `MemDial(s)`, `Redial`, `AnswerIncomingCall(b)`, `ReleaseActiveCall`, `SendDtmf(y)->b`, `GetCalls()->q+a(qiii(si)b)`, `GetRingState()->i`, `SetCallWaitingEnabled(b)`, `GetCallWaitingEnabled()->i` |
| `com.contiautomotive.PhonePlugin.ThreeWayCall` | all seven call-control methods -> `(ii)` |
| `com.contiautomotive.PhonePlugin.Apple` | `GetSiriStatus()->i`, `EnableSiriEyesFree(b)->(ii)` |

`TelephonyService.PluginManager.GetPhoneDeviceList` returns
`(q, a(sis))` — count + `(phoneId, phoneType, name)`. A plugin that returns
`GetActivation()=true` and a connected `GetDeviceConnection()` is what makes
the shipped app leave the disconnected content area. Numeric enums come from
`translateDbusToQt*`; `device_connection=2` is the value the `libphoneapi.so`
branch treats as the devices-available state (hypothesis to confirm in the
runtime frame, not a claimed fact).

## Opt-in surface

| Knob | Effect |
|---|---|
| `NAC_TILE_PHONE_MODE=off` (default) | no change; existing real no-phone path |
| `NAC_TILE_PHONE_MODE=paired` | start the plugin stand-in with one connected fixture |
| `NAC_TILE_PHONE_MODE=no-phone` | start it inactive with an empty device set |

The launcher waits for `NAC_PHONE_MOCK_NAME_OWNED` before starting
TelephonyService. The stand-in stands down with `NAC_PHONE_MOCK_NAME_BUSY` if
`PhonePluginBtWrapper` already owns the name. The wrapper also names
`com.contiautomotive.PhonePlugin_BT2` for a second instance; this stand-in owns
only the primary plugin, so a dual-phone device list is out of scope. Every call
is logged as `NAC_PHONE_MOCK_CALL`; an untaught member is answered with a D-Bus
`UnknownMethod` error and logged as `NAC_PHONE_MOCK_UNHANDLED`, so the next run
measures the missing contract instead of guessing it.

## Next runtime acceptance observation (no claim yet)

1. `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (builds
   `emulator-rt/guest/libNacPhoneMock.so`).
2. `NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_TILE_PHONE_MODE=paired \
   SIX_TILES=phone SIX_EVIDENCE=evidence/phone-paired-2026-12-06 \
   sh tools/qemu_gate.sh python3 tools/six_tile_witness.py`
   (one gated QEMU, normal snapshot lane).
3. Read, in order:
   - `NAC_PHONE_PROVIDER_READY name=com.contiautomotive.PhonePlugin_BT`
   - `NAC_PHONE_MOCK_NAME_OWNED` in `/tmp/nac-phone-mock.log`
   - the `NAC_PHONE_MOCK_CALL` sequence from TelephonyService
   - `NAC_PHONE_MOCK_UNHANDLED`, if any
   - the `PHONE_0004` frame: connected content area (phone name / battery /
     signal) vs the known disconnected frame.
4. Compare with `NAC_TILE_PHONE_MODE=no-phone` and `off` baselines. A pixel
   change without `NAC_PHONE_MOCK_CALL` is not a provider pass; a call log
   without a connected frame is a no-claim with the exact missing member.

Offline run:

```sh
python3 -m unittest tests.test_phone_service_contract -v
NAC_PHONE_FIRMWARE_ROOT=/path/to/ubifs-root python3 tools/phone_service_contract.py
```

## 2026-12-06 completion attempt — GDBus properties are empty, activation did not forward

The previous "next runtime observation" suggested reading `GDBusPropertyInfo`
and answering `GetAll` with the same values. That hypothesis is now pinned
**empty**: the parser walks the actual `GDBusInterfaceInfo.properties` array in
both `usr/bin/PhonePluginBtWrapper` (provider) and `usr/bin/TelephonyService`
(client), and every `com.contiautomotive.PhonePlugin.*` interface has a NULL
property array. `tools/phone_service_contract.py` therefore asserts an empty
property list, and the stand-in's empty `a{sv}` `GetAll` answer is
contract-correct. The state is exchanged by methods/signals, not properties.

The same tool now pins the activation chain:

```text
TelephonyService.PluginManager.SetActivation(phoneID: s, activ: b) -> i
  -> PhonePlugin.Plugin.SetActivation(active: b) -> (ii)
  -> PhonePlugin.Plugin.ActivationChanged(active: i)
```

`emulator-rt/guest-src/nac_phone_mock.c` reads the boolean, stores it, and
emits `ActivationChanged`; `NAC_PHONE_MOCK_SET_ACTIVATION` makes the forward
visible. Gated run 12 (`evidence/phone-2026-12-06/app-phone-run12/`,
`zeron/orch-phone-complete`) drove the stock parent method before the app:

- first `NAC_TILE_PHONE_ACTIVATE` returned `reqError=4` and **never reached the
  plugin** (no `NAC_PHONE_MOCK_SET_ACTIVATION`);
- parent `GetActivation=1`, but `GetDeviceConnection=255`,
  `GetPhoneType=0`, `GetPhoneName=""`; the aggregate stayed
  `(com.contiautomotive.PhonePlugin_BT, 0, "")`;
- the mock answered the loader's `GetActivation`/`GetDeviceConnection`/
  `GetPhoneType` calls and emitted `ActivationChanged(1)` /
  `DeviceConnectionChanged(2)`; the frame remained the shipped disconnected
  content (11,904 px). HOME stayed `host-focus-only (rejected)`, so the run is
  **NO-CLAIM**.

Next discriminator: `count=1` from `GetPhoneDeviceList` is not activation
readiness. The launcher now retries the stock `SetActivation` for up to 10 s
and probes the bus name, fixture MAC (`3c:5a:b4:11:22:33`), fixture name
(`Pixel 7`) and empty string when the bus-name key still maps to connection
255. Read `NAC_TILE_PHONE_ACTIVATE`, `NAC_TILE_PHONE_AGGREGATE`,
`NAC_TILE_PHONE_KEY_PROBE` and the mock's `NAC_PHONE_MOCK_SET_ACTIVATION`
marker before another acceptance claim. `vehicle_tested=false`,
`installable=false`.
