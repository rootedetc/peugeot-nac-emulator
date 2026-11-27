# nav-rct-2 — nav RCT seeding runs; GenKit still doesn't own MapMatchedPosition

Same lane as `evidence/nav-rct-1` (which proved the nav-units env var was not
forwarded to the guest and the seed did not run). Run 2 added the
`NAC_RT_SEED_RCT_NAV` guest-env forwarding (`tools/qemu_rt3.py` whitelist).

```
NAC_RCT_SEED units=ovip-sys-hmi-uifwkmasterprocess node-state-manager \
  node-startup-controller ovip-sys-conn-internet-app ovip-sys-hmi-settings-app \
  ovip-sys-radio-app genkit navkit navapp
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK timeout=MapMatchedPosition
terminate called after throwing an instance of 'std::runtime_error'
  what(): 4 - org.freedesktop.DBus.Error.ServiceUnknown - The name
          org.genivi.navigationcore.MapMatchedPosition was not provided by
          any .service files
NAC_TILE_APP_EXIT tile=nav rc=134
```

- Observation: the seeded RCT units include `genkit navkit navapp` this time
  (`/Data/mnt-*/genkit/.../resource-table-cfg.itz` = the genkit preset with
  its 17 ERG_* rows).
- Observation: GenKit launches via `nac-tile-apps.sh start_nav_stack` under
  `busybox env -i` **without** a fake-unit cgroup, so PCL's
  `sd_pid_get_unit()` cannot resolve `genkit` — the seeded RCT is not
  consulted (same class of failure the master had before `nac-fake-unit.sh`).
- Follow-up (run 3): launch NavKitApp/GenKit under
  `nac-fake-unit.sh {navkit,genkit}.service` when `NAC_RT_FAKE_UNITS=1`,
  and dump `genkit.log`/`navkit.log` from the witness on nav-tile death.

Command (exact):
```
NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 \
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1 \
NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_NAV=1 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 \
NAC_RT_TILE_LUC_SET_APP=1 NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 \
NAC_RT_DBUS_TRACE=0 NAC_RT_DBUS_WATCH=1 \
SIX_TILES=nav SIX_EVIDENCE=evidence/nav-rct-2 SIX_APP_WAIT=240 \
SIX_DEADLINE=1500 python3 -u tools/six_tile_witness.py
```
Host: 5-vCPU sandbox, QEMU 7.2.22 (`/tmp/q` prefix), fresh zig-built guest script,
snapshot=on. `vehicle_tested=false, installable=false`. nav open=false.
