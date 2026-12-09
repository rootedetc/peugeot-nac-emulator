# Wave-5 content lanes run A (2026-12-09) — L9, L4, L7-A

**Agent:** fleet subagent `cl-a` · **worktree** `/private/tmp/nac-w5/cl-a` ·
**branch** `zeron/w5-cl-a` (from `origin/main` `d93ae8a5`) · **slot** 4 ·
**image** `emulator-rt/images/rt.cpio.gz` sha256
`acebc69245446e2ab46f893334b35ce675acafdc22965c27d5122d4d8622f679`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, built once for all three
lanes).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a vehicle or install claim.

Post-B8-verdict switch applied: `NAC_PROFILE_DET=1` prepended to L4 and L7;
L9 keeps `NAC_PROFILE_DET=0` on purpose (card control).

## Per-lane verdict table

| Lane | Run dir | Verdict | Accept markers found | Missing / discriminator |
|---|---|---|---|---|
| L9 ext-temp run9A | `/tmp/w5/ext9a-4` (+ inv1 preserved) | **no-claim (B8 stall)** | fixture lines pre-master in 4/4 boots | owned=1, 405 peer, `NAC_MOCK_VEHICLE_EXTRA id=405`, `CExtTemperature`/`TemperatureGroup` |
| L4 drive run3 | `/tmp/w5/drive-r3-4` | **no-claim (OBC chain unobserved, content region 0)** | master `owned=1` 8 s; open frame 23428 px; 23 post-launch registers; 17 `EXTRA` overrides; `det` arm-live by `NAC_PROFILE_DET=1` | `CObcLogic::` in the captured app log; next: capture the full app log / `newSignalNotification` connect |
| L7 internet A | `/tmp/w5/iw-a4` | **control markers PASS** (B comparison pending on another slot) | `NAC_PCL_SEED_DONE … ok=9 fail=0`; `NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off`; no `NAC_WIFI_MOCK_NAME_OWNED`; apps open 19956 px | B (typed WiFi mock) runs elsewhere; compare frames |

---

## L9 — ext-temp run9A (card §1 L9, control `NAC_PROFILE_DET=0`)

Command (verbatim card line, `$SLOT=4`):

```sh
cd /private/tmp/nac-w5/cl-a && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=0 SIX_TILES=media SIX_EVIDENCE=/tmp/w5/ext9a-4 SIX_BOOT_RETRIES=3 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Env forwarding audit (`tools/env_forwarding_audit.py`, before the run):
`NAC_RT_SMP`, `NAC_RT_STREAM_PARK`, `NAC_RT_MEM`, `NAC_RT_SEED_RCT`,
`NAC_RT_APP_SERVICES`, `NAC_RT_EXT_TEMP_AVAIL` = `forwarded:prefixed`;
`NAC_MOCK_EXT_TEMP_RAW`, `NAC_MOCK_VEHICLE_LOG_SENDS`,
`NAC_MOCK_VEHICLE_VERBOSE`, `NAC_PROFILE_DET` = `forwarded:verbatim`.
Nothing inert in the card line (`NAC_QEMU_SLOTS`/`NAC_QEMU_SLOT_PREF`/`SIX_*`
are host-only by design).

**Result: 4 boots, 4 master-guard stalls.** The witness did one labelled
retry per invocation (`SIX_BOOT_RETRY reason=no_master attempt=2`), and since
`SIX_BOOT_RETRIES>1` is implemented as a single retry (see finding below) the
card command was invoked a second time to complete the card's intended
retry budget. All four boots:

```
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=… lived=0 comm=UIFwkMasterProc
NAC_MASTER_RETRY reason=not_owned attempt=2
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=… lived=0 comm=UIFwkMasterProc
NAC_MASTER_START_FAILED attempts=2
NAC_MASTER_CENSUS … sensor= appfwk=        (empty appfwk = the B8 stub died before notify)
```

Per the card and fleet rules this is a **lane no-claim**, not a content
verdict. No retry-guessing beyond the card's labelled budget.

Partial evidence that still stands (all four boots, fixture question):
`NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 hex=01` and
`NAC_EXT_TEMP_AVAIL_SEED key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01
source=emulator-fixture` both appear **below** the first `NAC_MASTER_START
attempt=1` line (e.g. boot1 lines 492/513 vs master 664). So the pre-master
PCL fixture from run7/8's merge regression was **present** in every stalled
boot of this run; the stalls are the B8 base rate, not a missing fixture.

`SENSOR_RENAME_ARMED`: **absent** in all four consoles (grep count 0) — no env
leak from another lane, as variant A requires.

**Next discriminator (card):** a boot with `owned=1`; only then read the
`registerFor` peer with cumulative ids containing 405, `NAC_MOCK_VEHICLE_EXTRA
id=405` and the master-side `CExtTemperature`/`TemperatureGroup` lines from
`/tmp/nac-hmi-master.log`.

**Evidence:** `evidence/wave5-exttemp-run9a-2026-12-09/boot{1..4}/`
(console logs, `summary.json`, final PNG; boot1/2 = first invocation,
boot3/4 = second).

### Finding: `SIX_BOOT_RETRIES=N>1` is one retry per invocation

`tools/six_tile_witness.py` (~line 2301) reads `SIX_BOOT_RETRIES` but performs
a single `if retries > 0:` retry, not a loop; the value only gates on/off.
The card's `SIX_BOOT_RETRIES=3` therefore yields at most two boots per
process. Not inert (0 disables the retry) but misleading; a card that wants
three retries must re-invoke the witness.

---

## L4 — drive run3 (card §1 L4, `NAC_PROFILE_DET=1` prepended)

Command: the card line with `NAC_PROFILE_DET=1` prepended (`$SLOT=4`,
`EV=/tmp/w5/drive-r3-4`). Two harness facts had to be handled before it could
boot, both recorded here because they are shared-code findings:

1. **Entry line 1244 bytes > `ENTRY_LINE_LIMIT` 1015** (`tools/qemu_rt3.py`):
   the card line aborted pre-QEMU (`guest entry line is 1244 bytes…`). Fixed
   in this worktree (commit `84e4fe75`) by adding `'NAC_MOCK_VEHICLE_'` to
   `DIAG_ENV_PREFIXES`, the designed mechanism that exports diagnostic
   families in a short preamble before the entry line instead of riding on
   it. After the fix: `guest confirmed the entry (NAC_ROOTFS_OK) after 987
   bytes`. Tests: `tools/test_qemu_rt3_stock.py` 23 checks OK (with
   `NAC_RT_STREAM_PARK=0`), `tests.test_qemu_rt3_extra_sd` 10 OK,
   `tests.test_b8_det_forwarding` + `tests.test_profile_mock_det` 28 OK.
2. `NAC_MOCK_VEHICLE_SIGNALS=…` was passed through `env '…'` because zsh does
   not treat a *quoted* assignment word as an env prefix (the card assumes
   sh/bash). The value bytes are unchanged.

Env forwarding audit (before the run): every card name is classified
`forwarded:prefixed` (`NAC_RT_STREAM_PARK`, `_MEM`, `_SMP`, `_TCG_THREAD`,
`_AEC_DEBUG`, `_AFW_NATIVE`, `_CRASH_PRELOAD` (diag-preamble), `_STATUSLINE_FORCE`,
`_APP_SERVICES`, `_FAKE_UNITS`, `_SEED_RCT`, `_SEED_RCT_FACTORY`, `_PCL_FIXTURE`,
`_PCL_FIXTURE_APPS`, `_DLT` (diag-preamble), `_VEHICLE_KIND`, `_EV_ENABLED`) or
`forwarded:verbatim` (`NAC_MASTER_OWN_WAIT_SECS`, `NAC_MOCK_VEHICLE_*`,
`NAC_PROFILE_DET`). Nothing inert.

**Run result (one boot, `SIX_BOOT_RETRIES=0`):**

- `NAC_MASTER_WAIT owned=1 wait=8s attempt=1` — det arm owned immediately.
- `NAC_TILE_APP_LAUNCH tile=drive pid=3086 port=5861` and
  `SIX drive open pixels=23428` (frame sha256 `1862735…b51fe9`, stream
  `drive`, sequence 12) → the shipped Drive app opened with real pixels.
- `NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=82 total=264 ids=485,517,…` (line
  truncated in the console: the log cap was NOT raised, so U1's untruncated
  `ids=` is still missing) and 17 `NAC_MOCK_VEHICLE_EXTRA id=…` overrides
  applied (368, 404, 755, 812, 813, 752, 487, 473, 346, 744, 806–811, 818).
- HOME: `home=False home_proof=fail-closed delta=0` (`base=1 after=1`) — not
  L4's question, recorded only.

**Readout** (`tools/drive_content_readout.py --evidence /tmp/w5/drive-r3-4`):

```
DRIVE CONTENT verdict=no-content reason=content region 0 < threshold 200 (the 2026-12-06 shape; sensor ids alone are not rendering)
ACCEPT region_nonblack=0 threshold=200 obc=none
console: launch_line=1683 post_launch_registers=23 chain={'obc_notify': 0, 'obc_gate': 0, 'conso_odb': 0, 'conso_inst': 0, 'conso_traj': 0, 'auton_odb': 0, 'autonomie': 0, 'vit_moy': 0, 'dist_trajet': 0}
```

U3: `grep -ac 'requestShow name=DRIVE_3515SkinLogic'` = **0**.

**Verdict: no-claim.** The OBC notification was not observed reaching
`CObcLogic` (zero chain markers) and the content region is 0 px. The
never-called vs not-captured fork is **not decided**: the witness dumps only
the last 60 lines of `/tmp/nac-tile-apps/drive.log` at open time
(`SIX_LOG_drive` block present in the console), and by then the OBC startup
lines, if any, have scrolled out. This is not a negative about `CObcLogic`.

**Next discriminator (card §5-B path):** while the app is alive, grep the
full `/tmp/nac-tile-apps/drive.log` for `CObcLogic::` (e.g. extend the
witness marker grep from `NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#` to include
`CObcLogic::`); zero lines in the full log ⇒ the OBC business app never
subscribed → inspect its `newSignalNotification` connect
(`Error: Cannot connect to newSignalNotification`) and
`Fail to get instance of SensorFrameworkService`; lines present ⇒
`STATE_OBC_PRESENT` is the gate and the §5-A presence/config experiment is
next.

**Evidence:** `evidence/wave5-drive-run3-2026-12-09/` (console logs,
`summary.json`, `home-verdicts.json`, carousel/open/home/final PNGs,
`drive-content-readout.txt`).

---

## L7 internet A (control) (card §1 L7, variant A only, `NAC_PROFILE_DET=1` prepended)

Command (card line A, `$SLOT=4`, `NAC_PROFILE_DET=1` prepended):

```sh
cd /private/tmp/nac-w5/cl-a && NAC_PROFILE_DET=1 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app NAC_WIFI_MOCK=0 SIX_TILES=apps SIX_EVIDENCE=/tmp/w5/iw-a4 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Env audit: `NAC_RT_STREAM_PARK`, `NAC_RT_SMP`, `NAC_RT_MEM`,
`NAC_RT_PCL_FIXTURE`, `NAC_RT_PCL_FIXTURE_APPS` = `forwarded:prefixed`;
`NAC_WIFI_MOCK`, `NAC_PROFILE_DET` = `forwarded:verbatim`. Nothing inert.
Entry line 839 bytes (under the cap).

**Run result (one boot):** `NAC_MASTER_WAIT owned=1 wait=9s`; the apps tile
(InternetApplication, port 5560) opened with a real frame, `SIX apps open
pixels=19956` (frame sha256 `99fb0571…0d4b1c`, stream `apps`, sequence 10,
nonblack 355847). HOME not required here and was fail-closed (`base=1
after=1`), recorded only.

**A's accept markers (control):**

```
NAC_PCL_SEED_DONE app=ovip-sys-conn-internet-app ok=9 fail=0
NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off
NAC_WIFI_MOCK_HOOK_SOURCED=1
NAC_WIFI_MOCK_HOOK=skipped reason=knob_off
```

`NAC_WIFI_MOCK_NAME_OWNED` count = **0** (required absent). A does not judge
Internet content by itself: B (typed `WIFI.MgrService` mock) runs on another
agent's slot and is compared against this frame.

**Verdict: A PASS as the control**; content verdict waits on B. If B ≈ A with
the reply accepted, the card's U1 reading applies (`InternetApi.features.*
.available` never set; the mock is not the lever). The console has no
`Cannot Spy persistence parameters as SEM service is not available` (PCL
half happened: 9/9 seeded).

**Evidence:** `evidence/wave5-internet-A-2026-12-09/` (console logs,
`summary.json`, `home-verdicts.json`, carousel/open/home/final PNGs,
`wifi-markers.txt`).
