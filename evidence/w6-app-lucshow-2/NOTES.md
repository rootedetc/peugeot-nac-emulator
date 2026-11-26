# w6-app-lucshow-2 — RCT fixture + stock LUC-context injection: PCL now reveals the exact key

Boot: apps lane with `NAC_RT_SEED_RCT=1 NAC_W1_BROKER_HOOK=1
NAC_RT_TILE_LUC_SET_APP=1 NAC_RT_STAT_SPY=1 NAC_RT_APP_SERVICES=1
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1` + DLT probe + D-Bus watcher.

## What ran (all stock code)

```
NAC_TILE_LUC_SET_APP_ENABLED
NAC_TILE_LUC_SET_APP tile=apps unit=ovip-sys-conn-internet-app.service
```
i.e. the tile router called the real master
`ClientBroker::sltMainScreenActive(HMIInternalApplication, <unit>)` - the
same call the HMI makes when an app's main screen becomes active - *before*
the app registered, so its own `sltAlive` would match. The W1 broker client
was registered first (`setHMIInternalAppId`), so the descriptor type check
passes.

## Why the show still does not fire: PCL rejects the write (now precisely)

The master's DLT (UIMP PCL) shows the exact persistence key and failure:

```
get_db_context =>error resource table
get_db_context => resource not in PRCT - not allowed to create shared resource : ERG_OVIP_HMI_LAST_APP_ID
pcl_internKeyWriteData: No database context for resource_id= ERG_OVIP_HMI_LAST_APP_ID ldbid= 0 user_no= 0 seat_no= 0 Error code : -1001
pclKeyWriteData: Failed to write data. Error code : -1001
```

So `HMIMaster::writeLastUserContext()` could not store
`ERG_OVIP_HMI_LAST_APP_ID`; therefore `mRequestedAppId` stays at the compiled
factory fallback (`ovip-sys-radio-app.service`) and `notifyAlive` cannot
match. The second line is the important one: **the key is a *shared* resource
and PCL refuses to create it locally** - it must be declared in the RCT.
(Also note `pclInitLibrary => Successfully established IPC protocol for PCL`
and NSM reading ApplicationMode: the empty RCT fixture did initialise the PCL
stack; only this shared resource definition is missing.)

## Consequence / next step

The per-app RCT SQLite is created by the shipped `pers_admin_svc` from a JSON
resource-installation tarball (`persadmin_tool -c install -p
PSA_..._ResourceInstallation.tar.gz`, see `/usr/bin/run_after_Full_SWL.sh`) -
the factory artifact that is not shipped. To supply the missing *data* without
any binary patching we now need the JSON resource definition for
`ERG_OVIP_HMI_LAST_APP_ID` (and the base app record) so the admin installs the
proper RCT rows; the JSON schema is being recovered from `pers_admin_svc`
(`cfg_priv_json_open_internal_handle`, `persAdmCfgRctRead`).

Apps tile: FAIL (0 px) in this boot.

vehicle_tested=false, installable=false.
