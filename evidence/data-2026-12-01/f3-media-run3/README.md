# data-2026-12-01 / f3-media-run3 — the provider hook RAN; mode arrived as `off`

**Lane:** `f3-media-b9` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`) · `NAC_RT_STREAM_PARK=0`
**Verdict:** `no-claim` for provider content, but **this run established the lane's
central datum and named the broken hand-off.**

## The datum (console, verbatim)

```
NAC_TILE_SRCPROBE_BEGIN mode=on nac_dir=/tmp/nac
NAC_TILE_SRCPROBE_HOOKS path=/tmp/nac/nac-tile-apps.sh fn=start_media_provider defs=1 marker=1
NAC_TILE_SRCPROBE_STAGED path=/tmp/nac/nac-tile-apps.sh md5=f8ff6db04d324083fbb017af2922bbf5
...
NAC_MMS_PROVIDER_ENV mode=off alias=unset diagenv=present
NAC_MMS_PROVIDER_OFF mode=off
NAC_TILE_APP_LAUNCH tile=media pid=4228 port=5556 bin=/usr/bin/ovip/Media/MediaApp
```

1. **The hook ran.** `marker=1` on the body the guest actually executes, and the
   md5 equals the build tree's (`f8ff6db0…`). So the "stale payload" theory
   (hypothesis A carried since data-fleet-3) is **disproven**.
2. **The mode was `off`, not `mock`.** The host passed `NAC_TILE_MMS_MODE=mock`;
   the guest shell saw `off`. `diagenv=present` says the diag file existed, so
   the value was lost *before* it was written.
3. The provider therefore declined correctly (`NAC_MMS_PROVIDER_OFF`). No
   `NAC_MMS_MOCK_CALL` can exist when the provider never starts — that is a
   consequence, not an independent finding.

## The broken hand-off (exact link)

The console contains the preamble line only as its **tail**:

```
xport NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1
```

`export NAC_TILE_MMS_MODE=mock …` never appears intact anywhere. The gate sends
that preamble as ONE line (verified offline:
`diag_export_lines()` → `export NAC_TILE_MMS_MODE=mock NAC_RT_DLT=0
NAC_RT_TILE_LUC_SET_APP=1`, 68 bytes, well under the 1015-byte cap). Kernel USB
enumeration logging landed in the same window and the leading bytes were
consumed, so the shell never executed the export.

The chain then fails in a way that *looks* like success:

1. `NAC_TILE_MMS_MODE` is not exported in the guest;
2. `hmi-start.sh` writes `NAC_TILE_MMS_MODE=${NAC_TILE_MMS_MODE:-off}` into
   `/tmp/nac-tile-diag.env` → records **`off`**;
3. `nac-tile-apps.sh` sources that file, so `start_media_provider` reads `off`
   and returns early at `NAC_MMS_PROVIDER_OFF`.

The host log said `guest entry: attempt 1/3: guest confirmed the entry
(NAC_ROOTFS_OK)` — the *entry* line landed, so the handshake reported success
while the *preamble* export silently had not. That is why data-fleet-2..5 all
looked like "the hook never ran": it ran with the wrong value.

## A second, independent delivery loss in this run

The tile-start command queued at the carousel was also lost:

```
chroot /mnt/root /bin/sh -c 'NAC_TILE_SRCPROBE=1 NAC_TILE_SRCPROBE_REF=/tmp/
nac-tile-apps.sh shNAC_MOCK_STATUSLINE_CLOCK_REKICK n=2 after_owner_s=60
 NAC_MOCK_BROKER_ROUND n=1 master_pid=821
```

The line is visibly spliced with the async `NAC_MOCK_*` tick output and never
ran (no `NAC_TILE_APP_LAUNCH` for it). The datum above came from a **manual
retry** typed once the ticks had quieted, which is why the provider lines appear
after `NAC_MMS_RETRY_QUEUED`.

## What this run does NOT establish

* Provider content, member list, or track rows. The provider never started.
* Track rows would still be in-process CAS (`MMS_DB_*`), so a D-Bus mock could
  only ever prove the source row and playback members — not the row list.

## Fix committed from this run

`e046bdf` — the guest entry now asks the guest to echo the value of each
preamble name and requires the exact expected value, searching only bytes
received after the probe. A preamble that did not execute fails the attempt and
is retried. Pinned by two tests, including the swallowed-head case.

## Next command

```sh
python3 tools/check_rootfs_image.py            # ROOTFS_IMAGE_OK required
python3 tools/check_payload_launcher.py        # OK required
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-2026-12-01/f3-media-run4 --secs 900
```

Read `NAC_MMS_PROVIDER_ENV mode=` first. `mode=mock` is now the pass condition
for this link; `mode=off` means the new confirmation did not hold and the
preamble is still being lost.

## Evidence

```
console.log          full console (this note's quotes come from here)
console-no-show.log  witness's own dump
srcprobe-no-show.txt the source probe markers
provider-calls-no-show.txt
summary.json
```

`vehicle_tested=false`, `installable=false`.
