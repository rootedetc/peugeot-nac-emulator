# QEMU malicious-USB device model — NAC usb-serial overflow lane

Emulator-side device model that makes the documented NAC Wave 4
`usb_serial_probe()` stack overflow reproducible inside QEMU against the
**shipped** kernel — the emulator counterpart of the Pi/raw-gadget lab in
`nac-exploit-lab/repos/psa-nac-usbserial-overflow/` (private). It belongs to the emulator lane by
GOALS.md §4 (future `peugeot-nac-emulator` repo gets device models, including
the malicious-USB one). It models the *attacker's USB device*, never the
target; the overflow runs in the guest's own stock `usbserial.ko`.

Per GOALS repo strategy this directory is emulator tooling, not an exploit
PoC: the gadget/payload blobs and the car-side raw-gadget tooling stay in the
private nac-exploit-lab repo.

Files:

- `dev-nac-usb-overflow.c` — QEMU USB device (`usb-nac-overflow`). Serves a
  raw descriptor blob **verbatim** over EP0 (no descriptor normalisation, the
  trailing 252-byte `extra` blob is preserved), accepts
  SET_ADDRESS/SET_CONFIGURATION, stalls everything else including all bulk
  data (the exploit never needs a data phase). Property `blob` = path to the
  gadgetfs-format blob file produced by `gen_blob.py`:
  `[4-byte zero prefix][config, wTotalLength bytes][device descriptor]`.
  `attached` is QMP-settable, so the device can be hot-plugged after the guest
  boots.

## Building it into QEMU

The device must be compiled into `qemu-system-arm` (QEMU has no out-of-tree
USB device support). Against a stock QEMU ≥ 9 (the i.MX6 chipidea host
controller model, `usb-bus.0..3`, is present):

```sh
cd <qemu-src>
cp <repo>/emulator-rt/qemu-usb-overflow/dev-nac-usb-overflow.c hw/usb/
# add to the softmmu_ss.add(when: 'CONFIG_USB', ...) file list in hw/usb/meson.build:
#   'dev-nac-usb-overflow.c',
./configure --target-list=arm-softmmu && ninja -C build
```

The `__has_include` guards cover the header moves on newer QEMU
(`hw/usb/usb.h` vs `hw/usb.h`, `hw/core/qdev-properties.h` vs
`hw/qdev-properties.h`); on QEMU ≥ 7 no other API shims are needed
(`handle_control(dev, p, request, value, index, length, data)` signature,
`attached_settable`, `g_memdup2`).

## Using it (owner Mac / any Linux lane)

```sh
python3 tools/gen_usb_overflow_blob.py marker /tmp/nac-ovf.bin
# run the usual lane with one extra -device, tablet off (it occupies a port):
NAC_RT_NO_TABLET=1 ... -device usb-nac-overflow,blob=/tmp/nac-ovf.bin,bus=usb-bus.3
```

Guest-side steps, expected markers, acceptance and safety rules:
see `notes/USB-OVERFLOW-EMU-RUNBOOK.md`.

## Status

- Device model written and reviewed against the QEMU ≥ 7 USB API
  (`hw/usb/bus.c`, `hw/usb/dev-storage.c` conventions); **not yet compiled or
  run** — no QEMU toolchain in the writing sandbox. Runtime verification
  pending for the local agent.
- Offline parity evidence (shipped `usbserial.ko` disassembly matches the
  documented overflow frame byte-for-byte; blob walker tests):
  `evidence/usb-overflow-static/NOTES.md`, `tests/test_usb_overflow_blob.py`.
