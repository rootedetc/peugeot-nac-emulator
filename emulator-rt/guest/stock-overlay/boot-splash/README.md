# boot-splash — interactive-only early-boot progress splash

Packed by `run-native-qemu.sh` only when `boot_splash=1`, i.e. a headed lane
(`display=sdl` / `display=cocoa`) or an explicit `NAC_BOOT_SPLASH=1`. Every
`--headless` / `display=none` lane stays `boot_splash=0` regardless of the
environment, so P0/snapshot witnesses that measure lit-vs-black `/dev/fb0`
frames never see this splash.

* `nac-boot-splash.service` — starts as early as systemd allows
  (`DefaultDependencies=no`, `Before=wayland.service`, wanted by both
  `sysinit.target` and `nac-full-os.target`) and runs with `--wait-hmi-frame`.
* The helper (`emulator-rt/guest-src/nac_boot_splash.c`, static ARM musl, built
  by `build_nac_boot_splash.sh` through `tools/host_build_cache.py`) owns
  `/dev/fb0` while no HMI pixels exist and runs a classic Linux verbose boot
  console: black page, one scrolling line per real boot record (milestone files
  plus `/dev/kmsg`), green `[  OK  ]` / red `[FAILED]` badges, indented
  in-progress lines, raw kernel lines at the left margin, and a slim progress
  bar. It clears the page exactly once; after that a new record costs exactly
  one row (`memmove` scroll when the page is full) and the bar only grows when
  the percentage changes, so an idle tick performs no framebuffer writes.
* In HMI-wait mode the helper rechecks the framebuffer base and length on
  each poll. A mode set can replace the allocation without changing the pan
  offset. The helper logs `SCANOUT`, discards the retired mapping without
  cleaning it, and publishes the current console only on a blank replacement.
  Incompatible geometry or a failed remap stops the helper.
* Handoff: when `wayland.service` (`winston`) starts and flips `/dev/fb0` to an
  empty black page, the helper logs the Wayland milestone, cleans its old
  console pixels off the off-screen backbuffer, and follows the blank scanout
  page through `UIFwkMasterProcess`, `nac-broker`, and `HMIInternalApplication`
  bring-up. A panned-in scanout page that already holds a few non-splash pixels
  is never written over: the helper logs `PAN … action=hold`, keeps its pixels
  in its shadow console, and resumes drawing only if that page is blanked
  again. The instant genuine non-black compositor/HMI pixels land on
  `/dev/fb0` (or an explicit `--sentinel` / SIGTERM / timeout triggers), it
  leaves every HMI pixel untouched, erases only intact leftover splash spans on
  off-screen/undamaged regions, unmaps and exits 0. It never draws or replaces
  an HMI screen (GOALS.md G8).

Offline proof: `tests/test_nac_boot_splash.py` runs the same source built for
the host against a throwaway raw 1920×720 framebuffer file.

RAM-only guest tooling.
