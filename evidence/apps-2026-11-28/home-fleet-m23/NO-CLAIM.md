# home-fleet-m23 — NO-CLAIM for HOME; the run measured the WRONG config (harness bug)

`vehicle_tested=false`, `installable=false`. One QEMU through `tools/qemu_gate.sh`
(acquired pid 36747, QEMU pid 36753, lock released, no QEMU left).

## Verdict

The boot was healthy and the master owned the name, but the two new knobs
never reached the guest, so this run did **not** test the re-assert and did
**not** try 0x24 first. Nothing about HOME can be concluded from it.

## What the run did prove

The NSM theory is now answered in the **positive** direction (the master gate
is not the blocker when the boot is fast):

```
NAC_MASTER_WAIT owned=1 wait=33s attempt=1
NAC_RT_NSM_DRIVE_STARTED
NAC_RT_NSM_DRIVE_MASTER_READY attempts=1
NAC_RT_MASTER_READY_FOR_COMBINED
SIX RUN SUMMARY boot_time_s=82.2 master_owned=True ckey_save=true
```

`attempts=1` means the name was already owned on the **first** probe, before
any NSM method was sent: on a fast boot (82.2 s vs m22b's 191.2 s) the drive was
not needed. So boot speed, not NSM, separates m22b from m23. NSM_DRIVE stays
useful as insurance but this run does not credit it with the fix.

The **carousel input line is confirmed a second time**, now with `reg_input`
firing (the master-side hook that never fired in m21b):

```
NAC_HOME_TRACE reg_input in=0f000000,00000000,24000000,05000000,00000000,... out=20000000,00000000,b2000000,... real=1
```

i.e. `SInputLine(sw=0xf, hnet=0, press=0x24, ctx=5, faceplate=0)` ->
`SOutputLine(hmi=0x20, ...)`, exactly the lead's capture.

## Why it did not reach HOME

1. **Harness (root cause of the invalid config):** `tools/qemu_rt3.py` `main()`
   forwards a whitelist of host env to the guest; it contained
   `NAC_HOME_TRACE` and `NAC_HOME_HKS` but **not** `NAC_HOME_FORCE_REQ` or
   `NAC_HOME_CMD_CANDIDATES`. Guest evidence: the console carries
   `NAC_HOME_HKS=1`/`NAC_HOME_TRACE=1` and no `NAC_HOME_FORCE_REQ` at all, and
   the run has `req_reassert` count = **0**.
   Fixed in `3d35533`; the new test derives the expected list from the shim's
   own `getenv()` calls so this cannot silently recur.
2. **The app never swapped to the `apps` stream** (`swap=False`, pixels=0, and
   `00-carousel.png`, `01-apps-timeout.png`, `zz-final.png` are all the same
   sha256 `b695ab17…`). `NAC_RT_GLDIAG swap#0..#2` and
   `NAC_RT_STREAM_CONNECTED=10.0.2.2:5560` do appear, so the app did render;
   the capture still saw the HMI carousel. Because open=False the witness
   correctly skipped the HOME command.
3. **`start_luc` count = 0** despite `NAC_TILE_APP_SHOWN` and two
   `sltMainScreenActive(reply=ok)`: the master's `notifyAlive` show branch did
   not fire. The trace shows why: `notify_req req='ovip-sys-radio-app.service'`
   at the first sync, then `notify_ids cid_str='-2930-1'
   name_str='ovip-sys-conn-internet-app.service'` with `runup=0` and
   `status=72`. The alive name is right, the runup byte is right, so the
   remaining candidate is `mRequestedAppId` not containing the name **at that
   instant** — precisely what the (never-forwarded) re-assert exists to fix,
   or the `*(int *)(this+0x29c)` word, whose value is not established here.

## Next run (m24) — same command, corrected passthrough

Identical env; the only change is `3d35533`, so `NAC_HOME_FORCE_REQ=1` and
`NAC_HOME_CMD_CANDIDATES=36,32` actually arrive. Discriminators, in order:

1. `grep -c NAC_HOME_FORCE_REQ` in the console — must be `>= 1` (config
   validity gate; if 0, stop, do not interpret).
2. `req_reassert name='ovip-sys-conn-internet-app.service' status=<n>`.
3. `start_luc` present and `open=true pixels>2000`.
4. Then the HOME ladder: `hks_enable → trigger_filters → filter_ret`,
   `carousel_cmd cmd=<0x20/0x24>`, and `SIX_HMI_BASE_COUNT` →
   `SIX_HMI_HOME_COUNT`.

No QEMU was left; gate free.
