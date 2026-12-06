# Media tile acceptance — media2 run1 (2026-12-06) — NO-CLAIM for the full target

**Branch/worktree:** `zeron/orch-app-media2` / `orch-app-media2` (this tree)
**Baseline:** AFW-native startup variant A (`NAC_RT_AFW_NATIVE=1`, shim
`d0245bdd…`) · light guest under contention (`NAC_RT_MEM=512M`,
`NAC_RT_SMP=1`) · one gated boot, slot 1, gate `NAC_QEMU_SLOTS=10`
**Honesty:** `vehicle_tested=false`, `installable=false`. QEMU `snapshot=on`;
no firmware/QML/binary byte edited, no board file edited.

## Verdict by target leg

| Target leg | Result | Evidence in this directory |
|---|---|---|
| AFW-native 8/8-owned startup baseline | **PASS for this boot** | `console-final-end.log:476,532-572,669`; `summary.json` (`master_owned=true`) |
| Real Media open frame | **PASS** | `01-media-open.png` (1920x720, 10,712 px, sha `6fb17b91…`); `NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG swap#`, stream `media` sequence 13 |
| Realistic data through the stock interface | **NO-CLAIM** | provider served 8 real `Manager.ListDevices` calls with the fixture device; **no CAS open** and **no row pixels** |
| Counted stock HOME return | **NO-CLAIM** | `/dev/vuc_key` write succeeded (`fd=1`, `rc=0`) but no stock `trigger_command`/filter/emit and no counted carousel `requestShow`; base=1, home=1 |

The run is **not** a pass for the full target. The open-frame leg is proven; the
data and counted-HOME legs remain open with named next observations.

---

## 1. Startup baseline — PASS (one boot)

Rebuilt payload (before the run):

```
rt.cpio.gz            a3112cbebefc28e3787e0a352c23a77db03532d6375f68d4ad8f9c44f027893b
libNacAfwInit.so      d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea
libNacHomeTrace.so    929fb6aa8a3be34c651e4a2effe5f8a2738a6cc1ff7e177f22efcfdad5157149
libNacCasSeed.so      c43f5166542aaed98e08d471c75785e2cd6a81a7d59e949e68b88a514d2119ac
libNacMmsMock.so      79ce4008c50fd9459662206228c0623c5c0207564b16d95437ed370c648d466a
```

Observed:

```
NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)
NAC_AFW_INIT_LIB i=1/8 … i=8/8   (all DLOPEN_OK, zero DLOPEN_FAIL)
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_MASTER_WAIT owned=1 wait=35s attempt=1 pid=902 comm=UIFwkMasterProc
SIX PREFLIGHT master_owned=yes after 9s (probes=1)
boot_time_s=126.2
```

This is one successful boot, not a statistical reliability claim.
`NAC_RT_AEC_DEBUG=0` matched variant A; no `34f49eac` or
`NAC_RT_COMBINED_EXIT` line appears.

## 2. Media open frame — PASS

`summary.json` → `detail.media.open=true`, `pixels=10712`,
`threshold=8000`, frame `1920x720`, stream `media`, sequence 13,
raw-RGB sha `6fb17b91b266a4e5e42e552b09553433e0265c9a96e227931756abed1a2e2e9a`.
The shipped app was launched by the stock tile router (`NAC_TILE_APP_LAUNCH
tile=media pid=2805`) and the pixels are from the shipped MediaApp stream with
the bridge/GL markers (`NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG swap#`).

## 3. Realistic data — NO-CLAIM (provider path exercised; rows not rendered)

Delivered data (inside the snapshot overlay only):

```
NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7
  sha256=3d22fde61c7fb8296ff3852485300b3d2c1495f9d70a89a4a9313b3c4b3528f8
NAC_MEDIA_CAS_TREE path=/media/datastore_rw/jukebox files=7
NAC_MMS_PROVIDER_READY name=com.contiautomotive.Multimedia secs=0
```

The shipped Media chain did use the stock D-Bus interface — the fixture
provider logged **8** requests and real replies:

```
NAC_MMS_MOCK_CALL n=1 iface=com.contiautomotive.Multimedia.Manager member=ListDevices sig=i
NAC_MMS_MOCK_REPLY n=1 member=ListDevices devices=1 sig=a(ssssiu)
… through n=8 …
```

But the in-process CAS reader was never opened:

* no `NAC_CAS_SEED open_req=…` line (interposer present),
* no `NAC_STAT_SPY open path=/var/lib/mms/…` line (stat spy present),
* `01-media-open.png` and `01-media-sources.png` have the **same** raw-RGB sha
  (`6fb17b91…`), so the SOURCES click produced no populated list.

A wiring defect was found and fixed **offline after this run** (not part of the
evidence): `NAC_MMS_MOCK_ACTIVE_DEVICE=1` was exported by the host but the guest
logged `NAC_MMS_MOCK_FIXTURE key=active_device value=0`; the
`NAC_MMS_MOCK_` prefix in `DIAG_ENV_PREFIXES` classifies a name only after it
is in the explicit forwarding list. The name is now in `tools/qemu_rt3.py`.

**Next discriminating observation:** re-run with
`NAC_MMS_MOCK_ACTIVE_DEVICE=1` (now forwarded) so the provider announces the
fixture source, and require a real `NAC_CAS_SEED open_rc=0` plus a changed
Media frame before any row claim. If the app still does not open CAS, capture
the source screen (HMI stream after the SOURCES click) and click the advertised
device row; do not claim rows from the provider reply alone.

## 4. Counted HOME — NO-CLAIM (vehicle node write not consumed)

The real `/dev/vuc_key` ingress was loaded and the master held the node:

```
NAC_RT_VUC_INSMOD rc=0 path=/lib/modules/…/kernel/oip/ntw.ko
NAC_RT_VUC_NODE path=/dev/vuc_key kind=char   (also key2/key3/vuc_sim)
NAC_TILE_HOME_VUC_PRE master_pid=902 vuc_key_fds=1 node=/dev/vuc_key kind=char
NAC_TILE_HOME_VUC frame=0f01240501 node=/dev/vuc_key write_rc=0
NAC_TILE_HOME_CMD sent=1 command=5 client=vehicle-frame mode=vuc
```

The write reached the node but **not** the stock command path:

* no `NAC_HOME_TRACE trigger_command`, `trigger_filters`, `filter_ret`,
  `emit_words`, `hmi_sig_in`, `hmi_restart_timer`, or `carousel_cmd` lines;
* no `NAC_DBUS_SIGNAL … sgnInputCmdReceived` line;
* no new `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`:
  `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`;
* the HMI did **not** crash (crash handler armed 4×, no `NAC_RT_CRASH sig=…`
  and no `NAC_RT_COMBINED_EXIT`).

So this run does not prove that the node write is consumed by
`CommandReader`; a successful `write(2)` is not delivery. `home_proof` stays
`host-focus-only (rejected)` and `home=false`.

**Next discriminating observation:** use the already-proven stock broker
dispatch with exactly one press and no probe/retry:
`NAC_HOME_CMD_MODE=dbus`, `NAC_HOME_HKS=1`, `NAC_HOME_SSW=1,0x24,5`,
`NAC_HOME_CMD_RETRIES=1`, `NAC_HOME_PROBE=0`, `NAC_HOME_VUC` off. Keep the
counted `requestShow` delta as the only verdict. The VUC read-side question is
separate: the node exists and is writable, but the shipped reader emitted no
command in this boot.

## 5. Environment and artifacts

Gated one boot, slot 1: `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`,
`NAC_RT_MEM=512M NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0`,
`NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180`,
`NAC_RT_STATUSLINE_FORCE=0 NAC_RT_CRASH_PRELOAD=1 NAC_RT_VUC_KEY=1`,
`NAC_HOME_CMD_MODE=vuc NAC_HOME_VUC_REQUIRE_FD=1 NAC_HOME_VUC_FALLBACK=1`,
`NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_SSW=1,0x24,5` (kept for a broker
fallback), `NAC_HOME_CMD_RETRIES=1`, `NAC_HOME_FILTER_LOG=1`,
`NAC_TILE_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=jukebox`,
`NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1`, `SIX_TILES=media`,
`SIX_MEDIA_SOURCES=1 SIX_MEDIA_SOURCES_X=1490 SIX_MEDIA_SOURCES_Y=672`,
`SIX_BOOT_RETRIES=0`.

Artifacts: `summary.json`, `00-carousel.png`, `01-media-open.png`,
`01-media-sources.png`, `01-media-home.png`, `zz-final.png`,
`console-final.log`, `console-final-end.log`. Raw `.ppm` files are gitignored.

`vehicle_tested=false`; `installable=false`; nothing was flashed or written
outside the QEMU snapshot overlay.
