# W5 full-OS boot 20261128-213944

- result: **PASS**
- stopped: `report-done+statusbar-frame` after 130s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-12ldqxvv`
- console: `evidence/statusline-b4-layout8f-dropin-ok/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (19690300 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout8f-dropin-ok/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout8f-dropin-ok/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout8f-dropin-ok/frame-1920x720-seq3-seq3.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout8f-dropin-ok/frame-1920x720-seq3-seq3.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout8f-dropin-ok/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout8f-dropin-ok/frame-1920x720-seq3-seq3.png`
- non-black frames: 1

## Crashes

- `sem_cfg` pid=1266 signal=6 pc=35584f6c lr=34f4f8c0
- `sem_dm_server` pid=8107 signal=6 pc=3577b9c0 lr=3577ac28

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1abce68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ab20d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b08b18 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b38bf0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1b41a80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b49c80 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1b456a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b49710 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b47fc0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1b52520 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b51f60 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b68cb8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1bfd870 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1c39d30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c34680 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1c355f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x226f038 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1c36708 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x23078e8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2307230 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2304c78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x23035d8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)
