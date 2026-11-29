# probe-a4 — NO-CLAIM (booted; the probe read the wrong console and ran to timeout)

Path of record: `evidence/master-stall-2026-11-29/probe-a4-aborted/`
(this directory was named `probe-a4` during the run and renamed right after;
the leader's listing at 22:48 pointed at the old name).

| fact | value |
|---|---|
| slot / port | 3 / 5755 (`NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=3`, SMP=1) |
| did it boot? | **yes** — `guest entry: attempt 1/3: guest confirmed the entry (NAC_ROOTFS_OK) after 548 bytes` |
| stop line | none — the probe ran its full 900 s window and stopped on its own timeout |
| verdict line | none (`master_wait: []`) |
| dump | none (`dump_markers: []`) |
| master owned? | unknown (`master_owned_attempt1: null`) |

Cause of the missing verdict: the probe polled its *evidence* file as the
console, but that file received **qemu_rt3's own stdout** (six startup lines,
written 22:41); the guest console lives in qemu_rt3's private run dir. So the
verdict regex had nothing to match and the dump path never ran.

Evidence in this directory:
- `qemu_rt3-stdout.log` (458 B, 22:41) — what the probe was reading. Notice its
  first line: `Console: …/run/console.log`.
- `probe.json` (22:48) — the timeout result.

Fixes (commit a1c933b + this one): the probe polls the run-dir guest console,
copies it to `<evidence>/guest-console.log`, gives qemu_rt3's own output its
own `lane-stdout.log`, prints qemu_rt3's last 12 lines on exit, and refuses to
reuse an evidence directory. Nothing about the stall is concluded.

`vehicle_tested=false`, `installable=false`.
