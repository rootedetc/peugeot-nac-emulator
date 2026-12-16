# Linux x86_64 bring-up — 2026-12-16

Ubuntu 24.04, patched QEMU 11.1.4, ARMv7 `sabrelite` under TCG. The images
below are direct 1920×720 QEMU witness captures. The completed runs used
`snapshot=on`; the pinned rootfs SHA-256 matched after each run. The runs
did not test a vehicle: `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

## Combined lane

- [Navigation highlighted on the shipped carousel](combined-carousel-navigation.png).
  With deterministic ProfileManagement enabled, the witness reported carousel
  readiness at 201.7 s and observed Master ownership. The first tap reached
  Qt and triggered `applicationChanged`. NavigationApp contacted MapUpdate,
  connected to the stream and created its EGL surface. No app swap or
  `sgnShowMainScreen("navapp.service")` was observed; HOME was not dispatched.
  The screenshot is the combined view after the failed Navigation attempt.
- [Shipped Media screen](combined-media.png). Stock `mms` listed `jukebox`,
  `plug:default`, type `513`; a 31,744-byte database was observed. The saved
  frames before and after SOURCES and the attempted selection were identical.
  No CAS open, populated rows or playback were proved by the Media browse probe.

## Native stock Wayland

[Before the tap](native-stock-before-touch.png) ·
[After the tap](native-stock-after-touch.png). The four-vCPU run sustained
DisplayManager readiness, rendered the stock central loading panel and
status chrome, and recorded seat-1 press and release. Each of three
post-click captures had 34,625 changed pixels, all in the left sidebar.
The centre stayed on **Loading…**. The guest report began at 282.06 guest
seconds but did not reach `REPORT_DONE`; the witness recorded `pass=false`.
Live process inspection confirmed `-smp 4`, `snapshot=on`, and a read-only
rootfs file descriptor. Independent verification found no guest or lock left.

See the [status board](../../notes/STATUS-2026-12-14.md) for open items and
the distinction between completed and interrupted runs.
