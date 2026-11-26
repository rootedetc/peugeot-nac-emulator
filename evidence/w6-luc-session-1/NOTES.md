# w6-luc-session-1 — driving the stock LUCRegisterSession (master reacted)

Gated apps witness boot (`NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1
NAC_RT_DLT=1 NAC_RT_SEED_LUC=1 SIX_TILES=apps`), seed as in
`w6-luc-seed-1` (StartUnit luc@ worked again). Apps tile FAIL (0 px).

## What this boot tested

RE of `UIFwkMasterProcess` (see `notes/RE-LUC-CHAIN-2026-11-26.md`) showed the
master emits `sgnBeginLUCRegistration` when NSM signals
`SessionStateChanged("LUCRegisterSession", seat=1, state=2)`. A host watcher
sent, through the public NSM Consumer API once the app was up:
`RegisterSession("LUCRegisterSession","HmiLc",1,1)` and
`SetSessionState(...,2)`.

## Result

- **The master reacted**: a follow-up
  `GetSessionState("ForegroundLUCRegisterSession",1)` returned
  `SessionState=2` (active), which the master only sets from
  `NSMWrapper::sltSessionStateChanged` after `sgnBeginLUCRegistration`
  (verified in the decompiled shipped binary).
- `NSM` accepted both calls (`int32 1` = Ok in the replies).
- NSC did **not** log a new `Updated LUC to:` -> the
  `HMIMaster::sltRegisterLUCtoNSC` step did not reach NSC in this boot
  (most likely the `getBrokerBySSWApplicationId(0x16d8)` lookup found no
  broker client at that moment, or the registration sequence needs the audio
  side too).
- The drive happened after the router's 90 s show window had already
  expired, so the app was never shown: `shm.screens` INTERNET_ slots=0,
  witness FAIL. Note: the host watcher writing `extra.cmd` interleaved with
  the witness's own commands (single-line writes only, but the timing is
  fragile).

## Next (already on main, not yet booted)

`services.d/94-luc-session.sh` (opt-in `NAC_RT_LUC_SESSION=1`) does the same
drive from inside the guest at a deterministic point (after master + HMI are
up, before the tile app launch), including the audio-side
`AudioLUCRegisterSession` activation that `libNodeStateMachine`'s
`LcCheckRegisterLUCStatus` needs for `FinishLUCRegistration`. Next boot:
seed + session hook + apps tile with one retry.

vehicle_tested=false, installable=false, installability_verified=false.
