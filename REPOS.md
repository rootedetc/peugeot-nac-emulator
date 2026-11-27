# REPOS — third-party repositories (vendored in this private repo)

These public repositories are **included as plain working trees** under
`repos/` (their `.git` directories were removed; `repos/VENDORED.md` records
the upstream URL/commit/license). This means a fresh checkout has the tools and
docs it needs without cloning anything.

```text
repos/
├── psa_NAC-emulator/                 # QEMU/offscreen reference, tools/dtb.py
│   (psa-nac-usbserial-overflow moved 2026-11-28 → nac-exploit-lab/repos/, private)
├── peugeot-nac-android-auto-fullscreen/
├── psa-nac-firmware-reverse-engineering/
├── psa-seedkey-algorithm/
├── arduino-psa-diag/
├── arduino-psa-nac_rcc_cirocco/      # Calibrations/ omitted (278 MiB)
├── PSA-RCC-AIO/
├── psa-nac-browser-experiment/
├── nac-infotainment-updater/
├── psa-update/
├── stellantis-config-messer/
├── ubi_reader/
└── VENDORED.md                       # upstream URLs + commits + licenses
```

| Repo | Vendored commit | Role |
|---|---|---|
| [`mxtpasontop/psa_NAC-emulator`](https://github.com/mxtpasontop/psa_NAC-emulator) | `472cb17` | QEMU/offscreen reference; `tools/dtb.py` used by `tools/qemu_prep.py`; its `render-packages.json` is also vendored in `emulator-rt/debs`. |
| [`jcmfernandes/psa-nac-usbserial-overflow`](https://github.com/jcmfernandes/psa-nac-usbserial-overflow) | `122112f` | **Moved 2026-11-28** to `nac-exploit-lab/repos/` (private): hardware entry-point research (`nac_pwn.py`, `lab/gen_blob.py`). Reference only; the offline blob tooling locates it via `NAC_LAB_DIR`. |
| [`Steprant/peugeot-nac-android-auto-fullscreen`](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen) | `e8945ba` (pin `79c854b`) | AA fullscreen candidate; the staged r3 bytes are already in `emulator-rt/build/aa-candidate/r3`. **AA, not CarPlay.** |
| [`ludwig-v/psa-nac-firmware-reverse-engineering`](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering) | `4ce14d0` | Firmware/SWL reverse-engineering notes/tools. |
| [`ludwig-v/psa-seedkey-algorithm`](https://github.com/ludwig-v/psa-seedkey-algorithm) | `5aef511` | Diagnostic seed/key algorithm. |
| [`ludwig-v/arduino-psa-diag`](https://github.com/ludwig-v/arduino-psa-diag) | `c1409e6` | Arduino UDS diagnostic/telecoding. |
| [`ludwig-v/arduino-psa-nac_rcc_cirocco`](https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco) | `d21cc90` | NAC/RCC/CIROCCO configuration/calibration. `Calibrations/` omitted (278 MiB). |
| [`HugoOliveira2/PSA-RCC-AIO`](https://github.com/HugoOliveira2/PSA-RCC-AIO) | `6e0fd97` | RCC AIO telecoding/climate (RCC, not NAC). |
| [`morcibacsi/psa-nac-browser-experiment`](https://github.com/morcibacsi/psa-nac-browser-experiment) | `b5401de` | `URL_PSA` browser-channel experiments. |
| [`hjertmann/nac-infotainment-updater`](https://github.com/hjertmann/nac-infotainment-updater) | `a4c6c8c` | NAC updater research. |
| [`zeld/psa-update`](https://github.com/zeld/psa-update) | `503a08e` | PSA update tooling. |
| [`plagu-fin/stellantis-config-messer`](https://github.com/plagu-fin/stellantis-config-messer) | `a788607` | Stellantis config tooling. |
| [`onekey-sec/ubi_reader`](https://github.com/onekey-sec/ubi_reader) | `5f45e50` | UBIFS extraction (firmware unpacking). |

Licenses: each vendored repo keeps its upstream `LICENSE` where one exists;
some have no license upstream (noted in `repos/VENDORED.md`) and are reference
material only. Nothing is relicensed.

**Do not** run third-party device model code against a car without reading it and
bench-testing; the owner's safety rules are in `notes/PROJECT-GOALS-2026-11-24.md`
§9 and `notes/PHASE2.md`.
