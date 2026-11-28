# HANDOVER DELTA — 2026-11-28 (vibe-sandbox-2, Debian 13 cloud sandbox)

Session scope: re-establish a runnable emulator lane in a fresh cloud sandbox
(no firmware staged, no QEMU, no Zig), then push the open runtime tasks
(stock-lane recheck, six-tile witness, apps/nav) as far as the host allows.

## Environment bring-up (works, reusable for the next sandbox agent)

1. **Assets:** `gh` was authenticated as `rootedetc`;
   `sh tools/fetch_boot_bundle.sh` staged the full required set
   (rootfs-sd.img, zImage, DTBs, initramfs, ubifs subset, tars) — only Zig
   was missing from `check_assets.py --staged`.
2. **Zig 0.14.1:** release asset `zig-x86_64-linux-0.14.1.tar.xz`; this
   sandbox has no `xz` binary and no root, so extract with
   `python3 -c "import lzma,tarfile,sys; tarfile.open(fileobj=lzma.open(sys.argv[1]), mode='r|').extractall(sys.argv[2])"`
   into `tools/zig/`.
3. **QEMU (no apt lists, no root):** parse the Debian `Packages` index from
   `http://deb.debian.org/debian/dists/<suite>/main/binary-amd64/Packages.gz`
   with python, download the `.deb`s, `dpkg-deb -x` them into a private
   prefix, set `NAC_QEMU=<prefix>/usr/bin/qemu-system-arm` and
   `LD_LIBRARY_PATH=<prefix>/usr/lib/x86_64-linux-gnu:<prefix>/usr/lib`.
   - `~/.local/qemu`  = Debian trixie **QEMU 10.0.13** (needed extra libs:
     libcapstone5, libpmem1, librdmacm1t64, libibverbs1, libbpf1, libndctl6,
     libdaxctl1, libnl-3-200, libnl-route-3-200, libelf1t64, libkmod2)
   - `~/.local/qemu72` = Debian bookworm **QEMU 7.2.22** (same version as the
     recorded cloud PASS runs; needed bookworm's libcapstone4 + libfuse3-3
     plus the trixie lib tree on `LD_LIBRARY_PATH`)
4. **Runtime:** `NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py` built the
   full guest runtime (bridge 88 016 B, full build) and both initrds.
   `sh tools/check_host.sh` PASSES (only the `emulator-rt/build/bridge.o`
   build artifact gets touched by builds — restore it, never commit it).

## Verified this session (all committed with evidence)

- **D0-class boot on this small sandbox:** `tools/bench_boot.py --label
  sbx-q10 --env NAC_RT_SMP=4` → carousel `NAC_RT_COMBINED_CAROUSEL_READY` at
  **107.9 s**, all 7 markers, no manual guest commands
  (`evidence/boot-bench/sbx-q10.json` + notes).
- **Stock lane on this sandbox:** 3 runs, all **PARTIAL** (never PASS):
  `HMIInternalApplication` is aborted by a timed-out job ~140 s after Xvfb
  becomes ready (Xvfb itself at ~1573 guest s — ~19× slower guest userspace
  than the owner Mac), stream never connects, 3–5 failed units
  (`evidence/p0-stock-sbx{1,2,3}/NOTES.md`). The P0 PASS evidence remains the
  owner-Mac `p0-stock-mac7`. The abort is delivered as SIGABRT through the
  stock crashDump flow (`wd_trigger@<pid>`); the stock crash tars contain only
  `core.lz4` + `AdditionalInfo.tar.gz`, no text backtrace.
- **Six-tile witness at `NAC_RT_SMP=4`:** fails on this host with BOTH
  Debian QEMU 10.0.13 and 7.2.22, in the same way: rotating
  `rcu_preempt` stalls across the 4 vCPUs + every tile app aborting
  `rc=134` with the identical bridge signature
  (`NAC_RT_PBUFFER_CREATED` → `NAC_QT_NATIVE_INTERFACE_FALLBACK` → `Aborted`).
  Runs: `evidence/w6-sbx1` (QEMU 10, phone tile did open 11 904 px),
  `evidence/w6-sbx3` (QEMU 7.2, no tile open). Both are labelled no-claim;
  they match the previously recorded "4-CPU failed / 1-CPU clean" pattern,
  now shown to be QEMU-version-independent on Debian builds.
- `NAC_RT_SMP=1` boots without a single RCU warning on this host but the
  lane is ~10× slower; patient run `evidence/w6-sbx4` (QEMU 7.2.22) was
  still in progress when this delta was written.

## Code changes (small, committed, host checks pass)

- `emulator-rt/guest/stock-overlay/crash-extract.sh`: also glob
  `/tmp/crash_reports/*.tar` (the stock reporter writes the top level, not
  `tmp/`) — previously the extractor printed nothing.
- `emulator-rt/guest/stock-overlay/app-watch.sh` + `nac-app-watch.service`:
  new opt-in (`NAC_FULLOS_APP_WATCH=1` at image build) HMI app sampler
  (state/utime/wchan/fds per interval to the console) for the slow-host
  stock lane. Default image unchanged.

## Next steps for the local/owner agent

1. Let the patient `NAC_RT_SMP=1` six-tile run finish or re-run it on the
   owner Mac (where `NAC_RT_SMP=4` boots clean) — the apps/nav acceptance
   runs (T-APPS-1, T-NAV-1) need a host without the MTTCG stall pattern.
2. If a sandbox must be used: prefer `NAC_RT_SMP=1` + generous timeouts, or
   a from-source QEMU 7.2.22 (the Debian build was not the differentiator,
   but from-source is what the historical PASS runs used).
3. Stock lane on a slow host: use `NAC_FULLOS_APP_WATCH=1
   NAC_FULLOS_APP_WATCH_BUDGET=7200 tools/stock_full_boot.py --with-display
   --frame-wait 3600` to capture the app's state when the abort fires; the
   open question is which timer aborts the app ~140 s after Xvfb READY
   (our drop-ins set 3600 s start / 1800 s watchdog, so the killer is
   likely framework-internal, e.g. AEC/AFW app-start timeout).
4. `tools/stock_full_boot.py` report fires `report-done` ~5 min in and the
   host then stops QEMU; for slow hosts pass a large `--frame-wait`.

## Honesty

`vehicle_tested=false`, `installable=false`, snapshot=on for every run; no
QEMU left running; all failed/stalled runs are committed as labelled
no-claim evidence, never counted as pass/fail of the lane itself.
