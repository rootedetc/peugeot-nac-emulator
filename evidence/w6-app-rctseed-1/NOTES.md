# w6-app-rctseed-1 — empty per-app RCT fixture unblocks the persistence client

Boot: apps lane + `NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1
NAC_RT_APP_SERVICES=1 NAC_RT_STAT_SPY=1 NAC_RT_SEED_RCT=1` (seed+LUC session).

## Result: PCL now gets past the RCT existence gate

```
NAC_RCT_SEED units=ovip-sys-hmi-uifwkmasterprocess node-state-manager node-startup-controller ovip-sys-conn-internet-app ovip-sys-hmi-settings-app ovip-sys-radio-app
NAC_STAT_SPY __xstat path=/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/resource-table-cfg.itz
NAC_STAT_SPY fopen path=/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/resource-table-cfg.itz mode=rb
NAC_STAT_SPY __xstat64 path=/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/resource-table-cfg.itz
```

The shipped `libpersistence_client_library` accepted the fixture (a valid empty
SQLite DB at the per-app RCT path — data a real car's factory partition
provides) and **opened the RCT file** (`fopen ... rb`), where earlier boots
only saw the failed `__xstat` and `Not RCT available for application`. NSM's
own PCL also stat'ed `/Data/mnt-wt/node-state-manager/resource-table-cfg.itz`.

Recall the recovered formats: `.itz` = SQLite 3 (`pers_lldb_open` checks the
`SQLite format 3\0` magic, then `CREATE TABLE IF NOT EXISTS RCT (key TEXT
PRIMARY KEY, ResourceID INTEGER, Data BLOB)` etc.), and PCL's
`get_db_context()` explicitly supports a key that is not in the RCT
("create resource not in PRCT" -> default/A_CUSTOM_ID context), so the shipped
library creates the per-app key store itself.

Apps tile still FAIL in this boot (no LUC show yet — the fixture only unblocks
persistence). Next boot adds the stock `ClientBroker::sltMainScreenActive`
LUC-context call so the app's own `sltAlive` matches the requested app.

vehicle_tested=false, installable=false.
