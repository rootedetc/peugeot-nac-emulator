# w5 g2 lane — phone + apps on slot 2 (wave-5b)

**Lane:** worktree `/private/tmp/nac-wave2/w2-g2-02`, gate slot **2**, branch
`zeron/w5-g2-phone-apps` from `origin/main` @ `8488f9aa` (fetched 2026-12-09
~10:10 local). The B10 witness fix merge `7dc37bc7` is confirmed an ancestor of
the checkout (`git merge-base --is-ancestor`).

**Image (built once, used by both tiles):** `NAC_RT_MINIMAL=1 python3
tools/prepare_rt.py` in this worktree; `emulator-rt/images/rt.cpio.gz` sha256
`62ed1aecd1bf2a3b1f06e10fd800ba4c3a772a211b8a342a9313e0477bf277df`.
The rebuilt guest `libNacProfileMock.so` carries the `NAC_PROFILE_DET` string
(staging check `grep -c` = 1).

**Env discipline:** `NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1`, final
`NAC_RT_MEM=1G`, `NAC_HOME_CMD_RETRIES=0`, `NAC_PROFILE_DET=1` plus the SSW
HOME chain, appended at the end of the canonical `tools/wave2_launch.py` env
prefix, immediately before `sh tools/qemu_gate.sh`:

```
NAC_RT_MEM=1G NAC_PROFILE_DET=1 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5
NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0
```

The launcher's single-tile plan names `w2-g2-01` / `g2-<tile>-1`; the run used
the assigned worktree `w2-g2-02` and the fleet run-dir convention
`/tmp/w5g2/g2-<tile>-<slot>` (`g2-phone-2`, `g2-apps-2`). Nothing else in the
generated line changed. One boot per tile, `SIX_TILE_RETRIES=0`, run
sequentially in this one worktree; no retry.

**Honesty:** `vehicle_tested=false`, `installable=false`. Two boots, small
sample; every statement below is tied to a committed log line.

## Per-tile verdicts

Accept = `open=True` AND `home=True`.

| tile | open | home | g2_pass | verdict | requestShow base→after (delta) | HOME dispatch | master | crashes | `SIX witness exception` |
|---|---|---|---|---|---|---|---|---|---|
| phone | **True** | False | False | no-claim | 1 → 2 (+1) | cmd=36 single, sent=1 reply=ok | `owned=1 wait=21s attempt=1` | 0 | NONE |
| apps | **True** | **True** | **True** | **pass** | 1 → 2 (+1) | cmd=36 single, sent=1 reply=ok | `owned=1 wait=13s attempt=1` | 0 | NONE |

**phone: NOT accepted (no-claim).** Open frame is real (`stream: phone`,
1920x720, sha256 `d15f26ef1248112bafec6428f5657f99f9aa55d55e1f1a4e251f7f73e51372d5`).
HOME ran the stock 0x20 path once and the carousel requestShow count moved
1→2, but `prove_home` failed closed on `verify block torn (no clean
SPEAK/END)`. The final console contains a complete VERIFY block
(`BEGIN`/`SPEAK`/5 `PAYLOAD`/`END`, console lines 1527–1534), so the block was
torn in the snapshot the verdict read, not in the final capture. Mechanism is
not proven: `g2_combined.py` stage 4 can leave its wait as soon as the
`show_count` payload, a fresh frame and the pixel threshold are satisfied
(`tools/g2_combined.py:739-743`), i.e. possibly before `END VERIFY` reached the
console. **Next discriminator:** require a complete VERIFY block (single
SPEAK, `END` present) before computing the verdict, or dump the raw console
tail at verdict time, then rerun phone.

**apps: ACCEPTED.** `open=True` (real `apps` stream frame, sha256
`110af2a83068dbf2644ebdc4178aceb17312ce1d1ea785cbdca1211191572f1b`) and
`home=True home_proof=counted-requestShow-1 delta=1`, fresh carousel frame
(247736 non-black), `master_injects=1`, 0 crash lines, no witness exception.

## Marker lines (verbatim)

phone (`evidence/g2-2026-12-09-wave5b/phone-slot2/console-final.log`):

```
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_MASTER_WAIT owned=1 wait=21s attempt=1 pid=1013 lived=0 comm=UIFwkMasterProc
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_FILTER name=ssw ret=1 line=0000000f,00000000,00000024,00000005,00000000,012d07b0
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
HOMEZ 749c0082 PAYLOAD BASELINE show_count=1
HOMEZ 749c0082 PAYLOAD VERIFY show_count=2
G2 phone open=True pixels=11904 frame_sha256=d15f26ef1248112bafec6428f5657f99f9aa55d55e1f1a4e251f7f73e51372d5 reasons=[]
G2 phone home=False home_proof=guest-show-without-frame (rejected) delta=1 frame_nonblack=467704 carousel=131813 fresh=True reasons=['verify block torn (no clean SPEAK/END)']
```

apps (`evidence/g2-2026-12-09-wave5b/apps-slot2/console-final.log`):

```
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1311 lived=0 comm=UIFwkMasterProc
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_FILTER name=ssw ret=1 line=0000000f,00000000,00000024,00000005,00000000,01d41698
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
HOMEZ a815009d PAYLOAD BASELINE show_count=1
HOMEZ a815009d PAYLOAD VERIFY show_count=2
G2 apps open=True pixels=22208 frame_sha256=110af2a83068dbf2644ebdc4178aceb17312ce1d1ea785cbdca1211191572f1b reasons=[]
G2 apps home=True home_proof=counted-requestShow-1 delta=1 frame_nonblack=583627 carousel=247736 fresh=True reasons=[]
```

Both boots: filter chain for the injected line
`0f 00 24 05 ...` full pass (`faceplate/ssw/audio/displayctx/steering ret=1`
on the first pass; `NAC_HOME_TRACE trigger_filters … cmd=5 flag=1`), the
`filter_ret cmd=5 flag=1 ret=1` line is the chain return for that VUC frame
(the frame's command byte reads as `cmd=5`; there is no `filter_ret cmd=36`
line in this build). No crash lines, no `SIX witness exception:` in either
console.

## Caveats / no-claim labels

- **`G2 LANE_ENV` line absent in both boots.** `apply_lane_env()` prints only
  the keys it newly sets (`tools/g2_combined.py:1058-1061`); the launch line
  already pinned `NAC_W1_BROKER_HOOK/NAC_W1_ONCE/NAC_W1_BROKER_SECS` and both
  SIX retries were 0, so it had nothing to print. The guest env echo shows the
  pins applied (`NAC_HOME_SSW=1,0x24,5 … NAC_PROFILE_DET=1` in the guest
  command line, console line 370/405) and the `NAC_HOME_SSW set/readback`
  lines prove the chain ran.
- **Stub-level arm-live is unverified.** `NAC_RT_PROFILE_MOCK_DET det=1
  single_client=1` (hmi-start's arm marker) is present, but
  `^NAC_PROFILE_MOCK_READY det=1` and the `REGISTER`/`NOTIFY det=1` edges are
  **not in the console**: the stub's markers go to `/tmp/nac-profile-mock.log`
  and `g2_combined` does not surface the `SIX_PROFILE_STUB` block that
  `six_tile_witness` prints. Per the strict rule a missing READY reads INERT,
  but here the absence is explained by this lane's log routing, not by
  `det=0`; the honest label is **unverified**, not inert. Next discriminator:
  tail the stub log into evidence (add the block to the g2 lane) on a future
  boot.
- Both runs are single boots; `apps` is one pass, not a rate. `nav` was not
  run in this lane.
- Other agents' QEMUs (`w2-g2-01`, `w2-g2-03`) were running during these boots;
  they were not touched. No QEMU from this lane remains, and no gate slot lock
  is held; the empty `.qemu-rt.lock` file in this worktree predates the runs
  (2026-12-08 21:28) and has no holder.

## Evidence

| tile | dir | console sha256 | verdicts sha256 |
|---|---|---|---|
| phone | `evidence/g2-2026-12-09-wave5b/phone-slot2/` | `dec907185520d2ac006e575cdb95d8962f7375cd86b2eedc10c9da378b0a6736` | `34480e6f5954536310d3cec0aa179b5ca9633b82161600d1fa2457459bfe60cd` |
| apps | `evidence/g2-2026-12-09-wave5b/apps-slot2/` | `65bfb51e4a26333240e70f63fa5fe56dcc885d8da7e7ad2e7a0e81d62b2426bf` | `b30d5d370a352ed563e83da2f5b16dc69d0d76a81f05b1df191eb0fb6f8bfd98` |

Each dir holds `console-final.log`, `g2-verdicts.json`, the open/home PNGs and
the harness stdout (`run-<tile>-2.log`). The 1920x720 raw PPMs stay in
`/tmp/w5g2/g2-<tile>-2/` (4 MiB each); the PNGs are the committed frames.
