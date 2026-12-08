# Apps isolated rerun 1 — startup no-claim

The run used one gated `snapshot=on` guest (1 GiB, `NAC_RT_SMP=1`) and the
main worktree's existing initrd, SHA-256
`34ff324042d6f754e669ffce134b955c70b3feb69f339dc56edb6bd063dd45f6`.
The guest confirmed entry. Its console recorded:

```text
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=1320 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1793 lived=0 comm=UIFwkMasterProc
NAC_MASTER_START_FAILED attempts=2
```

The run was stopped at that point. There was no tile click or HOME dispatch.
On shutdown the in-flight pre-commit witness attempted to serialize a
`PosixPath` in its report; the console had already been copied. The committed
version writes the path as a string and stops when the guest reports terminal
master startup failure before the carousel.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
