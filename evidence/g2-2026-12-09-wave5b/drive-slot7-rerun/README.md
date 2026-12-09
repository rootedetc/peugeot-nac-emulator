# g2 drive rerun (slot 7) with the B11+B12-fixed witness — 2026-12-09

Rerun of the wave-5b drive boot (`evidence/g2-2026-12-09-wave5b/drive-slot1/`,
which was no-claim on the VERIFY read race + whole-log inject count).

**Verdict: PASS** — `G2 DONE tile=drive pass=True exit=0 tag=final`.
`open=True` (real shipped Drive frame, 1920×720, 28807 nonblack px,
sha256 `44d919f4d7ba23a65200c2279e6082d7eb5d46e132eeff30516f48a98b437231`),
`home=True home_proof=counted-requestShow-1 delta=1`, carousel requestShow
`BASELINE show_count=1` → `VERIFY show_count=2`.

Windowed double-dispatch fields (B12): `dispatch.inject_count=1`,
`dispatch.window_home_inputs=1` (`window_force_inputs=[36]`,
`window_other_inputs=[]`); `verify.master_injects_whole_log=2` is reported
only (the extra whole-log input is the Drive app-start `force_input cmd=98079`
before the dispatch, not a HOME dispatch).

Arm: `NAC_MASTER_WAIT owned=1 wait=13s attempt=1`,
`NAC_RT_PROFILE_MOCK_DET det=1 single_client=1`, SSW
`set=1,36,5 readback=00000001,00000024,00000005`,
`filter_ret cmd=5 flag=1 ret=1`; 0 witness exceptions; 0 crash lines
(`hmi_log_crash=0 hmi_log_sigs=0`).

Env/command: exact wave-5b rerun line in
`notes/w5-g2-drive-rerun-2026-12-09.md`; image `rt.cpio.gz` sha256
`819c1bd9a71f113b3446f3aea414c6cb09d38ac1d53774f6e32fb8cacf2a8c8a`
(built once from `origin/main` @ `1f87561a` with `NAC_RT_MINIMAL=1`).
`vehicle_tested=false`, `installable=false`; QEMU snapshot lane only.
