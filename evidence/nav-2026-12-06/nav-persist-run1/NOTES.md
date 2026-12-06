# Nav persistence observation run 1 — no-master attempts (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; the owner map transport image is attached `readonly=on`.
Branch `zeron/orch-spec-nav-persist`, worktree
`b7cbce/orch-spec-nav-persist`.

## Purpose

Exercise the merged REA verdict path for `libNavKit.NDS.so+0x38f8b2cc`:
start the real persistence stack (`pers_admin_svc`, `ssw_pers_cache_svc`, PCL)
before NavKitApp/GenKit, with the owner map staged read-only, then check
whether `0x38f8b2cc` disappears and the failure moves forward.

## Command

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_TILE_NAV_PERSIST_WAIT_SECS=60 \
SIX_TILES=nav SIX_BOOT_RETRIES=2 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/nav-persist-run1 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
NAC_RT_OWNER_MAP=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

The witness enabled, for the nav lane, `NAC_RT_APP_SERVICES=1`,
`NAC_RT_SEED_RCT_NAV=1`, `NAC_RT_FAKE_UNITS=1`, `NAC_RT_NAV_PERSIST=1`,
`NAC_RT_NAV_PCL_SPY=1`. This run still used the witness default
`NAC_RT_AEC_DEBUG=1` (AFW init skipped).

## Result — two labelled attempts, both `no-master`

Attempt 1 (`summary.json` tag `no-master`): carousel reached, then
`SIX PREFLIGHT DEADLINE after 120s (probes=9, no OWNED); no click, no-claim`,
`master_owned=False`. Attempt 2 is the witness's documented B8 retry
(`SIX_BOOT_RETRY reason=no_master attempt=2`); it ended the same way
(`boot_time_s=225.3`, `master_owned=False`).

No tile click was made, NavigationApp was never launched, and no claim about
`0x38f8b2cc` or the persistence path follows from this run. The B8 master
stall is the already-recorded ~50 % startup event, not a nav result.

## Safety / integrity

| item | value |
|---|---|
| SD rootfs sha256 | `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` |
| owner map image sha256 | `0de6edd2c3ed95b17b5d8c15d0d75d834abf70690b17fbfc8c8b9ef9a88460ca` |
| owner wrapper | `-drive file=...nac-owner-map-w4.ext4,...,readonly=on` |
| QEMU rootfs | `snapshot=on` (`tools/qemu_rt3.py`) |
| QEMU left | none (gate slot 3 released) |

Evidence: `console-no-master.log`, `console-no-master-end.log`,
`summary.json`, `zz-final.png/ppm`.
