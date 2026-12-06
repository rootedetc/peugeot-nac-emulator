# Navigation tracing attempt — staging timing, no navigation verdict

The gated slot-1 run obtained master ownership but stopped before the nav
click: `summary.json` records `tag=owner-map-refused`, `no_claim=true`,
`queued=false`, `launched=false`. The witness first reported no ready marker;
the final console subsequently recorded `SIX_OWNER_MOUNTED`,
`NAC_OWNER_MAP_READY target=/media/nav/map ro=1 ...` and
`SIX_OWNER_MAP_RC=0`. Thus this is a **harness timing/observation failure**,
not proof that the map mount failed or that NavKit accepted the dataset.

The emitted shell command itself contained the literal `SIX_OWNER_MAP_END`,
which the previous wait loop could mistake for completion when echoed.
`runner.log` records unchanged rootfs and map-image SHA-256 values before and
after, no remaining QEMU and a released slot. The runner printed its metadata
to stdout instead of writing `run.json`; the preserved `runner.log` contains
that actual output. No map-screen or file-open claim is made.

Next: verify a completed staging result, then run the file/registry observation
only after the fail-closed gate permits the nav click. `vehicle_tested=false`;
`installable=false`.
