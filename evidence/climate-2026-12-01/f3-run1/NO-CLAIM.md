# climate-2026-12-01/f3-run1 — NO-CLAIM (no domain ownership, no AC frame)

`vehicle_tested=false`, `installable=false`. `NAC_QEMU_SLOTS=3`, `NAC_QEMU_SLOT_PREF=3`,
`NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0`, one QEMU at a time through
`tools/qemu_gate.sh`, via `tools/climate_run.sh` (labelled boot retries).

Command (this run):

```sh
sh tools/climate_run.sh evidence/climate-2026-12-01/f3-run1 900
#  -> sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
#       --out <dir> --secs 900 --luc-unit ovip-sys-veh-climate --probe-mode none
```

## Attempt 1 (`f3-run1/`) — master owned, app ran, ownership verdict unreachable

| marker (console-exit.log) | meaning |
|---|---|
| `guest entry: … confirmed the entry (NAC_ROOTFS_OK) after 948 bytes` | clean boot (driver.out) |
| `NAC_MASTER_WAIT owned=1 wait=34s attempt=1` + `NAC_MOCK_NET_MASTER_OWNER=1 name=org.ovip.uifwk` | **B8 did not hit** — the master owns its name |
| `NAC_RT_COMBINED_CAROUSEL_READY` | real HMI carousel |
| `NAC_PCL_SEED_DONE app=ovip-sys-veh-climate ok=10 fail=0` | PCL fixture through the real client (fixture, not the car's coding) |
| `CLIMATE_START_BG` (line 1056) | the launcher start landed |
| `NAC_MOCK_VEHICLE_SET call=3400 n=2 total=13` (last, after 900 s) | a client kept writing the **sensor plane** the whole run |

Not proven: no `com.ovip.hmi.ClimateHMIService`, no `NAC_TILE_APP_SHOW`,
`nonblack=0 size=0x0` (no frame at all, not even the 6181-px mirror), empty
`climate-report-timeout.txt` — the launcher never reached `climate_report`.

`NAC_MOCK_CARINFO_SIGNAL` floods the console (~2.5 k lines in 120 s). This is the
same ~1500-write class as run7 (`call=1..1500` there, `..3400` here), **not
attributed to ClimateApplication**: its own `NAC_MOCK_VEHICLE_REGISTER n=24
ids=407,…` set never appears in this console.

Root cause of "empty report": `wait_owner` (§`nac-tile-apps.sh`) declared the app
dead after `NAC_TILE_FAIL_FAST_SECS=60` because `pidof`/`/proc/*/comm` do not see
`ClimateApplication` 60 s after launch, even though the process was clearly up.
So the run cannot say **how far** the app got. That is not a climate verdict.

## Attempts 2 and 3 — infrastructure fault, never reached the guest

Both retries (not kept: they never reached the guest, raw dirs
`/tmp/nac-climate-f3-run1-attempt{2,3}`) showed the root filesystem failing:

```
mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid argument
/nac/enter-guest.sh: line 22: /mnt/root/bin/busybox: not found
guest entry: … line accepted but no guest entry marker within 180s
```

Cause (host-side, diagnosed and fixed after the run): `tools/qemu_rt3.py` opens the
boot card at `emulator-rt/images/rootfs-sd.img`, which in this worktree must be a
symlink to `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` (where
`tools/qemu_prep.py` writes it). The link was missing, so QEMU created an empty
0-byte SD image (visible in the boot: `mmcblk3: mmc0:818d QEMU! 1.00 GiB`,
`no valid journal superblock`). The firmware image itself is intact
(ext4 superblock magic `0xef53`, journal inode 8). An absolute link is now in
place and `tools/climate_run.sh` refuses to boot without a plausible image.

## Next discriminating observation

Rebuild payload, then one gated run with the new `/proc` liveness guard: the
console must print `NAC_TILE_APP_EXEC_ALIVE` / `NAC_TILE_APP_NO_OWNER` with the
app log tail, i.e. whether the app reached exec, loaded
`libClimateHMIServiceAdaptor.so` (`ClimateDataServiceRegister::registerService`,
`Interface found … createAdaptor`) or stopped earlier.
