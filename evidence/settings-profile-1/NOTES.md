# evidence/settings-profile-1 — NO-CLAIM (setup blockers, not the fixture)

Run: 2026-11-29 22:0x, slot 2 (`NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2`),
ports 7555–7561 (slot 2's 5655 was already taken by the `fleet-data`
worktree, whose QEMU was listening on `*:5655`; 7555–7561 verified free
before the run), `NAC_RT_SMP=1`. One QEMU, gate acquired slot 2, released.

**Result: `pass=false`, `settings` `open=false pixels=0`.** This run does
**not** test the profile-name fixture — it never got that far. Two
independent setup blockers, both visible in `console-final.log`:

## B1 — the PCL fixture hook never seeded anything

```
NAC_RT_APP_SERVICES_SKIPPED
NAC_PCL_FIXTURE_NO_PERSADMIN wait=30s
```

`NAC_RT_PCL_FIXTURE=1` reached the guest (it is in the kernel cmdline echo),
but `17-pcl-fixture.sh` waits 30 s for `pers_admin_svc` (the persistence
administrator) and then returns. With no `pers_admin_svc`, *no* PCL key can be
written through the real `pclKeyWriteData()` — this affects every PCL fixture
in the lane, not just the profile names. Zero `NAC_PCL_SEED_*` markers were
emitted (expected: they only appear after `NAC_PCL_SEED_INIT`).

## B2 — the Settings app launched and was shown but never painted

```
NAC_TILE_APP_LAUNCH tile=settings pid=2957 port=5558 bin=/usr/bin/ovip/Settings/SettingsApp
NAC_TILE_APP_SHOW_SENT tile=settings
SIX settings APP TIMEOUT pixels=0
NAC_TILE_APP_EXIT tile=settings rc=0 secs=4138
```

The stock show path ran (`sltRequestShowSettingsPrimaryPanel` sent), the
stream connected, but no app pixels arrived. `bridge_loaded=false`,
`gl_swap=false`. Note the known-good reference lane
(`evidence/cloud-20261125-settings7`, Settings `open=true pixels=33786`) *also*
logged `NAC_RT_APP_SERVICES_SKIPPED`, so B2 is not explained by B1 alone.

## Not evidence either way

`00-carousel.png` / `01-settings-*.png` are the **carousel** frame (466755
non-black px, unchanged sha256 across all three captures) — the settings stream
never delivered a frame. Do not cite them as a Settings render.

## What would make this a real test

1. `pers_admin_svc` running in the guest before the fixture hook, so
   `NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings-app rc=0` and
   `NAC_PCL_SEED_DONE … ok=3 fail=0` appear.
2. A Settings lane that actually paints — the reference setup from
   `cloud-20261125-settings7` (that run was a plain
   `python3 tools/six_tile_witness.py` on the default ports with the run
   directory it chose itself).

The port/argv workaround used here (patching the witness's `sys.argv` so
`--ports 7555-7561` wins over its hardcoded `5555-5561`) also changed the lane
shape, so B2 cannot be ruled out as a side effect of it. The next attempt
should either reuse the reference lane verbatim on a free slot, or land the
port shift properly in the witness instead of patching argv.
