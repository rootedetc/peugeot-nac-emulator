# W5 mock hook contract (W2-W4)

The full-OS lane lets the **stock systemd** own the boot. Mocks must therefore
appear as systemd units, not as ad-hoc children of a launcher script.

## Where to put the hook

Add a shell script here:

```
emulator-rt/guest/stock-overlay/scripts/mocks/20-vehicle-status.sh   # W2
emulator-rt/guest/stock-overlay/scripts/mocks/30-radio-audio.sh      # W3
emulator-rt/guest/stock-overlay/scripts/mocks/40-nav-internet.sh     # W4
```

`tools/stock_full_boot.py` packs this directory to `/run/nac-full/scripts/`
and `stage.sh` installs it at `/run/nac-full/mocks/`. The matching unit is
already present (`nac-mock-vehicle.service`, `nac-mock-radio.service`,
`nac-mock-nav.service`, `nac-mock-net.service`) with
`ConditionPathExists=/run/nac-full/mocks/<script>`; a missing script simply
skips the unit. Nothing else has to be enabled.

## Runtime contract

* Run in the foreground (Type=simple). The unit stays active while the script
  runs; exit only when the mock dies.
* Use the **stock system bus**: `DBUS_SYSTEM_BUS_ADDRESS` is inherited from
  systemd and is `unix:path=/run/dbus/system_bus_socket`.
* Own the **real** bus name/path/interface the vehicle provides. Never own a
  name that a real provider in this boot owns (see the report's
  `NAC_FULLOS_NAME`/`NAC_FULLOS_PROC` lines).
* Print exactly one readiness line when the interface answers:
  `NAC_MOCK_<AREA>_READY name=<bus-name> pid=$$`. Use `NAC_MOCK_*` for every
  other diagnostic line so host witnesses can filter them.
* Do **not** paint pixels, replace QML, or answer an app's show method. Mocks
  provide data/services only.
* Do not start `dbus-daemon`, `systemd --user`, or any unit. The stock manager
  and bus already exist; starting a second one is a failure.
* Keep the lifetime bounded or self-healing; `Restart=no` is deliberate so a
  broken mock does not spin during a witness.

## Ordering the units already provide

| unit | After |
|---|---|
| `nac-mock-vehicle.service` | `nac-prepare`, `dbus`, `ovip-core-ssw-carinfo`, `date-and-time` |
| `nac-mock-radio.service` | `nac-prepare`, `dbus`, `media-audiomanager`, `ovip-core-cea-service` |
| `nac-mock-nav.service` | `nac-prepare`, `dbus` |
| `nac-mock-net.service` | `nac-prepare`, `dbus` |

If a W3/W4 hook needs an additional stock unit started, prefer a drop-in under
`stock-overlay/run/systemd/system/<unit>.d/` with `After=`/`Wants=` over a
`systemctl start` from the hook.

## What the report tells you

`nac-report.service` prints `NAC_FULLOS_MOCK unit=... active=...` for each mock
unit and `NAC_FULLOS_NAME name=... owner=1|0` for the interface names it knows.
Add new names to `report.sh` when a mock owns a name the milestone must assert.
