# HANDOVER DELTA — 2026-11-30 (vibe sandbox session, Debian 13, 5 vCPU / 6 GiB)

Session scope: bring a fresh sandbox up to a runnable gated lane, fix the B5
harness blocker, run the B1/B2/B8 runtime probes the board asked for, and
record honest no-claims where the sandbox cannot reach the verdict.
`vehicle_tested=false`, `installable=false`; every run `snapshot=on` through
`tools/qemu_gate.sh`; no QEMU left running; no gate lock left.

## 1. Sandbox bring-up recipe (works here; reusable)

1. **Assets:** `sh tools/fetch_boot_bundle.sh` (private `boot-assets` release,
   sha256-verified) + `sh tools/fetch_prebuilt_initrd.sh` + Zig from the same
   release — but extract the **whole** `zig-x86_64-linux-0.14.1/` tree to
   `tools/zig/` (binary + `lib/`), not just the `zig` binary: prepare_rt
   otherwise fails with "unable to find zig installation directory".
2. **QEMU (no root, no apt lists):** fetch apt lists without root:
   `apt-get -o Dir::Etc::sourcelist=/tmp/apt/etc/sources.list -o
   Dir::Etc::sourceparts=- -o Dir::State::Lists=/tmp/apt/lists -o
   Dir::Cache=/tmp/apt/cache -o APT::Get::List-Cleanup=0 update`
   (sources: `deb http://deb.debian.org/debian trixie main`). Then resolve
   `qemu-system-arm` (+ `qemu-utils` for `qemu-img`) over
   `dists/trixie/main/binary-amd64/Packages.gz` in python, download the
   `.deb`s, `dpkg-deb -x` into `~/.local/qemu`. Run with
   `NAC_QEMU=$HOME/.local/qemu/usr/bin/qemu-system-arm`,
   `LD_LIBRARY_PATH=$HOME/.local/qemu/usr/lib/x86_64-linux-gnu:$HOME/.local/qemu/usr/lib`,
   `PATH=$HOME/.local/qemu/usr/bin:$PATH`. Result: QEMU 10.0.13 + qemu-img.
   (`trixie-updates` has no `Packages.gz` at that path — trixie main only.)
3. **Guest libs the build needs that the bundle omits:** `prepare_rt.py` links
   against host copies under `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.
   The bundle ships libc/libdl/libdbus but NOT `libpthread.so.0`,
   `usr/lib/libpersistence_client_library.so.7`, `usr/bin/NavKitApp`,
   `usr/bin/GenKit`, the AppFwk domain libs, `libcas-mms.so`, the
   `usr/share/ovip/**` XML/JSON/CSV, `etc/mms.conf`, or the `ui/` QML tree.
   All are inside the ext4 `rootfs-sd.img` — dump them without mounting with
   `debugfs -R "dump /path /tmp/x" rootfs-sd.img` (symlink names: dump the
   real file, place it under the symlink name), and unpack
   `emulator-rt/guest/assets/ui-app-data-resource.tar.gz` into
   `firmware/w4-44.07.33.32/unpacked/ui/`. (`firmware/` is gitignored; this
   is staging, not committing firmware.)
4. **Build:** `NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py` → full guest
   runtime + both initrds. Watch for `emulator-rt/build/*.o` churn —
   `git checkout -- emulator-rt/build` before committing.
5. **Host checks:** `sh tools/check_host.sh` → 687 tests, **685 pass**; the
   only 2 failures are `test_fidelity_diff` reference tests, which need macOS
   `sips` to decode the private JPEG photos (a Pillow `sips` shim decodes
   differently, so the byte-reproducible pin fails — environment-limited,
   passes on the owner Mac; revert `tools/fidelity_reference.json` +
   `notes/fidelity-diff-2026-11-29.md` after any local run, they get rewritten).

## 2. Code/board changes this session (all on main)

- `d384733` **B5 harness fix:** `NAC_RT_NAV_FDT*` added to `DIAG_ENV_PREFIXES`
  in `tools/qemu_rt3.py`, so the nav FDT boot's guest entry line no longer
  exceeds the 1015-byte serial cap (the 23:17 run aborted pre-QEMU at 1036
  bytes). Verified: with the FDT keys the entry line is 845 bytes and the
  preamble exports land; `tests.test_diag_env` + `test_nav_fdt_fixture` OK,
  `tools/nav_fdt_fixture.py --check` PASS.
- `7ace68c` board claims (B1/B2/B5 by vibe-sbx) + updated B1/B2/B5/B8 rows
  after the runs below.

## 3. Runtime runs this session (all gated, slot 1, all no-claim)

| run | config | outcome |
|---|---|---|
| `evidence/apps-2026-11-29/home-sbx-probe1` | SMP=1, apps tile, `SIX_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=1` | B8: `NAC_MASTER_START_FAILED attempts=2`, never owned; shim loaded (`NAC_HOME_TRACE loaded=1` in 5 pids); B1 probes never fired |
| `evidence/apps-2026-11-29/home-sbx-probe2` (+`-attempt2`) | SMP=2, same env | both attempts no_master within 120 s window, but attempt 1 did reach `NAC_RT_COMBINED_CAROUSEL_READY` **after** the guard gave up; no tile, no HOME |
| `evidence/apps-2026-11-29/home-sbx-probe3` | SMP=2, `SIX_PREFLIGHT_WAIT=900 SIX_BOOT_RETRIES=2` | `SIX PREFLIGHT DEADLINE after 900s (probes=77, no OWNED)`; carousel ready again; B1/B2 unobserved |
| `evidence/master-stall-2026-11-29/probe-sbx-a1` | `tools/master_stall_probe.py --alternative A --timeout 2400`, SMP=2 | `master_owned_attempt1=false`, **no `RequestName` from the master at all**, `NAC_MASTER_SVC_WAIT missing= com.ovip.afw.ProfileManagement com.ovip.afwk.ResourcesResetManager com.contiautomotive.sensor`; no SIGUSR1 dump markers (stall is before RequestName) |

**Sandbox B8 finding:** on this Debian 13 sandbox (QEMU 10.0.13, SMP=1 and
SMP=2, 4 combined boots + the stall probe) the master process starts but
never owns `org.ovip.uifwk` and never reaches its own D-Bus `RequestName`,
while the HMI still renders the carousel. All master-dependent lanes (B1/B2
HOME probe, B5 nav FDT boot, tile app show) are therefore **blocked on this
host**, not disproven. The exact B1/B2 command is in
`evidence/apps-2026-11-29/home-sbx-probe1/NO-CLAIM.md` — rerun it on the
owner Mac (master owns in 28-35 s) to decide B1/B2; same for the nav FDT
boot (`/tmp/run_navfdt.sh` recipe: `SIX_TILES=nav NAC_RT_NAV_FDT=1`).

## 4. Traps hit (so the next agent doesn't repeat them)

- `pkill -f master_stall_probe` kills your own shell (the pattern matches the
  invoking command line) — use exact pids.
- `master_stall_probe.py` needs `NAC_RT_PORT` or `NAC_QEMU_SLOT` set (with
  `NAC_QEMU_SLOTS=1` the gate does not export a slot number): set
  `NAC_RT_PORT=5555 NAC_QEMU_SLOT=1`.
- SMP=2 on this host: no RCU stalls, boot ~245 s to carousel, but master still
  never owns. SMP=1: clean but very slow. Neither fixes B8 here.
- The fidelity `--reference`/`--check` runs rewrite
  `tools/fidelity_reference.json` + `notes/fidelity-diff-2026-11-29.md` —
  always `git checkout --` them after a local run on Linux.

## 5. Next for the owner-Mac / master-owning host

1. B1/B2: run the probe1 command verbatim → `NAC_HOME_PROBE flag/line`
   returns + `filter_ret` + `runup_cleared` decide both in one boot.
2. B5: nav boot with `NAC_RT_NAV_FDT=1` (entry line now fits) → three-outcome
   readout (A `Open : file … does not exist` / B `No device code!` / C parsed).
3. B8 on the sandbox: why do ProfileManagement / ResourcesResetManager /
   sensor never own their names here (`NAC_MASTER_SVC_WAIT missing=` vs the
   owner Mac) — likely mock-service death under TCG; compare
   `NAC_RT_SERVICE_HOOK`/mock logs between hosts.

## 6. Follow-up in the same session: B8 attribution boot (probe-sbx-b8diag)

Drove a raw diagnostic lane (`qemu_rt3.py --run-dir /tmp/nac-b8diag
--console-commands`, combined mode, SMP=2, `NAC_RT_HMI_TAIL=1`) and dumped the
stalled master through the `extra.cmd` mailbox after `NAC_MASTER_START_FAILED`
(scripts committed in the evidence dir). Findings (verbatim markers in
`evidence/master-stall-2026-11-29/probe-sbx-b8diag/console.log`, analysis in
its `NOTES.md`):

- Master process starts (fake-unit ok), its stderr ends after opening
  `resource-table-cfg.itz` + `wt.itz`(+journal) + the `shared_public` dir —
  **no `RequestName` for `org.ovip.uifwk` ever happens**; while stalled it is
  `S (sleeping)` with threads in `poll_schedule_timeout`/`futex`/`pipe_wait`,
  and the process is gone by a later dump. Not a crash at startup — a block in
  AFW init, then exit.
- Bus at stall time HAS ProfileManagement, sensor(s), AEC, NSM, NSC, carinfo,
  WIFI.MgrService, `org.ovip.uifwk.hmilc`; only `ResourcesResetManager` was
  missing at `NAC_MASTER_SVC_WAIT` (it is not started by any lane script).
- AEC `onRegisterApplication` calls are seen; regreply answers some
  (`seen=8 answered=5`).

Conclusion: on this sandbox B8 is a deterministic block before RequestName;
master-dependent lanes (B1/B2/B5) stay pending here and are staged for the
owner Mac. Extra.cmd mailbox driving pattern (write whole file, new mtime =
one command, keep lines short) works well for ad-hoc guest dumps — reuse it.

## 7. B7 instant-boot lane on the sandbox (create + smoke + 2 resumes)

Commands in `evidence/instant-boot-2026-11-28/run_ib_*.sh`, results in
`SBX-2026-11-30-NOTES.md` + `instant-{smoke,create,resume}-sbx-*.json` there.
- create/smoke: carousel ~123 s at SMP=2, savevm 3.3-4.7 s (392 MiB valid
  VMState), loadvm <1 s, VM running after — mechanics solid on this host.
- Both resumes: probe port 5605 **ACCEPTED on retry attempt 2** (~0.52 s) —
  the release transport works. But restored console is 0 bytes, no
  `NAC_RT_STREAM_CONNECTED`, no fresh frame → `release_claim: unreleased`.
  Guest-side `NAC_RT_STREAM_PARK_RELEASE` goes to the dead UART, so whether
  the accepted probe really releases the park is unobservable from the
  console. Next: bridge writes park/release markers into the stream
  protocol (survives loadvm), then re-run one resume.
- `--mode check` compares the pinned profile: create at SMP=2/HMI_TAIL=1
  fails the SMP=4/HMI_TAIL=0 pin — expected; resume tolerates it.

## 8. B3 status-line readout attempt on the sandbox (sbx-b3diag)

Raw combined-lane boot with `NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1
NAC_RT_MOCK_VERBOSE=1 NAC_MOCK_VEHICLE_SIGNALS=736=9` (command in
`evidence/statusline-2026-11-30/sbx-b3diag/run_b3.sh`, console + NOTES
there). Findings: mock vehicle emits all four carinfo signals; the real
CarInfo (pid file written, `SIDEBAR_SERVICES_STARTED carinfo=1`) **exits at
startup** on this host (0-byte log, `pidof` empty) — same B8-class host
issue as the master; combined HMI logs only `TIMEGROUP_PROBE
step=availability_signal`, no DateTime slot lines; `736=9` yields no
`format: 9`. B3's discriminator needs the real CarInfo alive → stock lane /
owner Mac. Board B3 row updated.
