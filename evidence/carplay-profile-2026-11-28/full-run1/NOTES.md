# full-run1 — NO_CLAIM: the profile never reached the app (guard false)

**Lane:** T-CARPLAY-7/8 CarPlay display profiles. **When:** 2026-11-28, gate
released to this lane. **Command** (exactly as released):

```
NAC_CARPLAY_PROFILE=full NAC_FULLOS_CARPLAY_SETTLE=240 NAC_RT_SMP=4 \
  python3 tools/stock_full_boot.py --with-display --timeout 2400 \
  --frame-wait 120 --evidence evidence/carplay-profile-2026-11-28/full-run1
```

`vehicle_tested=false`, `installable=false`. No iPhone, no vehicle.

## Result

- Run verdict: **FULL-OS WITNESS PARTIAL** (no non-black frame). Not our gate:
  `com.contiautomotive.DisplayManager/DisplayConfigurationService` are not
  claimed in the software-compose path, so `frames=0` is expected here.
- CarPlay: `NAC_FULLOS_CARPLAY_DIRECT state=alive pid=13354` — the **shipped
  `CarPlayApplication` started and stayed up**.
- Profile: **no `NAC_CARPLAY_PROFILE_*` marker at all**, no
  `NAC_FULLOS_CARPLAY_PROFILE` / `_SETTLE` / `_COUNT` / `_GEOM` line.
  Verdict from `tools/carplay_profile_witness.py`: **NO_CLAIM**.
  `NAC_CARPLAY_PROFILE_APPLIED` is *not* claimed — the 1920x720/292x109
  question stays open.

## What the console proves, and what it does not

Proven by this run:

- The HMI dependency the AL needs was up: `org.ovip.uifwk owner=1`,
  `org.genivi.NodeStateManager owner=1`, `UIFwkMasterProcess pid=2324`
  (`NAC_FULLOS_REPORT_WAIT master_nsm_attempts=0`).
- `report.sh` ran to the CarPlay block and the shipped binary was executed
  (DIRECT + LOG block with `Time has been changed`).
- The shim was staged: `NAC_FULLOS_STAGE_HELPERS installed=1 path=/tmp/nac`,
  `NAC_FULLOS_STAGE_DISPLAY payload=1 path=/tmp/nac`; `/tmp/nac/services.d/…`
  helper libs were demonstrably in use by the mocks later in the same boot.
- The image carried both the drop-in
  (`nac-full/run/systemd/system/nac-report.service.d/zz-nac-carplay.conf`,
  sha256 `da68920f…`) and the shim in `nac-full/helpers` + diagnostic `/nac`
  (`c907a56d…` = committed `.so`).

Not proven: **which half of report.sh's guard was false** — the `Environment=`
from the drop-in reaching the unit, or the staged `.so` being visible at
`/tmp/nac` at that moment. The 8 s sample (the stock timing) also means the
block took the *non-profile* path, so nothing was even preloaded.

## Diagnosis and fix (committed after this run, `949eda1`)

1. `report.sh` now resolves the shim from `/tmp/nac` **or** `/nac` and prints
   `NAC_FULLOS_CARPLAY_GUARD env=[…] shim=…` unconditionally, so the next run
   answers the question above instead of leaving it to inference.
2. `tools/stock_full_boot.py` now also bakes the same `Environment=` lines into
   **our own** `nac-report.service` unit (appended as a later cpio record, so it
   wins). The unit file is what demonstrably runs; this removes dependence on
   the drop-in path, which had never been exercised in a guest before this run.
   Still our overlay only — no shipped byte is touched.

Verified offline after the change: with a profile the effective unit record
carries `Environment=NAC_CARPLAY_PROFILE=full` +
`NAC_FULLOS_CARPLAY_SETTLE=240` (2 records, last wins); without a profile the
unit is untouched (1 record, no env).

## Next step

One more bounded dry-run with the same command. Expected outcomes:

- `GUARD env=[full] shim=/tmp/nac/libNacCarPlayProfile.so` →
  `NAC_CARPLAY_PROFILE_APPLIED`/`GEOM 1920x720 292x109` (PASS), or a shim
  `NAC_CARPLAY_PROFILE_ERROR` if interposition fails (also PASS-shaped evidence,
  different verdict);
- `GUARD env=[none] …` → the guest's systemd still is not delivering the env
  (then the unit-file channel needs a closer look, e.g. `Environment=` quoting);
- `GUARD env=[full] shim=none` → the staging copy is the problem.
