# Media tile end-to-end acceptance — portfolio result (2026-12-06)

**Branch:** `zeron/orch-app-media` · **worktree:** `orch-app-media`
**Baseline:** startup variant A (`NAC_RT_AFW_NATIVE=1`, rebuilt shim
`d0245bdd…`) · light guest under contention (`NAC_RT_MEM=512M`,
`NAC_RT_SMP=1`) · gated runs only, slot pin 1, released after each run.
**Honesty:** `vehicle_tested=false`, `installable=false`.

## Label: NO-CLAIM for the full target; two of the three legs are proven

| Target leg | Result | Evidence |
|---|---|---|
| Real Media open frame | **PASS** (4/4 runs) | `01-media-open.png` in run1–run4: 1920x720 shipped MediaApp stream, 10712 px, bridge+GL-swap+stream markers |
| Realistic data through stock interfaces | **NO-CLAIM** | fixture reaches the shipped reader path (`/var/lib/mms/jukebox.db`, 7 rows, sha `3d22fde6…`), but the shipped app does not open it at launch; SOURCES click did not redraw and no `ListDevices`/CAS open was observed |
| Counted stock HOME return | **NO-CLAIM** | full shipped filter chain now passes (`filter_ret cmd=5 flag=1 ret=1`) and the stock `sgnInputCmdReceived` is emitted, but the HMI exits 139 before a counted carousel `requestShow` |

## What the four gated runs established

1. **run1** — variant A reproduced; media open frame; found the host→guest
   forwarding gap for the CAS/stat-spy knobs, and that the broker 4-byte HOME
   command is rejected by `triggerFilters`.
2. **run2** — fixture staged at the real path; the labelled vehicle-frame
   driver reached `triggerCommand`; SSW was still mismatched (frame bytes
   `00 01 00 24 01`); stat-spy flooding evicted the bridge marker.
3. **run3** — observation-only per-filter logging named the vetoing filter:
   `faceplate=1`, `ssw=0`; the shipped getters pin the line fields
   (`getHnetFlux` +8 = 0x24, `getPressType` +0xc = 5). SOURCES click inert.
4. **run4** — corrected frame `0f 01 24 05 01`: all five filters return 1,
   the stock signal is emitted, then `NAC_RT_COMBINED_EXIT=139` with no
   counted carousel show; the crash PC was not captured because
   `NAC_RT_CRASH_PRELOAD` was not forwarded (fixed offline after the run).

## Next discriminator (single observation)

Re-run the same media/HOME lane with the now-forwarded
`NAC_RT_CRASH_PRELOAD=1` and capture `NAC_RT_CRASH sig=11 comm=… pid=… tid=…
pc=… lr=… fault=…` for the HMI. That tells whether the post-emit 139 is in
QtDBus delivery/demarshal, the client slot, or the carousel slot before
`requestShow`, and whether the duplicate `force_input`/signal is the trigger.

Data path next: prove a click reaches the shipped MediaApp (its own input
trace), then select the source; the CAS DB is already staged and its rows are
not the blocker.

## Artifacts

`run1/` … `run4/`: summary.json, PNG/PPM frames, console logs, per-run
VERDICT.md. `NAC_MEDIA_CAS_FIXTURE_PACKED` and the fixture manifest pin the
data bytes; every frame has a raw-RGB sha256 and stream/sequence.

`vehicle_tested=false`; `installable=false`.

---

## Later per-app acceptance run — `media2-run1` (branch `zeron/orch-app-media2`)

One gated boot on the merged media lane with the AFW-native baseline and the
single-dispatch HOME path. Result: **startup + Media open frame PASS; data and
counted HOME NO-CLAIM.** See `media2-run1/VERDICT.md` for the full readout and
the two next discriminators. New facts from that run:

* AFW-native 8/8 extensions loaded and master owned on attempt 1 (`wait=35s`).
* The stock provider path was exercised: **8** real
  `com.contiautomotive.Multimedia.Manager.ListDevices` calls were answered with
  the fixture `a(ssssiu)` device; the in-process CAS reader was still never
  opened (no rows).
* The real `/dev/vuc_key` node loaded (`insmod rc=0`, master held `fd=1`) and
  the 5-byte frame wrote `rc=0`, but the stock `trigger_command`/filter/emit
  chain did **not** run and the counted carousel `requestShow` stayed flat
  (`1 → 1`); the HMI did not crash. A successful node write is not delivery.

