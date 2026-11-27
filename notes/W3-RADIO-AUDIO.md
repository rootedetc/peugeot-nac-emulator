# W3 — Radio and Audio (real apps/services, mock tuner/audio data)

Status: **real Radio QML frame captured** (`evidence/m3-radio-audio/radio-app-lane.png`); PulseAudio null sink + AudioManager are up, but the AudioApp frame was not captured. `vehicle_tested=false`, `installable=false`.

Scope: get the shipped Radio and Audio apps/services running under the
diagnostic QEMU lane with mock tuner/audio data, showing genuine app QML. No
emulator-drawn UI, no shipped binary/QML edits, no NAND/SWL writes.

---

## 1. Real stack inventory (read-only rootfs)

Root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (`$ROOT`).

### 1.1 Apps and services

| Item | Path / unit | Notes |
|---|---|---|
| Radio app | `/usr/bin/ovip/Radio/RadioApp` | 2,228,296 B; `-platform wayland` in `ovip-sys-radio-app.service`; `Type=notify` |
| Audio app | `/usr/bin/ovip/Audio/AudioApp` | 190,724 B; `ovip-sys-audio-app.service` |
| AudioManager | `/usr/bin/AudioManager` | 405,628 B; `media-audiomanager.service`; `Type=dbus`, name `com.contiautomotive.Multimedia.AudioManager`; args `-c/usr/lib/libpluginController.so -r/usr/lib/audiomanager/routing -l/usr/lib/audiomanager/command` |
| PulseAudio | `/usr/bin/pulseaudio` | 154,600 B; `pulseaudio.service` `--system --disallow-exit --disallow-module-loading --log-level=3` |
| AudioSourceShmUpdater | `/usr/bin/ovip/Audio/AudioSourceShmUpdater` | `ovip-core-audio-shm-updater.service`, `Before=media-audiomanager.service` |
| AudioSystemAdapter | `/usr/bin/ovip/Audio/AudioSystemAdapter` | `ovip-core-audio-system-adapter.service`; provides `com.contiautomotive.Ovip.Audio.IAudioConfig` |
| SoundGenerator | `/usr/bin/ovip/Audio/SoundGenerator` | `ovip-core-sound-generator.service` |
| Radio middleware | `/usr/bin/brsCore` | 4,442,256 B; `brs-amfmcore.service`; real hardware tuner via `libav-i2c-d3-hs.so`/`libssw-i2c.so` (cannot run without the tuner I2C device) |
| Radio adaptor unit | `ovip-sys-radio-adaptor-app.service` | references `/usr/bin/ovip/Radio/RadioAdaptorApp`, **not present** in this rootfs |
| Radio TSW unit | `ovip-sys-radio-tsw-app.service` | references `/usr/bin/RadioAppTSW`, **not present** |
| External amp | `/usr/bin/ovip/Audio/ExternalAmpDelegate` | optional, no unit in this lane |
| Audio tuning | `/usr/bin/ovip/Audio/AudioTuningInfra` | diagnostic/calibration; not needed for UI |

### 1.2 D-Bus names (stock)

Radio middleware (`brsCore`, real manufacturer service):

```
com.continental_corporation.DBus.radioservices.RadioMessageService
com.continental_corporation.DBus.radioservices.HwModule
com.continental_corporation.DBus.radioservices.TMCService
com.continental_corporation.DBus.radioservices.AudioSource
com.continental_corporation.DBus.radioservices.ModuleLoader
com.continental_corporation.DBus.radioservices.LifeCycleConsumer
com.continental_corporation.DBus.radioservices.ProfileManagerConsumer
```

Radio/Audio app HMI names:

```
com.ovip.interHMI.Communication.RadioHMI          -> ovip-sys-radio-app.service
com.ovip.interHMI.Communication.AudioHMI          -> ovip-sys-audio-app.service
com.ovip.interHMI.Communication.MediaHMI          -> ovip-sys-media-app.service
```

Audio manager / audio services:

```
com.contiautomotive.Multimedia.AudioManager       -> media-audiomanager.service
com.contiautomotive.Ovip.Audio.IAudioConfig       -> ovip-core-audio-system-adapter.service
com.contiautomotive.Ovip.Audio.SoundGen           -> media-audiomanager.service
com.contiautomotive.IAudioSource.media            (Media app audio source)
org.genivi.audiomanager.CommandInterface          (AudioManager command plugin)
org.genivi.audiomanager.IAudioSource / IAudioSink (routing plugin)
```

### 1.3 Radio wire protocol (from `libRadioServicesPlugin.so`)

`/usr/share/ovip/AppFwk/Radio/RadioServicesPlugin.xml` maps the Qt Service
Framework interfaces to the BRS D-Bus names:

| QSF interface | bus name |
|---|---|
| `com.ovip.afw.RadioService.TunerInterface` | `...radioservices.RadioMessageService` |
| `com.ovip.afw.RadioService.TunerExtendedInterface` | `...radioservices.RadioMessageService` |
| `com.ovip.afw.RadioService.TunerTMCInterface` | `...radioservices.TMCService` |
| `com.ovip.afw.RadioService.RadioHWInterface` | `...radioservices.HwModule` |

Object paths and interface:

```
/RadioServicesDBusServer   com.continental_corporation.DBus.RadioMessageInterface
/ModuleHwInfo              com.continental_corporation.DBus.RadioHwModule
/TMCDBusServer             com.continental_corporation.DBus.TMCMessageInterface
```

The client calls the `radioCommand(ay)` method with a QDataStream blob:

```
32-bit little-endian length | 0xD0 | opcode | args...
```

`0xD0` is `CDBusSerializer::createHeader`'s magic. There are four command
headers and the matching status header is always request+0x10:

| request header | meaning | status header |
|---|---|---|
| `0xD0` | normal tuner command | `0xE0` |
| `0xD1` | extended (AR/DR) command | `0xE1` |
| `0x50` | AR command | `0x60` |
| `0x10` | DR command | `0x20` |

The service method `radioCommand` is annotated **NoReply** (`brsCore` GDBus
skeleton: `radioCommand(@ay)` + `org.freedesktop.DBus.Method.NoReply true`),
so the server sends **no method_return**. State is delivered as the service
signal **`radioMessage(ay)`**; `onStatusReceived` is only the client-side C++
slot name connected to that signal. After the normal startup burst the app
sends extended commands such as `d1 04 ...`; without an `0xE1 04` status the
app retries those forever (observed `NAC_MOCK_RADIO_CMD`).

```
0xE0 | status opcode | 16-bit | payload...
```

Status opcodes recovered from `CDBusSerializer::initDeserializeHash`
(`libRadioServicesPlugin.so`; see §7):

| opcode | handler |
|---|---|
| `0x03` | `areaChanged` |
| `0x05` | `tunerTuneConfAvailableBandStatus` |
| `0x08` | `AMMixedMode` |
| `0x0A` | `tunerTuneConfBandRangeChanged` |
| `0x0C` | `tunerRDSModeStatus` |
| `0x0E` | `tunerTunersCount` |
| `0x10`, `0x12`, `0xA9` | `tunerTuneInformation` |
| `0x16` | `tunerSearchIndication` |
| `0x21` | `tunerListBuildProgessIndication` |
| `0x23` | `tunerStationListStatus` |
| `0x24` | `tunerListInformation` |
| `0x2F`, `0x32` | `tunerAnnouncementInformation` |
| `0x36` | `decodeSetCurrentUserStatus` |
| `0x42` | `tunerPresetListStatus` |
| `0x46` | `tunerPresetListInformation` |
| `0x54` | `tunerUserConfigurationChanged` |
| `0x56` | `restoreToFactorySettingsStatus` |
| `0x60`, `0x61` | `tunerRadioTextStatus` |
| `0x70` | `decodeSMPSControlIndexStatus` |
| `0xA1`, `0xA2` | `tunerState` |
| `0xAB` | `tunerTuneInformationStatus` |

Observed startup command sequence from RadioApp through our mock
(`NAC_MOCK_RADIO_CMD`): `0xB0` (interface version set), `0xAB`
(tuner information), `0xA1` (tuner state), `0x32` (announcement
information), `0x0E` (tuners count). The app retries the sequence until its
`businessLogicReady` path is satisfied.

### 1.4 QML roots

Apps extract from `emulator-rt/guest/assets/ui-app-data-resource.tar.gz`
into `/media` by `hmi-start.sh`:

```
/media/datastore/ui/HMIApplications/Radio/qml/RadioHMILib/
  Custom/nonDS/RADIO_0001SkinLogic.qml   (primary panel; DS variant exists)
  Custom/nonDS/RADIO_0001Skin.qml
  RADIO_0005/0007/0011/0012/0013/0016/0030/0048/0053/0056/0061/0069SkinLogic.qml
  StationGridDelegate.qml, StrippedListDelegate.qml
  RADIO_1519_Group_SettingsPanel_GeneralLogic.qml
  RADIO_1520_Group_SettingsPanel_AnnouncementLogic.qml

/media/datastore/ui/HMIApplications/Audio/qml/AudioHMILib/
  AUDIO_0001SkinLogic.qml   (settings/secondary screen, TabView)
  AUDIO_0008/0009/0010/0034/0036/0037/0039SkinLogic.qml
  AUDIO_1501/1502/1504/1505/1508/1509_Group_*.qml
```

`RadioApi`/`AudioApi` are the real QML plugins under
`/usr/lib/qt5/qml/RadioApi` and `/usr/lib/qt5/qml/AudioApi`; they bind to the
app's C++ singleton, which is backed by `libRadioServicesPlugin.so` /
`libAudioServicesPlugin.so`. The QML is never patched.

### 1.5 PulseAudio configuration

`/etc/pulse/system.pa -> /etc/pulse/default.pa`:

```
load-module module-alsa-sink device=hw:imxesai,0 ignore_dB=1 tsched=0
load-module module-null-sink
...
set-default-sink null
```

The real ALSA sink fails in QEMU; `module-null-sink` is shipped in
`/usr/lib/pulse-2.1/modules` and becomes the default. This is the null audio
backend for this lane.

---

## 2. Mock tuner/radio provider

`emulator-rt/guest-src/nac_radio_mock.c` (built to
`emulator-rt/guest/libNacRadioMock.so`) is a real **D-Bus service** with the
real names, not a UI mock. It owns:

```
com.continental_corporation.DBus.radioservices.RadioMessageService
com.continental_corporation.DBus.radioservices.HwModule
com.continental_corporation.DBus.radioservices.TMCService
```

and answers the real wire format: it consumes the NoReply `radioCommand(ay)`
method (no method_return) and emits the service signal `radioMessage(ay)` with
the `0xE0`/`0xE1`/`0x60`/`0x20` status frames. It parses the 32-bit length
prefix and the request header/opcode, maps the request opcode to its status
opcode, and answers the extended `0xD1` commands with the matching `0xE1`
status. It provides:

* tuner state (`0xA2`, state 2 = ready),
* one tuner (`0x0E`),
* FM available (`0x05`, availability bit `0x20` + band byte `0x03`),
* FM band range (`0x0A`, 87.500–108.000 MHz),
* empty station/preset/RDS list frames (the stock parsers then keep their
  defaults).

The real `brsCore` is **not** started: it talks to the tuner over
`libav-i2c-d3-hs.so`/`libssw-i2c.so` and cannot work without the I2C device.
The mock is the service stand-in; no pixels are drawn.

Env knobs: `NAC_MOCK_RADIO_SECS` (default 36000),
`NAC_MOCK_RADIO_DATA` (0 = handshake only), `NAC_MOCK_RADIO_TRACE`.

Build helper: `emulator-rt/guest-src/build_nac_radio_mock.sh` (see §8 for the
one-line wiring the lead must add to `tools/prepare_rt.py`).

---

## 3. Hook

`emulator-rt/guest/services.d/30-radio-audio.sh`, sourced by
`rt-start.sh:start_service_hooks()` after the real master is up.

Starts, in stock order:

1. `pulseaudio --system -nF /tmp/nac-pulse-null.pa ...` with
   `PULSE_RUNTIME_PATH=/var/run/pulse`, `PULSE_STATE_PATH=/var/lib/pulse`,
   `PULSE_SERVER=unix:/var/run/pulse/native`; ensures
   `/var/volatile/run/pulse` (the `/var/run` symlink target) exists. The
   RAM-only config loads the shipped `module-null-sink` (`sink_name=null`),
   sets it as default, and adds a null source + native unix protocol; it
   avoids the stock `module-alsa-sink hw:imxesai,0` failure that terminates
   the stock daemon in QEMU.
2. `AudioSourceShmUpdater` (stock `Before=media-audiomanager.service`).
3. `AudioManager -c/usr/lib/libpluginController.so -r/usr/lib/audiomanager/routing -l/usr/lib/audiomanager/command`.
4. `SoundGenerator` (real `SoundGen` / `SoundGeneratorInterface`).
5. `AudioSystemAdapter` (real `IAudioConfig`).
6. the mock radio service.

The hook is opt-in; other workstreams' witnesses share the same initrd and
do not pay for the extra services by default. Enable with
`NAC_RT_RADIO_AUDIO=1` (the lead added `RADIO_AUDIO`, `RADIO_PORT`,
`AUDIO_PORT`, `SERVICES_D` to `tools/qemu_rt3.py`'s forwarding list). In the
combined lane the same knob also launches RadioApp/AudioApp; app mode leaves
the app choice to `NAC_RT_APP`. A `NAC_RT_TILE_WAIT_SECS=4242` fallback is
kept only for an older qemu_rt3.

In the **combined** lane with `NAC_RT_RADIO_AUDIO=1` the hook launches the real
`RadioApp` on **5562** and `AudioApp` on **5563** after the HMI's first swap
(`NAC_RT_RADIO_AUDIO_APPS=1` is an optional explicit override but is not
forwarded by `qemu_rt3.py` yet), then exercises the stock show paths:

* Radio: master `ScreenManagerServer.requestShow` via the W4
  `libNacShmShow.so` registry reader, screen pattern
  `RADIO_0001SkinLogic.qml`.
* Audio: domain
  `com.ovip.interHMI.Communication.AudioHMI.sltRequestShowZoneAudio(0,0)`,
  with a `AUDIO_0001SkinLogic.qml` shm fallback.

Markers: `NAC_MOCK_AUDIO_*`, `NAC_MOCK_RADIO_*`, plus the existing
`NAC_RT_STREAM_CONNECTED`/`NAC_RT_GLDIAG` from the bridge.

Env knobs: `NAC_RT_RADIO_AUDIO=0`, `NAC_RT_RADIO_AUDIO_APPS=1`,
`NAC_RT_RADIO_PORT=5562`, `NAC_RT_AUDIO_PORT=5563`.

---

## 4. Start commands

Host prerequisites: assets present, `tools/check_assets.py` OK, one QEMU at a
time through `tools/qemu_gate.sh`.

Build the guest guest script (once the shared `prepare_rt.py` symlink issue in §8
is resolved, or with the W3 append helper during development):

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

Radio only (real app lane, port 5562):

```sh
NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0 NAC_RT_RADIO_AUDIO=1 \
  NAC_RT_MODE=app NAC_RT_APP=/usr/bin/ovip/Radio/RadioApp \
  sh tools/qemu_gate.sh python3 tools/run_visible_emu.py \
    --mode app --port 5562 --headless --console-commands --skip-build
```

Audio only (port 5563):

```sh
NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0 NAC_RT_RADIO_AUDIO=1 \
  NAC_RT_MODE=app NAC_RT_APP=/usr/bin/ovip/Audio/AudioApp \
  sh tools/qemu_gate.sh python3 tools/run_visible_emu.py \
    --mode app --port 5563 --headless --console-commands --skip-build
```

Both + real HMI carousel (combined lane, ports 5555/5562/5563):

```sh
NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0 NAC_RT_APPS=ondemand \
  NAC_RT_RADIO_AUDIO=1 \
  NAC_RT_RADIO_PORT=5562 NAC_RT_AUDIO_PORT=5563 \
  sh tools/qemu_gate.sh python3 tools/run_visible_emu.py \
    --mode combined --ports 5555,5562,5563 \
    --stream-names 5555=hmi,5562=radio,5563=audio \
    --headless --console-commands --skip-build
```

The host listener must exist before the app starts; the bridge connects to
`10.0.2.2:<port>`.

---

## 5. Runtime state (honest, 2026-11-24)

### 5.1 Radio — REAL QML FRAME CAPTURED

`evidence/m3-radio-audio/radio-app-lane.png` (1920x720, **20,978 non-black
pixels**) is the shipped `RadioApp` primary panel under minimalegl + softpipe,
streamed by `libNacStreamBridge.so` on port **5562**. It shows the genuine
Radio QML: `Band`, the frequency slider, `OPTIONS`, `Frequency`, `Presets`,
`List`, `SOURCES`. No emulator-drawn UI. Console markers:
`NAC_RT_HOOK_eglSwapBuffers`, `NAC_RT_GLDIAG swap#0/#1`,
`NAC_RT_STREAM_CONNECTED=10.0.2.2:5562`.

Command:

```sh
NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0 NAC_RT_RADIO_AUDIO=1 \
  NAC_RT_RADIO_PORT=5562 NAC_RT_AUDIO_PORT=5563 \
  NAC_RT_MODE=app NAC_RT_APP=/usr/bin/ovip/Radio/RadioApp \
  sh tools/qemu_gate.sh python3 tools/run_visible_emu.py \
    --mode app --port 5562 --headless --console-commands --skip-build
```

The mock service was up (`NAC_MOCK_RADIO_SERVICE_READY`), PulseAudio null sink
was ready (`NAC_MOCK_AUDIO_PULSE_READY socket=/var/run/pulse/native sink=null`)
and AudioManager owned its bus (`NAC_MOCK_AUDIO_NAME_READY
name=com.contiautomotive.Multimedia.AudioManager`).

The station label/frequency text was still the stock empty/default state; the
normal `tunerTuneInformation` field offsets need one more RE pass. The screen
is nevertheless a real Radio app frame, not a placeholder.

Evidence files:

```
evidence/m3-radio-audio/radio-app-lane.png      1920x720 real Radio frame
evidence/m3-radio-audio/radio-app-lane.ppm      raw RGB24 frame
evidence/m3-radio-audio/console-radio-app-lane.log  full serial console
evidence/m3-radio-audio/markers-radio.txt       extracted W3 markers
evidence/m3-radio-audio/radio-run.json          ports / pixel count / visible UI
evidence/m3-radio-audio/run-radio-app-lane.log  host harness output
evidence/m3-radio-audio/w3_probe.py             host harness (temp copy)
```

The host harness is a small wrapper around `tools/run_visible_emu.py`
(`run_visible_emu.main` + a frame-saving viewer loop). The repo command in §4
is the equivalent guest lane; the harness is included so the exact run is
reproducible without a manual snapshot tool.

### 5.2 Other observations (honest)

* `/usr/bin/ovip/Radio/RadioApp -platform minimalegl` launches with the bridge,
  creates `NAC_RT_PBUFFER_CREATED=1920x720 screen=0`, and parks in
  `poll_schedule_timeout`; no `NAC_RT_GLDIAG` swap and no
  `NAC_RT_STREAM_CONNECTED` without a radio backend.
* The successful run used the real `radioMessage(ay)` signal (not
  `onStatusReceived`) and answered the extended `d1 04` command with an
  `0xE1 04` status. The app then loaded its QML and swapped twice; the frame
  was captured.
* `NAC_MOCK_AUDIO_PULSE_READY socket=/var/run/pulse/native sink=null` and
  `NAC_MOCK_AUDIO_NAME_READY name=com.contiautomotive.Multimedia.AudioManager`
  were captured in the same run. `AudioSystemAdapter` (`IAudioConfig`) and
  `SoundGenerator` did **not** own their names within the 30 s watcher window;
  their logs are in the console evidence and need a follow-up.
* The AudioApp itself was not captured on a frame. A targeted Audio app-lane
  run was queued but canceled when the lead asked not to hold the gate for
  further broad probes; the exact command is in §4 and the guest hook is
  ready.

Remaining data gap / next targeted step:

1. The Radio QML is real but the station/frequency text is the stock
   empty/default state. The mock already sends tuner state (`0xA2`), tuner
   count (`0x0E`), FM availability (`0x05`), FM band range (`0x0A`) and a
   first `tunerTuneInformation` (`0x12`) frame with `RTL`/87.60 MHz. The
   app's exact field consumption (the large `tunerTuneInformation` parser and
   `deserializeListMessages` station/preset layouts) still needs one RE pass;
   it is not a one-line mock fix. The app also keeps polling `d1 04`; the
   extended `0xE1 04` parser needs its real guest script fields.
2. AudioApp depends on optional AFW domain services
   (`IResourcesResetClient`, `IAppExportService`, CarEasyApps audio) that the
   AEC-debug lane skips; start/observe them in the Audio lane.

Evidence actually captured: `evidence/m3-radio-audio/radio-app-lane.png`
(1920x720, 20,978 nonblack pixels) plus the console/markers/run JSON listed in
§5.1. No Audio PNG is claimed.

---

## 6. Honest limits / open issues

* The mock answers the real wire protocol and the real Radio QML renders. The
  app still shows its stock empty station/frequency state: the large
  `tunerTuneInformation` (0x12/0x10/0xA9) field layout and the
  `deserializeListMessages` station/preset layouts need one more RE pass so the
  mock's `RTL`/87.60 MHz and station list are consumed. This is the remaining
  data gap, not a UI gap.
* `brsCore` cannot run without the tuner I2C device; the mock is the only
  data provider.
* `RadioAdaptorApp` (referenced by `ovip-sys-radio-adaptor-app.service`) and
  `RadioAppTSW` are absent from this rootfs.
* AudioApp may wait on optional domain services that the AEC-debug lane skips
  (`IResourcesResetClient`, `IAppExportService`, CarEasyApps audio); see the
  app log in the evidence.
* No real sound hardware; PulseAudio null sink only.
* `vehicle_tested=false`, `installable=false`.

---

## 7. RE notes (opcode map)

Next targeted RE for the data gap (all in `libRadioServicesPlugin.so`):

* `CTunerImpl::tunerTuneInformation` `0x24f70` (size 0x690): field order /
  flags for the station name, frequency and RDS text. The mock's
  `build_tune_info()` currently writes the inferred order; the app still
  shows the empty state, so one field/flag is off.
* `CDBusSerializer::deserializeListMessages` `0x28d74` (size 0x7f8): station
  list and preset list item layout (called by `tunerStationListStatus` 0x23
  and `tunerPresetListStatus` 0x42).
* `initDeserializeHashExtended` `0x2afa0` and
  `CTunerExtendedImpl::deserializeAndSendDBusMessage` `0x2bd08` (accepts
  status headers `0xE1`, `0x60`, `0x20`): the `d1 04` poll's real guest script.

`libRadioServicesPlugin.so` `CDBusSerializer::initDeserializeHash` builds a
`QHash<quint8, parser>`; the map above was recovered by resolving each
`ldr r2,[pc]` / `ldr r3,[r5,r2]` insert block through `.rel.dyn`. The client
request header/opcodes came from `serializeAndSend*` disassembly and from the
live `NAC_MOCK_RADIO_CMD` trace.

`createHeader` writes `0xD0, opcode`; `createHeaderExt`/`AR`/`DR` write
`0xD1`/`0x50`/`0x10`. `CTunerImpl::deserializeAndSendDBusMessage` accepts
only `0xE0`; `CTunerExtendedImpl::deserializeAndSendDBusMessage` accepts
`0xE1`, `0x60` and `0x20` (the +0x10 status headers). The live trace showed the
app retrying `d1 04` until the mock answered `0xE1 04`.

---

## 8. Build wiring the lead must add (one line)

`tools/prepare_rt.py` currently does not compile `nac_radio_mock.c`. Add a
`build_radio_mock()` next to `build_regreply()` (or run
`sh emulator-rt/guest-src/build_nac_radio_mock.sh` before `prepare_rt.py`).
The resulting `.so` lives in `emulator-rt/guest/` and is packed by the normal
guest tree walk. `tools/qemu_rt3.py` already forwards `NAC_RT_RADIO_AUDIO`,
`NAC_RT_RADIO_PORT`, `NAC_RT_AUDIO_PORT`, `NAC_RT_SERVICES_D` (lead's
integration change).

During W3 the shared `prepare_rt.py` could not pack because of the unrelated
untracked symlink below, so the W3 runtime image was built by appending the
two W3 files to the existing `rt.cpio.gz` with
`evidence/m3-radio-audio/w3_patch_initrd.py` (same newc `record()` helper as
`prepare_rt.py`).

Separately, `prepare_rt.py` currently aborts on an unrelated untracked
symlink: `emulator-rt/guest/stock-overlay/run/systemd/system/sysinit.target.wants/nac-prepare.service`
(owned by the stock-systemd workstream). `pack_initrd()` raises
`Payload symlinks not supported` for it. Until that is resolved, a full
`prepare_rt.py` build cannot run; W3 used an append helper for the same
`rt.cpio.gz` during development.
