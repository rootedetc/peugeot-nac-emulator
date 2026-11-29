# data-fleet-5 — run 5: NO-CLAIM (stopped at owner wrap-up; boot stage only)

**Lane:** `zeron/fleet-data` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`), `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`
**Verdict:** `no-claim`. Stopped deliberately under the owner's wrap-up order
("stop after your current run; if it is long, keep it only if it ends within 10
minutes"). This run was ~18 minutes and had just begun, so it was terminated at
the **boot stage** and claims nothing.

## Stage reached (from /tmp/data-fleet-5.out)

```
NAC combined: listening on 127.0.0.1:5555,...,5561 streams=[hmi, media, ...]
NAC instant release: QEMU user nic + hostfwd; probe host 127.0.0.1:5605 -> ...
MMS VIEWER_START mode=mock
QEMU pid 7299; diagnostic lane
Console: /tmp/nac-visible-nvgw_xkl/console.log
QMP:    /tmp/nac-visible-nvgw_xkl/qmp.sock
waiting for initramfs shell        <-- stopped here
```

The guest never reached the initramfs shell, so **no console, no carousel, no
tile start, and no `NAC_MMS_PROVIDER_ENV` line** were produced. The open question
carried since run 3 (`mode=mock` vs `mode=unset`) is therefore **still open**.

The run was terminated with SIGTERM (exit 143). No evidence files were written
by the witness itself; only this note and the host log.

## What this run does establish

* The `NAC_RT_STREAM_PARK=0` path behaves as intended at argv level: QEMU started
  with the park hostfwd text present in the *lane banner* but no 5605 collision
  occurred (the port was free and no other lane used it). The definitive check
  for the collision fix remains a completed boot.
* Infra only. Nothing about Media content or the provider.

## Housekeeping at wrap-up

* Slot 1 released; no slot lock owned by this lane remains.
* The only `qemu-system-arm` still running belongs to the **master-stall lane**
  (`fleet2-master-stall/.../master_stall_probe.py --alternative A`, gate slot 3)
  and was left untouched.
* Everything in this branch is committed and pushed.

## Next command for the morning

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-data
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-6 --secs 900
```

Read `NAC_MMS_PROVIDER_ENV mode=` first, then the `NAC_MMS_MOCK_CALL member=`
lines. Precondition: nothing listening on 5555–5561 or 5605.

`vehicle_tested=false`, `installable=false`.
