# data-2026-12-01 / f3-media-run5 — NO-CLAIM: entry accepted, provider still `mode=off`

**Lane:** `f3-media-b9` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`) · `NAC_RT_STREAM_PARK=0`
**Verdict:** `no-claim` for provider content. The value of this run is that it
**exposed a false pass in my own fix** rather than producing a misleading green.

## What happened

The export-confirmation added in `e046bdf`/`4cf53bc` accepted the preamble:

```
guest entry: attempt 1/3: guest confirmed the entry (NAC_ROOTFS_OK) after 657 bytes
Guest entry launched
```

and the provider still declined (console, verbatim):

```
NAC_MMS_PROVIDER_ENV mode=off alias=unset diagenv=present
NAC_MMS_PROVIDER_OFF mode=off
NAC_TILE_APP_LAUNCH tile=media pid=5503 port=5556 bin=/usr/bin/ovip/Media/MediaApp
```

## Why it was a false pass

The gate sends ONE export line with three names, and the one that matters is
**first**:

```
export NAC_TILE_MMS_MODE=mock NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1
```

The console contains exactly one confirmation, for the **last** name:

```
/ # echo NAC_DIAG_EXPORT_OK_NAC_RT_TILE_LUC_SET_APP="${NAC_RT_TILE_LUC_SET_APP}"
NAC_DIAG_EXPORT_OK_NAC_RT_TILE_LUC_SET_APP=1
```

`NAC_TILE_MMS_MODE` has no confirmation line at all — it was swallowed again.
My checker had asked the guest about **only the last name**, which survived, so
the attempt was accepted. A swallowed head always loses the *earliest* names, so
checking the last one is blind to precisely the failure being guarded.

Fixed in `9ec3cdc`: every name on the line is probed and must equal the value
that was sent. `test_swallowed_HEAD_of_a_multi_name_line_is_caught` reproduces
this run exactly (three names, head cut, tail intact) and requires refusal.

## Second issue seen again

As in run3, the tile-start command queued at the carousel never executed (no
`NAC_TILE_APP_LAUNCH` until a manual retry) — the line collides with the async
`NAC_MOCK_*` tick output on the same console. The `NAC_MMS_*` lines above come
from a **manual retry** (`NAC_MMS_RETRY2_QUEUED`).

## What this run establishes

* The entry handshake can be accepted while the provider still reads `off`, and
  that gap is now closed by verifying every name (proven offline by test).
* Nothing about Media content: the provider declined, so there is no
  `NAC_MMS_MOCK_CALL` and no member list.

## Not claimed

* Provider owned / READY / call count — all zero, and meaningfully so: the
  provider was asked to start with `off`.
* Track rows. Even with the provider up, the Media track list is in-process CAS
  (`MMS_DB_*`); a D-Bus mock can only prove the source row and playback members.

## Evidence

```
console.log              full console (quotes above come from here)
console-no-show.log      witness's own dump
srcprobe-no-show.txt     source probe markers
summary.json             fail-closed summary
03-media-noshow.png      frame captured at the no-show point
```

`vehicle_tested=false`, `installable=false`.
