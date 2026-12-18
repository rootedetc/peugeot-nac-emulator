# boot-splash — interactive-only early-boot progress splash

Packed by `run-native-qemu.sh` only when `boot_splash=1`, i.e. a headed lane
(`display=sdl` / `display=cocoa`) or an explicit `NAC_BOOT_SPLASH=1`. Every
`--headless` / `display=none` lane stays `boot_splash=0` regardless of the
environment, so P0/snapshot witnesses that measure lit-vs-black `/dev/fb0`
frames never see this splash.

* `nac-boot-splash.service` — `nac-prepare.service` has ordered the tmpfs data
  roots and the stock D-Bus; the unit runs before `wayland.service`.
* The helper (`emulator-rt/guest-src/nac_boot_splash.c`, static ARM musl, built
  by `build_nac_boot_splash.sh` through `tools/host_build_cache.py`) owns
  `/dev/fb0` while nothing else does and runs a classic Linux verbose boot
  console: black page, one scrolling line per real boot record (milestone files
  plus `/dev/kmsg`), green `[  OK  ]` / red `[FAILED]` badges, indented
  in-progress lines, raw kernel lines at the left margin, and a slim progress
  bar. It clears the page exactly once; after that a new record costs exactly
  one row (`memmove` scroll when the page is full) and the bar only grows when
  the percentage changes, so an idle tick performs no framebuffer writes.
* Handoff: the instant `/tmp/wayland-0` exists (or `winston` appears in
  `/proc`, or SIGTERM/timeout) it stops writing, unmaps and exits 0. It never
  draws or replaces an HMI screen (GOALS.md G8).

Offline proof: `tests/test_nac_boot_splash.py` runs the same source built for
the host against a throwaway raw 1920×720 framebuffer file.

RAM-only guest tooling; `vehicle_tested=false`, `installable=false`.
