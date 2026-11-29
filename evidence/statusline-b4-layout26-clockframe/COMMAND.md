# layout26 runtime — exact command (slot-safe, one QEMU)

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet2-status-signal
env -u NAC_RT_MINIMAL -u NAC_BRIDGE_DIAG_MENU python3 tools/prepare_rt.py --bridge-only
sh emulator-rt/guest-src/build_mock_vehicle.sh          # rebuilds libNacMockVehicle.so
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=${SLOT} \
NAC_QEMU_REAL=$(command -v qemu-system-arm) \
NAC_FULLOS_QUIET=1 NAC_RT_SMP=1 \
NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 \
NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 NAC_RT_MOCK_VERBOSE=1 \
NAC_RT_HMI_MAPS=1 NAC_MOCK_VEHICLE_CLOCK_KICKS=9 \
NAC_MOCK_BSI_CLOCK=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --stream-port $((5555 + 100*(SLOT-1))) \
  --timeout 2400 --frame-wait 240 \
  --evidence evidence/statusline-b4-layout26-clockframe
```

`SLOT` is this lane's assigned slot (2 → stream port 5655). `NAC_QEMU_SLOT_PREF` pins it so a
lane that hardcodes ports never lands on another slot; the gate still refuses to run two QEMUs
on one slot. The mock's payload change is host-side source only — `prepare_rt.py` packs
`emulator-rt/guest/`, never a firmware byte.

Then read, in this order:

1. `grep -n "NAC_RT_TIMEGROUP_PROBE step=" ` evidence/.../console.log — first `reconnect_entry`
   line number.
2. `grep -n "DateTimeService:\|DateTimeClient:" ` — is the earliest instance traffic before or
   after (1)?
3. `grep -n "CarInfo:" ` — `processBsiDateTime`, `SIG_ID_..._HORLOGE_REP value is valid`,
   `emit signal DateTimeStatusUpdated`, `onDateTimeStatusUpdated`, `sltDateTimeStatusUpdated`.
4. `evidence/.../statusbar-markers.txt` — `NAC_RT_GROUP side=RW … item_vis=` and the capture
   verdict; look at the PNG, not the pointer.

If (2) shows the client exists first and (3) has no `emit signal DateTimeStatusUpdated`, the
status byte is on an id CarInfo registers but nobody set: rerun with
`NAC_MOCK_VEHICLE_SIGNALS="<unset id>=1"` for the registered ids the mock answers with 0.
