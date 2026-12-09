# L2 phone run15b — B13 mock-log export (2026-12-09)

**Lane:** L2 rerun of wave-5 content batch (agent `fu-l2`), worktree
`/private/tmp/nac-w5/fu-l2`, branch `zeron/w5-fu-l2` from `origin/main`
`439a5f17`. **QEMU:** one boot through `tools/qemu_gate.sh`, slot 8
(`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`), gate acquired slot 8, no retry.
**Image:** `emulator-rt/images/rt.cpio.gz` sha256
`fe3fd810190a0672bb9fcedbf0d3215c8a84fdd9b1d1168f9d0b351073197271`
(one `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` in this worktree).
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

## Verdict: NO-CLAIM (`KEY_NONE`, `FORWARD_UNKNOWN`, `FRAME_UNCHANGED`)

The B13 export worked: `/tmp/nac-phone-mock.log` is in the evidence
(`guest-logs/nac-phone-mock.log`, 814,597 B, sha256 `0b95eff0…ce7ea1`,
`status=exported`, `truncated=false`). It answers the run15 question
negatively: **`SetActivation` never reached the mock**. No
`NAC_PHONE_MOCK_SET_ACTIVATION` line exists, and none of the 1,942 method
calls the mock answered is `SetActivation`. Every probed key still returns
`reqError != 0`; the aggregate stays `connection=255 type=0`; the phone frame
is the unchanged 11,904-px disconnected frame.

## Command (exactly the `notes/log-export-2026-12-09.md` line, `$SLOT=8`)

```sh
cd /private/tmp/nac-w5/fu-l2 && SLOT=8 && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_AEC_DEBUG=0 NAC_TILE_PHONE_MODE=paired NAC_TILE_PHONE_KEY_PROBE=1 NAC_TILE_PHONE_KEYS='/com/contiautomotive/PhonePlugin_BT2/PPObject /com/contiautomotive/PhonePlugin_BT2 com.contiautomotive.PhonePlugin_BT2 /com/contiautomotive/Telephony/BtObject0/ com.contiautomotive.TelephonyService' NAC_PHONE_MOCK_DEVICE_CONNECTION=2 NAC_PHONE_MOCK_TYPE_SWEEP=0,1,2 SIX_TILES=phone SIX_EVIDENCE=/tmp/w5/phone-r15-8 SIX_BOOT_RETRIES=1 SIX_DEADLINE=2400 SIX_PREFLIGHT_WAIT=240 SIX_APP_WAIT=400 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Only the value of `NAC_TILE_PHONE_KEYS` is quoted (the fixed zsh form). Run
result: `SIX DONE pass=False` (exit 1); the overall pass needs HOME, which is
not the L2 accept. Boot 101.3 s, phone app exit `rc=0 secs=645`, 0 crash lines.

## Exact marker lines

### Master / provider (console)

```
NAC_MASTER_WAIT owned=1 wait=22s attempt=1 pid=827 lived=0 comm=UIFwkMasterProc
NAC_TILE_PHONE_PROVIDER_ARMED arm=1 mode=paired reason=armed rc=0     (×2)
NAC_PHONE_PROVIDER_READY name=com.contiautomotive.PhonePlugin_BT secs=0
NAC_TILE_PHONE_STACK launch=hfc / launch=TelephonyService unit=oip-pi-telephonyservice.service
NAC_TILE_PHONE_STACK_ALIVE bin=hfc pid=2719 / bin=TelephonyService pid=2792
NAC_TILE_PHONE_STACK devices=1 wait=0s
NAC_TILE_APP_LAUNCH tile=phone pid=3171 port=6259 bin=/usr/bin/ovip/Conn/PhoneApplication
```

No B8 stall (`owned=1`, attempt 1). There is no `NAC_TILE_PHONE_PROVIDER_READY`
line in this tree; the READY marker is `NAC_PHONE_PROVIDER_READY` (above) and
`tools/phone_readout.py` reports `provider_states: ["READY","READY"]`.

### Per-key `SetActivation` (parent `PluginManager.SetActivation`) and probes

```
NAC_TILE_PHONE_ACTIVATE try=0 key='com.contiautomotive.PhonePlugin_BT' reqError=4
NAC_TILE_PHONE_ACTIVATE try=1 key='/com/contiautomotive/PhonePlugin_BT2/PPObject' reqError=2
NAC_TILE_PHONE_ACTIVATE try=2 key='/com/contiautomotive/PhonePlugin_BT2' reqError=2
NAC_TILE_PHONE_ACTIVATE try=3 key='com.contiautomotive.PhonePlugin_BT2' reqError=2
NAC_TILE_PHONE_ACTIVATE try=4 key='/com/contiautomotive/Telephony/BtObject0/' reqError=2
NAC_TILE_PHONE_ACTIVATE try=5 key='com.contiautomotive.TelephonyService' reqError=2
NAC_TILE_PHONE_ACTIVATE try=6 key='/com/contiautomotive/Telephony/BtObject0' reqError=2
NAC_TILE_PHONE_ACTIVATE try=7 key='/com/contiautomotive/PhonePlugin_BT/PPObject' reqError=2
NAC_TILE_PHONE_ACTIVATE try=8 key='com.contiautomotive.PhonePlugin_BT' reqError=4
NAC_TILE_PHONE_AGGREGATE try=0 key='com.contiautomotive.PhonePlugin_BT' activation=4 connection=255 type=0 list=[com.contiautomotive.PhonePlugin_BT,255,0]
NAC_TILE_PHONE_AGGREGATE try=1..8 … activation=2 connection=255 type=0 list=[com.contiautomotive.PhonePlugin_BT,255,0]
NAC_PHONE_PROBE key='com.contiautomotive.PhonePlugin_BT' activation=1 connection=255 type=0     (×3)
NAC_PHONE_PROBE key='<any other probed key>' activation=255 connection=255 type=255            (all others)
```

The split is the same as run15: `reqError=4` on the BT bus name (both times it
is probed), `reqError=2` on every override/object key. **No key returns 0.**
Only `com.contiautomotive.PhonePlugin_BT` exists in the parent's getter table
(`activation=1`); it still reports `connection=255 type=0`.

### Exported mock log (`/tmp/w5/phone-r15-8/guest-logs/nac-phone-mock.log`)

| line kind | count / values |
|---|---|
| `NAC_PHONE_MOCK_SET_ACTIVATION` | **0 (ABSENT)** |
| `NAC_PHONE_MOCK_CALL` / `_REPLY` | 1,942 / 1,942 — GetAll ×6, GetActivation ×1, GetDeviceConnection ×968, GetPhoneType ×967; **no SetActivation** |
| `NAC_PHONE_MOCK_SIGNAL` | `ActivationChanged value=1` ×967; `DeviceConnectionChanged value=0` ×1, `value=1` ×1, `value=2` ×965; `SupportedServicesChanged value=1` ×967 |
| `NAC_PHONE_MOCK_REANNOUNCE` | ×967 (`reason=owned value=0|1|2 activation=1`) |
| `NAC_PHONE_MOCK_SWEEP_DONE` | ×964 `value=2` |
| `NAC_PHONE_MOCK_UNHANDLED` | 0 |

Identity/fixture lines:

```
NAC_PHONE_MOCK_NAME_OWNED name=com.contiautomotive.PhonePlugin_BT path=/com/contiautomotive/PhonePlugin_BT/PPObject
NAC_PHONE_MOCK_MODE mode=paired
NAC_PHONE_MOCK_PLAN device_connection=2 activation=1 type_sweep_n=3
NAC_PHONE_MOCK_FIXTURE key=device_connection value=2
NAC_PHONE_MOCK_FIXTURE key=activation value=1
NAC_PHONE_MOCK_PROPERTIES count=0
NAC_PHONE_MOCK_FORM member=DeviceConnectionChanged iface=com.contiautomotive.PhonePlugin.Plugin sig=(i) parent_sig=(si) reemit=parent
```

### Frame pixels before / after

| frame | content px | nonblack | sha256 (stream frame) |
|---|---|---|---|
| `00-carousel` (before) | — | 466,755 | `52afd69b…f769e9` |
| `01-phone-open` (after) | **11,904** | 347,795 | `8277431f…f40e72` |
| `01-phone-home` (after HOME) | 11,904 (same PNG as open, `29f234cf…`) | 347,795 | `8277431f…f40e72` |

`tools/phone_readout.py /tmp/w5/phone-r15-8` → `verdict: NO-CLAIM`,
`reason: keys: KEY_NONE (reqError!=0 for every probed key)`,
`forward: FORWARD_UNKNOWN`, `aggregate.verdict: AGGREGATE_EMPTY`,
`frame.verdict: FRAME_UNCHANGED` (baseline content_pixels 11,904 /
frame_pixels 347,795). The cl-b run15 frame had the same metrics
(11,904 / 347,795); the stream sha differs between runs (`2dc3839f…` vs
`8277431f…`) while the content count is identical — a metric match, not a
byte-identical frame (status-bar clock pixels change between boots).

## Reading (facts vs inference)

**Facts.**
1. The mock owns `com.contiautomotive.PhonePlugin_BT` at
   `/com/contiautomotive/PhonePlugin_BT/PPObject`, is `paired`, has
   `device_connection=2 activation=1`, and answered ~1,940 getter calls.
2. It never received a `SetActivation` call; `NAC_PHONE_MOCK_SET_ACTIVATION`
   is absent.
3. The parent returns `reqError=4` for the BT bus name and `2` for all other
   probed keys, on two sweeps; no key is accepted.
4. The parent's aggregate for its only listed device is `connection=255
   type=0`, even though the mock's getters answer `connection=2` and it emits
   plugin-form `DeviceConnectionChanged(i)=2` 965 times.
5. The phone frame is unchanged (11,904 px); HOME also no-claim
   (`no new counted carousel requestShow after HOME (base=1 after=1)`).

**Inference (labelled).** `reqError=2` is produced without any dispatch to the
mock, so the parent's forward path errors before (or instead of) the mock's
method handler; the static note pins only `4` (default) and `0` (after a
successful forward) in `CPluginManagerHandler::SetActivation`, so the
origin of `2` is an open RE question, not decoded. One candidate mechanism
(not proven): the mock declares `SetActivation(b)->(ii)` while the parent's
public method is `SetActivation(s,b)->i`, and the forward's real in-signature
is unproven. The parent also does not propagate the mock's `connection=2`
into its aggregate (`255`). Both need the D-Bus trace.

## Next discriminator

Same line plus `NAC_RT_DBUS_TRACE=1 NAC_PHONE_MOCK_ACTIVATION=0` (card §1 L2),
then read the exported mock log and the trace:

```sh
grep -aE 'NAC_PHONE_MOCK_(SET_ACTIVATION|CALL|REPLY)' /tmp/w5/phone-r15-$SLOT/guest-logs/nac-phone-mock.log
grep -a 'NAC_PROFILE_STUB_COUNT' /tmp/w5/phone-r15-$SLOT/console-*-end.log
```

The trace must show whether `SetActivation` is dispatched at all, to which
bus name/object path, and whether the parent re-emits the `(si)` form of
`DeviceConnectionChanged`. `NAC_PHONE_MOCK_ACTIVATION=0` makes the first
forward a real transition (`ActivationChanged 0→1`).

## Evidence

`evidence/wave5-phone-run15b-2026-12-09/`:
`console-final-end.log` (full console), `summary.json`, `home-verdicts.json`,
`guest-artifacts.json`, `guest-logs/nac-phone-mock.log` (the bounded B13
export, sha256 pinned above), `phone-readout.json`, `image-sha256.txt`,
`00-carousel.png`, `01-phone-open.png`.

**Limits.** One boot, one lane; the mock log records what the mock printed,
not that the shipped UI accepted the state. No vehicle was involved.
