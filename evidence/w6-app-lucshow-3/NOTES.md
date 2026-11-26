# w6-app-lucshow-3 — real RCT row fixture; PCL still rejects the write (why under investigation)

Boot identical to w6-app-lucshow-2 but with the generated `rct-localdb.itz`
(real `LocalDB` SQLite schema + 212-byte `PersistenceConfigurationKey_s` row
for `ERG_OVIP_HMI_LAST_APP_ID`, recovered from the public Tizen
`profile.ivi.persistence-common-object` source) seeded at
`/Data/mnt-{wt,rd,c}/ovip-sys-hmi-uifwkmasterprocess{,,/node,/defaultData,/user/1,/shared/public}/resource-table-cfg.itz`.

Result: the stock write still fails, with the same sequence:

```
get_db_context =>error resource table
get_db_context => resource not in PRCT - not allowed to create shared resource : ERG_OVIP_HMI_LAST_APP_ID
pcl_internKeyWriteData: No database context for resource_id= ERG_OVIP_HMI_LAST_APP_ID ... -1001
pclKeyWriteData: Failed to write data. Error code : -1001
UIMP UPer log info [ CPersistence::CKey::save(QString: HmiSessionState ): FALSE]
```

That `CKey::save(HmiSessionState)` line is the W1 internal-app broker sequence
writing the Last-App-Id (the app id passed to sltMainScreenActive), i.e. the
stock code path is reached but the persistence client still cannot obtain a
database context: `get_resource_cfg_table()` returned an error *during the
write context lookup* (the earlier RCT existence gate at PCL init passes and
`fopen(..., rb)` succeeds, so the file itself is accepted). The next
diagnostic adds `open/open64` logging to the stat spy to identify which RCT/DB
file the failing context tries to open (the `__xstat`/`fopen` spy does not see
sqlite's own open calls).

vehicle_tested=false, installable=false.
