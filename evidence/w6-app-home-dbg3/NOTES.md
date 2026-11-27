# w6-app-home-dbg3 — flaky no-claim (second consecutive stall)

Same lane as dbg1/dbg2. The app timed out on both attempts
(`app timeout pixels=0`, retry additionally `NACI click rejected`),
no screenmanagerserver capture. Together with dbg2 this is now **two
consecutive stall-pattern runs after dbg1 succeeded** — an observation for
the T-APPS-2 stability investigation: the stalls appeared only after
several hours of continuous QEMU runs on this 5 GB / 5 vCPU sandbox
(TCG thread=multi, smp4); a cold-started host produced clean runs
(dbg1, nav-rct-1..3, boot benches). Host-pressure suspicion, not proven.
vehicle_tested=false, installable=false.
