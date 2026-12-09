# Wave-5 content lanes — launch cards (2026-12-09, OFFLINE prep)

**Lane:** content-prep · worktree `/private/tmp/nac-w5/prep-content` · branch
`zeron/w5-prep-content` (from `main` `abee0a8a`).
**Mode:** OFFLINE ONLY. **No QEMU was started for this note**, no gate slot was
taken, no `prepare_rt` build was run, no firmware/QML/binary byte was touched.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Every command below is a plan for the slot
owner; nothing here is a run result.

These are the nine content lanes queued by the 2026-12-08/09 boards, prepared
so they can launch the moment the B8 A/B verdict lands. Each card carries the
exact gated one-liner, the slot preference, the env, the `/tmp` evidence dir,
the accept markers and the next discriminating observation when it no-claims.

Sources: `notes/STATUS-2026-12-09.md`, `notes/STATUS-2026-12-08.md` (priorities
§ and wave-4 §), and the per-lane notes linked in each card. Nothing in
`GOALS.md`, `notes/STATUS-*.md` or `notes/INDEX.md` was edited.

---

## 0. Global rules for every card

1. **One worktree per lane.** The QEMU lock is per-worktree
   (`emulator-rt/images/.qemu-rt.lock`), so two lanes in one worktree serialize
   or collide. Branch each lane from current `main`.
2. **Build in the lane's own worktree** immediately before its slot
   (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, or the full build where the
   card says so; a build occupies **2 gate slots**). A payload built elsewhere
   is the wrong overlay.
3. **Fleet env:** `NAC_QEMU_SLOTS=10`, `NAC_QEMU_SLOT_PREF=$SLOT`,
   `NAC_RT_STREAM_PARK=0`, `NAC_RT_SMP=1`, `NAC_RT_MEM=1G`.
   Ports shift by `100*(slot-1)` through `tools/qemu_slots.py`; never hard-code
   them. `$SLOT` = the granted slot (first choices 4, 5, 6).
4. **Evidence dirs are short and absolute under `/tmp/w5/`** (QMP socket path
   limit is 104 bytes). One dir per boot.
5. **Post-B8-verdict switch.** If the det arm is accepted
   (`NAC_PROFILE_MOCK_READY det=1 single_client=1`, owned ≥3/4, REGISTER before
   NOTIFY op=1 to the same id), prepend `NAC_PROFILE_DET=1` to every card
   below. For the two lanes that judge HOME (settings B9, nav run5-wd, and any
   g2 tile run) also prepend the SSW chain
   `NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1
   NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0`. If det is rejected, launch the
   cards as written (stock stub) and label every stall `B8 no-claim`.
6. **Every lane is a no-claim until its own accept markers exist.** A stall at
   the master guard (`NAC_MASTER_WAIT owned=0` → `NAC_MASTER_START_FAILED
   attempts=2`) is a lane no-claim, never a content verdict. Retry once,
   labelled.

---

## 1. Lane cards

### L1 — SWL retry4c: update package as the second medium

**Question:** does the stock SWL verifier (`SwlProdValidateMedia`) run against
the staged package tree, and which §6.3 ladder row fires first (U2/U7/U3)?
**Why retry4c:** retry4 (virtio-blk package drive) no-claimed with
`No 'virtio-bus' bus found`; the sabrelite machine has no virtio transport.
The package now arrives on the opt-in read-only USB mass-storage medium
(`NAC_RT_EXTRA_SD`, §3 of this note), which the guest already proves for the
nav owner-map lane.

**Worktree:** `zeron/w5-prep-content` or a fresh `zeron/fleet-swl-4c` from main
with this branch merged (contains `2a82628b`).

**Build (once, this worktree):**

```sh
cd <lane-wt> && sh tools/swl_validate_run2.sh build            # prepare_rt, 2 gate slots
sh tools/swl_validate_run2.sh image                            # host-only ext4 transport image
sh tools/swl_validate_run2.sh preflight                        # every line `ok`, no QEMU
```

**Slot:** `$SLOT` (first choice 6). **Evidence:** `/tmp/w5/swl4c-$SLOT`
(fresh; the session refuses a stale run dir).

```sh
cd <lane-wt> && rm -rf /tmp/w5/swl4c-$SLOT && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_DLT=1 NAC_RT_EXTRA_SD=<pkg.ext4> sh tools/qemu_gate.sh python3 -u tools/swl_validate_session2.py --run-dir /tmp/w5/swl4c-$SLOT --pkg-transport usb --pkg-image <pkg.ext4> --media /media/swl-pkg/001315031692686757
```

(`<pkg.ext4>` = `emulator-rt/images/swl-pkg.ext4` from `image`; the same file
must be in `--pkg-image` and `NAC_RT_EXTRA_SD` or the session refuses before
QEMU.)

**Accept markers (in order):**

```
NAC_SWL_SESSION_READY rc=0 slot=<n>
NAC_SWL_SESSION_BEGIN stage=probe delivered=<dir> media=<m>
NAC_SWL_ENTRY_IMAGE label=NAC_SWL_PKG dev=/dev/sdX mount=/media/swl-pkg ro=1
NAC_SWL_ENTRY_MEDIA file=.../MediaVersion.ini bytes=4524 sha256=ad322b19...
NAC_SWL_ENTRY_END helper_rc=<n> mount_ro=1
```

then `python3 tools/swl_validate_readout.py /tmp/w5/swl4c-$SLOT/console.log`
must print an `ACCEPT row=<n>` line; that row is the verdict.

**If no-claim:** read the first failure marker:
`reason=transport_image_not_found` → the USB medium did not enumerate: in the
same boot check `ls /dev/sd*`, `/proc/partitions` and `dmesg | grep -i
usb-storage`; if absent, the next discriminator is a `usb-storage` probe line
with `NAC_RT_EXTRA_SD_BUS=usb-bus.<n>` (bus 0 may be taken by another device).
`reason=transport_not_read_only` → mount came back rw, do not call the
verifier. `reason=mailbox_no_answer` → extra.cmd not consumed (harness).
Rows 12/15 only → DLT detail invisible in the helper process, no U7 claim.
**Not a P2(a) pass under any outcome** (§4.3 no PSA anchor, §5 broken official
signature).

---

### L2 — Phone run15: extended key sweep at `0x63ee0`

**Question:** which `phoneID` makes the shipped `TelephonyService`
`CPluginManagerHandler::SetActivation` (`0x63ebc`) forward to the plugin?
`0x63ee0` writes the out-slot default `reqError=4`; `0x63f20` writes `0` only
after the forward at `0x63f18`. run14 was `KEY_NONE` (all three literal keys
`reqError!=0`), so run15 widens the sweep: the aggregate id TelephonyService
itself reports, the three pinned literals (always probed with
`NAC_TILE_PHONE_KEY_PROBE=1`) plus five override keys from the shipped
name space.

**Slot:** `$SLOT` (first choice 5). **Evidence:** `/tmp/w5/phone-r15-$SLOT`.

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_AEC_DEBUG=0 NAC_TILE_PHONE_MODE=paired NAC_TILE_PHONE_KEY_PROBE=1 'NAC_TILE_PHONE_KEYS=/com/contiautomotive/PhonePlugin_BT2/PPObject /com/contiautomotive/PhonePlugin_BT2 com.contiautomotive.PhonePlugin_BT2 /com/contiautomotive/Telephony/BtObject0/ com.contiautomotive.TelephonyService' NAC_PHONE_MOCK_DEVICE_CONNECTION=2 NAC_PHONE_MOCK_TYPE_SWEEP=0,1,2 SIX_TILES=phone SIX_EVIDENCE=/tmp/w5/phone-r15-$SLOT SIX_BOOT_RETRIES=1 SIX_DEADLINE=2400 SIX_PREFLIGHT_WAIT=240 SIX_APP_WAIT=400 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

**Accept markers (read in this order):**

```
NAC_TILE_PHONE_ACTIVATE try=<n> key='<k>' reqError=0
NAC_PHONE_MOCK_SET_ACTIVATION active=1
NAC_TILE_PHONE_AGGREGATE try=<n> key='<k>' activation=<i> connection=<i != 255> type=<i != 0> list=[<name>,<i>,<i>]
NAC_PHONE_PROBE key='<k>' activation=<i> connection=<i != 255> type=<i != 0>
```

then `01-phone-open.png` must not be the 11,904-px disconnected frame and must
be visually reviewed.

**If no-claim:** every key `reqError=4` → the handler's plugin table is keyed
by something outside this sweep; read `NAC_PHONE_MOCK_CALL` for what the loader
actually asks, then sweep the value the parent reports in
`GetPhoneDeviceList`. `reqError=0` but no `SET_ACTIVATION` → rerun with
`NAC_PHONE_MOCK_ACTIVATION=0` so the first forward is a real transition.
Forward seen but `connection=255` → the parent does not take the plugin's
`DeviceConnectionChanged(i)`; check the parent `(si)` re-emit with
`NAC_RT_DBUS_TRACE=1`. Frame unchanged with markers green → the app phone-API
gate is elsewhere (read `NAC_PHONE_MOCK_UNHANDLED`).

---

### L3 — Stock writer r2: shipped jukebox indexer writes the Media DB

**Question:** does the shipped `media-player` (argv[0] `jukebox-player`,
`-u jukebox`) index the staged WAV tree into `/var/lib/mms/jukebox.db` and does
the shipped reader open it? r2 carries the chroot-payload-root and
`/var/lib/mms` fixes (merged `cc84948f`).

**Slot:** `$SLOT` (first choice 5). **Evidence:** `/tmp/w5/msw-r2-$SLOT`.

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_STATUSLINE_FORCE=0 NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=120 NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_RT_DBUS_TRACE=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 SIX_EVIDENCE=/tmp/w5/msw-r2-$SLOT sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**Accept markers (fail-closed, all of):**

```
NAC_MMS_INDEX_READY tree=/media/datastore_rw/jukebox files=3 sha256=<pin>
NAC_MMS_INDEX_START pid=<n> bin=/usr/bin/media-player alias=jukebox-player uuid=jukebox
NAC_MMS_INDEX_DB path=/var/lib/mms/jukebox.db event=create|write bytes=<n>   (>=1)
NAC_MMS_INDEX_ROWS rows=<n> class=0x100 source=db                     (n >= 3)
NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db
NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db
```

then `python3 tools/media_stockwriter_readout.py <evidence>` →
`verdict=rows-written`. A row-band pixel differential is the **next** claim,
not this one.

**If no-claim:** the classifier names the missing line.
`no-visible-tree` → `NAC_MEDIA_JUKEBOX_TREE_MISSING`/`_VIEW` shows the chroot
payload candidates; fix `NAC_TILE_PAYLOAD_ROOT` if the tree moved.
`no-dbdir` → `NAC_MMS_INDEX_DBDIR_FAIL`, check `/etc/mms.conf` `mms_rw_dir`.
`no-writer` → read the writer's `WALK`/`DB`/`PATH` observer lines + errno.
`no-rows` → extension filter (all fixture files must be `product_audio_filetypes`).
`no-reader` → rows exist but the app never opened the DB: exactly the CAS-seed
situation; next is the Media open-trigger lane, not another indexer run.
If `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db` appears, the run
is measuring the old fake DB → `no-data`.

---

### L4 — Drive run3: does `CObcLogic` receive the OBC notification?

**Question (one):** does the shipped Drive app's `CObcLogic` ever receive the
sensor notification, and if so is `STATE_OBC_PRESENT` the refusal? run2 had
registration + delivery but **zero** `CObcLogic::` lines, which is ambiguous
(never called vs not captured). run3 changes only the log capture.

**Slot:** `$SLOT` (first choice 4). **Evidence:** `/tmp/w5/drive-r3-$SLOT`.

```sh
cd <lane-wt> && EV=/tmp/w5/drive-r3-$SLOT && mkdir -p "$EV" && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_RT_DLT=1 NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 'NAC_MOCK_VEHICLE_SIGNALS=368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_APP_WAIT=300 SIX_HOME_WAIT=45 SIX_DEADLINE=1800 SIX_EVIDENCE="$EV" sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

The sensor fixture is byte-identical to run2 on purpose: the only variable is
log capture.

**Accept / readout:** `python3 tools/drive_content_readout.py --evidence
"$EV"` prints the `chain={...}` block. Decisive:

| observation | meaning | next |
|---|---|---|
| `obc_notify > 0` and `obc_gate > 0` | U2: notification arrives, `STATE_OBC_PRESENT` is the gate | §5-A of the run note: add the presence/config field first, values as multi-byte lists |
| `obc_notify > 0`, `obc_gate == 0`, a value marker > 0 | values decode already | look at the frame and `requestShow name=DRIVE_3515SkinLogic` |
| all `CObcLogic::` counts 0 **with** the app log captured | U2 decided the other way: `CObcLogic` never got it | §5-B: `newSignalNotification` connect / `Fail to get instance of SensorFrameworkService` |

Also record `grep -ac 'requestShow name=DRIVE_3515SkinLogic'` (U3) and the
untruncated `NAC_MOCK_VEHICLE_REGISTER … ids=` line (U1). **If no-claim:**
`no-content` with all-zero chain and no captured app log is *not* a negative;
fix the capture and rerun (never convert an uncaptured sink into a claim).

---

### L5 — Settings B9: seeded profile name through real PCL into real UI

**Question:** does the Settings app (`ovip-sys-hmi-settings`) read
`ERG_OVIP_PROFILE_NAME_1..3` through the real PCL client and render the
seeded name in `SETTINGS_0003`/`TabProfile`? Both legs must hold:
(a) PAS available, (b) identity + RCT declaration.

**Slot:** `$SLOT` (first choice 6). **Evidence:** `/tmp/w5/set-b9-$SLOT`.
**Self-gated:** `screen_tour_witness.py` takes the gate for its
`six_tile_witness` child itself. Do **not** wrap it in `tools/qemu_gate.sh`
again (an inherited gate is refused).

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 python3 -u tools/screen_tour_witness.py --run --screen SETTINGS_0014SkinLogic.qml --evidence /tmp/w5/set-b9-$SLOT
```

then the checker:

```sh
python3 tools/settings_b9_witness.py --evidence /tmp/w5/set-b9-$SLOT --out /tmp/w5/set-b9-$SLOT/b9.json
```

**Accept markers:**

```
NAC_RT_PERSIST_START persadm
NAC_B9_CONTRACT_RCT unit=ovip-sys-hmi-settings src=.../rct-factory-settings-b9.itz
NAC_PCL_FIXTURE_RCT_UNIT unit=ovip-sys-hmi-settings rows=3 responsible=ovip-sys-hmi-settings
NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings rc=0
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok
NAC_PCL_SEED_READ  key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f
NAC_PCL_SEED_DONE  app=ovip-sys-hmi-settings ok=3 fail=0
pclInitLibrary => Application: ovip-sys-hmi-settings
```

with **zero** `Failed to establish IPC protocol`, `error: -32`, `-6`/`-7` on
the name keys, and `SIX_SETTINGS_B9 {"status": "PASS", ...}` from the checker
(which also requires the PNG name-row region to carry ink).

**If no-claim:** `NAC_PCL_FIXTURE_NO_PERSADMIN` → `NAC_RT_APP_SERVICES=1` did
not bring PAS up (run defect); `error: -32` with PAS up → identity/RCT
namespace; `NAC_PCL_FIXTURE_RCT_DECLARE_FAIL`/`_MISSING` → staged RCT wrong;
`label_empty` vs `label_missing` in `b9.json` → the name value vs the reviewed
name-row rectangle estimate (§7.4); recalibrate the region from the PNG before
touching the fixture.

---

### L6 — Nav run5-wd: name the death with the watchdog

**Question:** is the NavKitApp death a hang inside the shipped profile handler
(P-HAND) or something before it? Run5 is diagnostic by construction: it exists
to name a death, not to pass a gate. Watchdog on, stock
`NAVKIT_REFLECTION_PORT` suffix.

**Slot:** `$SLOT` (first choice 6). **Evidence:** `/tmp/w5/nav-r5wd-$SLOT`.

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh NAC_RT_OWNER_MAP=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAV_HOLDER_BIND=1 NAC_RT_NAV_HOLDER_TRACE=pers NAC_RT_NAV_HOLDER_WD=4000 NAC_RT_NAV_REFLECTION_SUFFIX=1 NAC_RT_CRASH_PRELOAD=1 SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 SIX_EVIDENCE=/tmp/w5/nav-r5wd-$SLOT sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**Accept markers (fail-closed):**

```
NAC_TILE_NAV_STACK reflect=uds:///run/navkit;3000
NAC_NAV_WD ARMED label=...
NAC_NAV_PCL ...            (pclInitLibrary rc, pclKeyReadData rc, pclKeyGetSize rc)
NAC_NAV_WD HUNG label=... this=... vt=...
NAC_NAV_WD ALARM n=...  /  NAC_NAV_WD TGKILL n=...
CRASH DETECTED with signal ... bt# ...   or   NAC_RT_CRASH sig=... pc=...
SIX_LOG_nav ... SIX_NAV_HOLDER ... SIX_NAV_FDT_END   (non-empty: the run4 gap closed)
```

**Verdict rule:** `WD ARMED` → `WD HUNG` → `TGKILL` + `bt#`/`pc=` ⇒ P-HAND
proven (fix target is the fixture `this` identity, not the sensor plane).
`WD ARMED` but no `HUNG` and `rc=0` ⇒ P-EXIT (read the terminal literals).
No `WD ARMED`, no crash, silent exit ⇒ NavKitApp died before the manager ctor
(re-open the `NavKitMain`/prelink question). `NAC_RT_CRASH sig=… pc=…` ⇒ RE
that PC next. Evidence dump empty again ⇒ harness fault, fix the mailbox
before another run.
**If the watchdog never arms,** the cheapest next run is the §7 fallback:
`NAC_RT_NAV_HOLDER_TRACE=0` + `NAC_RT_DBUS_WATCH=1 NAC_RT_DLT=1`, stock lane,
no preload at all.

---

### L7 — Internet A/B: PCL only (control) vs typed `WIFI.MgrService` mock

**Question:** do the 9 seeded PCL factory keys alone light the Internet panel
(A), and does a typed `WIFI.MgrService` owner light it (B)? Run A first; B is
uninterpretable without it.

**Slot:** A `$SLOT` (first choice 4), B `$SLOT` (first choice 5).
**Evidence:** A `/tmp/w5/iw-a$SLOT`, B `/tmp/w5/iw-b$SLOT`.

```sh
# A - control (no WiFi owner at all)
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app NAC_WIFI_MOCK=0 SIX_TILES=apps SIX_EVIDENCE=/tmp/w5/iw-a$SLOT sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

```sh
# B - treatment (same line + typed mock)
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app NAC_WIFI_MOCK=1 NAC_WIFI_MOCK_VERBOSE=1 SIX_TILES=apps SIX_EVIDENCE=/tmp/w5/iw-b$SLOT sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**Accept markers:** both runs `NAC_PCL_SEED_DONE … ok=9 fail=0` (else void).
A: `NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off` (or no WiFi line) and
**no** `NAC_WIFI_MOCK_NAME_OWNED`. B:

```
NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService ... members=33
NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=<n>s
NAC_WIFI_MOCK_CALL n=... member=GetStatus ...
NAC_WIFI_MOCK_REPLY n=... member=GetStatus out=a{sv}
CWifiManagerService::sltGetStatusReplyReceived:emitting sgnGetStatus: status
```

and B's frame non-black count strictly greater than A's, extra pixels in the
centre panel (crop before calling a button "present").

**If no-claim:** `NAC_WIFI_MOCK_HOOK=skipped reason=knob_off` / `no_binary` →
run B is void (knob not forwarded / not packed). `NAC_WIFI_MOCK_HOOK=already` →
something else owned the name first. `… dbus reply for GetStatus() is invalid`
→ the reply shape/dict keys or the `WIFI_DBUS_T_*` numeric order (one run with
`NAC_WIFI_MOCK_ENABLE_CODE=…`/`READY_CODE=…` settles the order). B ≈ A with the
reply accepted → U1: `InternetApi.features.*.available` is never set; the mock
is not the lever. Also grep both consoles for `Successfully read value` vs
`Cannot Spy persistence parameters as SEM service is not available` (if the
latter, the PCL half did not happen).

---

### L8 — Climate b4-run3 a/b/c: ownership split, persistence, sensor plane

**Question:** with the corrected name contract
(`com.ovip.hmi.ClimateService`, not `…ClimateHMIService`), does the shipped
climate app own the name, and which guard fires if not?

**Slot:** `$SLOT` (first choice 4 for a, then 5 for b, 6 for c).
**Evidence:** `--out` `/tmp/w5/clb3{a,b,c}-$SLOT`, run dirs
`/tmp/w5/rd-clb3{a,b,c}-$SLOT` (absolute and short).

```sh
# (a) control - the owned-run shape
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/w5/clb3a-$SLOT --secs 900 --run-dir /tmp/w5/rd-clb3a-$SLOT --luc-unit ovip-sys-veh-climate --probe-mode none
```

```sh
# (b) U1 - seeded vs unseeded persistence store
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0 NAC_RT_PCL_FIXTURE=0 sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/w5/clb3b-$SLOT --secs 900 --run-dir /tmp/w5/rd-clb3b-$SLOT --luc-unit ovip-sys-veh-climate --probe-mode none
```

```sh
# (c) sensor plane - SENSOR_RENAME armed
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_MOCK_VEHICLE_SENSOR_RENAME=1 NAC_MOCK_VEHICLE_VERBOSE=1 sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/w5/clb3c-$SLOT --secs 900 --run-dir /tmp/w5/rd-clb3c-$SLOT --luc-unit ovip-sys-veh-climate --probe-mode none
```

**Accept markers:** `NAC_MASTER_WAIT owned=1` (else B8 no-claim);
`NAC_TILE_START_BEGIN tile=climate`, `NAC_TILE_APP_LAUNCH tile=climate pid=…`;
`NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=24 ids=…`;
`NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=1` +
`NAC_TILE_CLIMATE_OWNER_PID`; the app's own `Interface found` /
`accessGranted` / `invoking method createAdaptor` / `Service was registered
over systemBus` / `DBus service config OK`; `CLIMATE R2` with real min/max/step
values; `CLIMATE R3 registration_n=24 bound=…`; and a `climate` frame **not
byte-identical** to the `hmi` frame, > 4000 non-black px,
`CLIMATE FRAME_RULE accepted=1`.

**If no-claim:** `CLIMATE MASTER_STALL` → B8, retry flawed, not a B4 result.
`owned=0` + `m_pClimateAdaptorPlugin is NULL` → G3 (QSF loadInterface/dlopen).
`invoking method createAdaptor` but no `DBus service config OK` → G6
(registerService returned false; capture the QDBus warning). `m_pServiceImpl is
NULL` → G2. `owned=1` but mirror frame → no-claim (the app bridge mirrored the
carousel). R2 `unread` → the QML dump did not reach the console, numbers stay
unmeasured. Variant (c): if `NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` is absent
the variant is **INERT** (the helper never saw the knob) - note that only the
RT-lane `services.d/20-vehicle-status.sh` forwards it today; the stock-overlay
copy does not.

---

### L9 — Ext-temp run9A: the control (fixture restored, stock stub)

**Question:** is run7/8's stall explained by the **missing pre-master PCL
fixture** (merge regression), rather than by the rename/relisten knobs or the
lane's base rate? This is variant A of `notes/exttemp-run9-2026-12-07.md`, run
with the **stock** profile stub (`NAC_PROFILE_DET=0`) so it is also a B8
control.

**Slot:** `$SLOT` (first choice 4). **Evidence:** `/tmp/w5/ext9a-$SLOT`.

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=0 SIX_TILES=media SIX_EVIDENCE=/tmp/w5/ext9a-$SLOT SIX_BOOT_RETRIES=3 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

**Accept markers:** `NAC_MASTER_START attempt=1` … `NAC_MASTER_WAIT owned=1`;
`NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 … hex=01` and
`NAC_EXT_TEMP_AVAIL_SEED … value=01` **both with a line number below**
`NAC_MASTER_START`; a `registerFor`-bearing peer connection **after** the
master start whose cumulative `ids=` contains `405`; `NAC_MOCK_VEHICLE_EXTRA
id=405 …`; and the master-side `CExtTemperature`/`TemperatureGroup` lines.

**If no-claim:** `owned=0` → B8 base-rate stall, retry labelled, nothing about
the fixture. Fixture lines absent despite the restored forwards → read the
`NAC_DIAG_EXPORT_OK_*` probes for `NAC_RT_EXT_TEMP_AVAIL` / `NAC_MOCK_EXT_TEMP_RAW`.
Registered but no 405 → next is the master-side `CExtTemperature` chain from
`/tmp/nac-hmi-master.log`, not another mock tweak. `SENSOR_RENAME_ARMED` must
be absent in variant A (no knob) - if present, the env leaked from another
lane.

---

## 2. Forwarding audit (the known trap)

Method: `tools/env_forwarding_audit.py` parses `tools/qemu_rt3.py` with `ast`,
separates the two forwarding tuples **structurally** (the loop whose body builds
`'NAC_RT_' + name` vs the loop that assigns the bare name), and classifies each
name. A substring grep cannot tell these apart - that is exactly how the
`PROFILE_DET` (b8-det) and `MASTER_OWN_WAIT_SECS` (climate) knobs were once
thought forwarded while the guest saw a different spelling.

Labels: `forwarded:prefixed` = the guest sees the name
(`NAC_RT_<suffix>`); `forwarded:verbatim` = the guest sees the name exactly;
`host-only` = never enters the guest env.

### 2.1 Every guest-facing name used by the cards

| name | class | used by |
|---|---|---|
| `NAC_RT_STREAM_PARK`, `NAC_RT_SMP`, `NAC_RT_MEM`, `NAC_RT_TCG_THREAD` | forwarded:prefixed | all |
| `NAC_RT_DLT`, `NAC_RT_DBUS_TRACE`, `NAC_RT_AFW_NATIVE`, `NAC_RT_AEC_DEBUG` | forwarded:prefixed | L1, L2, L3, L4 |
| `NAC_RT_APP_SERVICES` | forwarded:prefixed | L4, L5, L9 |
| `NAC_RT_SEED_RCT`, `NAC_RT_SEED_RCT_FACTORY`, `NAC_RT_PCL_FIXTURE`, `NAC_RT_PCL_FIXTURE_APPS` | forwarded:prefixed | L4, L5, L7, L8b, L9 |
| `NAC_RT_PCL_PROFILE_NAMES` | forwarded:prefixed | L5 |
| `NAC_RT_FAKE_UNITS`, `NAC_RT_VEHICLE_KIND`, `NAC_RT_EV_ENABLED`, `NAC_RT_STATUSLINE_FORCE`, `NAC_RT_CRASH_PRELOAD` | forwarded:prefixed | L4 |
| `NAC_RT_EXT_TEMP_AVAIL`, `NAC_RT_EXT_TEMP_WAIT` | forwarded:prefixed (restored `485db123` regression) | L9 |
| `NAC_RT_NAV_FDT`, `NAC_RT_NAVCORE_MOCK`, `NAC_RT_NAV_HOLDER_BIND`, `NAC_RT_NAV_HOLDER_TRACE`, `NAC_RT_NAV_HOLDER_WD`, `NAC_RT_NAV_REFLECTION_SUFFIX` | forwarded:prefixed | L6 |
| `NAC_MASTER_OWN_WAIT_SECS` | forwarded:verbatim | L2, L3, L4 |
| `NAC_MOCK_VEHICLE_POWERTRAIN`, `_DEFAULT`, `_LOG_SENDS`, `_SIGNALS`, `_VERBOSE`, `_SENSOR_RENAME` | forwarded:verbatim | L2, L4, L8, L9 |
| `NAC_MOCK_EXT_TEMP_RAW` | forwarded:verbatim | L9 |
| `NAC_TILE_PHONE_MODE`, `_KEY_PROBE`, `_KEYS` | forwarded:verbatim | L2 |
| `NAC_PHONE_MOCK_DEVICE_CONNECTION`, `_TYPE_SWEEP` | forwarded:verbatim | L2 |
| `NAC_TILE_MMS_INDEX`, `_INDEX_UUID`, `_INDEX_WAIT`, `NAC_TILE_MEDIA_CAS`, `NAC_TILE_STAT_SPY` | forwarded:verbatim | L3 |
| `NAC_WIFI_MOCK`, `NAC_WIFI_MOCK_VERBOSE` | forwarded:verbatim | L7 |
| `NAC_PROFILE_DET`, `NAC_PROFILE_MOCK_OP1_TICKS`, `NAC_PROFILE_MOCK_OP2_TICKS` | forwarded:verbatim | post-verdict switch / L9 control |
| `NAC_HOME_SSW`, `NAC_HOME_SSW_AUTO`, `NAC_HOME_VUC`, `NAC_HOME_FILTER_LOG`, `NAC_HOME_EMIT`, `NAC_HOME_HKS`, `NAC_HOME_PROBE`, `NAC_W1_BROKER_HOOK` | forwarded:verbatim | post-verdict HOME chain |

### 2.2 Host-only names (by design; nothing in the guest reads them)

| name | why host-only |
|---|---|
| `NAC_QEMU_SLOTS`, `NAC_QEMU_SLOT_PREF` | the gate (`tools/qemu_gate.sh`) assigns the slot |
| `NAC_QEMU` | QEMU binary/wrapper path, read by `qemu_rt3`/lane scripts |
| `NAC_RT_OWNER_MAP` | host hook in `tools/six_tile_witness.py` (it decides to send the guest mount command) |
| `NAC_RT_EXTRA_SD`, `NAC_RT_EXTRA_SD_BUS` | new: consumed by `qemu_rt3.qemu_argv()`; explicitly excluded from the guest entry line |
| `SIX_*` (`SIX_TILES`, `SIX_EVIDENCE`, `SIX_BOOT_RETRIES`, `SIX_DEADLINE`, `SIX_PREFLIGHT_WAIT`, `SIX_APP_WAIT`, `SIX_STALL`, `SIX_HOME_TRACE`, `SIX_TILE_RETRIES`, `SIX_HOME_WAIT`, `SIX_DIAG`) | the witness's own configuration (verified consumed in `tools/*.py`/`run-real.sh`) |
| `NAC_SWL_*` (`PKG_IMAGE`, `MEDIA_PATH`, `MEDIA_DEVICE`, `CALLS`, `DLT_PROBE`, `DEADLINE`) | session/readout args; they reach the guest only as text inside the mailbox command, not as env |

### 2.3 Inert or misleading knobs found

1. **`NAC_RT_MASTER_OWN_WAIT_SECS` is forwarded but not read.** The prefixed
   tuple carries `MASTER_OWN_WAIT_SECS`, so the guest receives
   `NAC_RT_MASTER_OWN_WAIT_SECS`; `hmi-start.sh` reads the **bare**
   `NAC_MASTER_OWN_WAIT_SECS` (verbatim tuple). The cards therefore use the
   bare name. The doubled spelling is the 2026-12-07 climate finding, still
   true.
2. **`NAC_RT_PORTS` has no guest reader.** `swl_validate_session2.lane_env()`
   sets it and types it into its own entry line, but no guest script reads it
   (`grep -rn NAC_RT_PORTS emulator-rt/` → 0). It is harmless but must not be
   relied on to shift ports; the slot's port shift comes from
   `NAC_RT_PORT`/`NAC_RT_HMI_PORT` + `tools/qemu_slots.py`.
3. **`NAC_RT_EXTRA_SD` is deliberately host-only** - a run that greps the
   guest for it will find nothing by design; the QEMU argv line in the
   evidence is where it appears.
4. Everything else in §2.1 was confirmed forwarded structurally. `DIAG_ENV_PREFIXES`
   was checked separately: it only classifies already-forwarded names into the
   short export preamble (e.g. `NAC_RT_DLT`, `NAC_TILE_PHONE_*`,
   `NAC_PHONE_MOCK_*`, `NAC_HOME_*`, `NAC_RT_NAV_FDT`,
   `NAC_RT_NAV_HOLDER_*`, `NAC_RT_CRASH_PRELOAD`); it never forwards one.

**Mandated checks, run in this worktree:** `tests/test_b8_det_forwarding.py` +
`tests/test_profile_mock_det.py` → **28 tests OK**. The three bare names
`NAC_PROFILE_DET`, `NAC_PROFILE_MOCK_OP1_TICKS`, `NAC_PROFILE_MOCK_OP2_TICKS`
are in the verbatim tuple (structural AST test, not a substring grep).

---

## 3. SWL second medium: what was checked and what changed

**Checked first (read-only):**
`tools/qemu_rt3.py:qemu_argv()` attaches exactly one SD drive
(`id=nacroot`, `sd-card,bus=sd-bus`, `snapshot=on`); `run-real.sh` attaches no
drives itself - it delegates to `qemu_rt3`. `tools/swl_validate_session2.py`
appended a `virtio-blk-device` package drive, which is exactly retry4b's
`No 'virtio-bus' bus found` no-claim. There was **no opt-in second-drive
mechanism**.

**Why not a second sd-card (investigated, not assumed):** the sabrelite SoC
instantiates four `imx-usdhc` controllers and each child bus is literally named
`sd-bus`; QEMU's bus lookup returns the first match, which is the controller
already carrying the rootfs card (the guest itself reports `mmc0: SDHCI
controller on 219c000.usdhc`). A second `-device sd-card,bus=sd-bus` would land
on the same controller, not a second one, and the guest would still see one mmc
device. Attaching the extra medium over USB mass storage is the transport this
tree already proves (`nav-holder-run1`: `USB Mass Storage device detected`,
`scsi0 : usb-storage`) and is closer to the real NAC update path (USB stick).

**Implemented (`zeron/w5-prep-content` commit `2a82628b`):**

* `tools/qemu_rt3.py`: new host-only `NAC_RT_EXTRA_SD=<img>` (default off).
  When set it appends
  `-drive file=<img>,if=none,id=nacextra,format=raw,readonly=on -device
  usb-storage,drive=nacextra,bus=<NAC_RT_EXTRA_SD_BUS|usb-bus.0>`.
  Fail-closed (`SystemExit` before QEMU) on: missing path, non-file,
  empty file, any path under `firmware/`, or the SD rootfs image itself. The
  rootfs SD card keeps `snapshot=on`.
* `tools/swl_validate_session2.py`: `--pkg-transport virtio|usb` (default
  `virtio`, unchanged). `usb` adds no virtio drive and refuses unless
  `NAC_RT_EXTRA_SD` names the same file as `--pkg-image`. The knob is excluded
  from the guest entry assignments.
* `emulator-rt/guest/swl-probe.sh`: `modprobe sd_mod` / `usb-storage` and the
  label scan now also covers `/dev/sd*` (the ro-mount check is unchanged).

**Offline verification:** `tests/test_qemu_rt3_extra_sd.py` **10/10 OK**;
`tests/test_swl_session_extra_cmd.py` **38/38 OK**;
`tools/test_qemu_rt3_stock.py` **23/23** with `NAC_RT_STREAM_PARK=0` (the
pre-existing file is env-sensitive: without it, the default hostfwd changes the
historical argv - not a regression from this change).

**No-claim:** no boot has yet shown the USB medium in the guest. The guest-side
markers (`/dev/sd*`, `NAC_SWL_ENTRY_IMAGE dev=/dev/sdX ro=1`) are the runtime
proof; if the kernel does not auto-probe usb-storage in the SWL chroot, the
`modprobe` lines are the fix and their absence of effect is visible as
`transport_image_not_found`.

---

## 4. Recommended launch order

≤3 concurrent lanes, all `NAC_RT_MEM=1G`, `NAC_RT_SMP=1`, slots 4-6 first
(ports shift automatically; slots 1-3/7-10 when 4-6 are busy). Every batch is
three independent worktrees.

| batch | slot 4 | slot 5 | slot 6 | why this order |
|---|---|---|---|---|
| **5A** | L9 ext-temp run9A | L3 stock-writer r2 | L5 settings B9 | One B8 control (cheap, tells whether this image/host is stalling), one merged-fix lane, one tour baseline. All three produce a first-of-kind verdict. |
| **5B** | L4 drive run3 | L2 phone run15 | L1 SWL retry4c | The app-content lanes: Drive decides the OBC gate, Phone widens the key sweep, SWL exercises the new second medium (build the transport image in this window). |
| **5C** | L7 internet A | L7 internet B | L6 nav run5-wd | Internet control+treatment must be read A first; nav is diagnostic and self-contained. |
| **5D** | L8 climate a | L8 climate b | L8 climate c | The climate trio is the most follow-up-heavy; run last so their evidence lands together, order a → b → c. |

Within a batch, start the longest lane first (L3 stock-writer, L1 SWL, L6 nav,
L8 climate). If the B8 det verdict is accepted, add `NAC_PROFILE_DET=1` to all
of the above (and the SSW chain for any HOME-judging run) before launching.

---

## 5. Open questions for the lead

1. **B8 verdict** is the gate for the post-verdict switch; nothing here is a
   det verdict.
2. **L1 `NAC_RT_SMP=1` vs slirp hostfwd.** `notes/swl-driverA-run-2026-12-07.md`
   §8.8 kept the fleet grant but marked it UNVERIFIED: `-nic user` + hostfwd is
   expected to abort QEMU on 1 vCPU on this host. If QEMU refuses to start,
   the labelled fallback is `NAC_RT_SMP=2` (or leaving `NAC_RT_STREAM_PARK` at
   its default) - a harness outcome, never a verdict.
3. **L5 is self-gated** (`screen_tour_witness.py` takes the gate for its
   child); do not wrap it again.
4. **L2's key list is a hypothesis** (§1 of the phone contract note: the
   `phoneID` key space is INFERRED). The sweep is read by its own markers, so
   a wrong list costs one boot, not a wrong claim.
5. **L8 variant (c) plumbing:** the RT-lane `services.d/20-vehicle-status.sh`
   forwards `NAC_MOCK_VEHICLE_SENSOR_RENAME`; the stock-overlay copy does not.
   If the run uses the stock overlay, variant (c) is inert (`..._ARMED`
   absent) and must be labelled so.
6. **L1 medium naming:** the extra medium is `/dev/sdX` (USB), not a second
   `mmcblk`. Any readout that hard-codes `mmcblk` must use the device hint or
   the widened scan.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
