# nav-rct-3 — fake-unit nav stack launch; GenKit persistence still -32

Run 3 of the nav-RCT seeding experiment (see `nav-rct-2` for run 2). Change:
`nac-tile-apps.sh start_nav_stack` now launches NavKitApp/GenKit under
`nac-fake-unit.sh {navkit,genkit}.service` when `NAC_RT_FAKE_UNITS=1`, so
PCL's `sd_pid_get_unit()` can resolve the seeded RCT units.

## Observed

```
NAC_RCT_SEED units=... ovip-sys-radio-app genkit navkit navapp
NAC_TILE_NAV_STACK launch=NavKitApp
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK timeout=MapMatchedPosition
terminate called ... The name org.genivi.navigationcore.MapMatchedPosition
  was not provided by any .service files
NAC_TILE_APP_EXIT tile=nav rc=134
```

GenKit's output (witness SIX_LOG dump, first run of the two):

```
WARNING: Logger used but not initialized PersistentSettings @ (null) : 0
CPersistence::CPersistence(): unable to initialize persistence library
std::string CPersistencePaths::CreatePath(const string&): Failed to create path, error: -32
CPersistenceSetting::CPersistenceSetting(...): Error -32 when registering callback for key 0 (ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000)
... Error -32 ... (ERG_OVIP_SUID) (ERG_OVIP_SSW_UIN) (ERG_OVIP_SECURE_DATE_AND_TIME) ...
```

## Diagnosis (observation → inference)

- Observation: GenKit still fails *persistence-library init*, in
  `CPersistencePaths::CreatePath` — before any per-key RCT lookup. The
  failing resource IDs are exactly the ones our genkit RCT declares, so the
  RCT content is right, but the library never reaches the lookup.
- Observation: no `NAC_FAKE_UNIT ok unit=genkit` line reached the console
  (the wrapper's stdout is redirected into genkit.log; its head was cut by
  the witness's `tail -40`), so we could not confirm the cgroup join from
  this run's evidence.
- Inference: GenKit's PCL path differs from the master's (its own
  `CPersistencePaths` wrapper, likely wanting a *data-store* path such as
  `/media/datastore_rw` or a writable /Data resource dir that the lane does
  not create) — the master never showed `CreatePath` errors with the same
  seed. Next static step: RE `CPersistencePaths::CreatePath` in the shipped
  `GenKit` (SHA-256 3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790)
  to find which path string it builds and why -32 (its own error enum) is
  returned; then create that path in the lane (opt-in) and re-run.
- Status: nav open=false, honest fail; vehicle_tested=false.

Command: same as nav-rct-2 with the run-3 lane rebuild (fake-unit nav
launch), `SIX_EVIDENCE=evidence/nav-rct-3`.
Host: 5-vCPU sandbox, QEMU 7.2.22, fresh guest script, snapshot=on.
