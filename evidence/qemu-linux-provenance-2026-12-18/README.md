# Linux x86_64 · HOME-observer provenance pins · 2026-12-18 (slot 6)

`tools/native_home_trace.py` used to pin only the macOS QEMU 11.1.4 binary
(`02c462bf…`) and the Homebrew `qemu-plugin.h` (`335d4e47…`). On Linux the
`--stock-os --prepare-only` path that builds the TCG HOME observer therefore
stopped at `HOME trace unsupported build: qemu` before any boot. This pass adds
platform pins for the already verified Linux build; the macOS pins are
unchanged and provenance verification is never skipped.

## What changed

- `QEMU_PINS` is keyed by host: `darwin` keeps `02c462bf…` and `linux` pins
  `4f2d02a5…75889`, the six-patch v11.1.4 binary recorded in
  `evidence/qemu-linux-unified-2026-12-18/checksums.txt`.
- `qemu-plugin.h` keeps one digest (`335d4e47…`) on both hosts. Linux resolves
  it from `$HOME/nac-qemu-native/include/qemu-plugin.h` (now installed by
  `tools/build_qemu_native.sh` beside the binary) and falls back to the
  `QEMU_SRC` checkout's `include/plugins/qemu-plugin.h`. A candidate is used
  only when its bytes match the pin.
- The plugin links with `-bundle -Wl,-undefined,dynamic_lookup` on macOS and
  `-shared -fPIC` on Linux. Symbol validation normalizes nm's macOS leading
  underscore (`_qemu_plugin_*`) against Linux's `qemu_plugin_*`; it still
  requires every imported plugin symbol to exist in the pinned binary.

## Verification on this host

`python3 -m unittest discover -s tools -p 'test_*.py'` with `NAC_ASSETS`
pointing at the populated firmware checkout: **219 tests OK, 9 skipped**
([`tools-unittest.log`](tools-unittest.log)). The Linux build of the observer
module prints `NAC_HOME_TRACE_BUILD pinned=1 api=7`.

`NAC_ASSETS=/home/mkojic/Downloads/peugeot-nac-emulator` then:

```sh
./run-native-qemu.sh --stock-os --prepare-only
# -> board.dtb + 48M boot.img, exit 0  (prepare-only.log)

NAC_STOCK_HOME_PLUGIN=1 NAC_STOCK_HOME_TRACE=1 NAC_STOCK_GAL_SHIM=1 \
  ./run-native-qemu.sh --stock-os --prepare-only
# -> NAC_HOME_TRACE_BUILD pinned=1 api=7, board.dtb + 48M boot.img, exit 0
#    (prepare-only-plugin.log)
```

This is an offline build/prepare result only: no QEMU boot, no frame, tap,
carousel or HOME claim. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

Environment note: this Linux box's `Downloads/peugeot-nac-emulator` checkout
had no out-of-band `firmware/`, `emulator-rt/images/` or `tools/zig`; they were
linked to the populated checkout `t3-38702a56…`, and the pinned userspace files
read by the observer were extracted read-only from the pinned SD image (hashes
match `tools/native_home_trace.py`). The rootfs image was only read; its
SHA-256 stayed `6c83c8b1…56387d`.
