# Instant boot (QEMU savevm/loadvm) — 2026-11-28

Lane: `zeron/falcon-instant`. Goal: make the NAC emulator usable in <30 s by
resuming a real QEMU internal snapshot instead of cold-booting under TCG
(baseline 63.0–66.6 s, see `notes/boot-2026-11-28.md`; no knob beat it).

Everything below is a **real QEMU suspend/resume**: the guest RAM/device state
is saved by QMP `savevm` into a qcow2 overlay and restored by `-loadvm`. No
frame, boot stage or marker is faked; the firmware base image is never written.

`vehicle_tested=false`, `installable=false`.

## How it works

* Base SD image stays read-only: `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img`
  is only ever a **backing file** (QEMU opens backing files read-only) or opened
  with `snapshot=on` on the cold path.
* Persistent overlay `emulator-rt/images/nac-instant.qcow2` (gitignored via
  `emulator-rt/images/`) holds all guest writes **and** the internal snapshot:
  `qemu-img create -f qcow2 -b <rootfs-sd.img> -F raw emulator-rt/images/nac-instant.qcow2`
* `tools/qemu_rt3.py` host knobs (never forwarded into the guest env):
  * `NAC_RT_DISK_OVERLAY=<qcow2>` — SD slot boots from the overlay (no `snapshot=on`);
  * `NAC_RT_LOADVM=<tag>` — appends `-loadvm <tag>`.
  Both are validated before the workspace lock is taken (repo-internal path,
  `.qcow2` suffix, not under `firmware/`, existing file, tag charset).
* `tools/qmp_client.py` — minimal QMP unix-socket client. `savevm` goes through
  `human-monitor-command` so a device that blocks snapshotting reports its
  exact error text (`QmpError.desc`), e.g. `Device 'sd-card' does not support savevm`.
* `tools/instant_boot.py --mode cold|create|resume` owns the QEMU gate itself
  (`bench_boot.acquire_gate`, stale-lock handling included; gate wait is
  recorded separately in the evidence and is NOT part of the measured boot).
  * `create`: combined lane on the overlay, waits for
    `NAC_RT_COMBINED_CAROUSEL_READY` **plus** a real non-black 1920x720 HMI
    frame, settles 3 s, then QMP `savevm nacready`, verifies via
    `info snapshots` and `qemu-img snapshot -l`, records the base image sha256
    before/after (proof the base is untouched), exits.
  * `resume`: same overlay with `-loadvm nacready`; measures **QEMU start →
    first real carousel frame**, then proves the restored guest is interactive:
    Media tile click at `whd_center('media')` through the real NACI path (real
    HMI reaction + host tile router starts the shipped MediaApp), requires a
    real app-stream frame (nonblack ≥ 8000, sha256 recorded), then a sidebar
    HOME click (120,150) with the guest-observed proof: a NEW
    `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` after the
    pre-click console baseline (same pattern as `tools/six_tile_witness.py`).
* `run-real.sh --snapshot` = automated create; `run-real.sh --resume` =
  interactive boot from the snapshot (falls back with an error if the tag is
  missing; cold path unchanged: `./run-real.sh`).

## Why the streams survive the resume

The guest `nac_stream_bridge.c` reconnects its TCP stream after a socket goes
stale (`stream_connect` retry loop, `NAC_RT_STREAM_LOST` marker, cached-frame
resend so the host re-gets the last frame). After `-loadvm` the guest's old
TCP connections are dead (QEMU restores no socket state), the bridge notices
and reconnects; the host viewer accepts the new connection as a new generation
(`frame_generation == generation` guard in `tools/rt_viewer.py`). The resume
evidence records `NAC_RT_STREAM_CONNECTED`/`NAC_RT_STREAM_LOST` counts and the
set of HMI stream generations seen after restore.

## Usage

```sh
sh tools/check_host.sh
# one-time snapshot (cold boot once, ~65 s, then savevm):
./run-real.sh --snapshot            # or: python3 tools/instant_boot.py --mode create --label manual
# interactive instant boot:
./run-real.sh --resume              # -loadvm nacready from emulator-rt/images/nac-instant.qcow2
# measurements:
python3 tools/instant_boot.py --mode cold   --label cold-smp4
python3 tools/instant_boot.py --mode create --label create-1
python3 tools/instant_boot.py --mode resume --label resume-1
python3 tools/instant_boot.py --mode resume --label resume-2
```

## Design review 7b015b5 (zeron/falcon-review) — status

Verdict was: GO for a same-process save/load smoke test; NO-GO for
cross-process `--resume` until three fixes land. Status on this branch:

1. **Storage/topology — DONE (offline-verified, run pending gate release).**
   ONE pinned launch profile (`instant_boot.PINNED_PROFILE`; `lane_env` forces
   it, no setdefault) shared by create / headless resume / `run-real.sh
   --resume` via `--mode export-profile`. A manifest
   (`nac-instant.manifest.json` next to the overlay) records qemu build,
   machine, SMP/RAM/tablet, base+kernel+dtb+initrd sha256, overlay backing
   chain, ports/stream names and the profile; `--mode resume` and
   `run-real.sh --resume` (`--mode check`) refuse any mismatch before QEMU
   starts. The scoped `snapshot=on` exception for this lane (overlay backing
   file = read-only base; base sha256 recorded before/after every run) is
   documented in `AGENTS.md`. The restored SD sector view equals the capture:
   the overlay is the only writable node and the base digest is verified.
2. **Stream recovery — DONE (code), run pending.** `nac_stream_bridge.c`
   `stream_connect()` now sets `SO_RCVTIMEO=1s` + TCP keepalive
   (1 s idle / 1 s interval / 2 probes) on every stream socket, and
   `input_thread()` treats EAGAIN as an idle wake-up only; real errors
   (keepalive ETIMEDOUT on a rewound peer, EOF, ECONNRESET) reset the fd so the
   existing reconnect path re-sends the cached real frame. A restored guest
   can no longer block in `recv()` forever on the idle carousel; death is
   detected within ~3 s, independent of application traffic. Host side:
   `rt_viewer.drop_all_streams()` (restore barrier: closes every socket,
   clears held frames, bumps the generation) + `nac_tile_router.TileRouter.reset()`
   (press/debounce/focus) are used by the smoke test; fresh-process resume
   starts a fresh viewer/router, and input acceptance requires a
   current-generation frame (`can_queue`), so no pre-restore input is ever
   replayed. The witness's input wait is fully non-blocking.
3. **Evidence — DONE (code), run pending.** savevm is validated via
   `info snapshots` VM_SIZE > 0 (a bare QMP return or an existing tag is not
   accepted); loadvm return text + `query-status` recorded; the 5 s budget is
   scored load-request → first post-epoch frame → input-ready; both restores
   require a fresh guest app launch + real app frame + correlated guest HOME
   (console requestShow delta); `--no-click` resume is timing-only. Gate/port
   waits are recorded separately and never counted as boot time.

Same-process smoke test (`--mode smoke`) implements the review's step 1:
cold boot on the stock `snapshot=on` graph → savevm (validated) → host
restore barrier → `loadvm` in the SAME QEMU process → fresh-frame/input-ready
timing → real tile click + app frame + guest HOME → a second `loadvm` after
the interaction (rollback-contamination check).

## Measurements — 2026-11-28 (Apple M-series, QEMU 11.1.3 TCG, pinned SMP=4, 1G, no tablet)

From `evidence/instant-boot-2026-11-28/instant-*.json` (port/gate waits are
queueing behind parallel lanes and are recorded, not counted, below):

| run | QEMU start → first real carousel frame | carousel marker | notes |
| --- | --- | --- | --- |
| cold-smp4 (stock snapshot=on base) | **75.75 s** | 76.47 s | port_wait 90 s, gate_wait 0 s |
| create-1 (overlay) | 65.16 s | 67.08 s | savevm `nacready` at 68.21 s, took 0.4 s, **VM state 404 MiB** (`info snapshots` + `qemu-img snapshot -l` agree), base sha256 unchanged (`rootfs_base_untouched: true`) |

Restore measurements (smoke same-process load, and the two fresh-process
`-loadvm` resumes with click+HOME each) are **pending the QEMU gate release**;
the smoke-1 attempt was aborted by the operator mid-boot when a cross-lane
one-QEMU violation was broken (our QEMU was killed; nothing of ours left
running).

## Ready to run (after the gate is explicitly released)

```sh
python3 tools/instant_boot.py --mode smoke  --label smoke-1   # same-process save/load + interaction + reload
python3 tools/instant_boot.py --mode create --label create-2   # re-capture on the rebuilt bridge runtime
python3 tools/instant_boot.py --mode resume --label resume-1   # fresh-process -loadvm, click+HOME
python3 tools/instant_boot.py --mode resume --label resume-2   # second fresh-process restore
```

Claim rule (from the review): no <30 s claim until two fresh-process restores
each reach a current-generation, input-ready real carousel within 5 s AND each
opens a real tile app and returns HOME with guest-observed proof.

## Tests

`tests/test_instant_boot.py` (19 tests, no QEMU): argv knobs (overlay replaces
the `snapshot=on` base drive, `-loadvm` appended, invalid knobs rejected before
lock), overlay backing chain + base file untouched (size+mtime), snapshot
create/list/delete round-trip, `lane_env` per mode incl. smoke, fake-QMP
savevm success and verbatim error text, `info snapshots` VM_SIZE parser
(404 MiB sample; zero/missing tag rejected), `ViewerServer.drop_all_streams`
restore barrier (held frame cleared, stale epoch refuses input, fresh
connection accepted), `TileRouter.reset`, manifest build/verify round-trip +
tag/topology/missing-manifest rejection, the offline `Interaction` machine
(full click→app→HOME flow with guest requestShow delta; stale epoch never
accepts input), `run-real.sh` still parses. Full suite:
`python3 -m unittest discover -s tests` (91 tests) + `tools/` (12) — OK.

## Risks / failure modes handled

* savevm blocked by sd-card/slirp: exact QMP error captured in the evidence
  JSON (`savevm_error_raw`); fallbacks would be `migrate` to a file or
  snapshotting at a different point. **Not observed**: savevm succeeded on
  both the overlay graph (create-1, 404 MiB VM state) — sd-card/slirp are
  snapshot-capable in QEMU 11.1.3.
* Gate/port contention from parallel lanes: runs wait for ports 5555-5561 and
  then the QEMU gate; wait seconds are recorded in each evidence JSON,
  honestly, and are not included in the boot/restore measurements. One run
  (smoke-1) was aborted by the operator when a cross-lane one-QEMU violation
  occurred; nothing of ours was left running. `bench_boot.acquire_gate()` now
  enforces the hardened gate rule from main (3c89d3d): never acquire while an
  orphan `qemu-system-arm` runs without the lock; clear a stale lock only when
  no QEMU is alive. Gate queue per the operator 2026-11-28: data-lane climate
  witness -> home-bar witness -> this lane's smoke-1 / create-2 / resume-1 /
  resume-2; nothing starts before the explicit gate release.
