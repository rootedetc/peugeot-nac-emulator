# M5 display/stream boot — real stock frame, display-stack partial

Boot: 2026-11-24 22:53, `--with-display`, image display=1
(`rt-stock-full.cpio.gz`), command
`sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display --timeout 1800`.

The strict host verdict is **PARTIAL** because the display-stack criteria below
are not met. The main goal of this step — a real stock HMI frame from the
stock-systemd lane — **is met**.

## Frame (stock HMI carousel, not emulator-drawn)

```
evidence/m5-20261124-225331/frame-1920x720-nonblack-seq0.png
evidence/m5-20261124-225331/frame-1920x720-nonblack-seq0.ppm
```

1920x720 RGB24, **130,864 non-black pixels** (9.5%), bbox x=0..1279 y=0..614.
The visual is the real WHD carousel: Music, Phone, Navigation, Applications,
Climate, Vehicle with the stock blue accent/separator styling.

Markers in `console.log`:

```
NAC_FULLOS_XVFB_READY display=:0 pid=1143 waited=1s
NAC_FULLOS_NET_READY iface=eth0 addr=10.0.2.15 gateway=10.0.2.2 waited=0s
NAC_RT_PBUFFER_CREATED=1920x720 screen=0
NAC_HMI_TRACE schedule stock carousel
NAC_HMI_TRACE activate stock carousel self=0xb2c794
NAC_RT_STREAM_CONNECTED=10.0.2.2:5555
NAC_MOCK_VEHICLE_READY interfaces=ISensorServer,ISensorConnection names=com.contiautomotive.sensor,com.contiautomotive.sensorserver ...
```

## W2 mock (verified)

- `nac-mock-vehicle.service` active (final).
- `NAC_MOCK_VEHICLE_READY` on the serial console.
- `com.contiautomotive.sensor` and `com.contiautomotive.sensorserver` owner=1.
- `com.contiautomotive.carinfo` and
  `com.contiautomotive.InfrastructureServices.DateAndTime` owner=1.

The hook is sourced inside `sh -c '. hook; exec sleep 86400'`; the helper's
background process stays in the unit cgroup. W3/W4 units are active; W3 is
disabled by default (`NAC_RT_RADIO_AUDIO`), W4 starts its worker.

## Display-stack gaps (exact)

| check | result |
|---|---|
| `nac-xvfb.service` | active/exited; `NAC_FULLOS_XVFB_READY`, `/tmp/.X11-unix/X0` |
| `ovip-core-ssw-display-manager.service` | active/running (`DispMgrDaemon` pid 1208) |
| `com.contiautomotive.DisplayConfigurationService` | **owner=0**; process running (`DisplayConfigur`), `hrtimer_nanosleep` 250 ms loop |
| `com.contiautomotive.DisplayManager` | **owner=0**; `DispMgrDaemon` same 250 ms loop |
| `ovip-sys-hmi-uifwksurfacemanager.service` | **failed**, SIGSEGV signal 11, `pc=360f3be4 lr=37674f30`; crash report `/tmp/crash_reports/tmp/crash.SurfaceManager-11.00h00m55s390-full.tar` |
| `ovip-sys-hmi-uifwkappprocess.service` | **activating/start**; process live (`HMIInternalAppl`, `poll_schedule_timeout`); `NotifyAccess=all` did not produce READY |

`NAC_FULLOS_PROCSTATE` in the console gives the exact
`wchan`/`syscall` for DispMgrDaemon and HMI. The SurfaceManager crash is
recorded, not masked. The HMI frame is already live, so the remaining work is
display-manager registration/readiness, not rendering.

## Honest note on journald

The guest journal is `Storage=volatile`, `RuntimeMaxUse=2M`; the kernel i2c
flood evicts `NAC_MOCK_*` and `NAC_RT_STREAM_*` lines. The mock and HMI units
now use `StandardOutput=tty`/`StandardError=tty` + `TTYPath=/dev/console`, so
the exact `NAC_MOCK_VEHICLE_READY` and `NAC_RT_STREAM_CONNECTED` lines are on
the serial console. The `NAC_FULLOS_HMI_STREAM connected=0 line=-` guest line is
that journal limitation; the host listener and console are authoritative.

The earlier `evidence/m5-20261124-224130/` boot has the same frame and a host
PASS before the strict display gate; this directory is the conservative result.

`summary.md`/`crashes.tsv` list each crash twice because the console line and
the journal match both capture it. The unique crashes are `sem_cfg` signal 6
(`dlt.service` ExecStartPre, pc=350eba30) and `SurfaceManager` signal 11
(pc=360f3be4 lr=37674f30). Only the SurfaceManager crash is a display-stack
blocker; `dlt.service` is active/running.
