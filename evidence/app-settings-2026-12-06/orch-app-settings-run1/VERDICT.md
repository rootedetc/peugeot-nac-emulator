# Settings end-to-end acceptance run1 — OPEN + DATA PASS, HOME NO-CLAIM (broker precondition)

**Lane:** `zeron/orch-app-settings` · **Run:** one gated settings-only boot,
2026-12-06, gate slot 1 · **Branch:** `ef7f772` (variant-A rebuilt shim)
**Honesty:** `vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No firmware/QML/shipped binary byte was written; QEMU boots with `snapshot=on`.
Rootfs base sha256 unchanged before/after:
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
(`rootfs-sha256-before.txt` / `-after.txt`).

## Configuration

Startup variant A baseline: `NAC_RT_AFW_NATIVE=1`, rebuilt `libNacAfwInit.so`
sha256 `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
(the variant-A artifact), `NAC_RT_AEC_DEBUG=0`, `NAC_MASTER_OWN_WAIT_SECS=180`.
Light guest under contention: `NAC_RT_MEM=512M NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`, `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`.
Settings data path: `NAC_RT_APP_SERVICES=1`, `NAC_RT_SEED_RCT=1`,
`NAC_RT_SEED_RCT_FACTORY=1`, `NAC_RT_PCL_FIXTURE=1`,
`NAC_RT_PCL_FIXTURE_APPS=ovip-sys-hmi-settings`,
`NAC_RT_PCL_PROFILE_NAMES=1`.
HOME: `NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_SSW=1,0x24,5
NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1`, witness fail-closed on a strictly
larger counted `requestShow name=MenuPopup_GeneralMenuLogic.qml`.
Full command: [`run-cmd.txt`](run-cmd.txt); build hashes: [`PREFLIGHT.txt`](PREFLIGHT.txt).

## PASS — real Settings open frame

`lane-run.log`:

```
SIX carousel ready
SIX PREFLIGHT master_owned=yes after 9s (probes=1)
NAC_TILE_ROUTER tile=settings app=SettingsApp port=5558 focus=settings
SIX settings click=(568,600) queued=True
SIX settings open pixels=34912 ... stream='settings' sequence=13
SIX RUN SUMMARY tile=settings boot_time_s=100.1 master_owned=True ... app_launch=True swap=True stream_connected=True pixels=34912 ... open=True
```

`01-settings-open.png` is a real 1920x720 frame from the shipped SettingsApp
stream (`sha256 45e747cc…`, nonblack 370803; sidebars at the settled
168267/167624 baseline; bridge loaded, GL swap). Visual review: the shipped
Settings screen with "Profile activated", "Audio settings", "Turn off
screen", and the OPTIONS / Profile 1 / Profile 2 / Profile 3 bottom row.

## PASS — realistic data through the stock PCL interface

The opt-in fixture was seeded **inside** the persistence service under
SettingsApp's shipped PCL literal `ovip-sys-hmi-settings`
(`console-final.log`; `NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings rc=0`):

```
NAC_PCL_FIXTURE_PROFILE_NAMES file=/tmp/nac-pcl-settings.txt (EMULATOR FIXTURE, not car data)
NAC_PCL_FIXTURE_PERSADMIN wait=0s
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f      # "Demo"
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_2 len=9 rc=9 ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_2 len=9 hex=50726f66696c652032
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_3 len=9 rc=9 ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_3 len=9 hex=50726f66696c652033
NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings ok=3 fail=0
```

This proves the write/readback half through the real `pclKeyWriteData` API and
the real RCT declaration. **Not yet proven:** the name text rendered in the
Settings label. In this first frame the label under "Profile activated" is
blank; the settled capture is the next observation (run2 `SIX_OPEN_SETTLE=20`).

## NO-CLAIM — counted stock HOME return

The stock command was accepted and replied `ok`, but the master never
dispatched it:

```
NAC_TILE_HK_ENABLE client=HMIInternalApplication reply=ok
NAC_TILE_HOME_CMD sent=1 command=36 client=HMIInternalApplication reply=ok
NAC_HOME_TRACE broker_entry self=0x616f50 cid=0x7ebcb108 cmd=36 real=1
# no force_input / trigger_keyboard / trigger_command / trigger_filters / emit
SIX_HMI_BASE_COUNT=1
SIX_HMI_HOME_COUNT=1
SIX settings home=False home_proof=host-focus-only (rejected)
```

`home_proof=host-focus-only (rejected)`; the HMI did not crash in this run
(no `NAC_RT_CRASH`, no `NAC_RT_COMBINED_EXIT=139`), it simply never received
the command.

**Observation, with the known precondition:** `broker_entry` only is the
documented `ClientBroker::sltForceInputNotification` stop before
`HMIMaster::forceInputNotification` (`notes/apps-2026-11-28.md` §HOME fix: it
resolves the client's `BrokerDescriptor` and dispatches only when
`BrokerDescriptor+0x20` is 1 or 2). The controlled difference from the Apps
HOME run that did reach `trigger_command` (`orch-home12-run2`) is the stock W1
foreground broker registration: the witness sets `NAC_W1_BROKER_HOOK=1` for an
Apps run but not for a Settings-only run. That is the next discriminator, run
as `run2` in this lane with `NAC_W1_BROKER_HOOK=1` and no other change.

**Not claimed:** counted carousel return, HMI crash site, profile-name pixels.
