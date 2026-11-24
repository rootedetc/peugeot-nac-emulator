# Orchestration — 2026-11-24

Scope: goal 1 first; vehicle_tested=false, installable=false. Guest boots require snapshot mode, one QEMU at a time; no firmware or persistent guest writes.

| Goal | Task | Owner | Status | Evidence / blocker |
|---|---|---|---|---|
| 1 | T0 Linux headless runner and synthetic NACF/NACI test | T0 agent; lead review | Host checks passed | 3 headless tests, including non-Darwin selection; real witness phase machines and boot unverified |
| 1 | Host test command | host-tests agent | Passed | `sh tools/check_host.sh`: multistream 50 assertions, tile router 42, 3 headless tests, py_compile and shell syntax; asset check nonfatal |
| 1 | Setup and release bundle | lead | Blocked | `sh tools/setup_remote.sh`: Zig download `curl: (56) CONNECT tunnel failed, response 403`; `sh tools/fetch_boot_bundle.sh`: GitHub API Forbidden; staged checker reports 11 missing inputs |
| 1 | Local QEMU | assets agent | Ready | `/workspace/qemu-local/root/usr/bin/qemu-system-arm --version`: QEMU 10.0.13; requires `LD_LIBRARY_PATH=/workspace/qemu-local/root/usr/lib/x86_64-linux-gnu`; data at `/workspace/qemu-local/root/usr/share/qemu` |
| 1 | Reproduce r24 | lead | Blocked | Missing boot bundle and prebuilt initrd; prior r24 evidence is historical, not a new boot. Historical T21 PASS is documented in notes but no separate captured witness log was found. |
| 1 | Six real apps, touch, status data, performance | lead | Blocked | Requires runnable real guest and per-tile console marker, PNG and captured witness PASS; no current claim of success |

Next: independently review T0 and run host tests; retry a boot only after assets and a QEMU binary are available. Preserve witness stdout alongside console and PNG for every new boot.

For a future boot, capture the host witness output with `tee` into the evidence directory in addition to the guest console and PNG; the current scripts print PASS but do not persist their stdout automatically.
| 1 | Host compositor performance probe | lead | No change retained | Synthetic 1920x720 compose benchmark varied (~4.5–6.4 ms/frame across runs); a memoryview row-copy experiment was not repeatably faster and was reverted. Guest click-to-frame/stream-stall measurements remain blocked on boot assets. |
