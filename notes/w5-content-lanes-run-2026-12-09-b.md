# Wave-5 content lanes, agent B report (2026-12-09)

**Agent:** `cl-b` · worktree `/private/tmp/nac-w5/cl-b` · branch `zeron/w5-cl-b`
(from `origin/main` `93723b83`) · slot **5** reused sequentially for all three
lanes · one QEMU at a time.
**Image (all three lanes):** `emulator-rt/images/rt.cpio.gz` sha256
`2e8006be2f1e11045b0c962613d293834ebaae2af1d192d4f306432a02ff688b`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, this worktree).
**Fleet env per card §0:** `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G`, short `/tmp/w5` evidence
dirs. Post-B8 switch: `NAC_PROFILE_DET=1` prepended to every card command.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

Env forwarding audit before the lanes (`tools/env_forwarding_audit.py`, all 23
names used by the three cards): every one `forwarded:prefixed`,
`forwarded:verbatim` or `forwarded:verbatim diag-preamble`; **no inert knob**.

---

## L3 stock-writer r2 (slot 5, `/tmp/w5/msw-r2-5`) — NO-CLAIM

Evidence: `evidence/wave5-stockwriter-r2-2026-12-09/` (VERDICT.md, console,
summary, readout JSON, carousel/open/home PNGs).

Positive facts from the boot:

- `NAC_MASTER_WAIT owned=1 wait=33s attempt=1 pid=827 lived=0 comm=UIFwkMasterProc` (no B8 stall; no retry needed).
- `NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 seen=3 dirs=2 tree_sha256=a6389e2f4a4966c4a815d894eb2fb93e55e60116f02b2e98801d40d3d173b059 src=/tmp/nac/assets/media-jukebox cwd=/ chroot_root=none`
- `NAC_MMS_INDEX_START pid=2752 alias=jukebox-player uuid=jukebox bin=/usr/bin/media-player args=-u jukebox db=/var/lib/mms/jukebox.db dbdir_ok=1 s1_gap=no_shipped_starter_in_image`
- `NAC_MMS_INDEX_DB event=done n=2 where=create path=/var/lib/mms/jukebox.db flags=131138 rc=0 errno=0` (writer DB create rc=0)
- `NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox`
- `NAC_MMS_INDEX_DB_MODE path=/var/lib/mms/jukebox.db writable=1 dir_writable=1`

Missing accept markers (the no-claim):

- `NAC_MMS_INDEX_ROWS rows=<n> class=0x100 source=db` — absent; **this tree's
  harness has no such marker** (grep over `emulator-rt/`: 0), and no DB snapshot
  was exported (`NAC_MEDIA_DB_EXPORT_OFF switch=unset`), so the row count is
  unmeasured.
- `NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db` — absent; the shipped reader
  never opened the DB.
- Writer completion: `chrNAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db
  pid=2752 bytes=31744 sha256=135464642b90a748bc2ffa6e420e3f9bfb64e89fb383b28e880e53a3d3253920
  secs=120` — `secs=120` equals the full `NAC_TILE_MMS_INDEX_WAIT`; the wait loop
  breaks early only when the DB exists **and** the writer has exited, so the
  writer was still alive at the cap. The `chr` prefix is literal console bytes
  and defeats the classifier's `^NAC_MMS_INDEX_DONE` anchor.

Readout: `python3 tools/media_stockwriter_readout.py --console …` → rc=1,
`verdict: no-data`, next `the indexer opened the DB but never reported DONE (timed out?)`.

Det switch: `NAC_PROFILE_DET=1` was forwarded but is inert in this lane by
construction (`NAC_RT_AEC_DEBUG=0` → `NAC_RT_PROFILE_MOCK_AFW_REAL`; the profile
mock never starts, so no `NAC_RT_PROFILE_MOCK_DET` line). Master owned=1 anyway.

**Next discriminator:** rerun with `NAC_TILE_MEDIA_DB_EXPORT=1` and a larger
`NAC_TILE_MMS_INDEX_WAIT` (e.g. 300) to obtain the DB and count `class=0x100`
rows; if rows exist but the app still never opens the DB, go to the Media
open-trigger lane (card `no-reader` row), not another indexer run.

---

## L2 phone run15 (slot 5, `/tmp/w5/phone-r15-5`) — NO-CLAIM

Evidence: `evidence/wave5-phone-run15-2026-12-09/` (VERDICT.md, console,
summary, home verdicts, readout JSON, carousel/open/home PNGs).

Launch note: the card's `'NAC_TILE_PHONE_KEYS=…'` (whole assignment quoted) is
not an assignment in zsh/sh; the first invocation died with
`no such file or directory: NAC_TILE_PHONE_KEYS=…` and started **no QEMU**.
Relaunched with only the value quoted (all names/values identical) — this is a
quoting defect in the card, not a lane change.

Positive facts:

- `NAC_MASTER_WAIT owned=1 wait=27s attempt=1 pid=826 lived=0 comm=UIFwkMasterProc` (no B8 stall, no retry).
- `NAC_PHONE_PROVIDER_READY name=com.contiautomotive.PhonePlugin_BT secs=0`; `NAC_TILE_PHONE_PROVIDER_ARMED arm=1 mode=paired reason=armed rc=0` (×2).
- `NAC_TILE_APP_LAUNCH tile=phone pid=3305 port=5959 bin=/usr/bin/ovip/Conn/PhoneApplication`.

Missing accept markers / measured failures:

- `NAC_TILE_PHONE_ACTIVATE … reqError=0` — none: `reqError=4` for the BT bus name (try 0/8), `reqError=2` for the seven override/object keys (try 1–7), twice.
- `NAC_PHONE_MOCK_SET_ACTIVATION active=1` — absent; the mock's stderr log (`/tmp/nac-phone-mock.log`) is not exported by this tree's witness, so `forward=FORWARD_UNKNOWN` (readout) and a forward can never be proven from the console as built.
- `NAC_TILE_PHONE_AGGREGATE` connection/type still `255/0`; list always `[com.contiautomotive.PhonePlugin_BT,255,0]` (readout `AGGREGATE_EMPTY`).
- `NAC_PHONE_PROBE` BT name `activation=1 connection=255 type=0`; all other keys `255/255/255`.
- Frame = 11,904 content px / 347,795 whole-frame px = the shipped disconnected baseline exactly (`FRAME_UNCHANGED`).

Readout: `python3 tools/phone_readout.py /tmp/w5/phone-r15-5` → rc=1,
`NO-CLAIM`, `KEY_NONE (reqError!=0 for every probed key)`.

**Next discriminator:** new split `4` (aggregate BT name) vs `2` (all other
keys), where run14 was all-4. First export the mock log into evidence, then
rerun with `NAC_RT_DBUS_TRACE=1` and `NAC_PHONE_MOCK_ACTIVATION=0` (card row 2:
make the first forward a real transition) to see whether `SetActivation` is
dispatched to the mock name at all.

---

## L7 internet B, treatment (slot 5, `/tmp/w5/iw-b5`) — NO-CLAIM (partial)

Evidence: `evidence/wave5-internet-B-2026-12-09/` (VERDICT.md, console,
summary, carousel/open/home PNGs). Variant B only; internet A is another lane's.

Held:

- `NAC_PCL_SEED_DONE app=ovip-sys-conn-internet-app ok=9 fail=0` (both-arm prerequisite).
- `NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService path=/com/contiautomotive/WIFI/WIFIObject iface=com.contiautomotive.WIFIManager members=33`
- `NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=1s`
- Apps tile `open=True` (19,956 content px; whole frame 355,847), `slt_msa_replies=21 slt_msa_non_ok=0 slt_alive=True`.

Missing (the no-claim):

- `NAC_WIFI_MOCK_CALL` / `NAC_WIFI_MOCK_REPLY` — 0 lines in the whole console; the mock log `/tmp/nac-wifi-mock.log` is not exported by the witness.
- `CWifiManagerService::sltGetStatusReplyReceived:emitting sgnGetStatus: status` — absent; the app log dump is filtered to `NAC_R*` markers so app-side WiFi lines are not captured.
- A-vs-B frame comparison — **pending A**: no internet-A evidence on origin yet (`origin/main` `405f51c5`; `origin/zeron/w5-cl-c` `d1a51410` searched).

**Next discriminator:** export the wifi mock log and the unfiltered app log into
evidence, then read `GetStatus` call/reply acceptance; compare the centre-panel
crop against internet A once A lands (if B ≈ A with the reply accepted, U1 says
`features.*.available` is never set and the mock is not the lever).
