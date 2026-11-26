# w6-luc-target-3 — target synthesis WORKS; NSM reaches FullyOperational(5)

Gated apps-witness boot (`NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1
NAC_RT_DLT=1 SIX_TILES=apps`), one QEMU, snapshot=on. Apps tile still FAIL
(0 px, no stream, strict witness pass=false) — expected, the LUC persistence
file is still absent (separate next step).

## MILESTONE: the stock NSC target monitor now drives NSM's node state

`systemd1` shim with D-Bus object-path escaping fixed (`focussed.target` ->
`.../unit/focussed_2etarget`) emits the three startup targets after the NSC
subscribes (9 `JobRemoved` events over 18 s) and stays alive (keepalives
`alive t=510/540/570`).

NSC (`NSC- CTRL` DLT) processes every signal through its real
`target_startup_monitor`:

```
Creating D-Bus proxy: object path /org/freedesktop/systemd1/unit/focussed_2etarget
Active state of unit changed: unit focussed.target state active
... unfocussed.target ... lazy.target ...
```

and calls NSM `LifecycleControl.SetNodeState`; NSM (`NSM- 500-` DLT) logs:

```
LC: node state :  2   (BaseRunning)
LC: node state :  3   (LucRunning)
LC: node state :  4   (FullyRunning)
LC: node state :  5   (FullyOperational)
```

Probe sample: `Consumer.GetNodeState -> (5, 1)` = FullyOperational, Ok
(previously `(2,1)`). This is the first time the emulated lifecycle stack
reaches FullyOperational; it proves the shim target synthesis replaces the
missing systemd exactly as the real OS expects (upstream
`target-startup-monitor.c` semantics).

## Still missing (next cycle)

- `StartUnit luc@...`: NSC's luc-starter still fails with
  `Failed to read the last user context` because
  `/var/lib/node-startup-controller/last-user-conext` does not exist on the
  cold rootfs. Next: persist a real LUC through the stock NSC
  BeginLUCRegistration/RegisterWithLUC/FinishLUCRegistration calls
  (`NAC_RT_SEED_LUC=1`, helper `libNacLucSeed.so`) and restart the NSC so it
  replays it via `StartUnit`.
- App show chain (`sgnBeginLUCRegistration` / `sgnShowMainScreen` / shm
  INTERNET_ slot / pixels) still 0.

## Notes

- The shim now re-arms target synthesis on every `Subscribe`, so a restarted
  NSC (LUC seed cycle) also gets the target sequence and can raise node state
  again after its init resets it to BaseRunning.
- `LC: Error opening RTP` NSM spam continues (~4/s) and is unrelated.

vehicle_tested=false, installable=false, installability_verified=false.
