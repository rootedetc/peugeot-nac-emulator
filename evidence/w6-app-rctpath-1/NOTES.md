# w6-app-rctpath-1 — the exact PCL RCT lookup paths (stat spy)

Apps lane with the new `NAC_RT_STAT_SPY=1` preload (observes/forwards only) on
master/NSM/NSC. It recorded the real persistence-client lookups:

```
NAC_STAT_SPY __xstat path=/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/resource-table-cfg.itz
NAC_STAT_SPY __xstat path=/Data/mnt-rd/ovip-sys-hmi-uifwkmasterprocess/resource-table-cfg.itz
```

i.e. `libpersistence_client_library` `check_if_rct_exists_for_app()` wants a
per-application RCT file at `/Data/mnt-{wt,rd}/<app>/resource-table-cfg.itz`
(app name = unit name without `.service`, exactly what `sd_pid_get_unit()` +
the fake-unit cgroups now give). Both files are absent (no factory /Data
partition), so PCL aborts with `Not RCT available`.

## Format of the missing RCT (recovered from libpers_common / PCL RE)

- `.itz` files are **SQLite 3 databases**: `pers_lldb_open` checks the 16-byte
  magic `SQLite format 3\0`, then `sqlite3_open_v2`, `PRAGMA integrity_check`,
  `CREATE TABLE IF NOT EXISTS <table> (<key> TEXT PRIMARY KEY, <int> INTEGER,
  <blob> BLOB)`, `SELECT * FROM <table> WHERE <key>='<k>'`,
  `INSERT OR REPLACE INTO <table> (<k>,<i>,<b>) VALUES('%s', %d, ?)`.
  The RCT table is `RCT` (columns incl. `ResourceID`), the local data table is
  `LocalDB` (columns incl. `DataSize`, `Data`).
- PCL `get_db_context()` reads the RCT row for a key: it expects
  `persComRctRead()` to return `0xd4` (a 212-byte resource struct). If the key
  is **not present** in the RCT, PCL logs
  `get_db_context => create resource not in PRCT : <key>` and falls back to
  creating the (non-shared) resource with the `default`/`A_CUSTOM_ID` context,
  which is exactly what a custom application key needs.

So a minimal data fixture (a valid empty SQLite DB at the per-app RCT path) is
enough to get PCL past the existence gate; the rest (RCT/LocalDB tables, local
key creation) is done by the shipped library itself. That fixture is being
added opt-in as `NAC_RT_SEED_RCT=1` (data from the factory partition that this
emulator does not ship — no shipped bytes are edited).

Apps tile: still FAIL 0 px (PCL gate unchanged in this boot).
vehicle_tested=false, installable=false.
