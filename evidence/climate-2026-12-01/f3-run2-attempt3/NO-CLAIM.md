# climate-2026-12-01/f3-run2 — NO-CLAIM (launcher never ran; one host-state boot discarded)

`vehicle_tested=false`, `installable=false`. Slot 3 pinned, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`, one QEMU at a time through the gate, rootfs image
verified `ROOTFS_IMAGE_OK` (sha256 `6c83c8b1…387d`) before attempt 3.

## Attempt 3 (`f3-run2-attempt3/`) — the boot that counts

| marker (`console-exit.log`) | meaning |
|---|---|
| `guest entry: … confirmed the entry (NAC_ROOTFS_OK) after 948 bytes` | clean boot on the verified card |
| `NAC_MASTER_WAIT owned=1 wait=44s attempt=1` + `NAC_MOCK_NET_MASTER_OWNER=1` | **master owned — B8 did not hit** |
| `NAC_RT_COMBINED_CAROUSEL_READY` (line 1057) | real HMI carousel |
| `CLIMATE_START_BG` (1146/1147) then a fresh `/ #` prompt | the shell **ran** the start command |

**But no launcher output exists at all.** Zero `NAC_TILE_*` from this start
(the only one in the file, line 474, is the boot-time rt-start pass).
`NAC_TILE_LUC_ARM`, `NAC_TILE_APP_LAUNCH`, `NAC_TILE_APP_DIED`,
`NAC_TILE_APP_NO_OWNER` — none. The whole run wrote to `/dev/console`: 82
`NAC_MOCK_VEHICLE_SET` and 7748 `NAC_MOCK_CARINFO_SIGNAL` lines, nothing else.
So the app was never launched and no climate fact was observed.

Why the new `/proc` liveness guard did not fire: it lives in `wait_owner`,
which is only reached after `start_one` prints `NAC_TILE_APP_LAUNCH` — and
that line never happened. The guard is untested by this run (not falsified
either).

Console delivery was degraded: the echoed command shows CarInfo lines
interleaved *inside* the line (`…nac-tile-apps.sh s<noise>ta<noise>rt
climate >/tm<noise>p/nac-til<noise>e<noise>-start.log 2>&1 & echo`), and the
line was cut mid-character twice. The shell still printed a prompt, so the
deliverable conclusion is: **the shell consumed a mangled line; the launcher
subshell then produced no output**, and with the `&` this time the console
carries no trace of why (the known trap in `notes/FLEET-BRIEF`:
"the guest shell stops consuming extra.cmd after the tile start").

Second observation, independent of the launch: the sensor-plane writer is
**already running before any climate start** — `NAC_MOCK_VEHICLE_SET call=4`
at line 600, i.e. ~450 lines before the carousel marker. The ~1500–3800
`setSignals` writes seen in run7 and run1 therefore are **not** attribution
for ClimateApplication; only its own `NAC_MOCK_VEHICLE_REGISTER n=24 ids=407,…`
would be, and it never appears.

## Attempts 1 and 2 (discarded, host-state)

* attempt 1 ran before the lead re-staged the card: `JBD2: no valid journal
  superblock found` / `mounting /dev/mmcblk3 on /mnt/root failed` — not a lane
  result.
* attempt 2 was a **B8 no-master boot** (`NAC_MASTER_WAIT owned=0 wait=60s
  attempt=1`, `attempt=2`, then the carousel came up anyway). Per the brief
  that is a no-claim, not a result; nothing was concluded from it.

## Next discriminating fact

The launcher must be made to explain its own silence before another 900 s
budget is spent. Cheapest one-boot probe (no firmware change): start the tile
**without** the `&` redirection so the launcher's own output is on the console,
i.e. deliver
`sh /tmp/nac/nac-tile-apps.sh start climate >/dev/console 2>&1 &`
and read the first `NAC_TILE_*` line. If `NAC_TILE_LUC_ARM` then appears, the
silence was the RAM-log redirection; if the subshell still prints nothing, the
next suspect is the `mkdir "$work/.lock"` shortcut on `/tmp/nac-tile-apps`.
