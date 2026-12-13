# gal-shim/ — opt-in `/dev/galcore` stub + software libGAL overlay units
#
# Contents (Winston fbdev lane, option B — see
# `notes/re/winston-fbdev-design-2026-12-12.md`):
#
# | File | What it is |
# |---|---|
# | `galcore-stub.sh` + `nac-galcore-stub.service` | `/dev/galcore` stub: mknod `c 1 3` (null clone) so the stock `wayland-patch.conf` ExecStartPre poll and the shipped plugin's own `open("/dev/galcore")` succeed |
# | `gal-bind.sh` + `nac-gal-bind.service` | bind-mounts the separately delivered software shim (staged at `/tmp/nac/libGAL.so`) over `/usr/lib/libGAL.so` |
# | `nac-mt-touch.sh` + `nac-mt-touch.rules` + `nac-mt-touch.conf` + `nac-mt-touch.service` + the `nac-mt-touch-bridge` binary | W64/W66 multitouch touchscreen (`notes/re/w64-winston-input-caps-2026-12-13.md`): Winston classifies any `EV_ABS` device as `WL_SEAT_CAPABILITY_TOUCH` and then only forwards `ABS_MT_*` traffic, so QEMU's `usb-tablet` (no `ABS_MT_*`) delivers nothing at all. The bridge runs in its **own** `nac-mt-touch.service` (W66: `wayland.service`'s shipped `restrict.conf` drops `CAP_SYS_MODULE`, so the module cannot load from its `ExecStartPre`; the dedicated unit loads the **shipped** `uinput.ko` by absolute-path `insmod`/`modprobe` — `command -v` cannot see external commands in the shipped BusyBox 1.21.1 ash — falls back to `mknod` from `/sys/class/misc/uinput/dev`, signals READY after linking `/dev/input/nac-touch0`, and stays foreground for the unit's life). `nac-input-seat.sh` then binds seat 1 to that node (marker-gated bounded poll + sysfs name scan as fallback). Packed by `run-native-qemu.sh` only with `NAC_STOCK_MT_TOUCH=1` (needs `NAC_STOCK_INPUT=1`), built on the fly by `emulator-rt/guest-src/build_nac_mt_touch_bridge.sh` |
| `nac-input-seat.sh` + `nac-input-tablet.rules` + `wayland-input.conf` | W63 seat-bound input (`notes/re/w63-wayland-input-2026-12-13.md`): a tmpfs udev role rule (`/dev/input/nac-tablet0`) plus a **generated** copy of the shipped `compositor.conf` whose seat-1 `input[1]` names that node, selected through winston's own `WL_COMPOSITOR_CONFIG` knob. Packed by `run-native-qemu.sh` (its own third cpio, `NAC_STOCK_INPUT`, default = the gal-shim lane), not by `tools/build_gal_shim_overlay.py` |
#
# This subdirectory is deliberately NOT walked by `tools/stock_full_boot.py`
# (`run/`, `scripts/`, `helpers/` only), so the default packed image stays
# byte-identical. The units reach the guest only through the extra RAM cpio
# that `run-native-qemu.sh --stock-os` assembles when the opt-in flags are
# set (packed by `tools/build_gal_shim_overlay.py`).
#
# Flags (strict 0/1, launcher-level):
#
#   NAC_STOCK_GALCORE_STUB=1   stub only: /dev/galcore exists; wayland.service
#                              stays masked (for the option-A plugin lane or
#                              observation).
#   NAC_STOCK_GAL_SHIM=1       full option B: stub + unmask wayland.service
#                              (appended mask.list without the wayland.service
#                              line) + bind the built shim over
#                              /usr/lib/libGAL.so + pull wayland.service into
#                              nac-full-os.target (drop-in). GENUINE STOCK
#                              DISPLAY: the launcher stages NO native-fb
#                              bridge in this mode (no libNacStreamBridge.so
#                              helper, no zz-nac-native-fb.conf HMI drop-in);
#                              report.sh proves the absence with
#                              NAC_FULLOS_DISPLAY_MODE mode=stock-wayland and
#                              NAC_FULLOS_FB_BRIDGE bridge_pids=none.
#   NAC_STOCK_MT_TOUCH=1       (with NAC_STOCK_INPUT=1, --stock-os) uinput
#                              protocol-B multitouch touchscreen bound to seat 1
#                              instead of the tablet node — see the row above and
#                              notes/re/w64-winston-input-caps-2026-12-13.md.
#   NAC_STOCK_GAL_DIAG=1       (with GAL_SHIM=1) HMI loader-error diagnostic:
#                              mirrors the HMI unit's stderr to the serial
#                              console so the glibc fatal line
#                              "symbol lookup error: <lib>: undefined
#                              symbol: <name>" names the first loader error
#                              under the global libGAL bind; LD_DEBUG=bindings
#                              traces go to /tmp/nac/gal-diag-ld.<pid> files.
#                              Env/stdio only — no ExecStart/timeout/shipped
#                              -byte changes. Offline prediction:
#                              tools/check_gal_client_closure.py (the HMI's
#                              EGL/GLES closure imports 319 distinct gco*
#                              symbols; 297 are absent from the 32-symbol
#                              shim; first-call candidates gcoSURF_ResolveRect,
#                              gcoOS_GetDisplayByIndex, gcoOS_WaitSignal —
#                              the observed status=127 is the glibc fatal
#                              exit of exactly such a first unresolved lazy
#                              call).
#
# Build: `sh emulator-rt/guest-src/build_gal_soft2d.sh` compiles the delivered
# `nac_gal_soft2d.c` (path via `NAC_GAL_SOFT2D_SRC`) into `libGAL.so`; the
# launcher runs it automatically when `NAC_STOCK_GAL_SHIM=1`. Static check:
# `python3 tools/check_gal_shim_abi.py <libGAL.so>`.
#
# Rollback / opt-out: unset the flag(s) — the launcher then assembles the
# exact same boot image as before the feature (pinned by
# `tests/test_native_gal_shim.py`). Inside a running guest everything is
# RAM-only: `umount /usr/lib/libGAL.so`, `rm /dev/galcore`, and the snapshot
# discards the rest at power-off. No firmware/NAND/eMMC/SWL byte is ever
# written; QEMU-lane-only, never on real hardware
# (`vehicle_tested=false`, `installable=false`).
#
# Known integration boundaries (lead's call, documented honestly):
# - The HMI app units still run the packed offscreen variant; putting
#   HMIInternalApplication on the real wayland compositor is the next
#   integration step and is NOT part of these flags.
# - `ovip-core-ssw-window-manager.service` stays masked.
# - The plugin's own galcore fd use beyond `open` is unverified (design note
#   unknown #3); if real ioctls appear, the null clone must escalate to a
#   stub char driver in the emulator kernel — never on the real target.
#
# Display-stack owners (report.sh watch rows, witness review 2026-12-12):
# wayland.service -> wayland-viv-compositor (winston, WESTON);
# ovip-core-ssw-display-manager.service -> DispMgrDaemon;
# ovip-core-ssw-display-config.service -> DisplayConfigurationService;
# ovip-sys-hmi-uifwksurfacemanager.service -> SurfaceManager.
