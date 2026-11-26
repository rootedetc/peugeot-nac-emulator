# HANDOVER-DELTA — 2026-11-27 (vibe-cloud session)

For the next agent (local owner Mac lane). Board: `notes/STATUS-2026-11-27.md`.

## What changed (all committed on main, host checks PASS)

1. **P0 boot bench:** `NAC_RT_NO_TABLET=1` knob added to `tools/qemu_rt3.py`
   (boot-bench plan row 4, previously blocked on "needs a knob"). Headless
   witnesses never inject input, so the usb-tablet can be dropped to measure
   its cost. Default unchanged (tablet on).
2. **P1 USB-overflow lane (T-EXPLOIT-1/2):**
   - `emulator-rt/qemu-usb-overflow/dev-nac-usb-overflow.c` — QEMU device
     model `usb-nac-overflow` serving a raw descriptor blob verbatim over
     EP0 (trailing `extra` blob preserved; bulk stalled; `attached`
     QMP-settable for hot-plug). Build/usage: README next to it.
   - `tools/gen_usb_overflow_blob.py` — emulator presets
     (`marker`, `umh-probe`, `reboot`) pinned to the shipped-kernel UMH
     address 0x8003e7c0; wraps the vendored `gen_blob.py` unchanged.
   - `tests/test_usb_overflow_blob.py` — 8 offline parity tests (blob layout
     as the C model parses it, PL2303 IDs, kernel-walker landings, hijack
     chunk gadget, trailing-blob integrity, presets/tool round-trip);
     run by `sh tools/check_host.sh`.
   - `notes/USB-OVERFLOW-EMU-RUNBOOK.md` — full runtime procedure.
   - `evidence/usb-overflow-static/NOTES.md` — shipped `usbserial.ko`
     (SHA-256 `827f0d08…`, extracted from rootfs-sd.img via debugfs)
     disassembled: `usb_serial_probe` frame matches the documented car
     offsets byte-for-byte (push 0xd0c, `sub sp,#0xac`, store `sp+104+4i`
     at 0xed4, epilogue 0x1700) → slot 17/25 landing applies to the emulator
     guest too. Chipidea host is built-in (car.config), QEMU ≥9 models
     i.MX6 chipidea (`usb-bus.0..3`), all four usb@ nodes in board-rt.dtb.
3. **P2 verifier recon (T-VERIFY-1 seed):** `notes/re/swl-verifier-recon.md`
   — swl-manager + libsecuUtils.so + ProdSwlUtils extracted and SHA-256
   pinned; `CMS_verify failed using flags ` string is the runtime oracle.
4. Housekeeping: `.gitignore` now covers the fetched boot-bundle assets at
   repo root; STATUS/INDEX updated (T-EXPLOIT-1 claimed→delivered-offline,
   T-EXPLOIT-2 offline half marked done, T-VERIFY-1 recon noted).

## What is pending (runtime, owner Mac / any Linux host)

- Compile QEMU with `dev-nac-usb-overflow.c` and run the marker preset
  through `notes/USB-OVERFLOW-EMU-RUNBOOK.md` → guest
  `NAC_USB_OVERFLOW_RAN` marker on /dev/console; evidence under
  `evidence/usb-overflow-emu/`. One QEMU via the gate, snapshot=on.
- Verify 0x8003e7c0 == `call_usermodehelper` in the running shipped kernel
  before any preset beyond `marker` (see runbook "Helper address").
- Boot bench rows: run `tools/bench_boot.py` matrix on the Mac
  (SMP 1/2/4, thread, mem, `NAC_RT_NO_TABLET=1`), fill the results table in
  `notes/BOOT-SPEED-2026-11-25.md`.
- T-VERIFY-1 runtime half: feed swl-manager the invalid official package,
  capture the printed CMS flags.

## New traps / notes

- `/bin` in rootfs-sd.img is a symlink to `/usr/bin` — debugfs dumps need the
  `/usr/bin` path. `debugfs -R "dump …" $IMG` works without root.
- `objdump` in the sandbox can't do ARM; `pip install --user capstone` +
  `.text` at file offset 0x34 works for module disasm (script shape in the
  evidence NOTES.md).
- gen_blob blob format: the 252-byte `extra` blob is itself the kernel
  walker's *final descriptor landing* (bLength 0xFC), not bytes after the
  walk — don't "fix" it in tests.
- The device model was written against QEMU ≥7 USB API (bus.c/dev-storage.c
  conventions, checked against upstream master); it has **not been
  compiled** (no QEMU source/toolchain in the cloud sandbox) — expect only
  trivial include-path tweaks at most.

## Honesty

`vehicle_tested=false`, `installable=false`. No QEMU run, no firmware writes;
all USB-overflow claims above are static/offline, labelled as such.
