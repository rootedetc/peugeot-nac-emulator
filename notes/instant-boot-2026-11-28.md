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
    real app-stream frame (nonblack ≥ 8000, sha256 recorded). **HOME is the
    stock vehicle input command 0x20**, never a screen click: `(120,150)` is the
    notification/settings icon area on 44.07. The witness sends
    `sh /tmp/nac/nac-home-cmd.sh 32` through the guest mailbox
    (`sltForceInputNotification V:s:HMIInternalApplication i:32`), requires the
    guest broker's `reply=ok`, then a NEW counted guest
    `requestShow(HMI_2115/MenuPopup_GeneralMenuLogic)` after it. The evidence
    records `home_attempted`, `home_reply_ok`, `home_shows_delta`,
    `home_proof` and `home_pass`; host focus is recorded, never required.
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
   require a fresh guest app launch + real app frame, then the stock 0x20 HOME
   command with the broker reply and a counted requestShow delta.
   `--no-click` resume is timing-only. Gate/port waits are recorded separately
   and never counted as boot time.

Same-process smoke test (`--mode smoke`) implements the review's step 1:
cold boot on the stock `snapshot=on` graph → savevm (validated) → host
restore barrier → `loadvm` in the SAME QEMU process → fresh-frame/input-ready
timing → real tile click + app frame → 0x20 HOME with counted guest proof → a
second `loadvm` after the interaction (rollback-contamination check; the
post-reload phase only waits for the restored carousel frame, no second click).

### Evidence and entry-handshake fixes (2026-11-28, after the first smoke-1)

* **Lost evidence (fixed).** The first smoke-1 attempt died at the very end
  without a JSON: the witness result carried a Python `set`
  (`phases.hmi_generations`), so `json.dumps` raised and the evidence file was
  never written (console + PNG survived). Every evidence field now goes through
  `instant_boot.json_safe()` (set/frozenset → sorted list, Path → str, bytes →
  hex, non-finite float → None) and `instant_boot.write_evidence()` writes the
  JSON on **every** exit path: witness `finish()` writes inside
  `try/finally`, a failed result build still writes a minimal JSON, the witness
  exception handler calls `finish('exception')`, and `main()` writes a fallback
  JSON (mode/label/tag/reason/run_dir/env/gate+port waits/base digests) if the
  witness crashed before writing one. Regression tests:
  `tests/test_instant_boot.py::TestEvidenceJsonSafety`.
* **Guest entry stall (fixed).** The first smoke-1 stalled *before* guest
  entry: the initramfs console froze at `/ # export P` — only 8 bytes of the
  ~1 kB entry line reached the guest, the terminating newline never arrived and
  the guest sat idle (no `NAC_ROOTFS_OK`, no sdhci/mmc probe, no marker; the
  guest was not hung, just waiting at a partial shell line). `qemu_rt3.boot()`
  now performs an entry handshake instead of typing the line as one burst:
  a pre-flight newline must return a shell prompt, the line is typed in 16-byte
  echo-paced chunks (the console must grow after each chunk), the terminating
  newline must return a prompt, and an attempt that did not land is retried up
  to 3× (`^C` + newline back to a clean prompt). Success requires a guest-side
  marker (`NAC_ROOTFS_OK` from `enter-guest.sh` after the SD mount, then
  `NAC_RT_NET_READY` / `NAC_HMI_START_BEGIN`); a line that completed is never
  typed twice, so a retry cannot start a second `enter-guest.sh`. Tests:
  `tests/test_guest_entry_handshake.py` (fake tty: happy path, stalled-then-
  retried, dead input path, completed-but-unconfirmed).
* **HOME is the stock 0x20 command (fixed the fail-open click).** The
  resume/smoke interaction used to click `(120,150)` and accept a carousel
  `requestShow` as HOME. On 44.07 that point is the notification/settings icon
  area, not a HOME control, so the verdict was fail-open (the same bug the
  apps/home-bar lanes removed). `Interaction` now sends
  `sh /tmp/nac/nac-home-cmd.sh 32` through the guest mailbox
  (`sltForceInputNotification V:s:HMIInternalApplication i:32`), requires the
  guest broker's `reply=ok` marker, then a **counted** NEW guest
  `requestShow(HMI_2115/MenuPopup_GeneralMenuLogic)` after it. Evidence:
  `home_attempted`, `home_command`, `home_reply_ok`, `home_shows_delta`,
  `home_proof`, `home_pass`, `tile_interaction_pass`, `full_interaction_pass`
  and an explicit `claim` string. The smoke reload no longer re-clicks: after
  the second `loadvm` it only requires the restored carousel frame (fresh
  generation, non-black), so the rollback check is not contaminated.
* **Freshness baseline fixed (smoke-2 starved).** The barrier epoch was the
  global `ViewerServer.generation` (36) while the check compared it with the
  HMI stream's own accept counter (0..6), so input-ready could never fire and
  no click was ever sent. `drop_all_streams` still returns the pre-bump server
  epoch (evidence), and the smoke interaction now takes its baseline from
  `ViewerServer.stream_generation('hmi')` — the next reconnect lands on
  baseline+1 and its frame must be `frame_generation == generation`. The
  launcher prerequisites are now in `PINNED_PROFILE` too
  (`NAC_RT_SEED_HMI_LUC`, `NAC_RT_FAKE_UNITS`, `NAC_RT_SYSTEMD_SHIM`), because
  the shipped launcher only arms after a stock `sltMainScreenActive` reply=ok.
* **Stream parking (capture barrier, review 7b015b5).** smoke-3 restored
  cleanly (savevm 0.39 s, loadvm 0.18 s, VMState valid, `query-status: running`)
  but no post-load frame ever arrived: the idle HMI has nothing new to render,
  so it never swaps or sends, and the restored fd sits on a slirp connection
  that never delivers a FIN — recv() sees EAGAIN forever and the reconnect path
  is never exercised. Fix: the bridge latches on `/tmp/nac/stream-park` when
  `NAC_RT_STREAM_PARK=1`, closes the socket, keeps the cached real frame and
  prints `NAC_RT_STREAM_PARKED`; create/smoke park **before** `savevm`, so the
  snapshot holds no live TCP fd. After the restore the host removes the marker
  through the guest mailbox (not the stream); the bridge prints
  `NAC_RT_STREAM_UNPARKED`, reconnects on its own and re-sends the cached frame
  — no new swap required. Fresh-process resume stages the same release on the
  `-loadvm` path (first mailbox poll is 50 ms). Tests: `TestStreamPark`
  (socket-drop ack, timeout reported not claimed, no-hmi fail-closed, release
  command, bridge-marker drift guard).
* **Park acknowledgement is the host-observable socket drop (smoke-5).** The
  bridge's `NAC_RT_STREAM_PARKED`/`NAC_RT_STREAM_CONNECTED` markers are
  invisible from the host console: `hmi-start.sh` redirects the HMI's stderr to
  the guest-local `/tmp/nac-hmi-hmi.log` and `NAC_RT_HMI_TAIL=0` keeps it off
  the UART (this also explains the `STREAM_CONNECTED: 0` counts in every smoke
  JSON despite live streams). `park_stream(server)` therefore waits for the
  real effect — the HMI connection DROPS at the viewer within the 20 s bound
  (`reason: park-failed` otherwise, no non-park fallback) — and records
  `ack: hmi-socket-dropped`.

## Measurements — 2026-11-28 (Apple M-series, QEMU 11.1.3 TCG, pinned SMP=4, 1G, no tablet)

From `evidence/instant-boot-2026-11-28/instant-*.json` (port/gate waits are
queueing behind parallel lanes and are recorded, not counted, below):

| run | QEMU start → first real carousel frame | carousel marker | notes |
| --- | --- | --- | --- |
| cold-smp4 (stock snapshot=on base) | **75.75 s** | 76.47 s | port_wait 90 s, gate_wait 0 s |
| create-1 (overlay) | 65.16 s | 67.08 s | savevm `nacready` at 68.21 s, took 0.4 s, **VM state 404 MiB** (`info snapshots` + `qemu-img snapshot -l` agree), base sha256 unchanged (`rootfs_base_untouched: true`) |

## State after smoke-7 — 2026-11-28 21:00 (standing down from QEMU, lead's order)

**Proven (evidence, no claims beyond it):**

* Cold boot to the real carousel on this topology: 75.75–83.5 s
  (cold-smp4, create-1, smoke-2/5/6/7 all reached `NAC_RT_COMBINED_CAROUSEL_READY`
  and a real 1920x720 non-black HMI frame).
* `savevm`: **0.33 s** (smoke-2) / **0.39 s** (smoke-3), validated by
  `info snapshots` VM_SIZE (404–423 MiB) + `query-status: running`.
* `loadvm` (same process, after the host restore barrier
  `drop_all_streams` + `TileRouter.reset`): **0.18 s**, return text clean,
  `query-status: running` (smoke-2, smoke-3).
* Restore-barrier + freshness mechanics: pre-bump server epoch recorded,
  per-stream `stream_generation('hmi')` baseline, input refuses stale epochs,
  fresh connections accepted (`TestDropAllStreams`, `TestStreamPark`).
* Park env path landed on main (`f7d4c71`: rt-start.sh forwards
  `NAC_RT_STREAM_PARK` into the HMI env; bridge latch + mailbox release built
  and packed). **Not yet observed passing at runtime.**
* Evidence survives every exit path (fallback JSONs captured smoke-4's
  external kill; SIGTERM recorder landed after it).

**Blocked — the two remaining gaps, both no-claim:**

1. **Post-restore tile interaction** depends on the app-show path (master
   `sgnShowMainScreen` after the launcher's LUC arm) — the same B2 blocker the
   apps lane owns. No smoke run has yet reached a post-restore click.
2. **create/resume stalls when the HMI stream does not deliver a frame:**
   smoke-7 reached the carousel marker but the HMI stream churned 14
   connections (generations 0–13) without ever delivering a non-black frame,
   so the park was never attempted; the lead killed it after 9 min of idle
   REGREPLY ticks. Same for the earlier HMI-never-started flake (smoke-1
   attempt 2, smoke-4: `master=none hmi=none`). The park stage is also now
   non-blocking (smoke-6 lesson: a blocking park wait starved `server.poll()`
   and could never see the drop).

**Run-by-run (exact markers, all JSONs in `evidence/instant-boot-2026-11-28/`):**

| run | reason | frame | carousel marker | savevm | loadvm | park | notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| smoke-1 (18:07) | killed by operator (cross-lane one-QEMU violation) | — | — | — | — | — | pre-fix harness; console kept as `instant-smoke-smoke-1-console.log` |
| smoke-1 (18:29, rerun) | killed at guest entry (`/ # export P` stall) | — | — | — | — | — | entry handshake bug → fixed (`tests/test_guest_entry_handshake.py`) |
| smoke-2 (18:55) | `interaction-incomplete` (no-claim) | 76.57 s | 78.38 s | 0.33 s | 0.18 s | — | barrier epoch 36 (global) vs HMI gens 0–6 → epoch bug → fixed |
| smoke-3 (19:10) | `interaction-incomplete` (no-claim) | 71.43 s | 73.14 s | 0.39 s | 0.18 s | — | ran pre-epoch-fix code (`restore_epoch: 6` vs server 36); no post-load frame (idle HMI never reconnects) → park work started |
| smoke-4 (19:19) | `witness-did-not-write-evidence` (no-claim) | — | — | — | — | — | killed by external cross-lane SIGTERM at 430 s; HMI never started (`master=none hmi=none`, pre-existing flake) → SIGTERM recorder added |
| smoke-5 (19:31) | `park-failed` (no-claim) | 80.68 s | 82.96 s | — | — | parked=False, 20.02 s, `no NAC_RT_STREAM_PARKED within 20s` | markers unreachable (guest-local HMI log) → ack switched to socket drop |
| smoke-6 (20:38) | `park-failed` (no-claim) | 83.50 s | 85.09 s | — | — | parked=False, 20.01 s, `hmi stream still connected` | env knob not forwarded (`f7d4c71` fixed) AND blocking park wait starved poll → park is now a non-blocking stage |
| smoke-7 (20:45) | `guest-exited` (no-claim, killed by lead at ~9 min) | — (stream churned gens 0–13, no non-black frame) | 76.66 s | — | — | not attempted (needs frame) | HMI connected/disconnected 14× without a frame — the create/resume stall family |

**Next (queued, lead's go required):** smoke-8 = the same flow on the current
HEAD (non-blocking park stage + forwarded env). If park passes → savevm →
barrier → loadvm → mailbox unpark → cached-frame reconnect → tile → counted
0x20 HOME → reload; then create-2 / resume-1 / resume-2. The HMI-stream stall
family (frame never arrives / HMI never starts) is shared with the apps lane's
B2 work and gates every restore claim.


## 2026-11-29 21:18 — create-5 burned its slot: nested gate deadlock, and no evidence on SIGKILL

`create-5` produced **no claim and no evidence JSON**. Root cause, from the run's
own console and the lane log:

* The run was started as `sh tools/qemu_gate.sh python3 tools/instant_boot.py …`
  (the fleet brief mandates the wrapper) **while `instant_boot.py` also takes the
  same lock itself** (`bench_boot.acquire_gate()`). The wrapper acquired
  `/tmp/nac-qemu-gate.lock` and wrote its own pid; the child then waited for
  **its own ancestor's lock** — the log shows `waiting for qemu gate … (held by
  pid 43802)` for **1441 s**, 43802 being the wrapper.
* The caller's deadline killed the wrapper; the child then saw a "stale" lock,
  cleared it and started QEMU (`QEMU pid 48405`, `waiting for initramfs shell`)
  at 21:18 — and was itself killed (`RC=137`) while the guest entry line was
  still being typed (console ends mid-line at guest t=151.77 s). No carousel,
  no savevm, no resume.
* **Why nothing was written:** evidence is written by `witness.finish()` and by
  `main()`'s fallback, both on normal exits; SIGKILL cannot be caught, and the
  SIGTERM recorder does not run for SIGKILL. The JSON did not exist at all.
* The lock *looked* held by a live pid after the QEMU was gone because a
  SIGKILLed wrapper never runs its `trap rm -rf "$LOCK"` — the stale-clearing
  path is what eventually recovered it, i.e. the safety net, not the bug.

Fixes (offline-verified, no QEMU):

1. **Nested gates reuse the ancestor's lock** (`bench_boot.acquire_gate`). Two
   independent signals, neither of which a foreign holder can satisfy: the lock
   pid is one of our ancestors (`bench_boot.ancestor_pids()`, `ps` chain), or
   the holder exported `NAC_QEMU_GATE_HELD=1` (now exported by
   `tools/qemu_gate.sh`; only its descendants inherit it) and the lock pid is
   our parent. `release_gate()` already refuses a lock whose pid is not ours, so
   the wrapper keeps ownership. A real wrapper-script self-test returns in
   **0.03 s** where the old code waited forever; a foreign holder still blocks
   (tests: `TestNestedGate`).
2. **Evidence survives a kill** (`instant_boot.write_progress`). The JSON is
   written as `reason: "in-progress"` with `stage`, `elapsed_s`, `run_dir`,
   `gate_owner`, `console_bytes` and a bounded `console_tail` **before QEMU
   starts** and then on every stage change / every 10 s; `finish()` marks the
   run finished and the final write replaces it. A killed run now says exactly
   where it died (`TestProgressEvidence`).

Run protocol that follows from this: verify the gate is actually free
(`ls /tmp/nac-qemu-gate.lock`, `pgrep -x qemu-system-arm`) **and** give the
calling shell a deadline well above gate-wait + run (create ≈ 90 s + resume
≈ 60 s each once the gate is held).

## Ready to run (lead's explicit go required — see "State after smoke-7")

```sh
# payload (bridge latch + rt-start env forward):
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
python3 tools/instant_boot.py --mode smoke  --label smoke-8   # park -> savevm -> loadvm -> unpark -> tile -> 0x20 HOME -> reload
python3 tools/instant_boot.py --mode create --label create-2   # re-capture on the rebuilt runtime
python3 tools/instant_boot.py --mode resume --label resume-1   # fresh-process -loadvm, tile + 0x20 HOME
python3 tools/instant_boot.py --mode resume --label resume-2   # second fresh-process restore
```

Claim rule (from the review, updated 2026-11-28): no <30 s claim until two
fresh-process restores each reach a current-generation, input-ready real
carousel within 5 s AND each opens a real tile app AND each returns HOME with
the stock 0x20 command (`sltForceInputNotification V:s:HMIInternalApplication
i:32`, broker `reply=ok`) and a NEW counted
`requestShow(HMI_2115/MenuPopup_GeneralMenuLogic)`. It cannot be made from host
focus or a `(120,150)` click.

## Tests

`tests/test_instant_boot.py` (30 tests, no QEMU): argv knobs (overlay replaces
the `snapshot=on` base drive, `-loadvm` appended, invalid knobs rejected before
lock), overlay backing chain + base file untouched (size+mtime), snapshot
create/list/delete round-trip, `lane_env` per mode incl. smoke, fake-QMP
savevm success and verbatim error text, `info snapshots` VM_SIZE parser
(404 MiB sample; zero/missing tag rejected), `ViewerServer.drop_all_streams`
restore barrier (held frame cleared, stale epoch refuses input, fresh
connection accepted, per-stream generation baseline unchanged by the barrier
and advanced by the next accept), `TileRouter.reset`, the park stage
(`park_request`/`park_poll`: socket-drop ack, pending without sleeping — the
smoke-6 contract —, timeout fail-closed, no-hmi fail-closed), manifest
build/verify round-trip + tag/topology/missing-manifest rejection, the offline
`Interaction`
machine (tile click → real app frame → tile open; `sh
/tmp/nac/nac-home-cmd.sh 32` written to the mailbox; broker `sent=1 reply=ok`
+ counted requestShow → `home_pass`; no new requestShow or a broker error →
fail; no `(120,150)` click is ever queued; stale epoch never accepts input),
evidence JSON safety (`json_safe` for the set that lost the
first smoke-1 JSON, `write_evidence` flushes any shape and never raises),
`run-real.sh` still parses.
`tests/test_guest_entry_handshake.py` (4 tests, no QEMU): the initramfs entry
handshake against a fake tty — happy path (one line, `NAC_ROOTFS_OK` confirms),
stalled UART retried without a duplicate `enter-guest.sh`, dead input path
returns False instead of continuing, completed-but-unconfirmed line is not
retyped. Full suite: `python3 -m unittest discover -s tests` (284 tests,
9 skipped) + `python3 -m unittest discover -s tools -p 'test_*.py'` (14 tests,
1 skipped) — OK.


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

## 2026-12-06 — B7: make park/release observable over the stream (code offline-verified)

State on entry: in-band `NACP`/`NACR` code was merged (2026-12-01) but had
**zero runtime evidence**; `load_to_input_ready_s=null` in every run. Three
code-level defects explained why, all fixed here (no QEMU run yet):

1. **The wire record could never be parsed.** The host wrote a 5-byte record
   (`NACR` + action) while the guest only parses complete 6-byte records and
   consumes 6 (`pos += 6`). Every CLI write was left pending forever.
   `CLI_SIZE` is now 6 (magic + action + pad); the host sends the pad.
2. **There is no frame socket to write to while the park is latched.** A parked
   capture holds `stream_sock = -1` by design, so the frame-socket CLI cannot
   answer `attempt` before a release (the 2026-12-01 policy tried it first and
   then fell back to the one-byte probe, which is not the in-band channel). The
   bridge's **probe listener** (created after the park, never rewound by
   `loadvm`) now speaks the same protocol: it sends a `NACP` ping naming the
   restored pid, answers a `NACR` attempt/status with the bridge's own park
   state, and releases on a `NACR` release as well as the legacy `0x01`. It
   also has a 300 ms receive timeout (a connect-and-close sidecar sample must
   not block the input thread).
3. **A probe/timer release re-parked itself.** The marker file stayed in place,
   so the next loop iteration re-latched and the guest never streamed. Every
   release path now unlinks the marker; `cli_apply_release()` reports whether it
   actually consumed a park (no fake release marker).
4. **Fresh-process resume crashed before QEMU.** `release['t_start_inband'] =
   rel()` ran before `def rel()` in `witness()` (UnboundLocalError). Fixed to
   0.0 (the witness clock is 0 at QEMU spawn; `-loadvm` is inside startup).

Host side: `ViewerServer.probe_cli_send()` (transport `probe-listener`);
`cli_attempt()` tries the frame socket, then the probe listener, and records
which answered; `park_bridge_readback()` asks the just-latched bridge for
`parked=1` **before** `savevm`; `post_release_stream_probe()` asks the
reconnected **frame socket** for a NACR status and records the NACP pings/pids
after the release. `smoke` mode now runs the same in-band release (it used to
rely on the dead UART mailbox), always performs the second restore even when
HOME is unproven, and starts a **second release cycle** for it (the reload
rewinds the guest to the parked snapshot). Resume evidence records the base
`rootfs-sd.img` sha256 before/after too.

Claim gate unchanged: no `<30 s` claim until two fresh restores each reach a
current-generation, input-ready carousel within 5 s of the load and the tile +
stock-HOME leg is proven. `within_5s_budget` is only non-null where the internal
`loadvm` duration is measured (same-process smoke); a fresh-process resume
reports `qemu_start_to_input_ready_s` and says why the load duration is not
separately observable.

Runs: `evidence/instant-2026-12-06/` via `run_ib.sh` (slot 1, SMP=1).

### 2026-12-06 runtime result — the blocker moved to QEMU's `loadvm`

Two findings from the gated runs (full table in
`evidence/instant-boot-2026-12-06/NOTES.md`):

* **The reverse control channel works.** While parked the bridge dials
  `NAC_RT_STREAM_CTL` (guest → host, `10.0.2.2:base+51`) and answers
  NACP/NACR there; create-3/4/5 read `parked=1 own_connects=1` back **before**
  savevm, in 1.9–2.3 s. Host → guest delivery through the slirp hostfwd is
  unusable on this lane (create-1 ECONNRESET, create-2 EOF, resumes accepted
  but never answered), which is why the reverse direction was added.
* **`-loadvm` does not restore a runnable guest.** Every fresh-process resume
  restores the VM (`loadvm 'nacready': resumed guest`), and the vCPU is
  immediately frozen at the ARM high-vector page: `R15=ffff000c`,
  `PSR=60000197` (abt32) at t=3 s and t=5 s, while the guest was healthy at
  save time (`create-4`: `r15=7365d4ae PSR=60000030`, Thumb user mode).
  `-d int` names it: `Prefetch Abort … IFSR 0x9 IFAR 0x8023c550`, then the
  loop `IFSR 0x1b IFAR 0xffff000c` (excerpt kept). A vCPU-stopped save
  (create-5) aborts identically, so it is not the capture instant. Because the
  guest never executes, it never dials the control channel (`connections=0`),
  never reconnects the HMI stream, and no post-restore frame exists:
  `within_5s_budget=null`, tile/HOME not reached, both restores no-claim.

Next observation: compare cp15 `SCTLR/TTBR0/TTBCR/DACR` before savevm and after
`loadvm` (GDB stub / `info tlb`), then a QEMU 11.1.3 and `-cpu` matrix, and a
same-process smoke `loadvm` as the in-process control. A QEMU build that
restores the MMU state is the prerequisite for any <30 s claim.
