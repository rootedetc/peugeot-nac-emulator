# Wave-5b g2 drive rerun with the B11+B12 witness — 2026-12-09

**Lane:** `zeron/w5-rerun-drive` (worktree `/private/tmp/nac-w5/rerun-drive`,
slot 7) · **status:** PASS · **owner claim:** none.
`vehicle_tested=false`, `installable=false`.

Rerun of the 2026-12-09 wave-5b drive boot (`/tmp/w5g2/g2-drive-1`, evidence
`evidence/g2-2026-12-09-wave5b/drive-slot1/`), which was no-claim on the
VERIFY read race (B11) and the whole-log inject count (B12). Read with
`GOALS.md` (G2/D3/D9), `notes/STATUS-2026-12-09.md` (wave-5b drive row),
`notes/verify-race-fix-2026-12-09.md` (B11) and
`notes/inject-window-fix-2026-12-09.md` (B12, the rerun line).

## 1. Setup

* Worktree branched from `origin/main` @ `1f87561a`, which carries
  B10 (`7dc37bc7`), B11 (`177eb2a0` merge of `zeron/w5-verify-race-fix`) and
  B12 (`1f3702af` merge of `zeron/w5-inject-window-fix`).
* Image built once: `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` →
  `emulator-rt/images/rt.cpio.gz` sha256
  `819c1bd9a71f113b3446f3aea414c6cb09d38ac1d53774f6e32fb8cacf2a8c8a`.

## 2. Run (exact line, slot 7)

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 NAC_PROFILE_DET=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_W1_BROKER_SECS=150 sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile drive --evidence /tmp/w5g2/g2-drive-1b
```

Raw run dir `/tmp/w5g2/g2-drive-1b`; committed evidence
`evidence/g2-2026-12-09-wave5b/drive-slot7-rerun/` (console-final.log,
g2-verdicts.json, both PNGs, markers.txt, SHA256SUMS).

## 3. Verdict

`G2 DONE tile=drive pass=True exit=0 tag=final` · `g2_pass=true` ·
`verdict=pass` · `separate=false`.

| Field | Value (source) |
|---|---|
| `open` | `True` — real shipped Drive frame 1920×720, 28807 nonblack px, sha256 `44d919f4…a98b437231` (g2-verdicts.json) |
| `home` | `True` |
| `home_proof` | `counted-requestShow-1`, `show_delta=1`, `baseline=1`, `show_count=2` |
| carousel requestShow | `BASELINE show_count=1` → `VERIFY show_count=2` (console) |
| `dispatch.inject_count` | `1` |
| `dispatch.window_home_inputs` | `1` (`window_force_inputs=[36]`, `window_other_inputs=[]`) |
| `verify.master_injects_whole_log` | `2` — reported only, not a rule |
| master | `owned=1 wait=13s attempt=1` (no START_FAILED) |
| arm-live | `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` |
| SSW chain | `NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005`; `NAC_HOME_VUC SHIM=1 … method=commandReceived` |
| filter | `trigger_filters cmd=5 flag=1` → `filter_ret cmd=5 flag=1 ret=1` |
| witness exceptions | **0** (`SIX witness exception:` absent) |
| crash lines | **0** (`crash_lines_console=0`, `hmi_log_crash=0`, `hmi_log_sigs=0`) |

## 4. Exact marker lines (console-final.log)

```
NAC_MASTER_CENSUS attempt=1 bus=556 mocks=643,627 carinfo=624 sensor= appfwk=
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1314 lived=0 comm=UIFwkMasterProc
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_DIAG_EXPORT_OK_NAC_HOME_SSW=1,0x24,5
NAC_DIAG_EXPORT_OK_NAC_HOME_SSW_AUTO=0
NAC_DIAG_EXPORT_OK_NAC_HOME_VUC=1
NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived cm=0x11b8bdc real=1
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_TRACE broker_entry self=0x124b140 cid=0x7edb90d0 cmd=98079 real=1
NAC_HOME_TRACE force_input self=0x11b8938 cmd=98079 real=1
NAC_HOME_TRACE broker_entry self=0x124b140 cid=0x7edb90d0 cmd=36 real=1
NAC_HOME_TRACE force_input self=0x11b8938 cmd=36 real=1
NAC_HOME_TRACE trigger_filters self=0x11b8bdc cmd=5 flag=1 real=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
HOMEZ 8c731f30 PAYLOAD BASELINE show_count=1
HOMEZ 8c731f30 PAYLOAD DISPATCH inject_count=1
HOMEZ 8c731f30 PAYLOAD VERIFY show_count=2
HOMEZ 8c731f30 PAYLOAD VERIFY hmi_log_crash=0
HOMEZ 8c731f30 PAYLOAD VERIFY hmi_log_sigs=0
HOMEZ 8c731f30 PAYLOAD VERIFY master_injects=2
HOMEZ 8c731f30 PAYLOAD VERIFY probe_markers=0
```

Witness stdout:

```
G2 drive open=True pixels=28807 frame_sha256=44d919f4…a98b437231 reasons=[]
G2 drive HOME command ok=True sent=1 command=36 reply=ok
G2 drive home=True home_proof=counted-requestShow-1 delta=1 frame_nonblack=582513 carousel=246622 fresh=True reasons=[]
G2 DONE tile=drive pass=True exit=0 tag=final
```

## 5. B12 reading (windowed vs whole-log)

The windowed rule sees exactly one injector dispatch:
`inject_count=1`, `window_home_inputs=1` (the only in-window
`force_input` is `cmd=36`). The whole-log count is 2 because the Drive app's
startup keyboard input logs `broker_entry`/`force_input cmd=98079` before the
HOME dispatch; it is reported as `master_injects_whole_log=2` and is not a
pass rule. This is the exact shape predicted by
`notes/inject-window-fix-2026-12-09.md` §5.

## 6. Caveats / no-claim hygiene

* `NAC_PROFILE_MOCK_READY det=1` is not in the g2 console: stub stderr lands
  in guest `/tmp/nac-profile-mock.log`, not exported by the g2 witness.
  Arm liveness is carried by the DET marker + `owned=1` + the acked dispatch
  (`sent=1 command=36 reply=ok`), as in the other wave-5b lanes.
* `G2 LANE_ENV` line absent (launcher pre-pins the LANE_ENV keys); the
  SSW/DET/VUC knobs are proven by the guest readbacks above instead.
* One `grep` hit for crash-like words in the console is an echoed shell
  pattern inside the HOME script (`…gmentation fault|SIGSEGV|SIG…`), not a
  crash; the counted crash lines are 0.
* Single sample: this rerun is one boot. It removes the two recorded no-claim
  reasons; it does not change the G2 all-six tally (drive now PASS alongside
  media/apps/settings, phone rerun still pending, nav separate:nav).

## 7. No-claim

QEMU ran only through `sh tools/qemu_gate.sh` on slot 7 with `snapshot=on`;
no firmware, NAND/eMMC/SWL or shipped QML/binary bytes were written. No QEMU
or gate lock is left behind by this lane. This is emulator evidence only,
not on-car or installable proof.
