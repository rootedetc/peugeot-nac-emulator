# carplay-stock-1 — stock lane boot (T-CARPLAY-2 first attempt): PARTIAL, no carplay data

`NAC_FULLOS_QUIET=1 stock_full_boot.py --timeout 1200` on the cloud sandbox
(QEMU 7.2.22, smp4, snapshot=on). Result PARTIAL (summary.md): stock systemd
booted (dbus, date-and-time, nac-prepare active; 20 units recorded), but
`ovip-sys-hmi-uifwkmasterprocess` + appprocess + dlt + nac-broker failed and
the run stopped at `report-done` with `verdict=no-master failed_units=6`
(the known no-stock-GL lane: "stock GL unavailable" without --with-display).

Observation: `ovip-sys-conn-carplayapplication.service` never started in
this partial boot (no carplay lines in console.log/units.tsv — it is
wired into `unfocussed.target` and starts only after the HMI lane is up).
→ T-CARPLAY-2 needs the full stock lane with `--with-display` (Xvfb/GL)
before the carplay unit's stock state can be observed. vehicle_tested=false,
installable=false. QEMU terminated.
