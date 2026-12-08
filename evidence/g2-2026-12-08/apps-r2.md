# Apps isolated rerun 2 — interrupted before ownership verdict

The run used commit `a0b5c16c` in a separate worktree, one gated
`snapshot=on` guest (1 GiB, `NAC_RT_SMP=1`), and the previous Apps batch
initrd, SHA-256 `b36805ed533679c17c26fb9ac605c21bf2eee0427694f64f895cce0b38593e6f`.

The guest emitted `NAC_ROOTFS_OK`, `NAC_MASTER_PROBE` and
`NAC_MASTER_START attempt=1`. It emitted neither `NAC_MASTER_WAIT` nor
`NAC_RT_COMBINED_CAROUSEL_READY` before QEMU received SIGTERM from PID 16609.
The source process had already exited when checked; the cause of the signal
is unverified. The witness wrote `guest-exit`, `sent_commands=0`, with no
open or HOME claim. This attempt does not measure startup reliability.

Run host artifacts: `/tmp/g2-apps-r2.T4we7Y/` (verdict and console);
`/tmp/nac-visible-bbqcwr41/qemu-stderr.log` (signal).

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
