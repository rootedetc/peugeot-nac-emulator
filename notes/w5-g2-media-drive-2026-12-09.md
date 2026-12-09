# Wave-5b g2 media + drive, slot 1 (2026-12-09)

**Lane:** worktree `/private/tmp/nac-wave2/w2-g2-01`, branch
`zeron/w5-g2-media-drive` (from `origin/main` @ `8488f9aa`, carries the B10
witness fix `7dc37bc7` and the B8 v2 det stub `5b9b9b24`).
**Runs:** one gated boot per tile, sequential, slot 1, run root
`/tmp/w5g2/g2-<tile>-1`. `NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G`,
`NAC_HOME_CMD_RETRIES=0`, `NAC_PROFILE_DET=1`, SSW chain
`NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1
NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0`, plus the tile env from
`tools/wave2_launch.py --lane g2`.
**Image:** `emulator-rt/images/rt.cpio.gz` sha256
`ee50d1befb6b19aba6bcb4427fceaaaa1f705dc24b2ee89cb2bb6632d691843c`
(built once in this worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`;
`strings emulator-rt/guest/libNacProfileMock.so | grep NAC_PROFILE_DET` hits).
**Honesty:** `vehicle_tested=false`, `installable=false`. A pass below is a
guest-emulator witness pass only, never on-car or flashable proof.

## Per-tile verdicts

| tile | arm-live | owned | `filter_ret` | requestShow base→after | open | home | tag | verdict |
|---|---|---|---|---|---|---|---|---|
| media | `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` | `owned=1 wait=19s attempt=1` | `cmd=5 flag=1 ret=1` | 1→2 (delta 1) | **true** (pixels=10712) | **true** (`counted-requestShow-1`) | final | **pass** |
| drive | `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` | `owned=1 wait=15s attempt=1` | `cmd=5 flag=1 ret=1` | 1→2 (delta 1) | **true** (pixels=25818) | **false** (verify block torn at snapshot) | final | **no-claim** |

Per-tile accept is `open=True AND home=True`: **media passes; drive does not
(open only)**.

## Exact marker lines

### media (`evidence/g2-2026-12-09-wave5b/media-slot1/`, raw `/tmp/w5g2/g2-media-1`)

```
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_MASTER_WAIT owned=1 wait=19s attempt=1 pid=1016 lived=0 comm=UIFwkMasterProc
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_TRACE trigger_command self=0x19c34c4 bytes=0f012405 hks=1 real=1
NAC_HOME_TRACE trigger_filters self=0x19c34c4 cmd=5 flag=1 real=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
NAC_HOME_TRACE broker_entry self=0x1a2b0c0 cid=0x7ea4b120 cmd=36 real=1
NAC_HOME_TRACE force_input self=0x19c3220 cmd=36 real=1
HOMEZ 303e7de6 PAYLOAD BASELINE show_count=1
HOMEZ 303e7de6 PAYLOAD VERIFY show_count=2
G2 media open=True pixels=10712 frame_sha256=781175fa1d8575675f0431e368135ee1a61defb021cd5628a2b1dfd8df973375 reasons=[]
G2 media home=True home_proof=counted-requestShow-1 delta=1 frame_nonblack=466755 carousel=130864 fresh=True reasons=[]
G2 DONE tile=media pass=True exit=0 tag=final
```

### drive (`evidence/g2-2026-12-09-wave5b/drive-slot1/`, raw `/tmp/w5g2/g2-drive-1`)

```
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_MASTER_WAIT owned=1 wait=15s attempt=1 pid=1316 lived=0 comm=UIFwkMasterProc
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_TRACE trigger_command self=0x1e05aac bytes=0f012405 hks=1 real=1
NAC_HOME_TRACE trigger_filters self=0x1e05aac cmd=5 flag=1 real=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
NAC_HOME_TRACE broker_entry self=0x1e73d58 cid=0x7eabe0d0 cmd=36 real=1
NAC_HOME_TRACE force_input self=0x1e05808 cmd=36 real=1
HOMEZ ad59dc34 PAYLOAD BASELINE show_count=1
HOMEZ ad59dc34 PAYLOAD VERIFY show_count=2
HOMEZ ad59dc34 PAYLOAD VERIFY master_injects=2
G2 drive open=True pixels=25818 frame_sha256=82fed759bc52269f6e77fb07bf73e57e92b6fc520b0a856934f2e6f3f957b884 reasons=[]
G2 drive home=False home_proof=guest-show-without-frame (rejected) delta=1 frame_nonblack=466755 carousel=130864 fresh=True
  reasons=['verify block torn (no clean SPEAK/END)', 'master inject count missing or garbled']
G2 DONE tile=drive pass=False exit=1 tag=final
```

## Reading the two common deviations from the expected line

* **`G2 LANE_ENV` is absent** in both consoles. `g2_combined.apply_lane_env()`
  only prints keys it had to add; the launcher line already pins every
  `LANE_ENV`/`LANE_ENV_PINNED` key, so it printed nothing. The SSW/DET knobs
  are not part of `LANE_ENV` at all - they are read from the environment
  (`NAC_HOME_SSW readback=…` and `NAC_RT_PROFILE_MOCK_DET det=1` prove they
  reached the guest).
* **`NAC_PROFILE_MOCK_READY det=1 single_client=1` is absent** from both
  consoles. The stub writes its markers to stderr, which `hmi-start.sh`
  redirects to the guest's `/tmp/nac-profile-mock.log`; the g2 witness does not
  export that file. Arm-liveness is instead evidenced by the DET marker printed
  by `hmi-start.sh`, `owned=1`, and the acked single dispatch. This is a
  limitation of the evidence, not an inert arm - but the READY line itself is
  no-claim here.
* **`filter_ret` logs `cmd=5`, not `cmd=36`**: the filter stage reads the
  second word of the `0f 01 24 05` vehicle frame; the dispatch then reaches
  `broker_entry`/`force_input` as `cmd=36`. What matters is `flag=1 ret=1`
  (accept) - the wave-4 no-SSW lanes dropped at `flag=0 ret=0`.

## Drive no-claim (exact cause)

`home=False` even though the dispatch was single and acked (`sent=1
command=36 reply=ok`), the counted requestShow grew 1→2, and the carousel
frame was fresh (`carousel=130864`). The g2 witness takes its verdict as soon
as the count grew + a fresh frame + pixels cleared threshold, i.e. while the
VERIFY block was still being written; its snapshot had no `END VERIFY` and no
`master_injects` line, so `prove_home` failed closed. The final console text
contains the complete block (above), so the open question is the witness read
race, not the HOME path. **Next discriminator:** make the witness wait for
`END VERIFY` (or re-read the final console) before `prove_home`; rerunning the
same line and hoping for a different interleaving is retry-guessing and would
not be a result.

## Absence checks

* `SIX witness exception:` - **none** in either console (B10 fix in effect).
* Crash lines: 0 in both consoles, 0 since dispatch, 0 in the HMI log (drive
  verdict counters), no `NAC_RT_CRASH sig=` in the media run.
* No QEMU left by this lane (the two runs exited; gate slot 1 released).
  The empty `.qemu-rt.lock` file in this worktree predates the runs
  (2026-12-08) and is not held (flock free after the runs).
