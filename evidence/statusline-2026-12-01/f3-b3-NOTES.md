# f3-b3 — B3 push-vs-pull: probe built, both lane runs no-claim on this host

`vehicle_tested=false`, `installable=false`. Date 2026-12-01. Slot pin
`NAC_QEMU_SLOT_PREF=2`, `NAC_QEMU_SLOTS=3`, `NAC_RT_STREAM_PARK=0`, every run
through `tools/qemu_gate.sh`, `snapshot=on`; no QEMU and no slot lock left by
this lane (slot 2 released after each run; slots 1/3 are other agents).

## What was built (the B3 discriminator, as asked)

`emulator-rt/guest-src/nac_mock_vehicle.c` (commit `8db40d1`), three opt-ins:

| Env | What it does |
|---|---|
| `NAC_MOCK_VEHICLE_LOG_SENDS=1` | logs every `newSignalNotification` the mock pushes: `NAC_MOCK_VEHICLE_SEND call= path= peer= id= sig=(iiay) len= bytes=`. Bounded: first 3 sends, then every 60th (a 2 s notify_all with 7 registered ids would otherwise flood the 115200 console). |
| `NAC_MOCK_VEHICLE_ECHO=id=v[,id=v]` | once a client has registered for an echoed id, pushes a value that is **different** from the steady state (`id=next` steps it). Wins over `NAC_MOCK_VEHICLE_SIGNALS` extras and over a client's own `setSignals` write, so a delivered push is unambiguous. Markers `NAC_MOCK_VEHICLE_ECHO` (armed) / `NAC_MOCK_VEHICLE_ECHO_FIRE`. |
| `NAC_MOCK_VEHICLE_GETS=1` | logs the pull path: `NAC_MOCK_VEHICLE_GETS call= peer= req= ids=` (first 3, then every 100th). |

The task asked for `NAC_MOCK_VEHICLE_ECHO=736:9`; the parser accepts
`idx=value` (the repo's `NAC_MOCK_VEHICLE_SIGNALS`/extras syntax), so the
spelling here is `736=9`. Both forms mean the same thing; only the separator
is normalised.

**Plumbing that was silently missing** (2nd commit):
- `tools/stock_full_boot.py: mock_env_lines()` — the stock lane's mock service
  carries a fixed `Environment=` list, so host knobs never reach it. The B3
  knobs are now forwarded with the same strict grammar as the clock knobs (a
  typo fails the build), **and** `NAC_RT_MOCK_VERBOSE=1` is now mapped to
  `NAC_MOCK_VEHICLE_VERBOSE=1`. The helper reads only the latter, so every
  earlier "verbose" stock-lane run (layout26 included) had the mock quiet.
- `tools/qemu_rt3.py` — the four names added to the diagnostic lane's
  verbatim allowlist.
- `tests/test_mock_vehicle_echo.py` — 5 tests pinning the allowlist, the
  verbose-name mapping and the strict grammar.

## Run 1 — stock lane: **no-claim, host-side rootfs mount failure**

`evidence/statusline-2026-12-01/f3-b3-stock-push-pull/`

Image built with the knobs and verified in the packed unit:
`mock env: NAC_MOCK_BSI_CLOCK=1, NAC_MOCK_VEHICLE_LOG_SENDS=1,
NAC_MOCK_VEHICLE_GETS=1, NAC_MOCK_VEHICLE_VERBOSE=1,
NAC_MOCK_VEHICLE_ECHO=736=9` (sha256 `2d13e23201e6a4ab…`).
Run: `NAC_RT_MOCK_VERBOSE=1 NAC_RT_TIMEGROUP_PROBE=1 … --skip-build
--stream-port 5655 --timeout 1500`.

Result, `console.log` lines 385-390, 2 s of guest time:

```
NAC_FULLOS_INITRD_ROOT root=mmcblk3 init=/sbin/init
EXT4-fs (mmcblk3): couldn't mount as ext3 due to feature incompatibilities
JBD2: no valid journal superblock found
EXT4-fs (mmcblk3): error loading journal
mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid argument
Something went wrong. Dropping to a shell.
NAC_FULLOS_RESCUE_SHELL
```

The stock lane never reaches systemd, so no mock, no CarInfo, no HMI: nothing
about the push channel could be observed. This is **not** a B3 result.

## Run 2+3 — diagnostic combined lane (layout27 pushcheck): same failure

`evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck/` and
`…-attempt2/`. Command identical to the board's `layout26 COMMAND.md` plus the
B3 knobs, `--stream-port 5655`, slot 2. Both attempts die at the same guest
line 390 (`mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid
argument`), i.e. **deterministic**, not the B8 boot lottery.

## Diagnosis (host-side, evidence-backed)

| Fact | Evidence |
|---|---|
| The SD image is a valid ext4: magic `0xEF53`, 100 032 inodes, log_block_size 2 | read-only superblock dump of `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` |
| Its JBD2 superblock is **absent**: block 1 reads `c0860100`, JBD2 magic is `0xc03b3998`; `s_journal_inum=8` but the journal area is not a journal | same dump (read-only, no write) |
| The same image **did** mount in `layout23`/`layout24`/`layout25` (`NAC_FULLOS_INITRD_ROOTFS mounted=1`) | `evidence/statusline-fleet-layout25/console.log:392` |
| The image file was **re-staged at 19:50:55 today**, 6 min before run 1, whereas layout25's evidence is 19:44:58 | file `mtime` |
| Host checks pass, so the staging script did not report a problem | `sh tools/check_host.sh` → `HOST CHECKS PASS` |

So the SD rootfs currently on disk cannot be journalled on read-only mount
(`snapshot=on`); something in today's re-staging left the journal empty. That
is **host state owned by the lead** — repairing it means rewriting the boot
bundle, which this lane must not do (`firmware/` is off-limits to me).

The image *builder* is not at fault in this checkout: `W5 STATIC PASS` and the
packed `rt-stock-full.cpio.gz` contains the mock unit with the B3
`Environment=` lines (verified by unpacking the archive).

## Next observation (one boot, the moment a mountable rootfs is back)

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 \
NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 NAC_RT_MOCK_VERBOSE=1 \
NAC_MOCK_BSI_CLOCK=1 NAC_MOCK_VEHICLE_CLOCK_KICKS=9 \
NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_GETS=1 NAC_MOCK_VEHICLE_ECHO=736=9 \
NAC_FULLOS_QUIET=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --skip-build --stream-port $((5555+100*(<slot>-1))) \
  --timeout 2400 --frame-wait 240 \
  --evidence evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck-run3
```

Readout, in this order:
1. `grep NAC_MOCK_VEHICLE_SEND console.log` → the push really left the mock
   (id list + bytes per send). Absent ⇒ the mock never had a registered client.
2. `grep NAC_MOCK_VEHICLE_ECHO_FIRE` → the changed value was armed after
   registration.
3. `grep "DisplayTypeUpdate with format" console.log` → **format: 9** means the
   push channel works and only the date/time frame is wrong (branch a);
   format: 0 with sends logged means the push is dead in this lane and
   `getSignals` (see `NAC_MOCK_VEHICLE_GETS`) is the transport (branch b).
4. `grep NAC_MOCK_VEHICLE_GETS` → who polls, how often, for which ids.

Both branches are decisive; no further id sweeping is needed to pick one.
