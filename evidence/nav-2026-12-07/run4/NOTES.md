# nav run4 (slot 4, 2026-12-07) — mutex fix VERIFIED at the fixture level; gate formally no-claim

Env: owner-map wrapper, NAV_FDT=1 NAVCORE_MOCK=1 NAV_HOLDER_BIND=1
CRASH_PRELOAD=1 (run4 prep `330c27fa`). Master owned in 9 s, owner-map
staged+ready.

## Proven markers (console-final.log)

- `NAC_NAV_HOLDER FIXTURE obj=0x76fa89c0 vptr=0x76f88930 mutex_off=0x38
  mutex_rc=0 mutex_roundtrip=0 errno_name=0 slot08_store=1` — the run3
  `mutex_not_usable roundtrip=22` is FIXED (roundtrip=0, errno 0).
- `NAC_NAV_HOLDER BIND via=shipped_setter holder=0x3ab47344 fake=0x76fa89c0
  after=0x76fa89c0 getter=0x76fa89c0 ok=1` — fixture bound through the shipped
  setter; getter reads it back. `bound: true`.
- **`SIX_NAV_CRASH_38F8B2CC=0` and `SIX_NAV_CRASH_3823A168=0` with the bind
  engaged** — the null-holder deref at 0x38f8b2cc did NOT reproduce when the
  fixture is bound (contrast run3: count 38 unbound).

## No-claim (per the verdict rule)

- `MANAGER state=real` NOT reached (`manager_real=false`; the MANAGER marker
  reads before bind), no gate markers (TRACE still `tas_range`-refused,
  documented harness limit) → verdict `no_claim`.
- Nav app still died: `errors: ['app died before bus ownership', 'no stream
  connect marker']`, open=False pixels=0 — a DIFFERENT early gate, crash
  counters 0/0, no `NAC_RT_CRASH sig=` line. Next discriminator: why the
  app dies before bus ownership with the holder bound (app log tail /
  nav.log in the run dir).

vehicle_tested=false installable=false
