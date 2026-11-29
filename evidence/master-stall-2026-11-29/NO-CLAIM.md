# Master-init stall probe — 2026-11-29 (offline fixes, no successful boot yet)

`vehicle_tested=false`, `installable=false`.

Two granted slot-2 attempts aborted before QEMU ran. Both are kept as
evidence with their own NO-CLAIM, never counted as a pass.

| attempt | failure | cause | fix |
|---|---|---|---|
| `probe-a1-aborted/` | `[Errno 2] … run/console.log` | probe pre-created the run dir, then `qemu_rt3` could not create its own `console.log` | run dir created empty (no console.log) |
| (first slot-2 attempt, deleted) | same `[Errno 2]` | `qemu_rt3` sets the child QEMU's `TMPDIR` to `--run-dir`; QEMU aborted before its console file existed | run dir must exist and stay empty |
| (second slot-2 attempt, deleted) | QEMU: `Could not set up host forwarding rule 'tcp::5655'` | a sibling lane already listened on 5655; the probe used the default stream port | port derived from `NAC_QEMU_SLOT` (5555+100*(slot-1)), occupied port refused |
| `probe-a4-aborted/` | booted, ran the full 900 s window, no verdict, no dump | the probe polled its evidence file, which held qemu_rt3's own stdout (6 startup lines); the guest console lives in the private run dir | poll the run-dir console, copy it to `guest-console.log`, give the lane its own `lane-stdout.log`, refuse to reuse an evidence dir |
| `probe-a3-aborted/` | booted (guest confirmed the entry) but the probe stopped it after ~2 min | the probe's stop condition matched `NAC_MASTER_WAIT owned=1`, text that also rides on the console as `hmi-start.sh`/probe script content | stop only on a verdict line (`owned=[01] wait=<n>s attempt=` / `START_FAILED attempts=`), tested |

The probe's QEMU stderr is now copied into the evidence directory
(`_quote_qemu_error`) so an aborted lane always shows QEMU's own error line.

Port derivation (fleet brief 2026-11-29): slot 1 → 5555, slot 2 → 5655,
slot 3 → 5755; a caller-set `NAC_RT_PORT`/`NAC_RT_HMI_PORT`/
`NAC_RT_STREAM_PARK_PORT` wins, and with neither the probe refuses to guess.
Verified offline: 5555 / 5655 / 5755 / refuse / explicit wins.

Next discriminating observation: the same single boot under the multi-slot
gate (which must export `NAC_QEMU_SLOT`; this branch still carries the older
single-lock `tools/qemu_gate.sh`, so the slot must come from the lead's gate or
an explicit `NAC_RT_PORT`).

## probe-a6 (2026-11-29, slot 3) — NO-CLAIM for the master

Booted (handshake confirmed), guard verdict `NAC_MASTER_WAIT owned=0 wait=60s
attempt=1` → retry. The observers produced **nothing**: the lane sets
`NAC_RT_HMI_TAIL=0`, so the master's stderr never reaches the console, and
`NAC_MASTER_PRELOAD`/`NAC_MASTER_DUMP_ON_STALL` are not in qemu_rt3's
forwarded-env whitelist, so they never reached the guest. The crash reporter
named no pid. Details: `probe-a6/NO-CLAIM.md`.
