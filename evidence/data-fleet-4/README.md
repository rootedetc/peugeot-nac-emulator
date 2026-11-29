# data-fleet-4 — run 4: NO-CLAIM (QEMU never booted: park-probe port collision)

**Lane:** `zeron/fleet-data` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`), `NAC_RT_SMP=1`
**Verdict:** `no-claim`. This run produced **no guest at all**, so it says
nothing about Media or the provider. The `NAC_MMS_PROVIDER_ENV` datum was never
reached — the pending question from run 3 is still open.

## Command

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-4 --secs 900
```

## What happened

```
NAC combined: listening on 127.0.0.1:5555,...,5561   <- my listeners were fine
NAC instant release: QEMU user nic + hostfwd; probe host 127.0.0.1:5605 -> guest 10.0.2.15:5605
QEMU pid 92541; diagnostic lane
waiting for initramfs shell
[Errno 32] Broken pipe
```

`console.log` is **0 bytes** and QEMU's own stderr says exactly why:

```
qemu-system-arm: -nic user,model=imx.enet,hostfwd=tcp::5605-:10.0.2.15:5605:
  Could not set up host forwarding rule 'tcp::5605-:10.0.2.15:5605'
```

QEMU refused to start because the **instant-boot park/release probe port 5605**
was already bound. The witness then ended with
`reason=media_app_never_launched` (correct: nothing launched).

## Cause (measured)

`5605` was held by another lane's QEMU:

```
qemu-syst 87375  *:5605  (LISTEN)
  ↳ .../worktree/b7cbce/fleet-wireless/tools/stock_full_boot.py --evidence .../run-1
  ↳ .../tools/carplay-wireless-harness/run_harness.py
  ↳ gate slot 2 (/tmp/nac-qemu-gate.lock.slot2, pid 87352)
```

That lane holds **slot 2** but bound **5605**, which is *slot 1's* park-probe
port. Not touched: it is live and not mine.

**This is not a fault in this lane.** `tools/qemu_rt3.py` derives the probe
port correctly as `hmi + PARK_PROBE_OFFSET(50)` → slot 1 = 5605, slot 2 = 5705,
slot 3 = 5805, and `tools/qemu_slots.py::park_probe_port()` encodes the same
rule (`port_for('hmi', slot) + PARK_PROBE_OFFSET`), with a comment noting +50 was
chosen precisely so the probe never lands on the next slot's stream base. This
lane exported `NAC_RT_HMI_PORT=5555` via `qemu_slots.env_for_slot(1)`, so 5605
was the correct, slot-pinned value for slot 1.

**What I can and cannot claim about the other lane.** I observed its QEMU argv
carrying `hostfwd=tcp::5605-:10.0.2.15:5605` while it held slot 2, and its
process tree (`stock_full_boot.py` under `carplay-wireless-harness`). I did
**not** read that worktree's source (`fleet-wireless` is a different checkout;
this worktree's own `tools/stock_full_boot.py` contains no probe logic). So the
*mechanism* is inferred, not proven: something in that lane binds a
slot-1 probe port while running in slot 2.

Suggested shared fix, to be confirmed against that lane's source by whoever owns
it — the probe port should come from the shared map, never a literal:

```python
from qemu_slots import park_probe_port
port = park_probe_port(slot)     # 5605 / 5705 / 5805
```

## What is proved

Nothing about Media content. The only positive findings are infrastructure:
the slot-1 stream listeners bound correctly (`5555..5561`), and the witness
failed closed with an explicit reason instead of inventing a result.

## What is NOT proved

Everything the task asks about. Run 3's open question — whether the guest
launcher receives `NAC_TILE_MMS_MODE=mock` — is **still unanswered**, because no
guest shell ever ran in run 4.

## Next discriminating observation (run 5)

Unchanged from run 3, and it must actually boot:

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-5 --secs 900
```

Precondition to check first: nothing listening on **5605** (this lane's probe)
by a foreign QEMU, i.e. no other lane on a slot other than 1 while this runs.

`vehicle_tested=false`, `installable=false`.
