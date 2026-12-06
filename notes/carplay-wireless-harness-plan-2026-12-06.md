# CarPlay wireless harness plan — emulator-side DIPO/Bonjour path (W15, 2026-12-06)

**Worker:** W15 (OFFLINE, registered in `notes/STATUS-2026-11-29.md` §7.6,
branch `zeron/orch-wireless-plan`). **Deliverable only** — this file; no code,
no firmware, no board file was changed.

**Status: PLAN, prepared offline, NOT run.** No QEMU, no gate, no build, no
guest-runtime image was produced while writing this note. It is the decision
procedure and command set for **one gated run per slot** the moment the
orchestrator sends `GO slot=<n>`.

**Honesty:** `vehicle_tested=false`, `installable=false`. Everything below that
is not a committed marker line is labelled *design*, *inference* or *no-claim*.
Nothing here says wireless CarPlay works — on the car or in the emulator.

**Canonical context (not edited by this note):** `GOALS.md` §3 P5/P5a,
`notes/STATUS-2026-11-29.md` §2 blocker B6 and §7 queue row 7,
`notes/CARPLAY-FEASIBILITY-2026-11-27.md` (goal verdicts),
`notes/carplay-wireless-enablement-2026-11-28.md` (startup chain, key matrix),
`notes/carplay-wireless-runbook.md` (real-unit procedure).

**What this note supersedes:** the marker table and COUNT table in
`notes/carplay-wireless-fleet-checklist.md` (2026-11-29) are a subset of §2
here. That file stays as the pre-run procedure of record; where the two differ,
§2 wins because it is derived from the guest script that now runs
(`tools/carplay-wireless-harness/guest-setup.sh`, sha256 pinned in §7).

---

## 0. Where this sits, and what already happened

**Goal slice (P5a):** prove the *shipped* wireless-CarPlay receive path — the
DIPO service `oip-pi-dipo.service` → `conn_DigitalIPodOut` → `libNmeCarPlay.so`
(Bonjour `CarPlayBonjourService`, AirPlay RTSP receiver,
`NmeWifiTransportServer`) — is alive and advertises/receives over IP in the
emulator, with raw wire evidence captured **inside the guest**.

**Not in this slice:** the CarPlay *UI* (`CarPlayApplication` geometry, B6),
MFi/iAP2, H.264/audio, radio behaviour, any real iPhone.

**Two attempts exist, both no-claim (do not read them as results):**

| attempt | evidence | verdict |
|---|---|---|
| ad-hoc boot, gate bypassed, SIGINT after 29 s | `evidence/carplay-wireless-2026-11-28/run-1/` (`PROVENANCE.md`: *"NOT produced by this lane"*) | not evidence of anything |
| fleet run-1, slot 2, 2026-11-29 | `evidence/carplay-wireless-fleet-2026-11-29/run-1/NO-CLAIM.md` | harness aborted **before** the capture: `line 76: can't create /etc/airplay.conf: Read-only file system` killed the script (busybox ash makes a redirection error on `:` fatal). Markers reached: `CWH_BEGIN`, `CWH STEP env systemd=1 pid1=systemd`, `CWH NET eth0_present=1 addr=10.0.2.15`, `CWH STEP unmask … result=removed` |

Both defects named in that NO-CLAIM are fixed on main (guarded writes + a
never-abort path to the capture; `driver.log` reopen). **Offline verification
for this plan (2026-12-06, no QEMU, no build):**

- `python3 -m unittest discover -s tests -p 'test_carplay_wireless_harness.py'`
  → **12 tests, OK** (0.6 s): gate refusal in dry-run, RAM-only audit, unit
  parse, opt-in isolation, `--dry-run` env selection.
- `CWH_DRY_RUN=1 … run-gated.sh` for slots 1/2/3 → `slots=3 pref=<n>
  base_port=5555/5655/5755`, exit 0, no slot taken.
- `run_harness.py --dry-run` → env has `NAC_FULLOS_CARPLAY_HARNESS=1`,
  `CWH_ALLOW_ROOT_REMOUNT=1`, `NAC_RT_SMP=1` when exported; child command is
  `stock_full_boot.py --evidence <dir> --timeout … --hold --no-gate`.

**Environment fact that shapes the plan:** this worktree has **no**
`emulator-rt/images/rt-stock-full.cpio.gz`, and the harness unit only exists in
an image built with `NAC_FULLOS_CARPLAY_HARNESS=1`. A run without `--skip-build`
builds the image **inside** the gated boot, so the first run must happen in a
**≤2-guest window** (fleet capacity rule), not at the 3-guest ceiling.

---

## 1. Acceptance definition for the gated run

The run may be called *"shipped DIPO/NME wireless receive path alive over IP"*
**only** when all of the following are true in the same evidence directory:

1. `CWH STEP env systemd=1 pid1=systemd` and `CWH NET eth0_present=1
   addr=10.0.2.15` (the stock-systemd lane, addressed guest).
2. `CWH UNIT mdnsd.service state=active` **and** `CWH MDNSD pid=<n>`.
3. `CWH UNIT oip-pi-dipo.service state=active|activating` **or**
   `CWH DIPO direct pid=<n>` — with `CWH DIPO_SIZE bytes>0` so "alive" is not
   an empty log.
4. A capture that is **valid**: `CWH CAPTURE af_packet=1 …` and **no**
   `CAPTURE_ERROR af_packet=…` line inside `CAPTURE_RESULT_BEGIN … END`.
5. `COUNT sent>0 rcvd>0` and the captured DNS summary names at least one of
   `_carplay-ctrl._tcp` / `_airplay._tcp` (SRV/TXT for it, or a PTR to it).

Anything weaker is **no-claim**, and the note must name the layer that refused
(§2 verdict table). The host probe (§2.4) is never part of acceptance: slirp
forwards TCP only, `qemu-system-arm` rejects `hostfwd=udp`, so "no answer from
the host" says nothing about the guest.

Accepted evidence set (all written by the driver, all committed):
`console.log`, `console.txt`, `guest-cwh.txt`, `markers.json`, `probe.txt`,
`slot.txt`, `driver.log`, `summary.json`, `harness-argv.txt`,
`harness-env.txt` — plus a hand-written `NOTES.md` with host class and the
one-line verdict.

---

## 2. Marker list and COUNT decision table (extends the 2026-11-29 checklist)

### 2.1 Marker list — authoritative, from `guest-setup.sh`

`say()` prefixes every line with `CWH `, so the literal console text is
`CWH STEP …`, `CWH NET …` etc. Rows marked **NEW** are emitted today but are
missing from the 2026-11-29 checklist table; a run that only greps the old
list can miss the reason it failed.

| marker (literal prefix) | meaning | required for a claim |
|---|---|---|
| `CWH_BEGIN pid=<n>` | guest script started | yes (liveness) |
| `CWH STEP env systemd=1 pid1=systemd` | stock-systemd lane, PID 1 = systemd | yes |
| `CWH NET eth0_present=1 addr=10.0.2.15` | slirp NIC up and addressed | yes |
| `CWH STEP unmask path=… result=removed` | RAM-only `mdnsd.service` mask lifted | yes |
| `CWH STEP airplay_conf state=absent|present etc_writable=0|1` | **NEW** — what NME will read | diagnostic |
| `CWH STEP airplay_conf remount_rw=1 created=<0|1> snapshot_backed=1` | **NEW** — the in-guest remount happened (snapshot-backed; record base sha256, §3.5) | diagnostic |
| `CWH AIRPLAY_CONF bind=1 iface=eth0 …` / `bind=0 note=…` | NME transport pointed at eth0, or left on built-in `eth3` | diagnostic (changes how `sent=0` is read) |
| `CWH UNIT mdnsd.service state=active` | shipped mDNSResponder running | yes |
| `CWH MDNSD pid=<n>` | `mdnsd` forked, wrote `/var/run/mdnsd.pid` | yes |
| `CWH UNIT oip-pi-dipo.service state=…` | shipped unit started | yes (or fallback) |
| `CWH STEP dipo_unit_failed=1 fallback=direct_exec …` | **NEW** — shipped unit could not start; `ExecStart` run directly | diagnostic |
| `CWH DIPO direct pid=<n>` | `conn_DigitalIPodOut` alive via fallback | yes |
| `CWH UNIT ovip-sys-conn-carplayapplication.service state=…` | **NEW** — GUI shell start attempt only (its `Requires=` cannot hold) | never |
| `CWH CAPTURE af_packet=1 bin=… secs=<n> out=…` | capture helper **launched** (not necessarily bound — see `CAPTURE_ERROR`) | yes |
| `CWH PROCS …` | **NEW** — `conn_DigitalIPodOut|mdnsd|CarPlayApplication` as seen by `ps` | diagnostic |
| `CWH LISTEN_BEGIN` / `CWH LISTEN_UNAVAILABLE no=netstat,ss` / `CWH LISTEN_END` | **NEW** — socket table | diagnostic |
| `CWH DBUS_NAMES com.contiautomotive.cedc,…` / `none` | **NEW** — CEDC / `com.ovip.carplay.CarPlayQtService` ownership | diagnostic |
| `CWH MDNS_MEMBERSHIP_BEGIN … 224.0.0.251 … END` | what `mdnsd` joined | diagnostic |
| `CWH SOCK_BEGIN … END` | `:5353` and 7000-7100 from `/proc/net/*` | diagnostic |
| `CWH CAPTURE_RESULT_BEGIN` … `COUNT …` … `CWH CAPTURE_RESULT_END` | **the wire verdict**, verbatim | yes |
| `CWH DIPO_HEAD_BEGIN/END`, `CWH DIPO_LOG_BEGIN/END` | first 12 / last 40 dipo lines | yes for the *reason* on failure |
| `CWH DIPO_SIZE bytes=<n>` | dipo log size (`0` = never reached logging) | yes |
| `CWH JOURNAL_BEGIN … END` | mdnsd/dipo journal tail | diagnostic |
| `CWH READY iface=eth0 guestside=1 radio=absent claim=none` | guest finished, claim explicitly none | yes |
| `CWH DONE` | driver may probe and stop | yes |

Also emitted by the capture helper inside the result block (read them, do not
grep for `COUNT` alone): `SENT <src>:<sport> -> 224.0.0.251:5353 bytes=<n>
dns=…`, `RCVD <src>:<sport> -> <dst>:<dport> bytes=<n> dns=…`,
`SYN <src>:<sport> -> <dst>:<dport>`, and on failure
`CAPTURE_ERROR af_packet=open-failed|bind-failed`.

### 2.2 Gate checks (run these first; they decide whether COUNT may be read)

| id | observation | if it fails |
|---|---|---|
| G1 | `CWH STEP env systemd=1` | lane is not the stock-systemd lane → **no-claim**, fix the image |
| G2 | `CWH NET eth0_present=1` | net unit did not run → **no-claim** (nothing can be on the wire) |
| G3 | dipo alive (`UNIT state=active|activating` or `DIPO direct pid=`) | `DIPO_HEAD` first refusal names the layer (library load, `CINEMO_PLUGIN_INIT`, `CCinemoCarPlayHandler`, `Create() of io service`) |
| G4 | `CWH DIPO_SIZE bytes>0` | "alive but silent" — do **not** call it a clean start |
| G5 | `CWH CAPTURE af_packet=1` **and** no `CAPTURE_ERROR` | helper not staged or `AF_PACKET` open/bind failed → **no-claim**, ignore the empty capture |
| G6 | `CWH AIRPLAY_CONF bind=1` | stack is on NME's built-in `eth3` (does not exist): `sent=0` then means "wrong interface", not "gate closed" |

### 2.3 COUNT decision table

`COUNT sent=<n> rcvd=<n> syn=<n> other=<n> secs=<n> iface=<name> group=224.0.0.251`

| # | observation (with G1-G6 satisfied unless stated) | verdict | next observation |
|---|---|---|---|
| V1 | `sent>0`, `rcvd>0`, names include `_carplay-ctrl._tcp` and/or `_airplay._tcp` | **acceptance met** for the code path (still: code path only) | record the exact `SENT`/`RCVD` lines; P5a slice closes |
| V2 | `sent>0`, `rcvd=0` | stack announced, `mdnsd` never answered | name the missing half: control socket/`/var/run/mdnsd`, or the Bonjour callback never fired (`CarPlay/LogLevel` + the `Registered Bonjour` line in `dipo.log`) |
| V3 | `sent=0`, `syn>0` on 7000-7100 **and** `AIRPLAY_CONF bind=1` | receiver listens, registration gated | `DIPO_HEAD` + `dipo.log` for the registration refusal |
| V4 | `sent=0`, `syn>0` on 7000-7100 **and** `AIRPLAY_CONF bind=0` | listens on the default transport; nothing proven about eth0 | rerun with `bind=1` before interpreting |
| V5 | `sent=0`, `syn>0` but every `SYN` source is `10.0.2.2` | the SYN is the **host probe**, not the shipped stack | not evidence; re-run with a capture window that ends before probing (see T4) |
| V6 | `sent=0`, `syn=0`, `DIPO_SIZE>0` | stack came up, advertised nothing | `DIPO_HEAD`/`dipo.log` first refusal; check `CarPlay/Bonjour/ZeroconfType` was honoured |
| V7 | `sent=0`, `syn=0`, `DIPO_SIZE=0` | dipo never reached logging | `PROCS` + `JOURNAL` for the dead layer; treat as did-not-start |
| V8 | no `COUNT` at all, or `CAPTURE_ERROR` inside the result block | **no-claim**, capture invalid | fix staging/AF_PACKET; never interpret |
| V9 | `sent=0`, `rcvd>0` | an answer without a question — mDNS misclassification or a unicast reply from a guest-local service | not acceptance; keep the raw lines and inspect `RCVD` sources |

### 2.4 Host probe (recorded, never decisive)

`host_probe.py` runs while QEMU is held. Exit codes: `0` found, `1` answered
nothing, `3` **udp-deaf** (slirp cannot deliver UDP 5353 to the guest) — `3`
is the expected outcome and must be written into `summary.json` as such, not
read as "nothing advertised".

**Trap, verified by reading the driver:** `run_harness.py` returns
`0 if found else 1`, and `found` comes only from the host probe. A **green
wire verdict therefore exits 1** unless TCP happened to answer. The verdict is
in `summary.json` → `capture.{sent,rcvd,syn,verdict}`, never in the exit code.
Follow-up ticket (not done here, one-deliverable rule): make the exit code
reflect the capture verdict, or print `summary: capture=… exit_hint=…`.

### 2.5 Other traps to carry into the run

- **T1 — `--skip-build` can boot the wrong image.** The image name does not
  encode the opt-in. Reusing a `rt-stock-full.cpio.gz` built without
  `NAC_FULLOS_CARPLAY_HARNESS=1` yields zero `CWH` markers. Verify before use:
  `strings emulator-rt/images/rt-stock-full.cpio.gz | grep -c 'nac-full/scripts/carplay-wireless-harness.sh'` must be `≥1`.
- **T2 — `NAC_RT_SMP` defaults to 4** inside `run_harness.py`; in a multi-guest
  window it must be exported as `1` (the commands in §3 do).
- **T3 — `CWH_ALLOW_ROOT_REMOUNT=1` is the driver default.** The guest remounts
  `/` rw to create `/etc/airplay.conf`; QEMU has the SD image open with
  `snapshot=on` (`qemu_rt3.py` `-drive …snapshot=on`), so the base is not
  written — record the base sha256 before/after anyway (§3.5), the same honesty
  pattern the instant lane uses.
- **T4 — capture window vs probe.** `guest-setup.sh` sleeps 20 s, then the
  capture runs `CWH_CAPTURE_SECS` and is reported after another equal sleep, so
  `CWH DONE` lands at ≈20 + 2·secs. The host probe starts after `DONE`; keep
  `CWH_CAPTURE_SECS=20` so TCP SYNs from `10.0.2.2` cannot be captured, and
  still apply V5.
- **T5 — fresh evidence directory per run.** `console.log` is unlinked but
  `markers.json`/ledger files from an earlier boot in the same directory would
  be stale. Use `…/run-slot<n>-r<k>`.
- **T6 — serial line length.** The guest entry line accepts ~1015 bytes; the
  harness does not add `NAC_RT_*` diag env, so keep the shell prefix short
  (the §3 commands are inside the budget).
- **T7 — neighbour attribution.** The lane binds no 55xx port (no
  `--with-display`), but in a shared window confirm only one
  `qemu-system-arm` is yours and `slot.txt` matches `NAC_QEMU_SLOT_PREF`.

---

## 3. Exact gated commands (ready for `GO slot=<n>`)

All commands are run **in the granted lane's worktree** (whatever branch the
orchestrator grants), not necessarily this plan's branch. They are
branch-independent because the harness lives in `tools/`.

### 3.1 READY line to send before the grant

```
READY P5a carplay-wireless-harness cmd=NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 CWH_CAPTURE_SECS=20 sh tools/carplay-wireless-harness/run-gated.sh --evidence evidence/carplay-wireless-2026-12-06/run-slot<n> --wait 1200 --timeout 1800 eta=25
```

`eta≈25 min` = image build inside the first boot (TCG) + `CWH` settle
(`20 + 2·20 s` guest, but wall-clock stretches under TCG) + probe + SIGINT.
Declare **"requests a ≤2-guest window for the first run (it builds the image)"**.

### 3.2 Preflight (offline, no QEMU, no slot)

```sh
sh tools/check_host.sh                      # label the host; record host_class
python3 -m unittest discover -s tests -p 'test_carplay_wireless_harness.py'
```

Record the `check_host.sh` output verbatim in `NOTES.md`. If it still reports
`FAIL payload launcher != working tree`, that is the known interactive-payload
item: this run is `--with-display` off with no `NAC_CARPLAY_*` profiles, so
`stock_full_boot.build_image()` packs neither the diagnostic initramfs nor the
CarPlay profile shim and the harness build does not consume that artifact.
`prepare_rt.py` is therefore **not** required for this lane (and is not run by
this plan).

```sh
CWH_DRY_RUN=1 NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> \
  sh tools/carplay-wireless-harness/run-gated.sh \
     --evidence evidence/carplay-wireless-2026-12-06/run-slot<n>
```

Expected dry-run line (verified 2026-12-06): slot 1 → `base_port=5555 (stream
10.0.2.2:5555)`; slot 2 → `5655`; slot 3 → `5755`; then
`dry-run — not taking a slot, not starting QEMU`, exit 0.

### 3.3 The run — slot 1

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 CWH_CAPTURE_SECS=20 \
sh tools/carplay-wireless-harness/run-gated.sh \
  --evidence evidence/carplay-wireless-2026-12-06/run-slot1 \
  --wait 1200 --timeout 1800 \
  2>&1 | tee evidence/carplay-wireless-2026-12-06/run-slot1-driver.out
```

Slot 2 — identical, with `NAC_QEMU_SLOT_PREF=2`, `run-slot2`, and the driver
log `run-slot2-driver.out` (port base 5655; `NAC_RT_STREAM=10.0.2.2:5655`,
recorded in `slot.txt`). Slot 3 — `NAC_QEMU_SLOT_PREF=3`, `run-slot3`
(5755 / `10.0.2.2:5755`). **Never** pin a slot different from the granted one.

Rerun in the same session (image already built **with** the opt-in, T1 checked)
— add `--skip-build` to the same line and keep the same slot pin:

```sh
… sh tools/carplay-wireless-harness/run-gated.sh --skip-build \
  --evidence evidence/carplay-wireless-2026-12-06/run-slot<n>-r2 …
```

### 3.4 Commands that must NOT be used

- no bare `python3 tools/stock_full_boot.py … --no-gate` (that is what produced
  the non-evidence `carplay-wireless-2026-11-28/run-1`);
- no `NAC_QEMU_SLOTS=1` legacy lock while other lanes are in slot mode;
- no `--with-display`/`NAC_RT_STREAM` in this lane (it would bind a port for no
  benefit and add a frame listener that can drown the capture);
- no `CWH_ALLOW_ROOT_REMOUNT=1` override to `0` on the first run — it is what
  lets NME bind `eth0`; changing it mid-series breaks comparability.

### 3.5 Post-run, before the report (5 minutes)

1. `pgrep -x qemu-system-arm` → must be empty; `ls -d /tmp/nac-qemu-gate.lock*`
   → only other lanes' slots, never yours.
2. Record in `NOTES.md`: `host_class=owner-mac qemu=<ver> slot=<n>`, the
   `COUNT` line verbatim, the marker lines that satisfy G1-G6, the verdict row
   (V1-V9), and `wire_verdict=claim|no-claim`.
3. Base-image honesty: `shasum -a 256 firmware/**/rootfs-sd.img` (the exact
   path the lane used, from `qemu-argv.txt`) before the run if possible, after
   the run always; both values go into `NOTES.md`.
4. Commit evidence + `NOTES.md` in one commit; push the lane branch.
5. Update the board row **only** through the orchestrator (STATUS is
   lead-owned).

### 3.6 Abort/label rules

| stop | label |
|---|---|
| `child-exit-<rc>` before `CWH DONE` | no-claim; read `stock-boot.log` tail (B8 no-master boots are a known ~50 % failure — name it, retry once if the grant allows) |
| `CWH DONE` but no `COUNT` | no-claim (V8) |
| `CWH DONE` + `COUNT` all zeros + `CAPTURE_ERROR` | no-claim (V8) |
| `CWH DONE` + valid `COUNT` | read V1-V9; acceptance only on V1 |
| exit code `1` with valid green `COUNT` | still a **claim**; the exit code is the trap in §2.4 |

---

## 4. Telecoding keys — matrix and what the emulator may claim

Sources: `notes/carplay-wireless-enablement-2026-11-28.md` §2 (readers),
`evidence/carplay-2026-12-01/NOTES.md` (the shipped availability gate),
`notes/carplay-fleet-wrapup-2026-11-29.md` (coding default + strings). Image
defaults below are **facts from the shipped coding files**, not runtime values.

| key | image default | shipped reader(s) | value for wireless | emulator today | may claim? |
|---|---|---|---|---|---|
| `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` | `00` (`SysCfgMapCodingFile.xml` DefVal) | `UIFwkMasterProcess`, `libHMIMasterLib.so`, `InternetApplication` (`CWifiPersistenceClient::readCarPlayState`), `libCarPlayAL.so` (`CCarPlayDiagnosis::isCarPlayAvailable`, `this+8`) | `01` — "Wifi CarPlay state" on | **not written**; the harness starts the DIPO unit directly at runtime | code path only; **no** "CarPlay enabled" claim |
| `ERG_OVIP_FLAG_WIFI` | `00` | rdbi read path, `com.wifiapp.service.dbus` `getAvailability` | `01` | a read at most; no radio | no |
| `ERG_OVIP_SSW_TELECODING_FCT_WIFI` | `00` | telecoding storage / SSW | `01` | not written | no |
| `ERG_DUU_BTEL_HW_WIFI_000` | `00` | telecoding | `01` | no SDIO device to attach | **never** — hardware claim |
| `ERG_DTW_BTEL_CONNECT_WIFI_AP_000` | `00` | telecoding / wifimgr | `01` (AP mode; phone joins NAC) | no `wifimgr`/AP | **never** |
| `ERG_DTU_BTEL_CONNECT_WIFI_CLI_000` | `00` | telecoding / wifimgr | `01` if STA instead | no | **never** |
| `ERG_E2R_BTEL_OPTION_WIFI_000` | `00` | telecoding | `01` | not written | no |
| `ERG_OVIP_WIFI_AP_NAME` | row deleted | `InternetApplication`, `wifimgr` → `shim-hostapd.conf` | an SSID | no AP to name | **never** |
| `ERG_OVIP_OBM_WIFI_AP_CONFIG_SSID` / `…_PWD` | runtime | `OnstarBoxManagerApplication` | AP credentials | no | **never** |
| `ERG_OVIP_WIFI_USER_ENABLE` / `…_MODE` | runtime | `InternetApplication`, Settings | `01` | Settings UI not reached for Wi-Fi | no |
| `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST` (+`_LDBID`) | runtime | `CCarPlayTrustedDevicesManager` | a phone BT/Wi-Fi id present | needs a real phone id | **never** (owner only) |
| `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000` | runtime | `CCarPlayBluetoothManager` | BT on for discovery | no BT radio | **never** |
| `/etc/airplay.conf` (not telecoding: data file) | absent from RO rootfs | `libNmeCarPlay.so` (`CarPlay/WifiTransportName`, `CarPlay/Bonjour/ZeroconfType`) | the WLAN interface name on the unit | **runtime bind-mount** over a snapshot-backed create (`CWH AIRPLAY_CONF`) | data change, labelled |

### 4.1 Claim rules (config-gated; telecoding is not a magic switch)

1. **The emulator never writes a telecoding key.** Persistency is the unit's
   eMMC-backed keystore; the matrix is owner-only, and the harness reaches the
   same code path without a single key write (runtime unit start). Any future
   emulator-side key fixture would be a separate, labelled decision.
2. **The DIPO key gates the *app*, not the service.** `CarPlayApplication`
   calls `CCarPlayDiagnosis::isCarPlayAvailable()` before it builds UI; with the
   coding default `00` the shipped log line is `CarPlay session is not enabled`
   + `emitStopApplication()`. The harness therefore proves the
   **DIPO/NME Bonjour + AirPlay receive path**, not a CarPlay HMI screen. B6
   stays open and is not closed by this run.
3. **Two layers, not one.** The gate path is
   `readCarPlayAvailabilityKeyFromSSWConfig::appFwk_scGetFeature` → *"Carplay
   Feature coded available, checking persistency key"* → persistency. A coding
   write without the persistency value is **unproven**; on the unit both must
   agree (runbook Part A reads both).
4. **Telecoding cannot create a radio.** `ERG_DUU_BTEL_HW_WIFI_000=01` in the
   emulator would be a lie: `board-headless.dtb` disables both SDIO-capable
   usdhc slots and QEMU sabrelite has no SDIO Wi-Fi model, so no
   `/dev/unifiudi0`, no `wifimgr`, no AP, no phone join. Wireless *radio*
   behaviour is owner/bench-only.
5. **Telecoding cannot create an MFi identity.** iAP2 authentication is
   coprocessor-backed (`libiap.so`: *"RequestAuthentication expect serial
   number"*); no key in this matrix changes that.
6. **Widescreen is not a telecoding key.** `libCarPlayAL.so` knows only 7SD/7HD
   screen types; there is no wide type to code on.
7. **Emulator key *reads* are themselves no-claim** unless
   `org.ovip.diag.service.rdbi` / `org.ovip.diag.service.telecoding` are running
   in the booted lane — unproven and deliberately not part of the §3 run. What
   the emulator knows today is the **image coding default** (`00`).

---

## 5. Owner-dependency items for goals 4 and 5 (proposed `CP-OD` rows)

**Numbering note (register accuracy):** the live owner-dependency register is
`notes/STATUS-2026-11-29.md` §7.6 — **OD1 = NDS map-SD dump**, **OD2 = real
iPhone for a real CarPlay session**. The rows below are the CarPlay
decomposition of **OD2** plus the additions that are not yet in that register.
They are prefixed `CP-OD` so nothing renumbers the board's OD1/OD2; the
orchestrator folds in whichever rows it wants (suggested: keep OD2 as the single
iPhone row and attach `CP-OD4`…`CP-OD8` to it as sub-items).

| id | owner-dependency | blocks | why it needs the owner | emulator substitute already/can provide | we will not claim |
|---|---|---|---|---|---|
| CP-OD1 | Read-only key readout on the unit (`carplay-wireless-readout.sh` Part A) | all wireless decisions | persistency lives on the unit's `/Data`; needs diag access | the image-default matrix (§4) + the code-path run | runtime key values |
| CP-OD2 | Radio/Wi-Fi state on the unit (`/dev/unifiudi0`, `wifimgr`, AP) | AP/phone-join model | hardware present only on the unit | — (no SDIO model) | any radio behaviour |
| CP-OD3 | Owner-authorized telecoding writes + recorded revert (runbook Part B) | enabling the feature | writes to the vehicle | nothing; emulator stays read-only on keys | that telecoding alone enables wireless |
| CP-OD4 | mDNS advertisement check from macOS on the NAC AP (`dns-sd -B _carplay-ctrl._tcp`) | decisive on-car check | needs the car's AP | guest-side wire capture (this plan) | that the unit advertises |
| CP-OD5 | **Wireless CarPlay session with a real iPhone** (board **OD2**) | **goal 5 acceptance** | iPhone + MFi + the car | Bonjour/AirPlay receive path only | wireless CarPlay works |
| CP-OD6 | Wired CarPlay session with a real iPhone (board **OD2**) | goal 4 baseline | same | phone-side harness (§6) is protocol-only | any real-phone session |
| CP-OD7 | Widescreen (goal 4) via dongle in front of the NAC | goal 4 | hardware bench + iPhone | none (firmware has no wide type) | widescreen on the NAC itself |
| CP-OD8 | Dongle compatibility bench test (catplay / Carlinkit; README claims NAC W4, unverified) | goal 7 fallback path | purchase + bench | none | dongle works with NAC |
| CP-OD9 | `/etc/airplay.conf` on EFS (`CarPlay/WifiTransportName`) read | unit-side interface truth | rw partition on the unit | runtime `eth0` bind is an emulator-only data change | that the unit uses eth0-equivalent |
| CP-OD10 | MFi coprocessor board identification (I2C) | only if wired-with-real-phone is pursued | physical board | none | any MFi workaround |
| CP-OD11 | Perceived latency / audio / UX on the car | goal 7c efficiency acceptance | subjective, on-car | measurement tooling in the harness (§6) | any on-car latency number |
| CP-OD12 | Any statement about the real unit's telecoding state | honesty | only the unit answers | coding-file defaults | that the unit's keys are `00` |

The emulator's contribution is named per row so the register can say *what is
already covered*.

`vehicle_tested=false` applies to every row until CP-OD1…CP-OD5 are executed by
the owner on the unit.

---

## 6. Phone-side harness option (`orangecar` / `carplay-rs --simulate-iphone`) — sketch, **NOT STARTED**

**Scope note first:** this is a **different leg** from §3. §3 exercises the
wireless *DIPO/Bonjour over IP* path. The phone-side simulators drive the
**wired USB gadget** path (`g_ffs` + NCM + iAP2), which is what a real iPhone
would use over the cable. They do not make DIPO wireless work and they do not
give the NAC a CarPlay UI.

**What the public options actually are (from `notes/carplay-research-2026-11-28.md`):**

| project | side | maturity | credential need |
|---|---|---|---|
| `sbuysse/orangecar` | phone/TX (pretends to be an iPhone) | end-to-end in a production car (Jaguar F-PACE, wired), byte-level protocol docs | **no MFi**, accepts the car's certificate |
| `vieiraricardo/carplay-rs` (`--simulate-iphone`) | RX + self-test mode | self-test/demo; wireless "not validated end-to-end" | Apple certs (`identity.pk8`, `certificate.p7b`) or an MFi chip for a real session; **not included** |

**Hard prerequisite (unchanged from the feasibility note):** the NAC is the USB
**device** (UDC, `g_ffs` NCM per `/etc/modprobe.d/carplay_ncm.conf`), while
QEMU's chipidea model today exposes the **host** side (the usb-overflow lane).
Testing this leg needs a device-side (UDC) endpoint model, or one of the two
fallbacks.

**Phased sketch (all phases unstarted; each has a stop rule):**

| phase | work | gate to continue | stop rule |
|---|---|---|---|
| PH-0 | vendoring/pin of orangecar (or carplay-rs) outside the emulator repo, licence note (GPL-3.0 / Apache-2.0), no credentials committed | runs its own loopback/self-test on the host | cannot build on macOS/arm64 → run in a Linux container |
| PH-1 | protocol-only bench: orangecar talking to a locally built `libiap.so`/NCM consumer in a chroot (feasibility §4b) | iAP2 session + NCM link comes up, PCAP captured | no session without the accessory side → record and stop |
| PH-2 | UDC device-model spike in QEMU chipidea (FunctionFS-backed endpoint) so the guest's `g_ffs` sees a host | guest `carplay_ncm.sh` finds the interface and `ifconfig`s it | model work exceeds the usb-overflow effort by a wide margin → defer |
| PH-3 | measurement harness `emulator-rt/carplay-harness/`: PCAP + latency timestamps for H.264 frame requests and audio buffer events from DLT/D-Bus markers, JSON under `evidence/carplay-harness/` | reproducible latency report within the emulator | numbers are emulator-only, never on-car |

**Deliverable of the leg:** measurement evidence and protocol coverage, never a
CarPlay screen (all NAC pixels stay shipped). **Out of scope:** real iPhone,
MFi bypass, wireless (the unit has no wireless CarPlay machinery in the AL
layer per the feasibility note), CarPlay Ultra.

**Decision needed before PH-0:** owner go/no-go on vendoring a third-party
phone simulator, and the licence/red-line statement that no Apple identity or
dongle credential is used.

---

## 7. Pins (so a later reader knows exactly what this plan describes)

```
bc654ff94b8fb519471f8566dbfa55026ef3a40a76a9d553be2d2c77f14e2846  tools/carplay-wireless-harness/run-gated.sh
ba8f9f80e9b774b06318c60d705dbddc2a9e6fdbc5320b254483c7d183f8875a  tools/carplay-wireless-harness/run_harness.py
696f91a773ce2e21a7fda2712c90cbcab7fe36302246959ed1ad72f138e293d7  tools/carplay-wireless-harness/guest-setup.sh
441ded5ac8f858dee45d8fa8e69fc926dc77bdbb8e5bd591b97177137e597aa9  tools/carplay-wireless-harness/host_probe.py
ceb3e4e14a76274e49c18c77674ceb130b369f335afc7485ce1ffdacd2f36511  emulator-rt/guest/cwh_capture
6e2394458847b171b7ebfc97075f8a61919f05e9052632c6903f190cf4082ca4  emulator-rt/guest-src/cwh_capture.c
```

Shipped-stack artifact pins used by §4 are in
`notes/CARPLAY-FEASIBILITY-2026-11-27.md` §1 (CarPlayApplication,
`libCarPlayAL.so.1.0.0`, `libiap.so`, `libcarplayapi.so.1.0.0`,
`libCarPlayQtService.so`, `carplay_ncm.conf`).

## 8. What changes when the run lands (lead-owned docs)

Not edited here. On a V1 claim the P5a slice in `GOALS.md` §3 and the B6 row in
`STATUS` gain the evidence path + the `COUNT` line; on a V2/V6/V7 no-claim they
gain the named refusing layer instead. §5's register is what keeps goals 4/5
honest while the emulator claims stay code-path-only.

`vehicle_tested=false`, `installable=false` — plan prepared offline, run not
started.
