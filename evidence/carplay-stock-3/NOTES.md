# carplay-stock-3 — stock lane with display on this sandbox: PARTIAL again (HMI master/app units failed; carplay unit never reached)

`NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 python3 -u tools/stock_full_boot.py --with-display --timeout 2400 --frame-wait 300 --evidence evidence/carplay-stock-3`
(QEMU 7.2.22, snapshot=on, 2026-11-27 15:24 UTC). summary.md: PARTIAL, stopped at
report-done after 436 s, failed units 4 (nac-broker, ssw-application-framework,
hmi-uifwkappprocess, hmi-uifwkmasterprocess), `org.ovip.uifwk=0`, HMI stream never
connected, no carplay lines in console.log/units.tsv — `ovip-sys-conn-carplayapplication.service`
is wired behind the HMI lane (`unfocussed.target`) and never started.
Same blocker as carplay-stock-1/2: the stock HMI lane does not come up on this
contended sandbox host (historical PASS: w6-stock-stable3 on a settled host).
No carplay service-state data obtained; **no-claim**, not a fail of the unit.
T-CARPLAY-2 stays open — retry on the owner Mac / a cold settled host.
vehicle_tested=false, installable=false. QEMU terminated, gate free.
