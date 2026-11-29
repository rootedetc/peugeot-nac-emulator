# W5 full-OS boot 20261129-211809

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-status/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-dnmf1lmm`
- console: `evidence/statusline-fleet-layout25/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 3
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-fleet-layout25/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-fleet-layout25/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `evidence/statusline-fleet-layout25/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-fleet-layout25/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-fleet-layout25/frame-1920x720-seq1-seq1.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-fleet-layout25/frame-1920x720-seq1-seq1.png`
- non-black frames: 1

## Crashes

- `sem_cfg` pid=1249 signal=6 pc=35636924 lr=35636b44
- `, thread , signal , , 
Time has been changed
Exception: Crash in , thread , signal , , 
NAC_MOCK_CARINFO_SIGNAL member=TimeFormatUpdated path=/com/contiautomotive/carinfo/DateTime sig=y
NAC_MOCK_CARINFO_SIGNAL member=SystemTimeUpdated path=/com/contiautomotive/carinfo/DateTime sig=
Time has been changed
NAC_MOCK_CARINFO_SIGNAL member=DisplayTypeUpdated path=/com/contiautomotive/carinfo/DateTime sig=y
NAC_MOCK_CARINFO_SIGNAL member=SystemTimeUpdated path=/com/contiautomotive/carinfo/DateTime sig=
NAC_MOCK_CARINFO_SIGNAL member=TimeFormatUpdated path=/com/contiautomotive/carinfo/DateTime sig=y
[ 2396.029945] Exception: Crash in sem_dm_server` pid=7951 signal=6 pc=000a2c10 lr=000927e4
- `sem_dm_server` pid=7951 signal=6 pc=000a2c10 lr=000927e4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4d34f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4dfb88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x523758 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x564c80 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x566f98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x56e948 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x568d98 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x56e1e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x56cb78 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x56f998 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x576e30 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x58e890 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x6223f0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x62b3f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x65d670 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x604da8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x65e540 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xc90a78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfc4560 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xfbdff8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfc30b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xfc92f0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
