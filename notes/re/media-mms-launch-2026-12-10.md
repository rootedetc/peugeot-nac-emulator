# mms.service launch and ownership — offline establishment (Wave 8 Media S2 prerequisite)

Date: 2026-12-10 · branch `zeron/dec10-wave8-media-stock-bus` · offline analysis
only: no QEMU, no `prepare_rt`, no new runtime on this turn.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## 1. Exact normal stock launch and the missing dependency

From the committed static unit inventory `evidence/m5-static/m5-units.json`
(lines 752–763; `m5-units.tsv` line 58):

| property | value |
|---|---|
| unit | `mms.service` |
| Description | `Multimedia Service` |
| ExecStart | `/usr/bin/mms` (no arguments) |
| `has_exec` / `masked` | `true` / `false` |
| `in_multi_user_closure` | **`false`** |
| `w5_started` | `false` |
| watchdog | `40` |

- The exact normal stock launch is therefore `systemctl start mms.service`
  (system manager, ExecStart `/usr/bin/mms`, no crafted arguments).
- **The missing dependency is the multi-user closure gap**
  (`in_multi_user_closure=false`): nothing in the shipped image pulls
  `mms.service` into boot, so a normal boot never starts it. Corroborated by
  `evidence/media-quiescent-stock-db-2026-12-10-slot7/readout.json`
  (`s1_gap=no_shipped_starter_in_image`) and
  `notes/re/media-mock-contract-2026-12-07.md` ("`mms.service` is not running
  in the HMI lane (config says so; verify `pidof mms)`").
- Supporting stock config: `/etc/tmpfiles.d/mms.conf` creates `/var/lib/mms`
  (0770 media:media); `mms.conf` uses pulse
  (`notes/re/media-mock-contract-2026-12-07.md` §4.5, trap 2).
- **Unavailable from committed evidence:** the raw unit file itself
  (`After=`/`Requires=` edges). Only parsed properties are committed.

## 2. Verified rows and the actual quiescent writer

The verified existing rows come from
`evidence/media-quiescent-stock-db-2026-12-10-slot7/`: 31,744-byte
`/var/lib/mms/jukebox.db`, sha256 `1e9690145ab8...aac48`, three `class=0x100`
rows, writer/export digests matching. The quiescent writer was
`/usr/bin/media-player -u jukebox` (indexer pid 2757, `readout.json` lines
32/47) — not mms. No S1/S2 same-boot mix is proposed.

## 3. Manager.ListDevices — what the committed evidence shows

- `evidence/media-quiescent-stock-db-2026-12-10-slot7/console.log` lines
  1141–1144 and 1323–1327: read-only
  `svc=com.contiautomotive.Multimedia path=/com/contiautomotive/Multimedia
  iface=com.contiautomotive.Multimedia.Manager method=ListDevices` calls made
  by the shipped Media chain, plus `GetNameOwner`/`NameHasOwner` probes on the
  same bus.
- `notes/re/media-mock-contract-2026-12-07.md` (O2): run-1's D-Bus trace showed
  only `ListDevices` (28×) on `com.contiautomotive.Multimedia.*`.
- **Not captured anywhere: a `ListDevices` reply or an ownership verdict.**
  Existing evidence proves the call pattern, not ownership. Expected state per
  §1: no owner (mms not started). Ownership confirmation is therefore
  **unavailable** from committed evidence and needs one gated run.

## 4. Pin-ready command (not run on this turn)

Existing reviewed tool, real (no-mock) mode, stock config only; snapshot=on
(default non-instant lane; the lane never `--resume`s):

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --mode real --out evidence/mms-owner-2026-12-10-slot8 --secs 900
```

- Read-out: the witness reports `provider_name_busy_real_mms_owns_it` when the
  name is owned by real mms; an unowned name confirms the §1 closure gap at
  runtime. All `NAC_MMS_*` / `NAC_DBUS_CALL` lines, including the
  read-only `Manager.ListDevices` pattern, land in the fresh evidence
  directory.
- Unique evidence dir; slot 8 (unused by prior 2026-12-10 runs: 1, 3, 5, 6, 7
  all released). Run only inside the gate; no S1 in the same boot.
