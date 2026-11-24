# REPOS — third-party clones (not in git)

These are the public repositories this project learned from or uses. They are
**not vendored** in this private repo (size + their own licenses). Clone them
under `repos/<name>` when you need them; `notes/EXTERNAL-LAB-GITHUB.md` has the
fuller survey and citations.

```sh
mkdir -p repos && cd repos
git clone https://github.com/mxtpasontop/psa_NAC-emulator.git
git clone https://github.com/jcmfernandes/psa-nac-usbserial-overflow.git
git clone https://github.com/Steprant/peugeot-nac-android-auto-fullscreen.git
# optional diag/telecoding tooling
git clone https://github.com/ludwig-v/arduino-psa-diag.git
git clone https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco.git
```

| Repo | Pinned local HEAD | Role |
|---|---|---|
| [`mxtpasontop/psa_NAC-emulator`](https://github.com/mxtpasontop/psa_NAC-emulator) | `472cb17` | Upstream QEMU/offscreen emulator reference; source of the pinned `render-packages.json` (vendored here). Their status still says touchscreen not implemented; our lane is ahead. |
| [`jcmfernandes/psa-nac-usbserial-overflow`](https://github.com/jcmfernandes/psa-nac-usbserial-overflow) | `122112f` | **Hardware entry point** (goal 3): `exploit/nac_pwn.py`, `lab/gen_blob.py`; 26 bulk-IN descriptor overflow → `call_usermodehelper` root. Lab-verified, not car-confirmed. |
| [`Steprant/peugeot-nac-android-auto-fullscreen`](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen) | `e8945ba` (bundle pin `79c854b`) | AA fullscreen candidate (r3) already staged/hash-pinned in `emulator-rt/build/aa-candidate/r3`; **AA, not CarPlay**. |
| [`ludwig-v/arduino-psa-diag`](https://github.com/ludwig-v/arduino-psa-diag) | `c1409e6` | Arduino UDS diagnostic frame sender; telecoding path. |
| [`ludwig-v/arduino-psa-nac_rcc_cirocco`](https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco) | `d21cc90` | NAC/RCC/CIROCCO configuration & calibration. |
| [`ludwig-v/psa-nac-firmware-reverse-engineering`](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering) | `4ce14d0` | Firmware reverse-engineering notes/tools. |
| [`ludwig-v/psa-seedkey-algorithm`](https://github.com/ludwig-v/psa-seedkey-algorithm) | `5aef511` | Seed/key algorithm (diagnostic security access). |
| [`HugoOliveira2/PSA-RCC-AIO`](https://github.com/HugoOliveira2/PSA-RCC-AIO) | `6e0fd97` | RCC AIO telecoding/CAN climate (RCC, not NAC). |
| [`morcibacsi/psa-nac-browser-experiment`](https://github.com/morcibacsi/psa-nac-browser-experiment) | `b5401de` | Browser / `URL_PSA` channel experiments. |
| [`hjertmann/nac-infotainment-updater`](https://github.com/hjertmann/nac-infotainment-updater) | `a4c6c8c` | NAC updater research. |
| [`zeld/psa-update`](https://github.com/zeld/psa-update) | `503a08e` | PSA update tooling. |
| [`plagu-fin/stellantis-config-messer`](https://github.com/plagu-fin/stellantis-config-messer) | `a788607` | Stellantis config tooling. |
| [`onekey-sec/ubi_reader`](https://github.com/onekey-sec/ubi_reader) | `5f45e50` | UBIFS extraction (firmware unpacking). |

**Not needed to boot:** only `psa_NAC-emulator` (for the deb list; vendored),
`peugeot-nac-android-auto-fullscreen` (AA re-staging; already staged) and
`psa-nac-usbserial-overflow` (hardware exploit) are directly relevant. The rest
are research/context.

**Do not** run third-party exploit code against a car without reading it and
bench-testing; the owner's safety rules are in `notes/PROJECT-GOALS-2026-11-24.md`
§9 and `notes/PHASE2.md`.
