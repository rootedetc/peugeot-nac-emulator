# UI controls fleet run — 2026-11-29 (home bar + screen tour)

**Lane:** `zeron/fleet-uicontrols` · **Branch base:** `origin/main` @ `365540b`
(merged) · **Evidence prefix:** `evidence/uicontrols-fleet-*`
**Scope:** the gated witnesses only — `tools/home_bar_witness.py`,
`tools/screen_tour_witness.py` (read/verified), their tests.
**Not touched:** shipped firmware/QML/binary bytes, `GOALS.md`,
`notes/STATUS-*.md`, `notes/INDEX.md`.
**Honesty:** `vehicle_tested=false`, `installable=false`. No host focus is
evidence; every screen is rendered by the shipped binaries.

## 1. What HOME is (unchanged, re-verified)

HOME is vehicle input command `0x20`, not a screen click. The guest injector
`nac-home-cmd.sh` sends the stock ClientBroker call
`sltForceInputNotification(v:s=HMIInternalApplication, i:32)` on
`/Public/Broker` (after `sltSetFirstTimeRunupIsDone`, the stock HK enable
surface), and the proof is a strictly larger counted
`NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` in the HMI log.
The master-side shim `libNacHomeTrace.so` (opt-in `NAC_HOME_TRACE=1`, inert
otherwise) logs the ladder inside the real `UIFwkMasterProcess`; the brief's
open step is the filter/dispatch stage (`hks=1` → `trigger_filters` →
`filter_ret` → `emit_words`).

## 2. Changes in this lane

* `tools/home_bar_witness.py` now enables the HOME evidence itself instead of
  relying on ambient env: `NAC_HOME_TRACE=1` (ladder + counted baseline) and
  `NAC_HOME_HKS=1` (the stock `CommandManager::setHksEnabled(true)` that
  `sltSetFirstTimeRunupIsDone` performs in the car). Both are labelled emulator
  shims in the summary (`home.shims`).
* After the HOME press the witness reads the **master** log
  (`/tmp/nac-hmi-master.log`, copied to `master.log` in the evidence dir) and
  records `home.chain`: a per-stage count of
  `broker_entry → force_input → hks_enable → trigger_keyboard →
  trigger_command → trigger_filters → filter_ret → emit_words`, the exact guard
  discriminator `HKs disabled because of event guard` (`home.chain.guard_drop`)
  and the stock `hks_enable … after=<0|1>` byte. It also counts the HMI's own
  carousel `requestShow` (`home.hmi_carousel_after`) and keeps up to three of
  the shipped master's own callout lines (`home.callouts`).
* The verdict rule is unchanged and fail-closed: pass needs boot, tile ack,
  tile frame, tile focus, HOME guest ack, broker `reply=ok` and the counted
  guest carousel show above the pre-command baseline. The chain is evidence
  describing where a failure stopped, never a substitute for the count.
* `tests/test_home_bar_witness.py`: `HomeChainTest` (complete ladder, missing
  stage not assumed, guard-drop named, empty log claims nothing, callouts
  filtered to master lines, the witness reads the master log).

## 3. Acceptance runs (gated, one QEMU at a time)

See the lead report: `evidence/uicontrols-fleet-homebar-*/summary.json` and
`evidence/uicontrols-fleet-tour-*/summary.json`. A run that does not meet the
rule is labelled `no-claim` with the exact marker it stopped at.

The lead held both runs until the HOME package proves the ladder; the gate
request and the exact commands are in the lead report, not here.

## 4. Offline selftest for the two rules

`python3 tools/uicontrols_selftest.py` (no QEMU, `tests/test_uicontrols_selftest.py`)
feeds the witnesses' own pure verdict functions a PASS summary and NO-CLAIM
summaries and asserts they fail closed:

* **tour frame rule** against the real `MEDIA_0001SkinLogic.qml` manifest row:
  accepted only with NACI queued on the media stream, a fresh 1920x720 guest
  frame carrying the exact post-show `NAC_TOUR_GL_FRAME seq=`, the exact QML
  filename in the last guest `requestShow`, no host failure marker and the
  Media nonblack threshold (8,000). Rejected: black/stale/wrong-size frames,
  wrong QML, missing GL sequence, capture skip.
* **tour HOME half**: `guest-hmi-carousel-show` (or the guest marker) only;
  `host-focus-only`, an unqueued HOME, a non-passing run and a drawn page are
  refused.
* **HOME chain**: a complete ladder is recognised stage by stage; a ladder that
  stopped at `trigger_command` with the stock
  `HKs disabled because of event guard` is reported as incomplete with the
  callout kept, and an empty log claims nothing.
* **HOME barrier**: while HOME is blocked (no counted show) the verdict stays
  `pass=false`, `home_proof=host-focus-only`, `missing=[guest_home_show]`; a
  failed broker reply is refused even with a counted show.

Full suite at this commit: 397 tests, 9 skipped.

## 5. Multi-slot QEMU gate (owner directive 2026-11-29)

Up to three QEMUs run at once; `tools/qemu_gate.sh` exports
`NAC_QEMU_SLOT=1..3` and every 55xx port moves by `100*(slot-1)`:

| Slot | HMI / viewer ports | tile streams (guest) |
|---:|---|---|
| 1 | `5555-5561` | media 5556 … drive 5561, climate 5562 |
| 2 | `5655-5661` | media 5656 … drive 5661, climate 5662 |
| 3 | `5755-5761` | media 5756 … drive 5761, climate 5762 |

* `tools/uicontrols_ports.py` is the single source of that mapping
  (`port_base`, `port_range`, `stream_ports`, `stream_names`, `lane_env`).
* `tools/home_bar_witness.py` builds `--ports`/`--stream-names` from
  `NAC_QEMU_SLOT` (slot 1 when run outside the gate, i.e. unchanged).
* `tools/screen_tour_witness.py` computes the slot range and passes it to
  `six_tile_witness.py` through `SIX_PORTS`/`SIX_STREAM_NAMES`
  (`NAC_TILE_PORT_BASE`, `NAC_RT_HMI_PORT`, `NAC_RT_APP_PORT_BASE` too), and
  the gate re-assigns the actual slot to the child.
* `emulator-rt/guest/nac-tile-apps.sh` derives every app stream from
  `NAC_TILE_PORT_BASE` (default 5555) instead of hardcoded 5556..5561;
  `rt-start.sh` exports it from the HMI port, logs
  `NAC_RT_TILE_PORT_BASE base=…`, and writes it into
  `/tmp/nac-tile-diag.env`, so a later host press (guest shell) uses the same
  base and still lands on the viewer's shifted listener.
* In a multi-slot window the lane runs `NAC_RT_SMP=1`.


