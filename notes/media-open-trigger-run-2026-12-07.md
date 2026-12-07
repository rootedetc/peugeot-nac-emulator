# Media open-trigger discriminator — run plan (2026-12-07)

**Lane:** G5/D5 media · worktree `fleet-media-run` · branch
`zeron/fleet-media-run` · **offline prep only: this package built and
unit-tested the instrumentation; no QEMU was run, no firmware was built and no
runtime claim is made here.** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

**Answers the open question in
[`re/media-mock-contract-2026-12-07.md`](re/media-mock-contract-2026-12-07.md)
§6.** That note proved statically that nothing in this build set calls
`MMSCasController::openDb` (0x37c32b48); no fixture on disk can produce rows
until a runtime trigger reaches `MMS_DB_open_database` (0x37c32e58). This run
is the single observation that decides whether that trigger exists.

---

## 1. What this run decides

| | |
|---|---|
| **Accept line** | `NAC_CAS_SEED open_req=/var/lib/mms/<id>.db` |
| **Moments recorded** | (1) app launch, (2) after a SOURCES activation, (3) after a per-device select |
| **Line present at moment N** | the in-process CAS read is **live** and was reached by moment N → next step is the 3-vs-7 row differential (contract §5.1-5) |
| **Line absent at all three** | the in-process CAS read is **dead code for the local store** → G5 moves to the **stock-writer branch** (§6 fallback) |
| **Sample missing** | inconclusive; re-run, claim nothing |

No pixel, tile verdict or row count comes out of this run. It is a marker run.

---

## 2. Instrumentation shipped here (reuse; do not re-discover)

| Piece | Path | Role |
|---|---|---|
| Guest observer | `emulator-rt/guest-src/nac_cas_seed.c` | interposes `MMS_DB_open_database`, prints `NAC_CAS_SEED open_req=<path>` then `NAC_CAS_SEED open_done n=.. rc=.. clean=..`; **observe-and-forward only** |
| Observer build | `emulator-rt/guest-src/build_cas_seed.sh` | `-nostdlib` guest ABI → `libNacCasSeed.so` |
| Stat spy | `emulator-rt/guest-src/nac_stat_spy.c` | second witness: libc `open`/`fopen` on `/var/lib/mms/*.db` (`NAC_STAT_SPY ... path=/var/lib/mms/...`) |
| Fixture | `tools/media_cas_fixture.py` (unchanged) | schema-v1 device DB, `class 0x100` |
| Fixture pack | `tools/prepare_rt.py` `stage_media_cas_fixture()` | builds + packs `/nac/assets/media-cas/jukebox.db` |
| Launcher | `emulator-rt/guest/nac-tile-apps.sh` `stage_media_cas()` + `start_one` | stages the fixture before launch, preloads both observers for `tile=media` |
| Guest snapshot | `emulator-rt/guest/nac-evidence.sh` mode `media` | counts CAS observations + D-Bus member inventory at any moment |
| Classifier | `tools/media_open_trigger.py` | parses the console, classifies the three moments, prints `MEDIA_OPEN_TRIGGER {...}` |
| Witness driver | `tools/six_tile_witness.py` `media_open_moment_step` | drives moments 1–3 when `SIX_MEDIA_MOMENTS=1`, writes `media-open-trigger.json` |
| Tests | `tests/test_media_open_trigger.py` | 27 offline tests, no QEMU |

**Honesty limits of the observers:** `nac_cas_seed.c` never defines a row
reader (`MMS_DBs_get_track_info`, `browse_*`, `MMS_DB_get_num_tracks` are all
absent); `NAC_RT_CAS_SEED_DB` redirects only when set, and this run leaves it
**unset** so `open_req=` names the path the shipped app actually asked for. The
stat spy observes and forwards; both are opt-in on `NAC_TILE_MEDIA_CAS=1`.

---

## 3. Build (host, once, before the run)

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

Prints `libNacCasSeed built: …`, `NAC_MEDIA_CAS_FIXTURE_PACKED path=… rows=7
sha256=…` and the usual `packed …rt.cpio.gz`. Record those three lines in
`COMMAND.txt` next to the run command.

---

## 4. The gated run (one command, slot/port placeholders)

Replace `<slot>` (1..10) with the granted slot. Ports shift **100 × (slot − 1)**;
the witness derives them from `qemu_slots.py` automatically.

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_TILE_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=jukebox \
NAC_MMS_MOCK_DEVICE_TYPE=0x801 NAC_MMS_MOCK_ACTIVE_DEVICE=1 \
NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_TILE_DBUS_TRACE=1 \
SIX_TILES=media SIX_MEDIA_MOMENTS=1 \
SIX_MEDIA_SOURCES_X=1490 SIX_MEDIA_SOURCES_Y=672 \
SIX_MEDIA_SELECT_X=640 SIX_MEDIA_SELECT_Y=260 \
SIX_MEDIA_MOMENT_WAIT=25 \
SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 \
SIX_EVIDENCE="$PWD/evidence/media-open-trigger-2026-12-07/run1" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**Budget:** one boot. `SIX_DEADLINE=1500` s; the three moments add ~2 ×
`SIX_MEDIA_MOMENT_WAIT` (≈ 50 s) on top of a Media open. Leave no QEMU and no
slot lock behind; the gate enforces both.

**Coordinates:** SOURCES `(1490, 672)` is the run1-pinned label in the app's
own 1920×720 frame (the generic viewer route would subtract the 320 px content
origin). The per-device row coordinate `(640, 260)` is **not yet pinned by any
evidence** — it is the left-column first row of the source list and is
env-overridable. If moment 3 shows the click landed on nothing (no new D-Bus
member, no frame change), re-run once with a corrected pair from the
`01-media-moment3-select.png` capture; that is a coordinate fix, not a verdict
change.

---

## 5. Decisive readout

In `summary.json` and on the console:

```text
SIX MEDIA_OPEN_TRIGGER {"verdict": "...", "first_path": "...", "first_source":
  "...", "counts": {"launch": N, "sources": M, "select": K}, "next": "..."}
```

| `verdict` | meaning | next |
|---|---|---|
| `open-at-launch` | the reader opens the DB at launch (a launch-time trigger) | rows differential (contract §5.1-5) |
| `open-at-sources` | SOURCES activation reaches the open | rows differential |
| `open-at-select` | the per-device select reaches the open | capture the select member + rows differential |
| `never` | **absent at all three** → in-process CAS read is dead code for the local store | **fallback branch (§6 below)** |
| `no-data` | a moment sample was not captured | re-run; claim nothing |

Cross-checks that must agree with the verdict (else the run is a no-claim):
`NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7`,
`NAC_TILE_CAS_SEED tile=media preload=1`, `NAC_TILE_STAT_SPY_PRELOAD`,
`NAC_MMS_MOCK_NAME_OWNED`, and the four SIX run-summary lines. A missing
`preload=1` means the observer was not loaded, so a `never` verdict is
**inconclusive**, not a finding.

---

## 6. Fallback plan if the verdict is `never`

Record in the board and do **not** add a row interposer (that would be a fake
render under G8/D8). G5 then moves to the **stock-writer branch**:

1. stage a real jukebox tree at `/media/datastore_rw/jukebox` (the
   `jukebox_path` in `/etc/mms.conf`, `directorys.directory` of the fixture),
2. start the shipped `/usr/bin/mms` writer (able to own
   `com.contiautomotive.Multimedia`, and only after `mms-device-monitor.service`
   stays masked) so it indexes that tree and writes its own
   `/var/lib/mms/<id>.db`,
3. let the shipped reader open **that** DB, with the same `NAC_CAS_SEED
   open_req=` observer as the only accept line.

A run where the real `mms` owns the bus is the "stock writer" experiment, not
the mock-provider experiment; the provider's `NAC_MMS_MOCK_NAME_BUSY` guard
already makes that switch explicit.

---

## 7. Offline test result (this branch)

```text
$ python3 -m unittest tests.test_media_open_trigger -v
Ran 27 tests — OK
$ python3 -m unittest tests.test_media_cas_fixture tests.test_media_open_trigger \
    tests.test_mms_provider_contract tests.test_diag_env
Ran 81 tests — OK
```

The observer's accept-line formatter is compiled natively from the real
`nac_cas_seed.c` and its exact bytes are asserted, so a guest build cannot drift
from the text these tests and the classifier expect.

---

## 8. Observation vs inference vs no-claim

**Observation (offline, this package):** the observer, stat spy, launcher
staging/preload, evidence snapshot, classifier, witness driver and env
forwarding exist and are unit-tested; the fixture is built by the real tool.

**Inference (not proof):** the open, if it happens, follows a source/device
select on a state machine driven by the focus/activate channel.

**No-claim:** the open trigger itself (§6 of the contract note) — this run
answers it; nothing about rows, playback or the Media screen is claimed here.

---

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
