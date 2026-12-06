# run3 — NO-CLAIM (B8: master never owned, both boots)

**Run:** 2026-12-06 W1, host_class=owner-mac qemu=11.1.4 **slot=2**
**Command:**
`NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 SIX_TILES=apps SIX_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_SSW=1,0x24,5 SIX_BOOT_RETRIES=2 SIX_EVIDENCE=$PWD/evidence/home-2026-12-06/orch-home12-run3 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py`

`NAC_HOME_PROBE` intentionally off (single stock dispatch test).

## Result: no-claim, B8 master stall on both boots

- Attempt 1 (`orch-home12-run3/`): `SIX PREFLIGHT DEADLINE after 120s (probes=9, no OWNED)`, `boot_time_s=198.9`, `master_owned=False`. No click, no app, no HOME command.
- Attempt 2 (`orch-home12-run3-attempt2/`): `SIX PREFLIGHT DEADLINE after 120s (probes=9, no OWNED)`, `boot_time_s=194.6`, `master_owned=False`. No click.
- Both `summary.json`: `no_claim=true`, `tag=no-master`, `open=false`.

Nothing about HOME was exercised: no `sgnInputCmdReceived` dispatch, no
`SIX_HMI_HOME_COUNT`, and no `NAC_RT_COMBINED_EXIT=139` (the HMI crash leg was
never reached). The previous run2 verdict (`B1-B2-VERDICT.md`) stands unchanged.

## Rebuild not done

The GO allowed one `prepare_rt` rebuild only if the HMI still exited 139 after a
single stock dispatch. That condition was not met (no master, no dispatch), so
the runtime and the HMI crash reporter are unchanged.

## Cap / next observation

This is the second consecutive B8 no-claim boot pair for this lane (run1
attempt 1 was the first). Per the CEO cap (2 consecutive), the slot banks back
to the critical path and this lane does not take another B8 retry.

Next observation when granted a slot: first boot must own `org.ovip.uifwk`;
then the probe-off single-dispatch test is read from
`SIX_HMI_BASE_COUNT` → `SIX_HMI_HOME_COUNT` and the fresh carousel frame. If
that dispatch still kills the HMI (`NAC_RT_COMBINED_EXIT=139`, no
`SIX_HMI_HOME_COUNT` delta), do the one allowed `prepare_rt` rebuild to preload
the crash reporter into the combined HMI and read `NAC_RT_CRASH sig=11 pc=…
lr=…`; that names the failing function (D-Bus proxy `sgnInputCmdReceived` /
`CCarouselHandler::sltInputCommandReceived` / `requestShow`).

`vehicle_tested=false`, `installable=false`.
