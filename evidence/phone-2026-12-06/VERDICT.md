# Phone tile end-to-end acceptance — 2026-12-06 — NO-CLAIM

**Branch:** `zeron/orch-app-phone` · **scope:** phone tile only
(`SIX_TILES=phone`), startup variant A baseline, light guest under contention.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Normal QEMU `snapshot=on` lane; no firmware,
NAND, eMMC or SWL byte was written. Every run went through
`tools/qemu_gate.sh`; no QEMU or slot lock was left behind. The one boot that
loaded `ntw.ko` only loads a shipped read-only module; it does not write it.

## Verdict in one paragraph

**No-claim for the combined target.** The phone tile opens a **real shipped
`PhoneApplication` stream** (1920x720, in-process bridge + `eglSwapBuffers`
markers, 11,904 non-black pixels), but the rendered screen is still the shipped
**“No phone connected.”** content area, not the connected screen: the
data-only plugin stand-in now owns the shipped `PhonePlugin_BT` contract,
`TelephonyService` now owns `com.contiautomotive.TelephonyService` and its own
`GetPhoneDeviceList` reports one device, but the aggregate entry is still
`(name, 0, "")` and the app never takes the connected branch. The counted stock
HOME return is also **not** proven: the stock 5-byte vehicle frame
`{00,01,00,24,01}` reaches `CommandManager::triggerCommand` with
`hks=1`/`event_guard=1`/`flag=1` and the SSW state `(1,0,0x24)`, but
`triggerFilters` still returns 0, so `sgnInputCmdReceived` is never emitted and
no new carousel `requestShow` is counted.

## Environment (all runs unless noted)

- Owner Mac, 24 GiB / 10 cores; QEMU 11.1.4; `NAC_QEMU_SLOTS=10`, pinned slot
  (see per-run table). `NAC_RT_SMP=1`, `NAC_RT_MEM=512M`,
  `NAC_RT_STREAM_PARK=0`, `NAC_RT_AEC_DEBUG=0`, `NAC_RT_AFW_NATIVE=1`,
  `NAC_MASTER_OWN_WAIT_SECS=180`; startup variant A.
- Rebuilt shim (matches variant A's pin):
  `libNacAfwInit.so` sha256
  `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`.
- Final runtime used by runs 10–11: `rt.cpio.gz` sha256
  `76a6ba2fe740c3a0cafd512288dcd24f5a7b952880ea4b8798cd3537f71a1ec5`;
  `libNacPhoneMock.so` `02efacdaac055212539842febfd499e8da07a9e6760b7339ceca9a3f4fb6b63a`;
  `libNacHomeTrace.so` `311837b9ac2adc731c27d635745d49194f1aaf1ca2f38ef950b2613f7b3bf88b`.
- Boot reached the real carousel in 80–96 s with the master owned on attempt 1
  in every accepted run (`SIX PREFLIGHT master_owned=yes`).

## Run matrix

| Run | Evidence | Slot | Result / discriminator |
|---|---|---|---|
| 1 | `app-phone-run1/` | 1 | First variant-A + 512M/SMP1 phone boot. Open frame 11,904 px (disconnected). HOME force 0x24/0x20 reached `broker_entry` but `hks=0`; no dispatch. |
| 2 | `app-phone-run2/` | 2 | Repeated counters with `homecount`; all `SIX_HMI_HOME_COUNT=1`. Phone mock owned the name but `TelephonyService` was absent from the bus and the mock log had zero calls. |
| 3 | `app-phone-run3/` | 1 | Added W1 internal-app broker hook + phone/telephony RCT seeds + `nac-fake-unit.sh` telephony unit. `runup_done after=1`, carousel line `0f,00,24,05,00 -> 20,00,b2` registered, full master ladder to `trigger_filters`, `filter_ret=0`. Telephony process alive at +2 s but still no bus name. |
| 4 | `app-phone-run4/` | 1 | `ntw.ko` loader not forwarded yet (`NAC_RT_VUC_KEY` absent from the gate allow-list): `vuc_key_fds=0`, node absent. |
| 5 | `app-phone-run5/` | 2 | `NAC_RT_VUC_KEY=1` reached the guest: `NAC_RT_VUC_KEY_LOADED`, master `vuc_key_fds=1`, node present, 5-byte write rc=0, but **no** `trigger_command` (the vuc node is read-side; the write is accepted but not delivered). |
| 6 | `app-phone-run6/` | 2 | Labelled `NAC_HOME_VUC=1` shim: `force_input` → `commandReceived({00,01,00,24,01})` → `trigger_command bytes=00010024 hks=1`, `event_guard=1`, `trigger_filters flag=1`, `filter_ret=0`. `runup after=0` at HOME time; fixed next by a just-in-time `setHMIInternalAppId`. |
| 7 | `app-phone-run7/` | 1 | `NAC_TILE_SET_INTERNAL_APP reply=ok` + `runup after=1`; VUC shim frame `0001002401`; same `filter_ret=0`. |
| 8 | `app-phone-run8/` | 1 | Added the phone process/aggregate diagnostic. `TelephonyService` alive (RSS 1.5 MB) in `poll_schedule_timeout`, no bus name, zero plugin calls. Only `.service` RCT absent; the non-`.service` RCT was present. |
| 9 | `app-phone-run9/` | 1 | Phone added to the stock LUC unit (`ovip-sys-conn-phone-app.service`): `slt_msa_replies=20`. Telephony called the mock's `GetAll` six times; the mock answered `UnknownMethod` (the exact missing contract). |
| 10 | `app-phone-run10/` | 1 | `GetAll` answered with an empty `a{sv}`. `TelephonyService` now owns the bus, calls `GetActivation`, `GetDeviceConnection`, `GetPhoneType`; `GetPhoneDeviceList` returns count 1 — but the entry is `("com.contiautomotive.PhonePlugin_BT", 0, "")`. Phone screen still disconnected. |
| 11 | `app-phone-run11/` | 2 | Readiness gate `NAC_TILE_PHONE_STACK devices=1 wait=1s` before launching PhoneApplication; same aggregate entry and still the disconnected frame. Counted HOME still `filter_ret=0`. |

The PNGs in each run are real captures of the phone app stream
(`stream=phone`, `w=1920`, `h=720`, a fresh `sequence` and a sha256 over the raw
RGB bytes); `01-phone-open.png` is the app's own first frame, and
`00-carousel.png` is the real WHD carousel. The witness also wrote `.ppm`
dumps; they are **not committed** (the PNG is lossless and the summary's
sha256 is over the exact raw RGB), so `summary.json`'s `ppm` path is a local
artifact path, not a repository file. Visual review of every
`01-phone-open.png` in runs 1–11 shows the shipped “Bluetooth search / No phone
connected.” content area.

## What is proven (accepted facts)

1. **Real phone app frame.** `PhoneApplication` launches from the tile router,
   connects its stream, and emits `NAC_RT_BRIDGE_LOADED` and
   `NAC_RT_GLDIAG swap#` from inside the shipped process. The 1920x720 PNG is
   the app's own stream, not a host page.
2. **Stock HOME ladder reaches the filter.** With the stock internal-app
   registration + just-in-time `setHMIInternalAppId`, the labelled 5-byte
   vehicle-frame shim and the loaded `ntw.ko`:
   `broker_entry → force_input → trigger_command bytes=00010024 hks=1 →
   event_guard value=1 → trigger_filters cmd=36 flag=1 → filter_ret ret=0`.
   No new carousel `requestShow` is counted (`SIX_HMI_HOME_COUNT` stays 1).
3. **Phone data path now reaches the plugin boundary.** `TelephonyService`
   owns `com.contiautomotive.TelephonyService`, calls the mock's
   `GetActivation`/`GetDeviceConnection`/`GetPhoneType`, and its own
   `GetPhoneDeviceList` returns one entry. `NAC_PHONE_MOCK_CALL` proves each
   call; the fixture strings are `Pixel 7` / `Fixture Mobile` (clearly
   synthetic; the operator and SW version stay labelled as a fixture).
4. **Light guest is viable.** Eleven boots at 512M/SMP1 reached the carousel in
   80–96 s and the master owned on attempt 1; no OOM-kill or RCU stall was
   observed. This is a phone-lane result, not a general 10-slot claim.

## What is not proven (no-claim)

- **Connected PHONE_0004.** The aggregate entry is `(name, 0, "")`; the app
  keeps the shipped disconnected content area. The stock `PhonePlugin_BT`
  wrapper is not the missing piece (the mock owns the same name); the missing
  data is the field source the loader uses for `phoneType`/name, and/or a
  `PluginManager.SetActivation(true)` before the app reads the list.
- **Counted stock HOME.** `filter_ret=0` means `sgnInputCmdReceived` never ran
  for the carousel line; the SSW state is valid `(1,0,0x24)` and the registered
  line is `0f,00,24,05,00`, so the veto is one of the remaining filters
  (audio-context or display-context are the only frame-independent candidates
  left in `notes/re/home-emit-2026-12-04.md` §3.3). The existing
  `NAC_HOME_FILTER` wrappers cannot interpose the filter vtable, so the
  per-filter verdict was not observed in this branch.
- **HOME through `/dev/vuc_key` alone.** The shipped `ntw.ko` loads, the
  master holds the node open (`vuc_key_fds=1`), and a 5-byte write returns 0,
  but it does not reach `CommandReader` (no `trigger_command`). The labelled
  `NAC_HOME_VUC` shim was therefore used for the frame experiments; it is not
  claimed as the stock vehicle ingress.

## Next discriminator (do not retry blindly)

1. **HOME filter.** In the master shim, replace the dead per-filter wrappers
   with a real observer that walks `CommandManager+0x10` and calls each
   `InputEventsFilter::acceptInput` with the *same* `SCommandLine`,
   `SOutputLine` and `SExtraParam` that `triggerFilters` builds. Log
   `NAC_HOME_FILTER name=... ret=...` for the exact 5-byte frame. That
   separates audio-context from display-context in one boot. Do **not** use
   `NAC_HOME_SSW_AUTO` or `NAC_HOME_EMIT` as a pass; both are labelled
   workarounds.
2. **Phone data.** The `GDBusPropertyInfo` hypothesis is now pinned empty
   (run 12 / `tools/phone_service_contract.py`): both the provider wrapper and
   the TelephonyService client carry NULL property arrays, so the empty
   `Properties.GetAll` answer is correct and is not the missing value. The
   remaining question is the **phone ID key and activation readiness** of
   TelephonyService's `PluginManager`: run 12's first `SetActivation(bus name,
   true)` returned `reqError=4` and never reached the plugin stand-in, while
   `GetActivation=1`, `GetDeviceConnection=255`, `GetPhoneType=0` and
   `GetPhoneName=""`. Retry the stock activation until the plugin manager
   handler accepts it, and probe the MAC/name/empty keys; then assert the
   connected content (`Pixel 7` / `Fixture Mobile` / battery 3 / signal 4) in
   `01-phone-open.png` and in `NAC_PHONE_MOCK_CALL`.
3. Re-run the exact acceptance only after (1) or (2) is fixed, with the same
   variant-A baseline and 512M/SMP1 slot; the command is below.

## Reproduce (run 11)

```sh
cd <worktree-on-zeron/orch-app-phone>
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 \
NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_AEC_DEBUG=0 \
NAC_RT_MEM=512M NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_TILE_PHONE_MODE=paired NAC_RT_FAKE_UNITS=1 NAC_W1_BROKER_HOOK=1 \
NAC_RT_VUC_KEY=1 NAC_HOME_VUC=1 NAC_TILE_PRELAND_SECS=12 \
NAC_TILE_PRE_RETRIES=4 SIX_TILES=phone \
SIX_EVIDENCE=evidence/phone-2026-12-06/app-phone-run11 \
SIX_BOOT_RETRIES=0 SIX_DEADLINE=2400 SIX_PREFLIGHT_WAIT=240 \
SIX_APP_WAIT=400 SIX_HOME_WAIT=120 SIX_HOME_SAMPLE_SECS=10 \
SIX_HOME_TRACE=1 NAC_RT_DBUS_TRACE=0 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

The run's `summary.json` is the machine-readable verdict; `no_claim` is false
only because the witness's `pass` is false for the two unmet sub-goals. Read
`01-phone-open.png`, the mock/telephony/aggregate section in
`console-final-end.log`, and the `NAC_HOME_TRACE` ladder before making any
claim. `vehicle_tested=false`; `installable=false`.

## Run 12 addendum (2026-12-06, `zeron/orch-phone-complete`) — NO-CLAIM

**Purpose:** pin the shipped `PhonePluginBtWrapper` GDBus property metadata and
the `PluginManager.SetActivation(true)` contract, then see whether the
connected-state aggregate populates before `PhoneApplication` starts.

**Result:** the property/activation contract is pinned, but the aggregate did
**not** populate. The open frame is still the shipped disconnected content
(11,904 non-black px, `01-phone-open.png`). The counted stock HOME remains
unproven (`host-focus-only (rejected)`), so the combined acceptance is a
no-claim.

### Contract pins

- **GDBus properties: none.** Both `usr/bin/PhonePluginBtWrapper` (provider
  view) and `usr/bin/TelephonyService` (client view) carry NULL
  `GDBusInterfaceInfo.properties` arrays for every
  `com.contiautomotive.PhonePlugin.*` interface. `Properties.GetAll` is
  correctly empty (`NAC_PHONE_MOCK_PROPERTIES count=0`); the connected state
  must come from methods/signals.
- **SetActivation chain:** wrapper
  `PhonePlugin.Plugin.SetActivation(active: b) -> (error: (ii))` and
  `ActivationChanged(active: i)`;
  parent `TelephonyService.PluginManager.SetActivation(phoneID: s,
  activ: b) -> (reqError: i)`. The API-phone stand-in now reads the boolean,
  stores it, and emits `ActivationChanged`; this is pinned by
  `tools/phone_service_contract.py::check_activation`.

### Run observations (evidence `app-phone-run12/`)

- Boot 94.1 s, variant A, 512M/SMP1, master owned attempt 1.
- `NAC_TILE_PHONE_ACTIVATE ... reqError=4` on the first parent call.
- `NAC_TILE_PHONE_AGGREGATE`: `activation=1`, `connection=255`,
  `GetPhoneType=0`, `GetPhoneName=""`, list entry
  `("com.contiautomotive.PhonePlugin_BT", 0, "")` (type briefly 255).
- **No `NAC_PHONE_MOCK_SET_ACTIVATION`**: the parent activation path did not
  reach the plugin stand-in, so the stand-in's SetActivation implementation is
  not the failing step.
- The mock answered `GetActivation`/`GetDeviceConnection`/`GetPhoneType`
  (n=7..13) and emitted `ActivationChanged(1)`/`DeviceConnectionChanged(2)`,
  but the parent getters still returned their fallback values (255/0/"").

### Next discriminator

The first `GetPhoneDeviceList` count=1 is **not** activation readiness: the
parent `SetActivation` handler (the `CPluginManagerSetActivation` command)
returned `reqError=4` before forwarding to the plugin. The launcher now
retries the stock `SetActivation` for up to 10 s and, if the bus-name key still
maps to connection 255, probes the fixture MAC (`3c:5a:b4:11:22:33`), the
fixture name (`Pixel 7`) and the empty string with
`NAC_TILE_PHONE_KEY_PROBE`. The next run should read those replies and the
mock's `NAC_PHONE_MOCK_SET_ACTIVATION` marker to identify the key the parent
handler uses. No second QEMU was run here (one-run budget); the code change is
unverified and this addendum is no-claim.

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`; `snapshot=on`; no firmware/NAND/eMMC/SWL
bytes written; no QEMU or slot lock left behind.

### Next-run command (retry/key-probe code)

```sh
cd <worktree-on-zeron/orch-phone-complete>
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_AEC_DEBUG=0 \
NAC_RT_MEM=512M NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_TILE_PHONE_MODE=paired NAC_RT_FAKE_UNITS=1 NAC_W1_BROKER_HOOK=1 \
NAC_RT_VUC_KEY=1 NAC_HOME_VUC=1 NAC_TILE_PRELAND_SECS=12 \
NAC_TILE_PRE_RETRIES=4 SIX_TILES=phone \
SIX_EVIDENCE=evidence/phone-2026-12-06/app-phone-run13 \
SIX_BOOT_RETRIES=0 SIX_DEADLINE=2400 SIX_PREFLIGHT_WAIT=240 \
SIX_APP_WAIT=400 SIX_HOME_WAIT=120 SIX_HOME_SAMPLE_SECS=10 \
SIX_HOME_TRACE=1 NAC_RT_DBUS_TRACE=0 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Read `NAC_TILE_PHONE_ACTIVATE try=... reqError=...`,
`NAC_TILE_PHONE_AGGREGATE`, `NAC_TILE_PHONE_KEY_PROBE` and
`NAC_PHONE_MOCK_SET_ACTIVATION` first. A `reqError=0` plus a
`NAC_PHONE_MOCK_SET_ACTIVATION active=1` proves the forward; only a frame with
the connected content and counted HOME closes the tile.
