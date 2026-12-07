# Drive content (D4) — run plan for the next gated attempt

Companion to `notes/re/drive-content-2026-12-07.md` (the static RE that names
the gate) and `tools/drive_content_readout.py` (the fail-closed classifier).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This plan was **written offline and NOT run**
in this package. No QEMU was started. It is a plan for the slot owner (the CEO
session owns every QEMU GO).

**What this run decides (one question, not three):**

> Does the shipped Drive app's OBC logic (`CObcLogic`) ever receive the sensor
> notification, and if so, is `STATE_OBC_PRESENT` the thing that refuses it?

It does **not** try to prove content pixels. It produces the evidence the
`content` verdict needs at the next iteration (§5).

---

## 0. Where we are (do not redo this)

The 2026-12-06 run (`evidence/drive-accept-2026-12-06/run2/`, `zeron/orch-app-drive2`
`45741b49`) is **no-claim** and stays that way. Re-derived offline here:

| fact | value |
|---|---|
| Drive tile opened, real shipped-app frame | yes, 19 599 px |
| content region (`x=360..1560, y=120..600`) nonblack | **0** |
| sensor ids registered after launch | 25 `NAC_MOCK_VEHICLE_REGISTER peer=1` lines |
| `CObcLogic::` lines | **0** |
| `requestShow name=DRIVE_3515SkinLogic.qml` | **0** |

So: **registration and delivery already work** for Drive. Do **not** rerun the
ext-temp `SENSOR_RENAME` / `PEER_RELISTEN` levers (`notes/re/exttemp-master-sensorplane-2026-12-07.md`
§7) — that gate is the *master's* and does not apply to this app.

---

## 1. Prerequisites (host, once)

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
python3 -m unittest tests.test_drive_content_readout -q     # 14/14, offline
python3 tools/drive_content_readout.py --self-test           # 13/13, offline
sh tools/check_host.sh
```

The build is expensive: do it immediately before the granted slot, not during
offline prep (fleet brief). The run needs the **full** payload for the
stream bridge (the minimal-only build omits `NAC_TOUR_GL_FRAME`; see
`notes/screen-tour-2026-11-28.md`) — if the witness reports a missing bridge
marker, rebuild without `NAC_RT_MINIMAL=1`.

---

## 2. The run's ONLY new knob: capture the app's own log

The 2026-12-06 console has zero `CObcLogic::` lines, which is ambiguous
(never called vs not captured). The run must make that decidable by capturing
the Drive app's own output into the evidence dir.

| knob | why | note |
|---|---|---|
| `NAC_RT_DLT=1` | raises DLT verbosity so the app's own diagnostics land | **verified forwarded** (`tools/qemu_rt3.py` `DIAG_ENV_PREFIXES`) |
| app stderr capture into `$SIX_EVIDENCE` | the app's `qDebug`/`printf` path | **check first**: if the lane already writes a per-app log in the evidence dir, reuse it instead of adding a knob |
| `NAC_MOCK_VEHICLE_LOG_SENDS=1` | prints each pushed `(id, bytes)` so a delivered payload is visible even if the app ignores it | **verified forwarded** |

**Do not copy `NAC_RT_TILE_CONSOLE_TRACE` or `NAC_RT_DRIVE_SHOW_ARG` from the
2026-12-06 script:** neither key exists anywhere in `tools/` or `emulator-rt/`
(checked), so they did nothing then and would do nothing now. They are omitted
from the command below on purpose.

**If no per-app log mechanism exists**, the acceptable fallback is to grep the
merged console for the app's own lines — but then a "zero `CObcLogic::`" result
**stays no-claim** (uncaptured ≠ not called) and must be recorded as such.
Never convert an uncaptured sink into a negative claim.

---

## 3. The one-line gated command (slot placeholder `<SLOT>`, evidence `<EV>`)

Keep the evidence dir short and under `/tmp` (long paths have cost runs on this
lane), and pass the **absolute** path (the QMP socket is bound relative to
QEMU's cwd — the run-real `--run-dir` relative-path trap in
`notes/STATUS-2026-12-07.md`).

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-drive-content && EV=/tmp/dc-<SLOT> && mkdir -p "$EV" && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_MEM=512M NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_RT_DLT=1 NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 'NAC_MOCK_VEHICLE_SIGNALS=368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_APP_WAIT=300 SIX_HOME_WAIT=45 SIX_DEADLINE=1800 SIX_EVIDENCE="$EV" sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

(The sensor fixture is **byte-identical to the 2026-12-06 run** on purpose: the
only variable this run changes is log capture, so the compared shapes differ in
exactly one way. Changing the payload at the same time would confound it.)

---

## 4. Readout (accept line)

```sh
python3 tools/drive_content_readout.py --evidence /tmp/dc-<SLOT>
```

The tool prints one verdict + one accept line. For **this** run the expected
outcome is still `no-content` (the values are not fixed yet) — what matters is
the **chain** block:

```
console: launch_line=<n> post_launch_registers=<n> chain={'obc_notify': N, 'obc_gate': M, ...}
```

| observation | meaning | next |
|---|---|---|
| `chain['obc_notify'] > 0` **and** `chain['obc_gate'] > 0` | **U2 decided**: the notification arrives, `STATE_OBC_PRESENT` is the gate | §5 A |
| `chain['obc_notify'] > 0` **and** `chain['obc_gate'] == 0` **and** a value marker `> 0` | values already decode; look at the frame and the `DRIVE_3515` requestShow | §5 C |
| all `CObcLogic::` counts `0` **with** the app log captured | **U2 decided the other way**: `CObcLogic` never got the notification | §5 B |
| all counts `0` **without** a captured app log | **no-claim** (uncaptured ≠ not called) | fix capture, rerun |

Also record, from the same run (they are separate open questions):
`grep -ac 'requestShow name=DRIVE_3515SkinLogic' ` → **U3**;
the full untruncated `NAC_MOCK_VEHICLE_REGISTER … ids=` line → **U1**'s id set.

---

## 5. The three follow-ups this run can open

**A. `STATE_OBC_PRESENT` is the gate (most likely).**
The payload has to carry the OBC **presence/config** field *before* the value
fields, and the value fields must be **multi-byte / multi-index lists**
(`processDatLiConsoTrajet`/`VitMoy`/`DistTrajet` log *"size received"* and
*"Index out of Bound"*). The static anchors are `CObcLogic::setHMIforObcPresence()`
(rodata `0x181744`) and `CObcLogic::initObcParam()` (`0x1815e0`) in
`DriveApplication` `afe6c07b…`. **Label any byte layout a hypothesis until the
run shows a decoder line printing a parsed value.**

**B. `CObcLogic` never got the notification.**
Then the failure is the app's own subscription, not the payload — the shipped
string ` Error: Cannot connect to newSignalNotification` (rodata `0x1a4f40`)
names it. Next discriminator: the `CSttBusinessApp`/`CObcBusinessApp`
`getServices()` result, which prints `… Fail to get instance of
SensorFrameworkService` (`0x1813a0`).

**C. Values decode but nothing draws.**
Then the remaining questions are U3 (`requestShow DRIVE_3515`) and the Qt
binding path; capture two frames (before/after the first value push) so the
content region can be differenced. The readout already measures the region, so
a second PNG is enough.

**Never** in any of A/B/C: rename or steal a `com.ovip.hmi.*` name, edit the
QML, or treat a registered id list as rendering (the 2026-12-06 error).

---

## 6. Evidence to keep in the run dir

The witness writes its usual set; add, at minimum:

* `console-final-end.log` (the readout's first choice), `summary.json`,
  `01-drive-open.png`;
* `readout.json` — `python3 tools/drive_content_readout.py --evidence <EV> --json > "$EV/readout.json"`;
* `chain.txt` — `grep -anE 'CObcLogic|NAC_MOCK_VEHICLE_REGISTER|requestShow name=DRIVE' "$EV/console-final-end.log"`;
* `qemu-before.txt` / `qemu-after.txt` and the gate-lock state, so "no QEMU and
  no slot lock left behind" is checkable.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`
belong in the run's own verdict file too.
