# home-fleet-m26 — NO-CLAIM (both boots hit the master-init stall; probes never ran)

`vehicle_tested=false`, `installable=false`. Slot 1
(`NAC_QEMU_SLOT_PREF=1`, ports 5555-5561, probe 5605, SMP=1). Slot-1 lock
released, no QEMU of mine left. Two boots — the second is the new labelled
retry doing its job, not a retry-guess.

## What ran

```
(boot 1) SIX PREFLIGHT DEADLINE after 120s (probes=9, no OWNED); no click, no-claim
         SIX RUN SUMMARY boot_time_s=208.8 master_owned=False open=False
         SIX_BOOT_RETRY reason=no_master attempt=2 first=evidence/.../home-fleet-m26
(boot 2) SIX PREFLIGHT DEADLINE after 120s (probes=10, no OWNED); no click, no-claim
         SIX RUN SUMMARY boot_time_s=198.8 master_owned=False open=False
```

Both `summary.json` carry `"tag": "no-master"`, `"no_claim": true`.
Host load at the time: `load average 1.97 2.61 3.70` with three lanes running.

## Proved

- **The new knob reaches the guest**: the console carries
  `NAC_HOME_HKS=1 NAC_HOME_PROBE=1` — the m23 silent-drop class is fixed and
  confirmed in the guest this time, not just in a unit test.
- **The boot retry works as specified**:
  `SIX_BOOT_RETRY reason=no_master attempt=2 first=…/home-fleet-m26`, the first
  attempt kept its own evidence directory and its own `no-master` no-claim, and
  the second went to `home-fleet-m26-attempt2`.

## No-claim

Nothing was learned about the filter. No HOME command was sent, so neither
probe A (`triggerFilters(cm, cmd, flag=1)`) nor probe B (line replay
`{0f,00,24,05,00}` / `{00,00,00,24,01}`) executed: `NAC_HOME_PROBE` appears
only in the echoed env line, never as a marker.

## Interpretation constraint

The stall rate today is now 5 of 7 HOME attempts (m22b 191 s, m24 206 s,
m26 208.8 s, m26-attempt2 198.8 s vs m23 98.7 s/m25 98.7 s owned). The retry
therefore halves, but does not close, the chance of losing a slot. The root
cause stays as recorded in `evidence/apps-2026-11-28/home-fleet-m24/ROOT-CAUSE-PROBE.md`:
both masters reach `sensorserver setSignals`, only a fast boot continues to
`RequestName(org.ovip.uifwk)`.

## Next discriminating observation

Re-run the identical command in a quiet window (single lane, target
`boot_time_s` ≲ 100 s). The probe needs only one boot that owns the master;
everything else in the ladder is already proven from m25.
