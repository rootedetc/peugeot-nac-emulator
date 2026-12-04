# evidence/settings-2026-12-01 — f3-settings-b9 (profile names)

`vehicle_tested=false`, `installable=false`. Data fixtures only; every frame or
key below comes from shipped code.

| run | verdict | why |
|---|---|---|
| f3-run1 | no-claim | QEMU exited 0 silently at `start_software_display` (now `NAC_XVFB_READY/FAILED`) |
| f3-run2 | no-claim | guest entry never landed — host under 3 QEMUs (`diag export echo stalled`) |
| f3-run3 | no-claim | **B8**: `NAC_MASTER_WAIT owned=0` ×2; also `rct_files=0` (the RCT staging hook had not run yet) |
| f3-run4 | no-claim | host restarted mid-run; **harness bug found**: `NAC_RT_PCL_FIXTURE_PRE_MASTER` was dropped by qemu_rt3's env allow-list |
| f3-run5 | **seed half PROVED**, frame no-claim | `NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings-app ok=3 fail=0`, `NAC_PCL_SEED_SIZE key=ERG_OVIP_PROFILE_NAME_1 declared=4`, `NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f`; B8 (master never owned) → no tile |
| f3-run6 | double seeding no-claim | pre-master (PAS absent) skipped the values; `nac-rct-ls` segfaulted (hand-written `_start`) |
| f3-run7 | no-claim | `nac-rct-ls` still faulted with entry=main → mechanism abandoned |
| f3-run8 | **RCT half PROVED**, frame no-claim | `NAC_RCT_ROWS file=/Data/mnt-wt/ovip-sys-hmi-settings-app/shared_public/resource-table-cfg.itz bytes=32768 profile_key_strings=6` (3 keys × schema+row) in BOTH the shared_public and the per-app RCT; B8 again (`owned=0 wait=60s` ×2) |

## What is proved

1. **Static (decisive, no boot):** a PCL key that is not a row of the app's RCT
   can never be read back — the client creates the row with a zeroed 212-byte
   `PersistenceConfigurationKey_s` and every read demands 212 bytes back
   (`decomp/pcl-all.c get_db_context`, `decomp/perscommon-all.c FUN_356f3ec4`,
   `decomp/perscommon-rct.c persComRctRead/lldb_sql_getKeySize` →
   `0xffebfffd`). Hence `pclKeyGetSize()==0`, `CKey::load` empty, `No profile`.
2. **Runtime:** with the three keys declared in the settings RCT and the rows
   staged before the master, the real PCL client writes and reads the fixture
   name: `declared=4` / `hex=44656d6f` / `ok=3 fail=0` (f3-run5).
3. **Runtime:** the RCT on disk really carries the rows
   (`profile_key_strings=6`, f3-run8), checked with the guest's own busybox.

## What is NOT proved (no-claim)

The Settings frame with a named profile row. Every run of this package ended
before the tile: either B8 (master never owns `org.ovip.uifwk`) or the
carousel-ready preflight deadline. No frame, no click, no app launch has been
claimed from any of them.

## Next command (unchanged lane)

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=2 NAC_RT_XVFB_WAIT=300 \
NAC_RT_APP_SERVICES=1 NAC_RT_PERSIST=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 NAC_RT_PCL_FIXTURE_PRE_MASTER=1 NAC_RT_PCL_HOLD_RCT=1 \
NAC_TILE_PCL_STACK=1 NAC_TILE_PCL_SEED=1 NAC_TILE_PCL_CONTRAST=1 \
SIX_TILES=settings SIX_EVIDENCE=evidence/settings-2026-12-01/<new> SIX_DEADLINE=2400 SIX_STALL=1500 SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Read-off for acceptance: `NAC_RCT_ROWS … profile_key_strings=6`,
`NAC_PCL_SEED_DONE … ok=3 fail=0`, then `NAC_TILE_ROUTER tile=settings`,
`NAC_TILE_APP_LAUNCH`, `NAC_TILE_APP_SHOW_SENT`, and a frame whose profile row
is not `No profile`. If `NAC_TILE_PCL_CONTRAST` prints
`NAC_PCL_SEED_INIT … rc<0` in-unit, the remaining suspect is PAS ownership
(`org.genivi.persistence.admin`), not the fixture.
