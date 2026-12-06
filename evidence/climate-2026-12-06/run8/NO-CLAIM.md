# climate run8 (2026-12-06) — NO-CLAIM (B8 master stall; launcher left no trace)

`vehicle_tested=false`, `installable=false`. **host_class=owner-mac qemu=11.1.4
slot=2** (two-guest window with W3/nav on slot 1). One gated boot through
`tools/qemu_gate.sh`; `snapshot=on`; `NAC_RT_STREAM_PARK=0` (set by the
witness); `NAC_RT_SMP=1`; no build ran during the boot.

Command (exactly as granted):

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_SMP=1 \
NAC_RT_DLT=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_SEED_RCT_FACTORY=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-12-06/run8 --secs 900 --luc-unit ovip-sys-veh-climate
```

Gate line: `qemu-gate: acquired slot 2 (pid 75263)`; ports 5655/5662/5656;
boot mounted the verified card (`ROOTFS_IMAGE_OK sha256=6c83c8b1…387d` before
the run).

## What the boot proved (infrastructure only)

| marker (`console-exit.log`) | line | meaning |
|---|---|---|
| `guest entry: … confirmed the entry (NAC_ROOTFS_OK) after 948 bytes` | driver stdout | clean boot; entry under the 1015 B cap |
| `NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=1331 lived=0 comm=UIFwkMasterProc` | 718 | **B8 hit** — master process lived, never owned `org.ovip.uifwk` |
| `NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1807 lived=0` | 865 | retry also failed |
| `NAC_MASTER_START_FAILED attempts=2` | 867 | B8 verdict for this boot |
| `NAC_RT_COMBINED_CAROUSEL_READY` | 2583 | the HMI carousel itself still rendered |
| `CLIMATE_START_BG` | 2652 | the start line was **delivered and executed** by the guest shell (the reconstructed echo is `chroot /mnt/root /bin/sh -c 'sh /tmp/nac/nac-tile-apps.sh start climate >/tmp/nac-tile-start.log 2>&1 & echo CLIMATE_START_BG'`) |
| `/ #` prompt | 2653 | the interactive shell returned immediately |

The climate app is a Last-User-Context app: the stock master starts it only
after `notifyAlive` matches its requested-app id. With the master never owning
its name, this boot **cannot** answer B4 — it is a no-claim on a host-state
fault, exactly the failure mode run7 died in for a different reason (SIGKILL).

## What is NOT proven

* **No `NAC_TILE_*` launcher output at all** — zero `NAC_TILE_START_BEGIN`,
  `NAC_TILE_APP_LAUNCH`, `NAC_TILE_LUC_ARM`, `NAC_TILE_APP_LAUNCH_SKIPPED`,
  `NAC_TILE_START_RC`, and an empty `climate-report-timeout.txt`. The launcher
  stdout was redirected to `/tmp/nac-tile-start.log`, a RAM file this lane can
  no longer read once QEMU exits, so the run cannot say **how far the launcher
  got**: a dropped byte in the typed line and an early launcher exit are
  indistinguishable in this capture.
* **No app launch / registration**: no `NAC_MOCK_VEHICLE_REGISTER … n=24
  ids=407,482,634,641,…` (the climate app's own set) anywhere in the console.
* **No service ownership**: no `com.ovip.hmi.ClimateHMIService` (the guest
  report that would print `NAC_TILE_CLIMATE_OWNER owned=0|1` never ran).
* **No frame**: `CLIMATE SNAPSHOT timeout nonblack=0 size=0x0`; no PNG was
  written (not even the carousel mirror). Never describe anything here as an
  AC screen.

## setSignals: the flood is real and still unattributed

* 88 rate-limited `NAC_MOCK_VEHICLE_SET` lines, last `call=4150` (line 9238),
  `total=13` stored ids — i.e. ~4150 client writes with **no climate app
  running**. This confirms run7's caveat from the mock's own counter: the
  `setSignals` volume is not evidence that `ClimateApplication` is alive.
* The new client tag is in the build: registrations now read
  `NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 … cli=peer ids=571,572,…`
  (line 608). The writes show `cli=?` because they arrive on **peer**
  connections, which carry no D-Bus sender name — the numbering fix
  (`peer#N` per connection slot) is prepared for the next rebuild.
* Registered id sets in this boot are CarInfo's only: `404`, `480`,
  `735,737,738,739,740,734,736`, `571-577,405,734-740,474,555,668` — no
  climate set.

## Next discriminating observation (one boot, same command)

Rebuild the payload first (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`);
this build adds:

1. `NAC_TILE_START_BEGIN tile=climate mode=start` written to `/dev/console`
   **before any gate** — a launcher that runs can no longer be silent;
2. console mirrors of `PRE_MASTER_WAIT`, `LUC_ARM`, `PRELAND_DEADLINE`,
   `APP_LAUNCH_SKIPPED`, `APP_LAUNCH`, `APP_SHOW` for the climate tile;
3. the witness sends `sh /tmp/nac/nac-tile-apps.sh start climate >/dev/console
   2>&1 &` (no RAM-log redirect) and, if no `NAC_TILE_START_BEGIN` appears
   within 90 s, re-delivers one short labelled start (`NAC_DIAG_RESTART`);
4. `NAC_MOCK_VEHICLE_SET/REGISTER … cli=peer#N` per peer connection.

Decision table for that boot:

* `NAC_TILE_START_BEGIN` present → the launcher ran; read the console trace:
  `PRE_MASTER_WAIT`/`LUC_ARM state=`/`LAUNCH_SKIPPED` says whether the LUC
  gate or the launch itself is the wall, and after master-owned boots the app
  launch (`NAC_TILE_APP_LAUNCH`) is the next fact.
* still absent, `NAC_DIAG_RESTART` present → the first delivery was corrupted
  in the tty; the short re-delivery is now the authoritative start.
* still absent, no `NAC_DIAG_RESTART` → the shell stopped consuming the
  mailbox; next step is the in-band start (rt-start driven) rather than
  extra.cmd.

A master-owning boot is required for a B4 verdict; a B8 boot stays no-claim
and is retried (never counted as a pass).
