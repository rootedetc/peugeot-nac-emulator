# Changelog

## 2026-12-17 — Linux Climate capture and pre-merge status refresh

- Verified that the native stock Wayland CarPlay run starts both shipped
  mDNS and DIPO services and completes the stock guest report. The CarPlay
  D-Bus interface still has no owner; no phone session is claimed.

- Verified the Linux combined-lane Climate run: genuine 1920×720 raw app stream
  distinct from HMI (`15,737` non-black pixels, accepted frame),
  `com.ovip.hmi.ClimateService` owned by `ClimateApplication` (`pid=3115`), and
  matching base rootfs SHA-256. Interactive controls remain unproven. Staged
  lossless capture:
  [`combined-climate.png`](evidence/linux-x86-bringup-2026-12-16/combined-climate.png).
- Recorded the Linux Applications + Settings witness (`no-claim` / `pass=false`
  for both tiles): Apps launched, swapped and connected at 2,560 px (below
  minimum) with `com.ovip.hmi.internet.InternetDataService` absent and no
  counted HOME return; Settings did not launch in that run.
- A separate Linux Settings run opened the shipped primary screen, with
  34,912 content pixels. It did not verify the Options subview or HOME return.
- Refreshed the [README](README.md),
  [current status board](notes/STATUS-2026-12-14.md), and
  [Linux run extract](evidence/linux-x86-bringup-2026-12-16/results.json) ahead
  of the `main` merge: the Dec 16 native stock P0 pass remains, and the three
  top priorities remain native carousel stock HOME, Navigation ordinary
  show/first frame, and VUC/persistence. CarPlay S3 still has no interface
  owner and remains hardware-separated from USB gadget/MFi requirements (no
  phone request).
- Verified native I²C aliases in the composed device tree and the Climate
  control diagnostics in host tests. Added an opt-in stock PulseAudio null
  sink and a verified fix for the `/dev/persist` alias race. Those changes
  still require live guest acceptance; no playback or discard claim follows.

## 2026-12-16 — Linux x86_64 bring-up

- Built the patched QEMU 11.1.4 native lane on Ubuntu 24.04. The launcher
  defaults to headless on Linux, keeps Cocoa on macOS, and honors
  `NAC_RT_SMP` (default four). The multitouch builder can use Zig from
  `NAC_ASSETS` in a separate worktree.
- Captured the shipped [six-tile carousel](evidence/linux-x86-bringup-2026-12-16/combined-carousel-navigation.png)
  in the Linux combined lane. Matching `run-real.sh`, the six-tile witness
  now defaults to deterministic ProfileManagement while preserving an
  explicit caller override. Navigation launched without a qualifying app
  frame or HOME dispatch.
- Captured [stock native scanout and touch](evidence/linux-x86-bringup-2026-12-16/README.md)
  on Linux. The initial report did not complete. After the report process
  lookup optimization, a four-vCPU repeat passed P0 with zero failed units,
  causal touch, and `REPORT_DONE` at 303.9 s. The native carousel remains
  unverified; the report timeout and acceptance rules were not changed.
- The native witness requires complete pre-click, control and post-click
  windows and checks run-owned processes even after launcher reparenting.
  The Media witness uses app-local SOURCES coordinates and requires a
  successful, unredirected jukebox completion for acceptance. A real Media
  screen and a listed device were observed; browsing and playback were not.
- Updated [Linux setup](ASSETS.md#linux-x86_64-build-and-boot), fixture lookup,
  and test isolation. The [status board](notes/STATUS-2026-12-14.md) records
  remaining blockers; no new counted HOME pass was added.
- The staged asset check now verifies the stock device tree and runs the
  pinned Zig version check. Opt-in native report tracing records systemd
  job, condition and dependency information without changing boot ordering.
- The CarPlay S3 witness accepts launch and management diagnostics in the
  order the guest emits them. The recorded S3 run still has no CarPlay
  interface owner.

## 2026-12-14 — Wave 81 checkpoint

- Recorded the verified Wave 81 morning handoff on the
  [2026-12-14 current board](notes/STATUS-2026-12-14.md). HEAD remains
  `a7cfc2eb` on `zeron/multi-agent-repo-orchestration`; overall progress stays
  ~65%, with no new G-list pass and witness `pass=false`.
- Waves 80–81 both observed stock HMI input reaching the Master with an empty
  filter list and no predicate execution. Wave 81 observed deferred stock
  registration through replay and provider entry, but broker forwarding,
  Master append/removal and the carousel acceptance transition remain
  unobserved. Genuine stock compositing and tap delivery were observed;
  sustained pixel difference remained below threshold.
- Added the 2026-12-14 index/current-board rollover and marked
  `notes/STATUS-2026-12-13.md` as prior detailed evidence. The centre 6-tile
  carousel remains black; no carousel fix is claimed.
- Origin/main was not promoted by this documentation commit and remains
  `12e3ad69`.

## 2026-12-08 — emulator validation and evidence

- Fixed the macOS headless tile witness, HOME helper staging, and the serial
  shell line limit. The all-six summary requires Navigation and HOME
  acceptance requires a fresh screenshot. A gated wave reported five app
  opens and no counted HOME passes; the isolated Media run confirmed one
  acknowledged dispatch but had no verification record.
- Verified the accepted clock and temperature capture and added discovery
  for grouped status-line runs. The temperature readout decodes current
  sensor records and treats the old hard-coded label as descriptive only.
  Mock-temperature attribution and full D9 acceptance remain open.
- Corrected opt-in profile-provider startup ordering and added bounded
  evidence output for the startup experiment. The Climate rerun stalled
  before app startup. The rebuilt image was checked for the corrected
  provider and evidence collector; it has no runtime verdict yet.
- Merged a separate opt-in deterministic single-client startup stub. Its
  host simulation passed; a fresh guest build and controlled runtime
  comparison are still required. Preserved the three interrupted G2 runs
  from the overnight shutdown.
- Added offline-verified Media database export and tightened its reader
  proof. Fixed Drive value-marker coverage, Wi-Fi mock control and
  configuration echo, Settings fixture forwarding and evidence validation,
  and Climate and screen-tour launch commands.
- See the [current status board](notes/STATUS-2026-12-08.md) for run evidence
  and remaining acceptance checks.

## 2026-12-07 — overnight roll-forward

- New current board [`notes/STATUS-2026-12-07.md`](notes/STATUS-2026-12-07.md);
  the 2026-12-06 board is historical with all evidence preserved.
- Recorded overnight verdicts: AFW-native startup 10/10 master-owned; QEMU not
  the bottleneck; nav anchor `0x38f8b2cc` cleared with `CPersistence -32`
  remaining; per-app matrix; status line G3 accepted; HOME passes all five
  filters then HMI exit-139; 10-slot gate on the verified 24 GiB host.

## 2026-12-06 — current-board rollover

- Created [`notes/STATUS-2026-12-06.md`](notes/STATUS-2026-12-06.md) as the
  current evidence-led capability and priority snapshot. The November board
  remains available as historical evidence, including its later dated entries.
- Updated the README, goals, index and agent/onboarding pointers; corrected
  stale claims about all-six HOME journeys, navigation data, climate service
  naming and the instant-boot safety exception.

## 2026-12-06 — evidence and documentation refresh

- **Boot:** an experimental branch-only, frame-settled comparison measured
  63.5/63.0 s baseline versus 45.8/47.4 s with faster host UART entry pacing
  (`zeron/orch-boot45-entrypace`, `b8c503a`). All four had 7/7 markers and
  zero gate wait. The ≤45 s goal is **unmet** and the treatment is not the
  released default; see board §7.18.
- **Shipped UI:** Media and Settings produced real open frames, but their HOME
  legs were rejected as host-focus-only. Clock/temperature pixels, climate
  content, and full app journeys remain unproven; see board §§7.5 and 7.12.
- **Navigation:** the owner-supplied map archive is available and a read-only
  staging path was exercised, but NavKit still exits 139; no map screen or
  successful dataset compatibility is claimed (§7.11b).
- **Startup and resume:** the proposed framework `RTLD_NEXT` correction and
  two startup experiments remain inconclusive (§§7.20–7.22). Snapshot creation
  does not establish a usable restored session (§7.17).
- README and handoff now point to the canonical goal board and document the
  instant-overlay exception and gate rules. Earlier entries below are historical
  snapshots, not current capability claims.

## 2026-12-01 — fleet-3: diagnosis banked, one host bug fixed

**Fixed**
- **Host:** `rootfs-sd.img` had been re-staged with a broken ext4 journal, so
  every boot died at `JBD2: no valid journal superblock found`. Restored from
  the boot bundle (sha256 `6c83c8b1…`) and pinned by `tools/check_rootfs_image.py`
  (now called from `tools/check_host.sh`).
- Witness default is now **3 boot retries**: the B8 master stall hits ~every
  second boot and a stalled attempt produces nothing.
- Gate: numbered slots and the legacy single lock exclude each other; live
  QEMUs are capped at the slot count; `qemu_slots.resolve_slot()` is the one
  port map (`six_tile`, `climate`, `instant`, `w1`, `run-real`).
- Media: `NAC_TILE_MMS_MODE` was in no passthrough list, so the provider never
  received `mock` (7 runs of `mode=off`). Media witness now fails closed
  instead of claiming a carousel frame.
- Home trace: `emit()` no longer writes past the caller's stack buffer; the
  labelled fallback no longer calls an `RTLD_NEXT` handle from inside a hook
  (that recursion killed the master once).

**Proven**
- **Nav B5 — device-code gate cleared:** the `emulator-fdt.txt` fixture is
  found, opened and parsed (`COvipDeviceInformation` constructed; zero
  "file does not exist"/"No device code"). NavKit now dies later on a missing
  `org.genivi.navigationcore.MapMatchedPosition` service (rc=134).
- **HOME B1 — filter stage solved:** `NAC_HOME_SSW_AUTO=1` derives the SSW
  filter triple from the line under judgement via the stock `setSSWInput`, and
  `filter_ret cmd=36 ret=1`. The failure is now one step later: the stock
  `triggerFilters` passes but `emit_input_cmd` does not fire.
- **Status B3 — the sensor push channel works:** echoing id 736 produced
  `DisplayTypeUpdate with format: 9` → `TimeGroup::sltDisplayTypeUpdated(9)`.
  Gap is now `DateTimeStatus value=3` instead of `1`.
- **Media B9 — provider owned + READY** (`com.contiautomotive.Multimedia`,
  `NameHasOwner=true`), and the shipped Media app makes **zero** calls to it.
- **CarPlay B6 — the stop point is one `if`:** `isCarPlayAvailable()` false →
  `emitStopApplication()` before any UI; gate is `DIAG_DIPO_ON_OFF` (ships `00`).
- **Instant B7 — park/release is observable in-band** (`NACP` ping / `NACR`
  CLI on the stream socket), replacing the one-way probe byte that proved
  nothing.
- Boot: **60.5 s** to carousel at SMP=2 (`evidence/boot-bench/f3-boot-smp2.json`).

**No-claim**
- HOME dispatch, status-line pixels, AC screen, CarPlay geometry, usable
  <30 s resume, Media track rows, Settings profile name.

**Repo hygiene**
- One canonical git author identity: `.mailmap` + repo/global config now use
  `Marko Kojic <61841347+rootedetc@users.noreply.github.com>` (the laptop
  hostname and Apple private-relay addresses are mapped). Historic commits keep
  their hashes; retroactive merging would need a force-push, which this repo
  forbids.
- Four stale 2026-11-25 issues closed with pointers to the live board.

## 2026-11-29 — fleet push (three-QEMU windows)

**Fixed**
- Gate: numbered slots (`NAC_QEMU_SLOTS`, `NAC_QEMU_SLOT_PREF`) with live-QEMU
  capacity cap, legacy/slot mutual exclusion, nested-gate deadlock fix
  (`NAC_QEMU_GATE_HELD` + slot pid scan).
- One port map for every lane (`tools/qemu_slots.py`), park probe offset `+50`
  in host and guest; all other lanes set `NAC_RT_STREAM_PARK=0`.
- CarInfo `SetTime` takes a bare `(qyyyyy)` struct (was a variant →
  `InvalidArgs`); `DATETIME_STATUS` now answers `1`.
- `stock_full_boot`/`six_tile_witness`: diag env split out of the 1015-byte
  guest entry line; boot retry labelled; fail-closed media/settings verdicts.
- Media witness no longer claims a carousel frame as "media".
- Gate-deadlock and qemu_slots default-slot bugs found by the fleet and fixed.

**Proven**
- Master guard owns `org.ovip.uifwk` in 28–35 s; combined lane reaches a real
  HMI frame (`DSC_FIRST_SWAP=1`, carousel window).
- HK path: `setHksEnabled(true)` shim → `hks=1` → `trigger_filters` executes.
- Apps open deterministically on healthy boots (`pixels=4316`).
- Media tile opens through the stock `sltOpenMediaScreen` path.
- Screen inventory: all 505 manifest rows / 485 SkinLogic mapped.
- Save/restore: `savevm 0.37–0.46 s`, VMState ~418 MiB, `loadvm 0.18 s`.

**Discovered**
- HOME is blocked by the force-input command's 4-byte shape vs the carousel's
  registered 5-word `SInputLine(0x0f,0,0x24,5,0)`.
- App presentation races the HMI's `setRunupComplete` (`HMIMaster+0x1c9`).
- Nav requires TomTom's emulator factory-data tree `emulator-fdt.txt`.
- Climate telecoding cannot enable controls (no PCL/`ERG_*` imports in the app).
- Media track rows are in-process CAS (`MMS_DB_*`), not D-Bus.

**No-claim**
- HOME dispatch, status-line pixels, AC screen, CarPlay geometry, usable
  <30 s resume, media/settings content.

