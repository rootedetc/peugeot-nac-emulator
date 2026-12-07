# Home witness — fail-closed, artifact-free G2 HOME proof (2026-12-08)

**Lane:** `zeron/fleet-home-witness` (worktree `fleet-home-witness`) ·
**status:** offline harness READY — **no runtime claim yet** ·
**owner claim:** none. `vehicle_tested=false`, `installable=false`.

Read with `GOALS.md` (G2 / D3 / D9) and `notes/STATUS-2026-12-07.md` (HOME row).
This note is the run plan for the harness; the board owns the verdict.

---

## 1. Why the old HOME proof produced artefacts

`tools/six_tile_witness.py` proved HOME by *sampling the serial console*: it
counted `NAC_TILE_HOME_CMD sent=…` / `SIX_HMI_HOME_COUNT=…` substrings in a
string the UART interleaves with echoed command text, guest chatter and app
logs. Two runs of the same branch exposed both failure directions:

| run | what the guest did | what the witness printed | why |
|---|---|---|---|
| apps-run1 (`evidence/home-139-2026-12-06/apps-run1/`) | `sent=1 command=36 reply=ok`, all five filters `ret=1`, counted requestShow **1→2**, carousel `nonblack=129706`, no 139 | `home=False reply=no-output` | the marker was present but not "fresh" in the sampled slice (`home_cmd_prev` was taken after an earlier delivery) |
| apps-run2 | identical guest behaviour | `home=False reply=no-output` | the line landed outside the 15 s console-tail window |

The guest was right twice; the *witness* was wrong twice. apps-run1 also
showed the opposite hazard: `NAC_HOME_PROBE=1` dispatches the stock command
**twice** and the HMI exits 139 — so a proof that cannot count dispatches can
also be wrong in the other direction.

## 2. What the new proof is

`tools/home_witness.py` (no QEMU, no guest of its own, pure host logic + two
tiny guest snippets):

1. **Token pairing, not substring sampling.** One per-run token
   (`new_token()`). Every step is a *recorded block*: the guest prints
   `HOMEZ <token> BEGIN|SPEAK|PAYLOAD|END <tag> key=value`. The parser accepts
   only strict `^HOMEZ <token> <record> <tag>( …)?$` lines and pairs them into
   `BASELINE` / `DISPATCH` / `VERIFY` blocks. The witness's own command text
   contains no `HOMEZ` record line, so a console **echo** can never be read as
   output; a **torn** line fails the strict match instead of matching by
   substring; a block without its `SPEAK` (the guest's own record) is torn and
   discarded.
2. **Exactly one dispatch per tile.** The dispatch goes through
   `nac-home-inject.sh`, which calls the **unchanged** stock
   `emulator-rt/guest/nac-home-cmd.sh` once and re-emits its own markers as
   records. `home_witness.assert_single_dispatch()` refuses a second dispatch
   from the witness; the injector counts its own invocations (`inject_count`);
   the master log is grepped for `NAC_HOME_PROBE` and for
   `NAC_HOME_TRACE force_input` count > 1. Any of those fails the tile.
3. **Counted requestShow over the whole HMI log.** The pre-dispatch count and
   the post-HOME count are both `busybox grep -ac '<marker>'
   /tmp/nac-combined-hmi.log` executed **in the guest**, carried in the record,
   and compared: `show_delta >= 1` is required.
4. **Fresh carousel pixels.** The HMI stream's own `last_rx` must be later than
   the dispatch (`frame_t >= dispatch_t`), the frame's non-black total must
   clear `SIX_HOME_PIXELS_<TILE>` (default 100000), and the carousel content
   region 320–1600 must be non-empty. Measured from the bridge's frames; a
   still captured before the command cannot pass.
5. **Crash gate.** Zero line-anchored `NAC_RT_CRASH sig=` in the console (an
   echo of the witness's own grep does not count), zero `NAC_RT_CRASH sig=`
   and zero `SIGSEGV|SIGABRT` in the HMI log, zero crash lines since dispatch.
6. **Per-tile JSON + D9 exit.** Each tile writes `<NN>-<tile>-home.json` and
   the accumulated `home-verdicts.json`; `summary.json.home_witness` carries
   `HW.summary_verdict()` (nav reported as `separate:nav`), and the run exits 0
   only when that verdict is green.

Every rule is fail-closed: a missing block, a garbled count, a `no-output`
reply, a double dispatch, a stale frame or a crash line is an explicit
`fail_closed` reason, never a pass.

## 3. Offline tests

`tests/test_home_witness.py` — 59 tests, no QEMU, no guest:

* **green path** (one dispatch, delta 1, fresh frame) is the only pass; the
  VUC variant is labelled as such; block order does not matter;
* **console artefacts**: echoed commands alone → no records, no verdict;
  an `NAC_TILE_HOME_CMD sent=1 … reply=ok` line in the console without the
  dispatch record → fail closed; torn `BEGIN`, two `BEGIN`s, missing `END`,
  missing `SPEAK`, duplicate `SPEAK`, a prefixed line, another run's token —
  each fails closed with its own reason;
* **dispatch gate**: `assert_single_dispatch` refuses the second; dispatch
  index 0/2/3 fails; two DISPATCH blocks fail; `master_injects=2`;
  `probe_markers>0`; injector missing on the guest;
* **reply gate**: missing reply, `no-output`, `error=…`, `sent=0`, VUC without
  a writer, VUC with a wrong frame;
* **requestShow gate**: zero delta, backwards count, missing/garbled counts;
* **pixel gate**: stale frame, missing timestamp, below threshold, missing
  threshold, empty/absent carousel region;
* **crash gate**: console line, crash since dispatch, HMI-log crash,
  HMI-log SIGSEGV; an echoed `grep 'NAC_RT_CRASH sig='` is not a crash;
* **summary**: all green passes; nav is `separate`, never masks the other five;
  any other tile red fails the run;
* **wire format** under a real `/bin/sh` with a busybox stand-in in an isolated
  guest root (`NAC_WIT_ROOT` / `NAC_WIT_BB`): staging ends in its OK marker,
  commands carry no record text, the count block emits exactly
  BEGIN/SPEAK/PAYLOAD/END, a missing log reads 0 (not empty), the stock
  injector's output is parsed, the VUC variant is parsed, and a second injector
  call is counted.

Run: `python3 -m unittest tests.test_home_witness -v`

## 4. Gated run commands (one tile per run)

Each line is ONE boot and ONE tile, so an abort (nav) cannot cost the others.
`<SLOT>` is 1..10; `SIX_EVIDENCE` is a short `/tmp` dir (the run dir the
witness creates inside it also has to be short: QEMU's QMP socket is bound
relative to its cwd). Build first if the worktree has no `emulator-rt/images`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, 2 slots during the build).

Common env (copy verbatim; `NAC_HOME_PROBE=0` is mandatory — the probe build is
the apps-run1 139 artefact, and the new witness fails such a run closed):

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 \
NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 \
SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300
```

| tile | one-line gated command |
|---|---|
| media | `cd <worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=media SIX_EVIDENCE=/tmp/hw-med-<SLOT> NAC_W1_BROKER_HOOK=1 NAC_TILE_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=jukebox sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py` |
| phone | `cd <worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=phone SIX_EVIDENCE=/tmp/hw-ph-<SLOT> NAC_W1_BROKER_HOOK=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py` |
| settings | `cd <worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=settings SIX_EVIDENCE=/tmp/hw-set-<SLOT> NAC_W1_BROKER_HOOK=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-hmi-settings sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py` |
| drive | `cd <worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=drive SIX_EVIDENCE=/tmp/hw-drv-<SLOT> NAC_W1_BROKER_HOOK=1 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py` |
| apps/internet | `cd <worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=apps SIX_EVIDENCE=/tmp/hw-app-<SLOT> NAC_RT_APP_SERVICES=1 NAC_W1_BROKER_HOOK=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py` |
| nav (separate) | `cd <worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=nav SIX_EVIDENCE=/tmp/hw-nav-<SLOT> NAC_RT_OWNER_MAP=1 NAC_W1_BROKER_HOOK=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py` |

The tile env blocks match `evidence/home-139-2026-12-06/run-home139.sh`, which
is the recipe apps-run1/run2 used; only `NAC_HOME_CMD_RETRIES=1` and
`NAC_HOME_PROBE=0` are pinned here because a retry/probe is a second dispatch.

## 5. Reading a run

* Witness lines: `SIX <tile> HOME command ok=True reply=sent=1 command=36 …`
  then `SIX <tile> home=True home_proof=counted-requestShow-1 open=True
  delta=1 frame_nonblack=… carousel=… reasons=[]`.
* `summary.json` → `home_witness` (`pass`, per-tile `verdict`) and
  `home_verdicts.<tile>` (the full `prove_home` dict).
* Exit code: 0 only when every non-nav tile is `open AND home`.

## 6. What is still no-claim

* **No runtime run has been made on this branch.** Everything above is offline:
  the module, the wiring, and 59 synthetic/real-shell tests. The first gated
  run is the discriminator.
* The nav tile is **expected to abort** (`SIGSEGV 0x38f8b2cc` in
  `libNavKit.NDS.so`) until the nav holder lane lands; the witness reports it
  as `separate:nav` and never lets it mask — or be masked by — the other five.
* The carousel pixel threshold (100000 non-black over 1920×720, region 320–1600
  non-empty) is calibrated on apps-run1 (`nonblack=129706` for the carousel
  alone, `466755` for a full carousel frame). It is a *rendered, not black*
  test, not a visual-correctness test: PNG review is still required (G2).
* `NAC_HOME_CMD_RETRIES=1` is a host/witness setting: the second press the old
  witness could issue is now forbidden by the harness, not by firmware.
