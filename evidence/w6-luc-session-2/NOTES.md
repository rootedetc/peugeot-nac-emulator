# w6-luc-session-2 — deterministic guest-side LUC session drive (master reacts, no show)

Gated apps witness boot: `NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1
NAC_RT_DLT=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 SIX_TILES=apps
SIX_TILE_RETRIES=1` (one retry). Apps tile FAIL again (0 px, retry #1 also
timed out, strict witness `pass=false`).

## What worked

- Seed + replay as in `w6-luc-seed-1`: NSC wrote the LUC through its own stock
  API and the restarted NSC issued `StartUnit
  luc@ovip-sys-conn-internet-app.service` through the shim.
- The new guest hook `94-luc-session.sh` ran **before** the tile app launch
  and deterministically registered/activated
  `LUCRegisterSession` (owner HmiLc) and `AudioLUCRegisterSession`
  (owner AudioSystemAdapter) via the public NSM Consumer API. NSM accepted
  both (`int32 1` = Ok) and registered both sessions (DLT:
  `NSM: Registered session. Name: LUCRegisterSession ...`,
  `... AudioLUCRegisterSession ...`).
- The master reacted exactly as the decompiled shipped code says
  (`NSMWrapper::sltSessionStateChanged`):
  - `ForegroundLUCRegisterSession` became `SessionState=2` (the master sets it
    right after `sgnBeginLUCRegistration`);
  - NSMC logged `LC: Foregorund LUC stored` and `LC: Audio LUC stored`.
- Target synthesis re-armed after the NSC restart and NSM cycled
  2 -> 3 -> 4 -> 5 again (FullyOperational).

## What is still missing

- NSC never logged a new `Updated LUC to:` after the session drive, i.e.
  `HMIMaster::sltRegisterLUCtoNSC` did not reach NSC (the NSC registration
  sequence was not open at that moment; the boot-7 build adds an explicit
  `BeginLUCRegistration` before the session drive, and a passive D-Bus
  watcher to see whether the master emits `sgnShowMainScreen`).
- The app called `LastUserContextImpl::sltAlive(
  ovip-sys-conn-internet-app.service)` and the master received
  `sltAlive` on `/Public/Broker`, but calling `sltLUCEnable` (router + two
  extra host calls) produced no `INTERNET_` screen slot and no app frame:
  `shm.screens.uifwk.ovip` slots stayed 0.
- Next visibility (already committed, not yet booted): `libNacDbusWatch.so`
  (`NAC_RT_DBUS_WATCH=1`) logs ClientBroker `sgnShowMainScreen` +
  Consumer/LifecycleControl/LifeCycleConsumer signals, so the next boot can
  tell whether `startLUCApp()`/`notifyShowMainScreen()` run at all and with
  which app id.

vehicle_tested=false, installable=false, installability_verified=false.
