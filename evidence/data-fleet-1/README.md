# data-fleet-1 — run 1: NO-CLAIM (environment conflict, not a data result)

**Lane:** `zeron/fleet-data` · **Task:** Media content provider through the stock chain
**Date:** 2026-11-29 · **Slot:** 3-slot policy, `NAC_QEMU_SLOT_PREF=1`, `NAC_RT_SMP=1`
**Verdict:** `no-claim` — **the witness never reached the guest.** No frame, no
provider markers. This record exists so the failure is not mistaken for a
negative data result.

## Command

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-1 --secs 900
```

## What happened

| step | result |
|---|---|
| gate | `qemu-gate: acquired slot 1 (pid 10523)` — slot acquisition worked |
| port derivation | `MMS PORTS slot=1 base=5555 ports=5555-5561` — correct for slot 1 |
| host build | OK, including `libNacMmsMock built: …/libNacMmsMock.so 7452 bytes` and `packed … rt.cpio.gz: 49,646,461 bytes` |
| viewer bind | **`[Errno 48] Address already in use; logs in /tmp/nac-visible-x_zuieaq`** |
| exit | `EXIT=1` |

No QEMU was left running by this lane; the gate released slot 1.

## Cause (measured, not guessed)

Ports 5555 and 5556 were already bound by **another lane's live witness**:

```
COMMAND   PID   USER   FD   TYPE    NODE NAME
Python    5173  marko  3u   IPv4    TCP 127.0.0.1:5555 (LISTEN)
Python    5173  marko  4u   IPv4    TCP 127.0.0.1:5556 (LISTEN)
  ↳ /opt/homebrew/.../Python -u tools/carplay_combined_witness.py
  ↳ parent: sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py
```

`/tmp/nac-qemu-gate.lock` (the **legacy single lock**) was held by that lane.
It therefore ran on the historic single-slot path and took the default port
base 5555 — it did not reserve a numbered gate slot, so the slot registry had
no way to know 5555 was taken.

**This is a policy gap in the new 3-slot model, not a fault in this lane:** the
multi-slot gate serialises QEMUs by *slot*, but a lane still using the legacy
single lock gets no slot number and no port offset, so its default 5555 base
collides with whoever else assumes slot 1. The net effect was briefly more
QEMUs than the host was told about (`qemu-system-arm` count 2 while only one
numbered slot was held).

The other lane's process was left untouched (it is live, and not mine to kill).

## Discriminating observation for run 2

The witness fails at bind, before boot, so it costs ~90 s to find out. To make
the retry deterministic instead of hopeful, the next run:

1. waits until nothing is listening on the chosen base (or picks a slot whose
   base is provably free), and
2. re-checks after the bind, so "bound by a foreign lane" can never be reported
   as a data result.

Next command (slot 2, whose 5655 base was observed free):

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_SMP=1 NAC_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-2 --secs 900
```

`vehicle_tested=false`, `installable=false`.
