# Binary verification — unified QEMU carries BOTH feature patches

Wave 3E Objective 1. Unified binary:
`/tmp/w90-qemu-unified/bin/qemu-system-arm`
sha256 `8692bc878ea94f3ffeb9817966f986d6e2e89b4e30e08aefe66d9f6d7ccdc9fa`,
`QEMU emulator version 11.1.4 (v11.1.4-dirty)`, 33,155,096 bytes, built
2026-12-18 04:16:52 on the owner Mac (Darwin `--enable-cocoa`,
`--target-list=arm-softmmu`, `QEMU_JOBS=6`).

Build inputs (see `../build/`): fresh
`git clone --depth 1 --branch v11.1.4 https://gitlab.com/qemu-project/qemu.git`
(HEAD = `d82d183997549b1c62836a19621dad1cb48fbaf5` = `v11.1.4^{commit}`),
then `tools/build_qemu_native.sh` applied, in order:
`qemu-vuc-sync.patch`, `imx-i2c-clean-nack.patch`, `qemu-imx6-gpt-3mhz.patch`,
`qemu-11.1.4-lcdif.patch`, `qemu-11.1.4-lcdif-vsync.patch`.
`tests/test_qemu_unified_build.py` pins that every patch `git apply --check`s
cleanly in exactly this order on a pristine v11.1.4 clone, and
`../build/source-tree-diff.txt` records the patched working tree the binary
was compiled from (full hunks for `hw/i2c/imx_i2c.c`, `hw/ssi/imx_spi.c`,
`hw/arm/fsl-imx6.c`, `include/hw/ssi/imx_spi.h`, `include/hw/arm/fsl-imx6.h`).

## Method

`llvm-objdump -d --no-show-raw-insn` over each binary's `_imx_i2c_write` /
`_vuc_clock` symbol range, normalized to mnemonic + symbol name (addresses,
hex constants and `symbol+0xoff` annotations stripped). Remaining `adrp`
lines that name different nearest-preceding symbols are page-alias annotation
noise between differently-linked binaries, not instruction differences.

Controls (all pre-existing, none overwritten):

| file | sha256 | patches |
|---|---|---|
| `/tmp/w88-i2c/qemu-system-arm` | `4e7df693…` | gpt + lcdif + lcdif-vsync + **clean-nack**, no vuc-sync (W88 private build; patch presence verified vs a pristine control per commit `1c655054`) |
| `$HOME/nac-qemu-native-vuc/qemu-system-arm` | `768e7664…` | all four `tools/patches/` (incl. **vuc-sync**), no clean-nack (= `/tmp/w88-wire`, the W88-peer wire binary) |
| `$HOME/nac-qemu-native/qemu-system-arm` | `b2635705…` | built 2026-12-13, before clean-nack existed: stock `imx_i2c` |

## Result 1 — clean-NACK is in the unified binary

* `n-unified.txt` (225 instructions) vs `n-w88i2c.txt` (225): **every diff
  line is `adrp` page-alias annotation noise; zero instruction differences.**
  The unified binary's `imx_i2c_write` is instruction-identical to W88's
  independently verified clean-NACK binary.
* `n-dec13.txt` (stock, 234) vs `n-vucnonack.txt` (234): **0 diff lines** —
  the two no-clean-nack controls are instruction-identical to each other.
* unified vs either stock control: 225 vs 234 instructions with a structural
  hunk at the data-NACK `i2c_end_transfer` site (the added
  `imx_i2c_raise_interrupt(s)` call sites change the live ranges; stock
  spills/restores registers around the call, the patched build flows through).
  Source-level proof that the difference is the patch:
  `../build/source-tree-diff.txt` shows the exact two added
  `imx_i2c_raise_interrupt(s);` call sites (address-phase and data-phase
  NACK) in the compiled `hw/i2c/imx_i2c.c`.

## Result 2 — vuc-sync is in the unified binary

* `strings` finds `NAC_NATIVE_VUC_SYNC` (the `g_getenv` site added by the
  `hw/arm/fsl-imx6.c` hunk) and `nm` finds the `_vuc_clock` symbol.
* `vuc-unified.txt` (238 instructions) vs `vuc-control.txt`
  (`$HOME/nac-qemu-native-vuc`, the known vuc-sync binary, 238):
  **0 non-`adrp` diff lines** — instruction-identical.
* Discriminating control: `/tmp/w88-i2c/qemu-system-arm` (no vuc-sync) has
  **no** `_vuc_clock` symbol at all.

## Honesty

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No firmware, QML or shipped binary bytes were touched; the QEMU source tree
lives in `/tmp/w90-qemu-unified/src` (gitignored overlay territory), the
binary in `/tmp/w90-qemu-unified/bin/`; `$HOME/nac-qemu-native*/` and
`/tmp/w88-i2c/` were only read, never written.
