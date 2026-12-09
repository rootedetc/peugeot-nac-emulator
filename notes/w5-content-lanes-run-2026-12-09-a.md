# Wave-5 content lanes run A (2026-12-09) — L9, L4, L7-A

**Agent:** fleet subagent `cl-a` · **worktree** `/private/tmp/nac-w5/cl-a` ·
**branch** `zeron/w5-cl-a` (from `origin/main` `d93ae8a5`) · **slot** 4 ·
**image** `emulator-rt/images/rt.cpio.gz` sha256
`acebc69245446e2ab46f893334b35ce675acafdc22965c27d5122d4d8622f679`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, built once for all three
lanes).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a vehicle or install claim.

Post-B8-verdict switch applied: `NAC_PROFILE_DET=1` prepended to L4 and L7;
L9 keeps `NAC_PROFILE_DET=0` on purpose (card control).

## Per-lane verdict table

| Lane | Run dir | Verdict | Accept markers found | Missing / discriminator |
|---|---|---|---|---|
| L9 ext-temp run9A | `/tmp/w5/ext9a-4` (+ inv1 preserved) | **no-claim (B8 stall)** | fixture lines pre-master in 4/4 boots | owned=1, 405 peer, `NAC_MOCK_VEHICLE_EXTRA id=405`, `CExtTemperature`/`TemperatureGroup` |
| L4 drive run3 | pending | pending | pending | pending |
| L7 internet A | pending | pending | pending | pending |

---

## L9 — ext-temp run9A (card §1 L9, control `NAC_PROFILE_DET=0`)

Command (verbatim card line, `$SLOT=4`):

```sh
cd /private/tmp/nac-w5/cl-a && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=0 SIX_TILES=media SIX_EVIDENCE=/tmp/w5/ext9a-4 SIX_BOOT_RETRIES=3 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Env forwarding audit (`tools/env_forwarding_audit.py`, before the run):
`NAC_RT_SMP`, `NAC_RT_STREAM_PARK`, `NAC_RT_MEM`, `NAC_RT_SEED_RCT`,
`NAC_RT_APP_SERVICES`, `NAC_RT_EXT_TEMP_AVAIL` = `forwarded:prefixed`;
`NAC_MOCK_EXT_TEMP_RAW`, `NAC_MOCK_VEHICLE_LOG_SENDS`,
`NAC_MOCK_VEHICLE_VERBOSE`, `NAC_PROFILE_DET` = `forwarded:verbatim`.
Nothing inert in the card line (`NAC_QEMU_SLOTS`/`NAC_QEMU_SLOT_PREF`/`SIX_*`
are host-only by design).

**Result: 4 boots, 4 master-guard stalls.** The witness did one labelled
retry per invocation (`SIX_BOOT_RETRY reason=no_master attempt=2`), and since
`SIX_BOOT_RETRIES>1` is implemented as a single retry (see finding below) the
card command was invoked a second time to complete the card's intended
retry budget. All four boots:

```
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=… lived=0 comm=UIFwkMasterProc
NAC_MASTER_RETRY reason=not_owned attempt=2
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=… lived=0 comm=UIFwkMasterProc
NAC_MASTER_START_FAILED attempts=2
NAC_MASTER_CENSUS … sensor= appfwk=        (empty appfwk = the B8 stub died before notify)
```

Per the card and fleet rules this is a **lane no-claim**, not a content
verdict. No retry-guessing beyond the card's labelled budget.

Partial evidence that still stands (all four boots, fixture question):
`NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 hex=01` and
`NAC_EXT_TEMP_AVAIL_SEED key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01
source=emulator-fixture` both appear **below** the first `NAC_MASTER_START
attempt=1` line (e.g. boot1 lines 492/513 vs master 664). So the pre-master
PCL fixture from run7/8's merge regression was **present** in every stalled
boot of this run; the stalls are the B8 base rate, not a missing fixture.

`SENSOR_RENAME_ARMED`: **absent** in all four consoles (grep count 0) — no env
leak from another lane, as variant A requires.

**Next discriminator (card):** a boot with `owned=1`; only then read the
`registerFor` peer with cumulative ids containing 405, `NAC_MOCK_VEHICLE_EXTRA
id=405` and the master-side `CExtTemperature`/`TemperatureGroup` lines from
`/tmp/nac-hmi-master.log`.

**Evidence:** `evidence/wave5-exttemp-run9a-2026-12-09/boot{1..4}/`
(console logs, `summary.json`, final PNG; boot1/2 = first invocation,
boot3/4 = second).

### Finding: `SIX_BOOT_RETRIES=N>1` is one retry per invocation

`tools/six_tile_witness.py` (~line 2301) reads `SIX_BOOT_RETRIES` but performs
a single `if retries > 0:` retry, not a loop; the value only gates on/off.
The card's `SIX_BOOT_RETRIES=3` therefore yields at most two boots per
process. Not inert (0 disables the retry) but misleading; a card that wants
three retries must re-invoke the witness.
