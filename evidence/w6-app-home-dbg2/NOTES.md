# w6-app-home-dbg2 — flaky no-claim (apps stall, known lab trap)

Same lane as dbg1; the app never reached a stream connect on either attempt
(`app timeout pixels=0`, retries exhausted) — the known intermittent
post-tile-launch stall from STATUS §4 (labelled no-claim, not a
pass/fail datapoint). No screenmanagerserver data captured. Host was warm
after several prior QEMU runs; rerun on a settled host for the observables.
vehicle_tested=false, installable=false.
