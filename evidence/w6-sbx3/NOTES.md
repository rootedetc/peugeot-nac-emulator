# w6-sbx3 — six-tile witness, QEMU 7.2.22 (Debian build) + NAC_RT_SMP=4 — NO-CLAIM

**Date:** 2026-11-28 · **Host:** Debian 13, 5 vCPU/~6 GiB, no KVM.
**QEMU:** 7.2.22 from Debian bookworm debs extracted to `~/.local/qemu72`
(same upstream version as the recorded cloud PASS runs, which used a
from-source build).
**Lane:** `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0
NAC_RT_NAV_WAIT_SECS=600 SIX_EVIDENCE=evidence/w6-sbx3
python3 tools/six_tile_witness.py`.

## Verdict — FAIL (no-claim)

- carousel real and clickable (nonblack 466755 px), all six tiles launched,
  `SIX DONE pass=False`
- media/phone: `app timeout pixels=0` + `Aborted` (rc=134)
- nav/settings: `app died before bus ownership`
- apps/drive: no stream connect, TIMEOUT stage=2
- guest kernel again shows rotating `rcu_preempt detected stalls` (30 lines,
  first at guest ~2876 s), i.e. the same 4-vCPU MTTCG stall pattern as
  w6-sbx1 — on BOTH Debian QEMU 10.0.13 and 7.2.22.

## App abort signature (identical in every failing tile)

`/tmp/nac-tile-apps/<tile>.log` tail:
`NAC_RT_BRIDGE_LOADED` → `NAC_RT_HOOK_eglCreateWindowSurface` →
`NAC_RT_PBUFFER_CREATED=1920x720` → `NAC_QT_NATIVE_INTERFACE_FALLBACK` →
`Aborted` → `NAC_TILE_APP_EXIT rc=134` — the app aborts between the bridge's
platform-native-interface fallback and the first EGL swap/stream connect.

## Conclusion so far

The 4-vCPU MTTCG RCU-stall pattern reproduces on this host with both Debian
QEMU builds and is not QEMU-version-specific. Next: patient `NAC_RT_SMP=1`
run (previous agents' clean pattern) to separate MTTCG races from a real
lane defect. Historical 5-GB-sandbox PASS runs were also on cold hosts;
this host has been under continuous load this session.
