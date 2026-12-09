# g2 phone rerun (slot 8) with the B11+B12-fixed witness — 2026-12-09

**Lane:** `zeron/w5-rerun-phone` (worktree `/private/tmp/nac-w5/rerun-phone`) ·
**status:** gated rerun DONE — **PASS** · **owner claim:** none beyond the
witness verdict. `vehicle_tested=false`, `installable=false`.

Read with `GOALS.md` (G2/D3/D9), `notes/STATUS-2026-12-09.md` (wave-5b phone
row: no-claim on the VERIFY read race), `notes/verify-race-fix-2026-12-09.md`
(B11) and `notes/inject-window-fix-2026-12-09.md` (B12).

---

## 1. What was rerun

The wave-5b phone boot (`/tmp/w5g2/g2-phone-2`,
`evidence/g2-2026-12-09-wave5b/phone-slot2/` on `zeron/w5-g2-phone-apps`) was
`open=True home=False` no-claim because the witness snapshotted a torn VERIFY
block and the double-dispatch rule counted the whole master log. This rerun
uses the merged B11 read-ordering fix and the B12 injector-window rule on
`origin/main` @ `1f87561a` in a fresh worktree/ image.

Branch ancestry checked: B10 `7dc37bc7`, B11 `9ec51b3b`/`bd955f98`, B12
`d197af04`/`6db8be2f` all present.

## 2. Image

Built once with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (one drive-rerun
QEMU was live on slot 7 during the build; inside the brief's 2-slot build cap):

`emulator-rt/images/rt.cpio.gz` sha256
`ca448084537dc1309edd60ac0a56233dbcde3b6544579f69c2b1e4e34d0d04e7`

## 3. Exact command (gated, slot 8)

```
cd /private/tmp/nac-w5/rerun-phone && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 NAC_PROFILE_DET=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_W1_BROKER_SECS=150 sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile phone --evidence /tmp/w5g2/g2-phone-2b
```

Gate: `qemu-gate: acquired slot 8 (pid 74202)`.

## 4. Evidence and markers

Evidence: `evidence/g2-2026-12-09-wave5b/phone-slot8-rerun/`
(`console-final.log`, `g2-verdicts.json`, `01-phone-open.png`,
`01-phone-home.png`, `markers.txt`, `SHA256SUMS`).

Witness verdict (`g2-verdicts.json`): `g2_pass=true`, `open=true`,
`home=true`, `home_proof=counted-requestShow-1`, `home_reasons=[]`,
`show_delta=1`.

Key console markers (exact lines in `markers.txt`):

- `NAC_MASTER_WAIT owned=1 wait=18s attempt=1 pid=1024 lived=0 comm=UIFwkMasterProc`
- `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1`
- `NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005`
- `NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived`
- `NAC_HOME_TRACE trigger_filters self=… cmd=5 flag=1 real=1` →
  `NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1`
- `HOMEZ 65e96357 PAYLOAD BASELINE show_count=1` →
  `PAYLOAD DISPATCH inject_count=1` →
  `PAYLOAD VERIFY show_count=2`
- `PAYLOAD VERIFY hmi_log_crash=0 hmi_log_sigs=0 master_injects=1 probe_markers=0`

Windowed B12 fields: `dispatch.inject_count=1`,
`dispatch.window_home_inputs=1` (`window_force_inputs=[36]`,
`window_other_inputs=[]`), `dispatch.blocks=1`,
`verify.master_injects_whole_log=1` (reported only, never a rule).

Open frame: real shipped Phone frame 1920×720, `pixels=11904`, sha256
`eb212e85b679d8d0d5a5ad709fb0be2e947e4797432afc1c67344d6f7ca8799a`.
HOME frame: fresh, `nonblack=584691` (threshold 100000),
`carousel_nonblack=248800`.

No `SIX witness exception:` line. 0 crash lines.

## 5. Caveats (labelled, not claims)

- `NAC_PROFILE_MOCK_READY` is absent from the g2 console: the stub's stderr
  goes to guest `/tmp/nac-profile-mock.log`, which the g2 witness does not
  export (B13 systemic log-export gap). Arm-liveness rests on the `DET`
  marker + `owned=1` + the acked single dispatch (`sent=1 command=36
  reply=ok`), the same reading the wave-5b/5c board uses.
- `NAC_MASTER_CENSUS … appfwk=` is empty on this owned run; recorded
  verbatim, not interpreted.

## 6. Honesty

QEMU ran only through `tools/qemu_gate.sh` on slot 8 (`snapshot=on` lane), and
nothing was left running by this lane (the gate released; no lock in the
worktree). No firmware, NAND/eMMC/SWL or shipped QML/binary bytes were touched.
This is an emulator-lane witness verdict only: `vehicle_tested=false`,
`installable=false`.
