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

### Continuation — host input delivery

- Git release listing via `gh api repos/rootedetc/peugeot-nac-emulator/releases` returned `Forbidden`; Git could read branch `work`. The original checkout's `.git` is read-only in this environment, so a fresh checkout was used. The previously recorded `/workspace/qemu-local/root/usr/bin/qemu-system-arm` is absent here. The staged asset check still reports 11 missing inputs. No guest was started.
- Host investigation reproduced a disconnected viewer rejecting both NACI events while the wrapper nevertheless called the tile router, which wrote a launch command. The router now receives the queue result, clears incomplete gestures on rejection, and requires an accepted press before a release can launch. This only establishes that events were queued, not that the guest received or processed them. Host regression tests cover rejection and stale presses; real touch and app behavior still require a guest witness.
- Continue with the six-tile plan after obtaining authorized access to the private boot bundle and a QEMU installation. Capture the guest console, relevant PNGs and witness stdout; do not infer an app opening from a launch command.

`vehicle_tested=false`, `installable=false`.
