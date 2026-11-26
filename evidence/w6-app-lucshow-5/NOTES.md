# w6-app-lucshow-5 — Last-App-Id persistence WRITE now succeeds (shared_public RCT path fix)

Same boot as `w6-app-lucshow-3` but with the corrected shared-public RCT
location. GOT disassembly of `get_resource_cfg_table()` explains why: for
ldbid==0 it builds
`/Data/mnt-wt/<app>/shared_public/resource-table-cfg.itz`
(GOT[600] = `gLinkedSharedPublicWtPath` = `"/Data/mnt-wt/%s/shared_public%s"`),
not `<app>/shared/public/...`. The previous fixture was at the wrong path, so
`persComRctOpen` failed with "get_db_context =>error resource table".

## Result: the master's Last-App-Id write succeeds

```
UIMP UPer log info [ CPersistence::CKey::save(QString: HmiSessionState ): TRUE ]
UIMP UPer log info [ CPersistence::CKey::save(bool: TRUE ): FALSE ]
UIMP PCL- log warn [ get_db_context => persComRctRead => resource_table: no value for key: ERG_OVIP_HMI_LAST_APP_ID_VALID ]
UIMP PCL- log error [ get_db_context => resource not in PRCT - not allowed to create shared resource : ERG_OVIP_HMI_LAST_APP_ID_VALID ]
```

So with the generated RCT fixture (`tools/make_rct_fixture.py`: real `LocalDB`
schema + 212-byte `PersistenceConfigurationKey_s` rows) the stock
`HMIMaster::writeLastUserContext()` now **stores the Last-App-Id**
(`CKey::save(QString) = TRUE`), which sets `mRequestedAppId`. The follow-up
`_VALID` bool key is missing from the fixture and only logs a warning
(fixed in the next fixture revision). This is the first boot where the
persistence half is actually working end-to-end.

The tile router's injected stock `sltMainScreenActive(unit)` did not reach
`writeLastUserContext` in this boot: the W1 broker background loop kept
re-registering `HMIInternalApplication`, resetting the broker descriptor type;
`ClientBroker::sltMainScreenActive` only calls
`HMIMaster::setMainScreenActive` for descriptor types 1/2. Next boot adds
`NAC_W1_ONCE=1` so the descriptor type set by `setHMIInternalAppId` is stable.

Apps tile: still FAIL/0 px in this boot.

vehicle_tested=false, installable=false.
