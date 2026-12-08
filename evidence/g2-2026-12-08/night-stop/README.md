# Overnight shutdown — interrupted G2 runs

On 2026-12-08 at about 22:08 local time, the three remaining wave-2 guests
were stopped with SIGTERM for the overnight shutdown. Their worktrees were
at `105f2245`. All three witnesses wrote `guest-exit` verdicts with zero
witness commands. These are interrupted runs, not app or HOME failures.

| Tile / slot | Guest progress before shutdown | Verdict |
|---|---|---|
| Media / 1 | `NAC_ROOTFS_OK`; master owned on attempt 1 (guest reported 18 s) | `guest-exit`; no tile or HOME result |
| Settings / 3 | `NAC_ROOTFS_OK`; master owned on attempt 1 (guest reported 11 s) | `guest-exit`; no tile or HOME result |
| Apps / 5 | `NAC_ROOTFS_OK`; master attempt 1 timed out; attempt 2 had started | `guest-exit`; no terminal startup result |

Each tile directory preserves the original verdict, serial console (gzip,
lossless) and QEMU stderr. Report paths inside the JSON are the original
run-host paths and have not been rewritten. `SHA256SUMS` verifies the
archived files. No further QEMU run was started for this handoff.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
