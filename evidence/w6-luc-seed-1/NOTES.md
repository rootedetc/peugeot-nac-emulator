# w6-luc-seed-1 — StartUnit luc@ ACHIEVED through the stock NSC LUC flow

Gated apps witness boot, one QEMU (snapshot=on):
`NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_DLT=1 NAC_RT_SEED_LUC=1
SIX_TILES=apps`. Apps tile still FAIL (0 px, no stream) — the *show* half of
the chain is still missing; this boot completed the **StartUnit** half.

## What ran (all real, no faked replies)

1. Opt-in `services.d/96-luc-seed.sh` (new): its helper
   `libNacLucSeed.so` makes the same three D-Bus calls the production HMI
   master makes:
   ```
   NAC_LUC_SEED_CALL member=BeginLUCRegistration
   NAC_LUC_SEED_CALL member=RegisterWithLUC unit=luc@ovip-sys-conn-internet-app.service
   NAC_LUC_SEED_CALL member=FinishLUCRegistration
   NAC_LUC_SEED_DONE
   ```
2. The **real NSC** handled them and wrote the real LUC persistence file
   (`NSC- CTRL`: `Updated LUC to: {0: ['luc@ovip-sys-conn-internet-app.service']}`).
   The file then existed (`NAC_LUC_SEED_FILE` marker + hex dump).
3. The seed hook restarted the stock NSC (`NAC_LUC_NSC_RESTARTED new_pid=...`)
   so `luc_starter_start_groups()` runs against the now-existing context.
4. The restarted NSC read it and replayed the stock flow:
   ```
   LUC start groups (ordered): 0
   Starting LUC group: 0
   Starting LUC app: luc@ovip-sys-conn-internet-app.service
   Finished starting LUC app: luc@ovip-sys-conn-internet-app.service
   Finished starting LUC group: 0
   ```
5. The systemd1 shim received the manager call and executed the stock unit
   body:
   ```
   NAC_SYSTEMD_SHIM StartUnit unit=luc@ovip-sys-conn-internet-app.service
   NAC_SYSTEMD_SHIM start luc instance=ovip-sys-conn-internet-app
   NAC_SYSTEMD_SHIM signal JobRemoved id=10 unit=luc@... result=done
   ```
   (`luc-client.sh` then writes `/tmp/luc-manager.fifo`; the stock unit body
   ran, `NAC_LUC_CLIENT_LOGS` -> `LUC-Client: Setting LUC for
   ovip-sys-conn-internet-app`.)
6. After the restart the shim re-armed target synthesis and the NSC target
   monitor again raised NSM node state (2 -> 3 -> 4 -> 5); NSM logs
   `LC: LC NSM ask LUC` and `LC: node state` transitions.
7. The app (launched by the tile router) registered with the master's LUC
   handler: `LastUserContextImpl::sltAlive( ovip-sys-conn-internet-app.service )`.

## Still missing (next)

- No `[NSMWrapper::LifecycleRequest()]` in the master, no
  `sgnBeginLUCRegistration`, no `sgnShowMainScreen`, `shm.screens` INTERNET_
  slot stays 0 -> apps pixels 0.
  Next: decompile `NSMWrapper::LifecycleRequest` / `HMILc` in
  `UIFwkMasterProcess` to learn which NSM request value/mode triggers
  `sgnBeginLUCRegistration`, and what drives NSM to call the master's
  lifecycle consumer (NSM LC group call / session `LUCRegisterSession`).

vehicle_tested=false, installable=false, installability_verified=false.
