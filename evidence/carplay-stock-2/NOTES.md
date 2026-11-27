# carplay-stock-2 — stock lane WITH display: PARTIAL again (host-warm lab state)

`stock_full_boot.py --with-display --timeout 1500 --frame-wait 240`
(QEMU 7.2.22, smp4, snapshot=on, display=1). Result PARTIAL: report-done
after 381 s, failed_units=4, HMI unit failed/failed, NACF stream never
connected, status bars not attached — the same HMI-unit failure class as
carplay-stock-1 despite display=1. Consistent with the warm-host flakiness
observed in the apps lane (dbg2/dbg3); the historical stock-lane PASS
(w6-stock-stable3) was on a settled host. No carplay lines; the carplay
unit was not reached. Honest status: T-CARPLAY-2 blocked on lab stability
on this sandbox; retry on a cold host. vehicle_tested=false,
installable=false. QEMU terminated.
