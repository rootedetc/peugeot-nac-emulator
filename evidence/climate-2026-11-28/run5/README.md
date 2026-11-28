# run5 (second attempt) — no claim: killed from outside while booting

The entry-line overflow was fixed and verified: `guest entry: attempt 1/3:
guest confirmed the entry (NAC_ROOTFS_OK) after 1011 bytes`.

The boot then reached `NAC_RT_COMBINED_CAROUSEL_READY` (console line 2192), the
witness issued the tile start, and QEMU was terminated by an external SIGTERM:

    qemu-system-arm: terminating on signal 15 from pid 211 (<unknown process>)

At that moment a QEMU from the `falcon-instant` worktree was starting outside
the gate (`/tmp/nac-visible-0nzxpv46`, started 11:08PM, no `/tmp/nac-qemu-gate.lock`).
No `NAC_TILE_*` marker was produced, so there is no climate observation here.

Not a climate result; re-run when the gate is held by one lane only.
