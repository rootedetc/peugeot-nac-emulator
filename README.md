# Peugeot NAC full-OS emulator

The native launcher runs the shipped ARM Linux kernel and systemd on a patched QEMU 11.1.4 i.MX6 model. The SD root filesystem stays unmodified. QEMU uses disposable writes with `snapshot=on`. The stock UI uses software graphics and RAM-only overlays. Some peripheral services still use stand-ins.

## Build and run

Use an owner Mac with the pinned firmware bundle under `firmware/w4-44.07.33.32`, the staged Mesa and UI assets under `emulator-rt/guest`, Zig under `tools/zig`, dtc, cpio and the QEMU build dependencies. The builder expects a dedicated Git checkout of QEMU at tag `v11.1.4` and applies six patches there.

```sh
export QEMU_SRC=/tmp/nac-native-11.1.4
sh tools/build_qemu_native.sh
python3 tools/stock_full_boot.py --with-display
sh tools/check_host.sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-ui
```

Choose a free slot on the owner Mac. Always use the gate. The default binary is `$HOME/nac-qemu-native/qemu-system-arm`. The packer rebuilds `emulator-rt/images/rt-stock-full.cpio.gz` from the firmware initramfs and stock overlay. Rebuild after changing guest assets. Add `--headless` for serial output or `--scale 2` for a larger window. Use `./run-native-qemu.sh --stock-ui --print-config` to inspect settings without launching QEMU.

Host checks verify the pinned SD image, native prerequisites, syntax, synthetic witness and unit suites. The patch application test needs a local tagged QEMU source checkout. Offline tests alone cannot establish boot, touch, HOME or vehicle behavior.

`vehicle_tested=false` · `installable=false` · `installability_verified=false`
