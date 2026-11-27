# VENDORED — third-party repos included in this private repo

These are public repositories vendored as plain working trees (their `.git`
directories were removed so the private repo owns one history). Upstream
URL/commit/license are recorded here; their `LICENSE` files are kept in place.
They are included so a fresh checkout has the tools/docs it needs.

| Directory | Upstream | Vendored commit | License | Purpose |
|---|---|---|---|---|
| `psa_NAC-emulator` | https://github.com/mxtpasontop/psa_NAC-emulator | `472cb17` | see `LICENSE` | QEMU/offscreen reference; `tools/dtb.py` + `render-packages.json` (the deb list is also vendored in `emulator-rt/debs`) |
| `psa-nac-usbserial-overflow` | https://github.com/jcmfernandes/psa-nac-usbserial-overflow | `122112f` | see `LICENSE` | **moved 2026-11-28 to `nac-exploit-lab/repos/` (private)** — owner's hardware entry-point research (`nac_pwn.py`, `lab/gen_blob.py`); no longer part of this tree |
| `peugeot-nac-android-auto-fullscreen` | https://github.com/Steprant/peugeot-nac-android-auto-fullscreen | `e8945ba` (bundle pin `79c854b`) | see `LICENSE` | Android Auto fullscreen candidate; the staged r3 bytes are already in `emulator-rt/build/aa-candidate/r3` |
| `psa-nac-firmware-reverse-engineering` | https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering | `4ce14d0` | see `LICENSE` | firmware/SWL reverse-engineering notes/tools |
| `psa-seedkey-algorithm` | https://github.com/ludwig-v/psa-seedkey-algorithm | `5aef511` | see `LICENSE` | diagnostic seed/key algorithm |
| `arduino-psa-diag` | https://github.com/ludwig-v/arduino-psa-diag | `c1409e6` | see `LICENSE` | Arduino UDS diagnostic/telecoding tooling |
| `arduino-psa-nac_rcc_cirocco` | https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco | `d21cc90` | no license file upstream | NAC/RCC/CIROCCO config/calibration tooling |
| `PSA-RCC-AIO` | https://github.com/HugoOliveira2/PSA-RCC-AIO | `6e0fd97` | see `LICENSE` | RCC AIO telecoding/climate (RCC, not NAC) |
| `psa-nac-browser-experiment` | https://github.com/morcibacsi/psa-nac-browser-experiment | `b5401de` | no license file upstream | `URL_PSA` browser-channel experiments |
| `nac-infotainment-updater` | https://github.com/hjertmann/nac-infotainment-updater | `a4c6c8c` | no license file upstream | NAC updater research |
| `psa-update` | https://github.com/zeld/psa-update | `503a08e` | no license file upstream | PSA update tooling |
| `stellantis-config-messer` | https://github.com/plagu-fin/stellantis-config-messer | `a788607` | see `LICENSE` | Stellantis config tooling |
| `ubi_reader` | https://github.com/onekey-sec/ubi_reader | `5f45e50` | see `LICENSE` | UBIFS extraction (firmware unpacking) |

## Omitted from git (deliberately)

- `arduino-psa-nac_rcc_cirocco/Calibrations/` — **278 MiB** of car calibration
  `.ulp` blobs. Not needed for the emulator; clone the upstream repo if you
  need them. The rest of that repo (code/configs, ~3.5 MiB) is vendored.
- `.git/` directories of every vendored repo — the private repo must own one
  history. Upstream commits are recorded above.
- Third-party binaries/toolchains (Ghidra, JDK, Zig) are not vendored; see
  `tools/setup_remote.sh` / `ASSETS.md`.
- Some repos have **no license file upstream**; they are included as reference
  material only, not relicensed. Check upstream before redistributing outside
  this private repo.
