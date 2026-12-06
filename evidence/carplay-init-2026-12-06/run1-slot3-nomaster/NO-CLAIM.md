# attempt1 — NO-CLAIM (B8: master never owned; not a CarPlay result)

`host_class=owner-mac qemu=11.1.4 slot=3`, command:
`NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=3 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 CAPP_SETTLE=150 CAPP_RETRIES=1 python3 tools/carplay_init_witness.py`

Marker lines (console.log):
- `NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=576 lived=0 comm=UIFwkMasterProc`
- `NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1042 lived=0 comm=UIFwkMasterProc`
- `NAC_MASTER_START_FAILED attempts=2`
- `NAC_MOCK_NET_MASTER_OWNER=0 name=org.ovip.uifwk`
- `CAPP_MASTER_WAIT wait=180s`, `CAPP_MASTER=0`

So the app was launched without `org.ovip.uifwk`: it stayed alive
(`CAPP_ALIVE=1 settle=150s`, 6 threads incl. `QQmlThread` and
`QDBusConnection`) but produced no log output (`CAPP_LOG_BYTES=0`) and did not
reach the diagnosis ctor (`NAC_CAPP_PCL_INIT` absent; libSystemConfigurationService
not mapped: `CAPP_SYSCFG_MAPPED=0`). This run says nothing about
`isCarPlayAvailable()`.

Side facts it did establish in this lane: the PCL backend was absent
(`CAPP_SVC name=pers_admin_svc pid=`, reader `NAC_CAPP_PCL_INIT app=ovip-sys-conn-carplay rc=-36`)
and the app's own stdio is not its log channel (the binary links
libQLogger/libOvipLogger/libdlt); the retry adds a DLT capture.
