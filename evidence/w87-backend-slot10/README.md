# W87 lifecycle witness, 2026-12-16

Run from the worktree root with an unused output path exported as `out`
and `sh evidence/w87-backend-slot10/run.sh`. The launcher selects the
gate. See argv for live snapshot mode and witness/result.json for integrity,
P0 verdict and descendant cleanup. See notes/STATUS-2026-12-14.md for
interpretation. vehicle_tested=false, installable=false.

Offline validation used NAC_ASSETS=/Users/marko/Documents/peugeot python3
-m unittest tools.test_native_home_trace. Five tests passed. The pinned
ARM image opcodes, page digests, producer tag order and ProductLcSession
literal are checked. The trace is diagnostic only and never sets a verdict.

Earlier local iterations w87-producer-slot8 (36 sites) and w87-context-slot8
(40 sites) retain their raw logs in this worktree. The former logged opcode
collisions individually. The latter rejected interior sites when QEMU
reported block start. Use the 50-site slot 10 run for conclusions.
