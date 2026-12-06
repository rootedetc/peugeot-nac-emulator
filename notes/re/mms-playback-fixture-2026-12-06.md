# MMS playback-state fixture — the observed Playback interface, opt-in data reply (2026-12-06)

**Lane:** `zeron/orch-wave-media-audio` · **worktree** `orch-wave-media-audio`
· **scope:** implementation + offline static pins only. **No QEMU, no build,
no runtime claim.** `vehicle_tested=false`, `installable=false`.

**Not the CAS library lane.** Track rows are the separate in-process SQLite
CAS problem (the existing `zeron/orch-re-media-seed` worker). This note and
the code it describes only add an opt-in **playback-state** reply on the
observed `com.contiautomotive.Multimedia.Playback` D-Bus boundary. Null audio
(PulseAudio `module-null-sink`) is untouched and no audible output is claimed.

---

## 0. Verdict

The shipped Media app's playback state crosses **system D-Bus**
`com.contiautomotive.Multimedia.Playback`, not the CAS database and not PCL.
The framework proxy lives in `libAfwMediaAppFrameworkService.so`
(`MMSPlaybackController`); the app consumer is
`ServiceAdapt::CMMSPlayerAdapter` in `libMediaAppLogic.so.1.0.0`. The reply is
one **seven-int struct** `(iiiiiii)`.

The field order is **not guessed**. The shipped signal slot
`MMSPlaybackController::PlaybackStatusChangedSlot` logs each struct offset
with its own label, and the shipped enum printer
`MMS_PRINT_playback_state` selects the eight `_mms_playback_state` names in
code order. From those two pins:

| offset | field | fixture value in this change |
|---|---|---|
| `0x00` | `_mms_playback_state` | opt-in state (default `playing` code 1 when enabled) |
| `0x04` | random mode | `0` = `NOT SUPPORTED` (shipped `MMS_PRINT_random_mode` code) |
| `0x08` | repeat mode | `0` = `NOT SUPPORTED` |
| `0x0c` | equalizer mode | `0` = `NOT SUPPORTED` |
| `0x10` | scan mode | `0` = `NOT SUPPORTED` |
| `0x14` | last mode | `0` (fixture; payload not recovered) |
| `0x18` | not labelled by the slot | `0` (no-claim, not guessed) |

Implementation: `emulator-rt/guest-src/nac_mms_mock.c` answers
`GetPlaybackStatus` only when `NAC_MMS_MOCK_PLAYBACK` names a pinned state
(`NAC_TILE_MMS_PLAYBACK` on the host). With the knob off, the member stays in
the existing measurement path and gets the same empty method_return +
`NAC_MMS_MOCK_UNHANDLED` line as before this change.

---

## 1. Pinned artifacts

Firmware root (read-only):
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`.

| role | path | SHA-256 |
|---|---|---|
| framework proxy + struct marshaller | `usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so` | `8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98` |
| app consumer (`CMMSPlayerAdapter`) | `usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0` | `6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2` |
| enum/print helpers | `usr/lib/libcas-mms.so` | `4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582` |

Addresses are virtual addresses in those exact files (ARM32, stripped;
symbol names come from `.dynsym`).

---

## 2. Wire form and field order (observed)

### 2.1 Seven ints, in a struct

`libAfw…so`:

```text
37c7a734  com::contiautomotive::Multimedia::operator>>(QDBusArgument&, SPlaybackStatus&)
          beginStructure
          QDBusArgument::operator>>(int&)   x 7
          endStructure
          store offsets 0x00..0x18
37c7a678  com::contiautomotive::Multimedia::operator<<(QDBusArgument&, SPlaybackStatus const&)
```

So the reply signature is `(iiiiiii)`; any other shape is misparsed by the
shipped proxy.

### 2.2 Which offset is which field

`libAfw…so` `MMSPlaybackController::PlaybackStatusChangedSlot` @
**0x37c5750c** logs the struct field-by-field. The label strings are at
`0x37c9be60..0x37c9bfdc`; the pairs are:

```text
0x00  playback
0x04  random
0x08  repeat
0x0c  equalizer
0x10  scan
0x14  last mode
```

`0x18` is not logged by that slot and is left `0` here. The separate `int`
argument the slot logs is `content_type`, not a struct field.

`libMediaAppLogic.so` `CMMSPlayerAdapter::playbackStatusChange` @
**0x37d33b90** confirms the two fields the app actually uses: offset `0x00`
is passed as `_mms_playback_state`, offset `0x14` is emitted under the
`"lastMode"` key.

### 2.3 State semantics

`libMediaAppLogic.so` `CMMSPlayerAdapter::createPlaybackStatusTrigger` @
**0x37d2ec50** jumps on the state value (`cmp r6,#7` + table at
`0x37d2ecf8`):

| state | branch | `EBasicPlaybackStatus` written |
|---|---|---|
| 0 | 0x37d2eec8 | unchanged (caller-initialised) |
| 1 | 0x37d2ef20 | `0` |
| 2 | 0x37d2ed18 | `1` |
| 3 | 0x37d2f03c | `1` |
| 4 | 0x37d2f0f8 | unchanged |
| 5 | 0x37d2f1b4 | unchanged |
| 6 | 0x37d2ed18 | `1` |
| 7 | 0x37d2f03c | `1` |

`CMMSPlayerAdapter::playbackStatusResult` @ **0x37d36bb0** treats states
`{1,2,3,6,7}` as ready (`cmp #7` + mask `0xCC`, then bit 1). The fixture
therefore uses state `1` (`PLAYING`) for the first observation; it is the
value the shipped code accepts as a valid playback state.

### 2.4 The eight state names

`libcas-mms.so` `MMS_PRINT_playback_state` @ **0x37ac4444** copies an
eight-pointer rodata table (table vaddr **0x37ade3f0**, entries
`0x37ad4fa2..0x37ad5111`) and indexes it for values `0..7`:

| code | name | string vaddr |
|---|---|---|
| 0 | `ERROR` | `0x37ad4fa2` |
| 1 | `PLAYING` | `0x37ad50f0` |
| 2 | `PAUSED` | `0x37ad4fda` |
| 3 | `STOPPED` | `0x37ad4fcd` |
| 4 | `FASTFORWARD` | `0x37ad50f8` |
| 5 | `REWIND` | `0x37ad5104` |
| 6 | `STILL` | `0x37ad510b` |
| 7 | `TRACKEND` | `0x37ad5111` |

Values outside `0..7` print the default string; this fixture accepts only the
pinned range and rejects anything else (`NAC_MMS_MOCK_PLAYBACK_BAD`), it does
not clamp.

### 2.5 Secondary mode codes

The same library prints the mode values the fixture uses for the secondary
fields; all four `0` entries are the shipped `NOT SUPPORTED` code:

| printer | function | codes |
|---|---|---|
| `MMS_PRINT_random_mode` | `0x37ac464c` | `0 NOT SUPPORTED`, `1 OFF`, `2 RANDOM TRACKLIST`, `3 RANDOM ALBUMS`, `4 RANDOM ALL` |
| `MMS_PRINT_repeat_mode` | `0x37ac46d4` | `0 NOT SUPPORTED`, `1 OFF`, `2 REPEAT ONE`, `3 REPEAT TRACKLIST`, `4 REPEAT ALL` |
| `MMS_PRINT_equalizer_mode` | `0x37ac475c` | `0 NOT SUPPORTED`, `1 OFF`, `2 ON` |
| `MMS_PRINT_scan_mode` | `0x37ac47d4` | `0 NOT SUPPORTED`, `1 OFF`, `2 SCAN TRACKLIST`, `3 SCAN ALL` |

The fixture deliberately defaults these to `0` (`NOT SUPPORTED`): it answers
the state boundary, not a claim that the mock implements random/repeat/scan.
The codes are pinned so a later observation can change one value without
inventing a range.

---

## 3. Implementation (data only; no shipped bytes changed)

### 3.1 Provider

`emulator-rt/guest-src/nac_mms_mock.c` (already the opt-in
`com.contiautomotive.Multimedia` stand-in started by
`start_media_provider()`):

* `NAC_MMS_MOCK_PLAYBACK` (`error|playing|paused|stopped|fastforward|rewind|
  still|trackend`, or numeric `0..7`; default `off`). Only valid names enable
  it; an invalid value logs `NAC_MMS_MOCK_PLAYBACK_BAD` and leaves it off.
* When enabled, `GetPlaybackStatus` returns one `(iiiiiii)` struct with
  `[state, 0, 0, 0, 0, 0, 0]` and logs
  `NAC_MMS_MOCK_PLAYBACK_FIXTURE state=… code=…`.
* When disabled, the member is not handled: unchanged empty method_return +
  `NAC_MMS_MOCK_UNHANDLED`.
* Introspection has two literal trees: the pre-existing tree, and one with
  `Playback.GetPlaybackStatus` that is selected **only when the fixture is
  enabled**. The base tree does not name a member the run cannot answer.
* No host drawing, no QML edit, no PCL/RCT read, no CAS access, no firmware
  write.

### 3.2 Plumbing (host → guest → provider)

* `emulator-rt/guest/hmi-start.sh` persists `NAC_TILE_MMS_PLAYBACK` into
  `/tmp/nac-tile-diag.env`.
* `emulator-rt/guest/nac-tile-apps.sh` exports it, logs it in
  `NAC_MMS_PROVIDER_ENV`, and passes it to the mock as
  `NAC_MMS_MOCK_PLAYBACK`.
* `tools/qemu_rt3.py` forwards `NAC_TILE_MMS_PLAYBACK` in the existing
  verbatim list (the `data-fleet-2..7` failure mode was a knob read in the
  guest but never forwarded).
* `tools/mms_provider_witness.py` accepts `--playback-state` and records
  `playback_state_env`, `playback_fixture`, `playback_calls`,
  `playback_replies`, `playback_observed`. The playback flag is **not**
  folded into the provider pass: a source row can be served without the app
  ever asking for playback state.

### 3.3 Default and rollback

Default is `off` on every path. To return to the pre-change behaviour, run
the existing commands with no playback argument; no code or binary edit is
needed. The provider still stands down (`NAC_MMS_MOCK_NAME_BUSY`) if the real
`mms` owns the name.

---

## 4. Offline tests

```sh
python3 -m unittest tests.test_mms_playback_fixture -v
python3 -m unittest tests.test_mms_provider_contract -v
```

`tests/test_mms_playback_fixture.py` (15 tests) pins:

* the state-name table order to the shipped `MMS_PRINT_playback_state` order;
* default-off, invalid-value rejection, and the `(iiiiiii)` reply shape
  (`int v[7]`, `TYPE_STRUCT`, seven `TYPE_INT32` appends);
* introspection gating (base tree has no `GetPlaybackStatus`; the enabled
  tree has it);
* the host/guest plumbing and witness fields;
* the three artifact SHA-256s and the shipped symbol/label/string pins when
  the firmware tree is present.

The firmware-pin class is skipped in a worktree without a `firmware/` tree;
the source/plumbing tests always run.

The full offline suite was also run in this worktree: **778 tests, one known
failure**. `test_payload_launcher.EndToEndOnPackedPayload` correctly reports
that the packed `rt.cpio.gz` still carries the old launcher
(`packed size=25038 md5=0e94…` vs `source size=52707 md5=1d9c…`). That is the
expected consequence of changing `nac-tile-apps.sh` without running
`prepare_rt.py`; it is not a code regression and no build was run here.

---

## 5. Limitations / no-claim

1. **No runtime observation.** No QEMU boot, no build, no provider start, no
   app call, no frame. `clang -fsyntax-only` is the only compiler check; it
   reports the pre-existing `fprintf` built-in warning because the file is
   written without headers.
2. **No proof the app calls `GetPlaybackStatus`.** It may call it after a
   source is selected, or wait for the separately connected
   `PlaybackStatusChange` signal instead. This change does not emit that
   signal; that is the next discriminator if no call appears.
3. **Field `0x18` is unassigned.** It is set to `0`, not claimed as a
   semantic field. Secondary modes are the shipped `NOT SUPPORTED` code; they
   are not evidence that the mock implements those modes.
4. **No CAS library, no track rows, no audible audio.** Null audio remains
   the existing PulseAudio `module-null-sink`; this change does not touch it
   and does not claim playback or sound.
5. **The mock is a stand-in.** It owns the D-Bus name only when the real
   `/usr/bin/mms` is absent; that is the same contract as before.

---

## 6. Next runtime acceptance observation

**Prerequisite: rebuild the guest runtime.** The packed `rt.cpio.gz` must be
regenerated so it carries the changed `nac-tile-apps.sh`,
`hmi-start.sh` and rebuilt `libNacMmsMock.so`:

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

No build was run in this lane; without it the run would exercise the old
launcher/mock and any playback marker would be a no-claim.

One gated media-tile run, slot assigned by the gate:

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/mms-playback-2026-12-06/run1 --secs 900 \
  --playback-state playing
```

Accept **interface** evidence only if all of these appear in
`evidence/mms-playback-2026-12-06/run1/provider-calls-pass.txt`:

```text
NAC_MMS_MOCK_PLAYBACK_FIXTURE state=playing code=1
NAC_MMS_MOCK_CALL  ... member=GetPlaybackStatus sig=si
NAC_MMS_MOCK_REPLY ... member=GetPlaybackStatus ... sig=(iiiiiii) playback=1
```

and `summary.json` has `"playback_observed": true`. That proves the shipped
chain called the observed member and the provider answered with the pinned
struct. A **UI** claim additionally needs a real MediaApp frame where the
shipped QML shows the state; record the frame and pixel count, and do not
read a state label from host-drawn pixels.

No call in the window is `no-claim`, not a pass. The next discriminating
observation is then:

1. select the fixture source in the shipped UI (SOURCES/device row) and
   re-check for `member=GetPlaybackStatus`; or
2. if the app instead waits for the signal, add the observed
   `PlaybackStatusChange(QString,int,SPlaybackStatus)` emission
   (`si(iiiiiii)`) at the same path and re-run. That signal name/signature is
   already pinned by the framework ctor; it is deliberately not emitted yet.

Provider-only shape check, independent of the app (inside the guest):

```sh
dbus-send --system --print-reply --dest=com.contiautomotive.Multimedia \
  /com/contiautomotive/Multimedia \
  com.contiautomotive.Multimedia.Playback.GetPlaybackStatus \
  string:USBMassStorage int32:0
```

Expect one `struct { int32 1 int32 0 int32 0 int32 0 int32 0 int32 0 int32 0 }`.
This proves the reply shape, not that the app asked or rendered it.

---

## 7. Reproduce the pins (read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
shasum -a 256 $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  $R/usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0 $R/usr/lib/libcas-mms.so

# (iiiiiii): seven int reads, begin/endStructure
objdump -d --start-address=0x37c7a734 --stop-address=0x37c7a800 \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so

# field labels: playback/random/repeat/equalizer/scan/last mode
strings -a -t x $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  | grep 'PlaybackStatusChangedSlot():'

# state table and mode printers
objdump -d --start-address=0x37ac4444 --stop-address=0x37ac4854 \
  $R/usr/lib/libcas-mms.so
```

`vehicle_tested=false`, `installable=false`.
