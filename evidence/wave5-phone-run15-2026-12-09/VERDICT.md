# L2 phone run15 — run verdict (2026-12-09, slot 5)

**Lane:** L2 of wave-5 content batch 5C (agent `cl-b`, worktree `/private/tmp/nac-w5/cl-b`,
branch `zeron/w5-cl-b`). **QEMU:** one boot through `tools/qemu_gate.sh`, slot 5.
**Image:** `emulator-rt/images/rt.cpio.gz` sha256 `2e8006be2f1e11045b0c962613d293834ebaae2af1d192d4f306432a02ff688b`.
**Honesty:** `vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## Verdict: NO-CLAIM (`KEY_NONE`, `FORWARD_UNKNOWN`, `FRAME_UNCHANGED`)

## Command (exact, after one quoting correction)

The card's token `'NAC_TILE_PHONE_KEYS=…'` (whole assignment quoted) is not an
assignment in zsh/sh — the first launch died instantly with
`no such file or directory: NAC_TILE_PHONE_KEYS=…` and started no QEMU. Relaunched
with only the value quoted; every other name/value identical:

```sh
NAC_TILE_PHONE_KEYS='/com/contiautomotive/PhonePlugin_BT2/PPObject /com/contiautomotive/PhonePlugin_BT2 com.contiautomotive.PhonePlugin_BT2 /com/contiautomotive/Telephony/BtObject0/ com.contiautomotive.TelephonyService' \
NAC_PROFILE_DET=1 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_AEC_DEBUG=0 NAC_TILE_PHONE_MODE=paired \
NAC_TILE_PHONE_KEY_PROBE=1 NAC_PHONE_MOCK_DEVICE_CONNECTION=2 NAC_PHONE_MOCK_TYPE_SWEEP=0,1,2 \
SIX_TILES=phone SIX_EVIDENCE=/tmp/w5/phone-r15-5 SIX_BOOT_RETRIES=1 SIX_DEADLINE=2400 \
SIX_PREFLIGHT_WAIT=240 SIX_APP_WAIT=400 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

## Accept markers (card §1 L2) vs this boot

| marker | this boot |
|---|---|
| `NAC_TILE_PHONE_ACTIVATE try=<n> key='<k>' reqError=0` | **ABSENT** — every key non-zero: BT bus name `reqError=4` (try 0/8, twice), the seven override/object keys `reqError=2` (try 1–7, twice) |
| `NAC_PHONE_MOCK_SET_ACTIVATION active=1` | **ABSENT** — the mock's own stderr log is not exported by this tree's witness, so its call lines cannot appear; the readout reports `FORWARD_UNKNOWN` |
| `NAC_TILE_PHONE_AGGREGATE … connection=<i != 255> type=<i != 0> list=[<name>,<i>,<i>]` | **FAIL** — `activation=4/2 connection=255 type=0 list=[com.contiautomotive.PhonePlugin_BT,255,0]`; readout `AGGREGATE_EMPTY` |
| `NAC_PHONE_PROBE key='<k>' activation=<i> connection=<i != 255> type=<i != 0>` | **FAIL** — BT name only: `activation=1 connection=255 type=0`; all other keys `255/255/255` |
| `01-phone-open.png` differs from the 11,904-px disconnected frame | **FAIL** — content 11,904 px / whole frame 347,795 px, exactly the shipped disconnected baseline; readout `FRAME_UNCHANGED` |

Supporting facts from the same boot:

- `NAC_MASTER_WAIT owned=1 wait=27s attempt=1 pid=826 lived=0 comm=UIFwkMasterProc` (no B8 stall; no retry).
- `NAC_PHONE_PROVIDER_READY name=com.contiautomotive.PhonePlugin_BT secs=0`, `NAC_TILE_PHONE_PROVIDER_ARMED arm=1 mode=paired reason=armed rc=0` (×2).
- `NAC_TILE_APP_LAUNCH tile=phone pid=3305 port=5959 bin=/usr/bin/ovip/Conn/PhoneApplication`.
- The aggregate list names `com.contiautomotive.PhonePlugin_BT` with `255,0` for **every** probed key (one device, unknown connection/type).
- `NAC_RT_PROFILE_MOCK_AFW_REAL` again: `NAC_PROFILE_DET=1` is inert in this lane by construction (real AFW used); master owned=1 anyway.

## Readout

`python3 tools/phone_readout.py /tmp/w5/phone-r15-5` → rc=1,
`verdict: NO-CLAIM`, `reason: keys: KEY_NONE (reqError!=0 for every probed key)`,
`forward: FORWARD_UNKNOWN`.

## Next discriminator

The new fact is the error split: `reqError=4` on the aggregate BT name vs
`reqError=2` on all other keys (run14 was `KEY_NONE` with all-4).
1. Export the mock's own log (`/tmp/nac-phone-mock.log`) into the witness
   evidence first — without it, a forward can never be proven in this tree.
2. Then rerun with `NAC_RT_DBUS_TRACE=1` to see whether `SetActivation` is
   dispatched to `com.contiautomotive.PhonePlugin_BT` at all, and with
   `NAC_PHONE_MOCK_ACTIVATION=0` so the first forward would be a real
   transition (card §1 L2 row 2).
