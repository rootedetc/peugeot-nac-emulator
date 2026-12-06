# Enabled initializer run: no startup-fix claim

2026-12-06, owner Mac, gated slot 1, alternative E, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`, `NAC_RT_AEC_DEBUG=0`, `NAC_RT_AFW_NATIVE=1`.
Code branch `zeron/orch-b8-fix-terra` at `2981c27`; runtime image SHA-256
`20f0cb6e0fe3afb08460a02e1f3799de1e3a8d8d805daa88a7a5d5a6126a3dea`.

The guest confirms `NAC_RT_AFW_NATIVE_ENABLED`, but the constructor logs
`NAC_AFW_INIT_LIB i=1/1 path=1` followed by `NAC_AFW_INIT_DLOPEN_FAIL`:
`hmi-start.sh` passes `NAC_AFW_INIT=1`, while `nac_afw_init.c` treats every
nonempty value other than `0` as a colon-separated library path. The default
library list was not exercised. ApplicationFwkCore is reported dead with
`QDBusMessage::service()+0x8`, and `NAC_MASTER_WAIT owned=0` is recorded for
attempt 1. The console ends during attempt 2. A zero probe exit status is not a
startup pass; neither the shim's effect nor B8 elimination is established.

Next: correct and test the opt-in default-list contract, then decide whether a
further bounded runtime test is warranted. No third blind retry.
`vehicle_tested=false`; `installable=false`.
