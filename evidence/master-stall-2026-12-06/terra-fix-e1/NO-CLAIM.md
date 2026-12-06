# Startup shim validation attempt: no claim

2026-12-06, owner Mac, QEMU 11.1.4, gated slot 1, alternative E,
`NAC_RT_STREAM_PARK=0`, `NAC_RT_SMP=1`, `NAC_RT_AFW_NATIVE=0`.
Runtime was rebuilt from branch commit `45ea8fc` before the run.
`libNacAfwInit.so` SHA-256:
`4cfc5de33591d39af15eb199384eb648b3b4d043277d9addae1d3a862f39e530`;
`rt.cpio.gz` SHA-256:
`20f0cb6e0fe3afb08460a02e1f3799de1e3a8d8d805daa88a7a5d5a6126a3dea`.

`guest-console.log` records `NAC_RT_AFW_INIT_PRELOADED` but also
`NAC_AFW_INIT_DISABLED trigger=constructor`, so this run does not exercise
the corrected `RTLD_NEXT` calls. ApplicationFwkCore is reported dead with
`NAC_RT_CRASH ... pc_sym=_ZNK12QDBusMessage7serviceEv+0x8`, while
`NAC_MASTER_WAIT owned=0` is recorded for the first master attempt.
`probe.json` reports `master_owned_attempt1=false`; the captured console
ends during the second attempt, so no complete second-attempt verdict is
claimed. The tool exited 0, which is not an acceptance pass.

Next: determine the exact supported configuration that activates the
initializer and confirm it from guest markers before attempting a bounded
repeat. Compare framework liveness and master ownership independently.
`vehicle_tested=false`; `installable=false`.
