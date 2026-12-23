# Slot 5 connectivity-mocks boot — partial/no-claim (2026-12-23)

Live gated headless `--stock-ui` boot from the isolated worktree at base commit `c25fc9b4`
(before the mask-order and app-launcher fixes added in this commit).
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## Command

```sh
cd <worktree>
NAC_ASSETS=/home/mkojic/Downloads/peugeot-nac-emulator \
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 \
  sh tools/qemu_gate.sh python3 tools/native_connectivity_witness.py \
  --out /tmp/nac-conn-run1 --timeout 1400
```

## Observed facts (console.log)

- `NAC_PHONE_MOCK_NAME_OWNED` / `NAC_MOCK_PHONE_READY`; mock mode paired.
  TelephonyService aggregated one plugin (`GetPhoneDeviceList` count=1).
- `NAC_WIFI_MOCK_NAME_OWNED`; the report connectivity-probe called
  `com.contiautomotive.WIFIManager.GetStatus` -> one `a{sv}` reply with
  Status=24 (CLIENT_RDY). No InternetApplication call occurred because the
  app unit did not start (`NAC_MOCK_WIFI_REOWN=done` absent).
- CarPlay S3 DIPO seed ok=1, `com.contiautomotive.cedc` owner=1, but
  `CPS3_PID ... owner=0 mapped=0 iface=0` and
  `NAC_FULLOS_NAME com.ovip.carplay.CarPlayQtService owner=0`.
- `ovip-sys-conn-phone-app.service` and `ovip-sys-conn-internet-app.service`
  were `inactive/dead` (target-level Wants did not start them; fixed in this
  commit with `nac-connectivity-apps.service`).
- `connman.service` / `bluetooth.service` still failed because the persist
  cpio's `nac-full/mask.list` was appended after the connectivity overlay and
  removed the hardware-only masks (fixed in this commit by appending the
  connectivity overlay last).
- Failed units at report: `nac-broker.service`, `nac-gal-bind.service` (host
  was running four other agents' TCG QEMUs concurrently). Rootfs SHA-256
  matched before/after: `6c83c8b1...56387d`. Slot 5 released; no QEMU of this
  run left; other agents' QEMUs/locks were not touched.

## Honest verdict

Partial/no-claim. This boot proved both D-Bus providers own their names and
answer real stock consumers (TelephonyService and the WiFi probe), but the
phone/internet app units, CarPlay owner and failed-unit count did not pass.
The follow-up fixes are committed in this commit and verified offline only;
a fresh bounded Slot 5 boot was not started because the first boot took
~20 min under TCG and the task time limit was reached.
