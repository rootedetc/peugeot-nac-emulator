# nav run3 (slot 4, 2026-12-07) — crash PC NAMED; gate still no-claim

Env: owner-map wrapper + NAC_RT_NAV_FDT=1 NAVCORE_MOCK=1 NAV_HOLDER_BIND=1
NAV_HOLDER_TRACE=pers **NAC_RT_CRASH_PRELOAD=1** (the run3 prep fix, honoured in
start_nav_stack) SIX_TILES=nav SIX_EVIDENCE=/tmp/nav-r3.

## Proven (markers in console-final.log)

- **Crash PC named: `0x38f8b2cc` in `libNavKit.NDS.so`, SIGSEGV** —
  `SIX_NAV_CRASH_38F8B2CC=38`, `CRASH DETECTED with signal 11`,
  `bt#2..bt#4 libNavKit.NDS.so() [0x38f8b2cc]`; `SIX_NAV_CRASH_3823A168=0`.
  `NAC_TILE_APP_EXIT tile=nav rc=139 secs=116`. This is the ORIGINAL null
  `IActiveUserProfileManager` holder deref (merged REA verdict d2a59d9) —
  with no store fixture bound, stock behaviour. The `0x3823a168` path only
  appeared when a stand-in was force-bound earlier.
- Crash preload worked: `SIX_NAV_CRASH_PRELOAD_LINES` present (run3 prep fix).
- Shim: `NAC_NAV_HOLDER BASE bias=0x0 holder=0x3ab47344 getter/setter shipped=1
  (NULSTORE)`, `SHAPE size=0x68 mutex_off=0x38 ctor_mutex_off=0x38
  abi_mutex_off=0x38` (FX_MUTEX fix confirmed: 0x38 everywhere), `TRACE
  pers=refused reason=tas_range` (documented harness limit: A32 bl ±32 MiB,
  preload at 0x76ee5000).

## No-claim

- Fixture bind failed: `NAC_NAV_HOLDER FIXTURE obj=0x76f40e80 mutex_rc=0
  mutex_roundtrip=22 slot08_store=1` then `FAIL step=fixture
  reason=mutex_not_usable` + `build_failed` → `MANAGER before=0x0 state=null`
  (x14), `manager_real: false`, no gate markers → verdict **no_claim** per the
  fail-closed table. Next discriminating observation: why the fixture mutex
  is "not usable" (roundtrip=22 vs expected) — or bind via the shipped
  setter with a shipped-shaped object. Any get rc=16 run remains a labelled
  fabricated stand-in.

vehicle_tested=false installable=false
