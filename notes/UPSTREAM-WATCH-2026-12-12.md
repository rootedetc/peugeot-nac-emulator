# UPSTREAM WATCH — public ecosystem + dependency scan (2026-12-12)

Read-only GitHub REST API (`gh api`, authenticated as rootedetc) + web search,
2026-12-12. Baseline: `REPOS.md` pins and the 2026-12-06 refresh at the top of
`notes/UPSTREAM-WATCH-2026-11-27.md`. Commit timestamps are UTC; links point to
upstream records and are not evidence that anything works in this emulator. No
code was downloaded, executed or vendored; no QEMU was run.

---

## 1. Headline findings

### 1.1 `ludwig-v/open-my-nac` — NEW repo, 2026-12-09/10 ⭐⭐

<https://github.com/ludwig-v/open-my-nac> — 50 stars, pushed 2026-12-10 20:40 UTC.

A turnkey **€10 ESP32-S3 USB-gadget jailbreak for every NAC family**, based on
the same PL2303 `usb_serial_probe()` stack-overflow (`d979e9f9ecab` never
applied) that `jcmfernandes/psa-nac-usbserial-overflow` documented. Plug the
board into the car USB port, join the `OPEN-MY-NAC` Wi-Fi, get root + SSH +
browser terminal. Published prebuilt images, automatic exploit-combo retry,
OTA updates.

Its README documents **two working descriptor geometries** (a second combo
beyond what we had pinned):

| NAC generation | kernel | overflowing table | saved LR at | endpoints streamed |
|---|---|---|---|---|
| NAC Wave 3, Wave 4 | `3.10.53-rt56…` | bulk-IN @ sp+104 | slot 25 | 26 × bulk-IN |
| NAC Wave 2, AIO Wave 1/2 | `3.10.17-rt12…` | interrupt-IN @ sp+136 | slot 17 | 18 × int-IN |
| NAC Wave 1 | TBC | TBC | TBC | TBC |

One exploit shot per NAC boot (the overflow wedges the hub thread; power cycle
to retry).

**Implication for us:**
- **P1 (device model) confirmation + extension:** the Wave 4 geometry
  (26 × bulk-IN, LR at slot 25) matches the jcmfernandes blob we already
  vendor; the **Wave 2 / AIO int-IN variant (18 × int-IN, LR at slot 17)** is a
  second target geometry our QEMU USB-serial device model should reproduce if
  we want family-wide coverage.
- **Real-device root access now exists.** With SSH on a real NAC we could
  obtain ground truth we currently reconstruct by RE: persistence/RCT format
  samples, `/proc`/`sysfs` snapshots, `resource-table-cfg.itz`, unit configs,
  fstab/partition layout, DLT logs from a booting real unit — all of which
  directly raise emulator fidelity. This is the biggest fidelity lever of this
  whole cycle. (Owner decision; hardware + safety rules in
  `notes/PROJECT-GOALS-2026-11-24.md` §9 apply.)

### 1.2 `mxtpasontop/psa_NAC-emulator` — native HMI renders with touch, 12 commits 2026-12-10 ⭐⭐

<https://github.com/mxtpasontop/psa_NAC-emulator> — pushed 2026-12-10 17:23,
newest `6a25345d`. The README/capability table is stale ("touchscreen still in
development"); the commits go far beyond it:

- **Guest clock fix (`cca5b766`)** — the vendor kernel drives the i.MX6 GPT
  from clock source 2 but **assumes 3 MHz; QEMU ran it at 66 MHz**, so guest
  time ran 13–96× fast, timer interrupts flooded the guest, firmware timeouts
  expired early, and the status-bar clock re-rendered constantly. Their fix:
  a QEMU patch mapping source 2 to the 3 MHz clock. After it, Radio appears in
  3.5 min (was ~10) and they switched `live.py` to **4 emulated cores
  (`8c4ed6f5`)** "now that the clock is right".
- **QEMU-visible display (`06586e30`, `571fd93e`, `a274831a`)** —
  `patches/qemu-11.1.0-imx6-lcdif.patch` maps QEMU's `imx6ul-lcdif` model at
  the **unmodelled IPU1 address (IRQ 6)** on fsl-imx6/sabrelite;
  `tools/dtb.py --lcdif` appends an `fsl,imx28-lcdif` node (mxsfb, 800×480
  panel, fixed clock); guest daemon `fbcompd` composites published windows
  into `/dev/fb0`; `tools/build_qemu_fb.sh` builds QEMU 11.1 with it; HMI now
  shows **in QEMU's own SDL window** with validation in `docs/VALIDATION.md`
  (Radio main screen).
- **Per-window EGL bridge + host compositing (`db044cc9`)** — each QWindow
  gets its own pbuffer; zone/priority/position parsed from the zone framework
  logs; host composites the stack. Touch via an evdev `touchd`; app switching
  via **`nac-unitd`, a stand-in for systemd's `StartUnit` on the private bus**
  (`unit-start.sh` maps `luc@`/service units to native apps).
- **Settings + Climate work (`c7e2b28e`)** — includes a concrete persistence
  trap: **`CPersistence::CKey::getFilePath` returns uninitialised `char*`
  output buffers** unless the caller clears them → Settings crashed. Their
  `nac-sensord` stands in for `com.contiautomotive.sensor` (empty
  ISensorServer answers, plus a D-Bus peer server behind
  `ISensorConnection.getSockAddress`) so Drive/Climate fill their logic
  tables.
- **Vehicle/Applications screens, Nav autostart, tuner stand-in
  (`6a25345d`)** — NavigationApp autostarts "as unfocussed.target does";
  `nac-radiod` is an unvalidated tuner/AudioManager stand-in.
- Guards: refuse DistriDog watchdog kills from `libZoneManagement`; a
  `master_timing` shim scales the 100 s LUC timeout to emulator speed.

**Actionables for our emulator (concrete, ordered):**
1. **Check our sabrelite GPT clock rate.** If our QEMU build also feeds the
   GPT at 66 MHz against the kernel's 3 MHz assumption, our boot benchmarks,
   LUC/DistriDog timeouts and app-load deadlines are all skewed. Even if we
   don't patch QEMU, the finding explains wall-clock anomalies.
2. **`nac-sensord` stand-in shape** — mirrors our own sensor stand-in needs
   (Drive/Climate tiles in G2); diff its `com.contiautomotive.sensor`
   surface (ISensorServer empty answers + `getSockAddress` peer server)
   against whatever our Drive tile expects.
3. **`CPersistence::CKey::getFilePath` uninitialised output** — check whether
   our Settings/g2-persistence paths can hit the same crash class.
4. **`nac-unitd` LUC unit mapping** and the **DistriDog kill refusal** are
   directly relevant to our app-opening pipeline (G2) and to long-boot
   stability under TCG.
5. Their **IPU1-address LCDIF patch** is a candidate for making our display
   QEMU-visible instead of host-composited; our current approach differs —
   diff before adopting anything.

### 1.3 QEMU upstream — FlexCAN on sabrelite is already in 11.1; 11.2-rc4 out ⭐

- Tags show `v11.2.0-rc4` as newest release state; 11.2.0 final is imminent.
  Keep passing `-smp`/`-m` explicitly on upgrade (sabrelite defaults changed).
- **FlexCAN support was merged into fsl-imx6/sabrelite** (commits dated
  2026-06-29 / 2026-07-28, incl. `imx6_ccm` PLL3/CAN clock, `hw/net/can/flexcan`
  core, qtests, docs) and **v11.1.0 was tagged 2026-08-11** — so our Homebrew
  11.1.3 very likely already has it. A `-M sabrelite` CAN-bus model may be
  available **without custom patches** (`-object can-bus` +
  `can-host-socketcan`/`can-host-*`). Worth a host-side check
  (`qemu-system-arm -device help | grep -i can`) next time a gated QEMU run
  happens; could replace part of our modelled-car CAN injection if the
  FlexCAN timing model is close enough.
- Still **no i.MX6Q IPU/GPU/display model** upstream — mxtpasontop's LCDIF
  patch (§1.2) exists because the IPU1 display path is unmodelled.

---

## 2. Per-repo detail

| Upstream | Newest state (2026-12-12) | Note |
|---|---|---|
| [mxtpasontop/psa_NAC-emulator](https://github.com/mxtpasontop/psa_NAC-emulator) | `6a25345d` 2026-12-10 — 12-commit series, see §1.2 | Big; README stale. |
| [ludwig-v/psa-nac-firmware-reverse-engineering](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering) | `0dbb18a5` 2026-12-09 — **new AIO Wave 1 firmware keys** (`65.05.24-42`, `65.06.41-22`, `65.07.68-22`, `67.01.62-52`, credit @HorusCurcino); open [PR #11](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering/pull/11) adds 681 lines of `Configuration/nac.json` descriptions | Keys decrypt (don't sign); relevant only if we touch AIO firmware. |
| [ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) | **NEW** 2026-12-09/10, 50 stars — see §1.1 | |
| [Steprant/peugeot-nac-android-auto-fullscreen](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen) | default branch unchanged since 2026-11-27; [issue #1](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen/issues/1) updated 2026-12-10: ludwig-v points to `open-my-nac`; the substantive [kapiszon53 comment](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen/issues/1#issuecomment-…) (dated 2026-11-04, not in our 12-06 refresh) describes a full QEMU bench (`-M virt` cortex-a15) with `vucshim` (V850 `/dev/vuc_<name>` SOCK_SEQPACKET, protocol from `ntw.ko`), `diranaboot` (emits `NOTIFY_DIRANA_STARTED`/`NOTIFY_ADSP_STARTED` or AudioManager never reports ready), `fbshim` (winston `FBIOPAN_DISPLAY` into a multi-buffer fb), `touchbridge`/`keybridge`, and an exact **three-clamp 1280→1920 AA fullscreen word-patch recipe** (`libAAutoHMILib` `getVisibleArea` @`37d8c648`, `sltScreenSize` @`37d8eb8c`; `libAndroidAutoAppLogic` `setHMIVisibleArea` @`37ebd9b4`; `conn_AndroidAutoProjection.out` `CGraphic::onSetVideoParams` @`77040` → real 1080p) | AA, not CarPlay; the V850/Dirana stand-ins and the clamp inventory are useful patterns; addresses are for the same `44.07.33.32_NAC-r0` build — verify independently with REA before use. |
| [HugoOliveira2/PSA-RCC-AIO](https://github.com/HugoOliveira2/PSA-RCC-AIO) | `1abf6501` 2026-12-10 — publishes AIO Assist 0.6.1.3, Uno 6.2.2 + discoveries summary (PT) | RCC/climate telecoding reference; not NAC. |
| [plagu-fin/stellantis-config-messer](https://github.com/plagu-fin/stellantis-config-messer) | v2.0.1 2026-12-07 — **Linux port + AppImage**, Arduino-only transport; `libmono-native`/CI fixes | Reference only; do not write to a vehicle or update the vendor tree. |
| [catplay-labs/catplay](https://github.com/catplay-labs/catplay) | `f348f3d1` 2026-12-12 (very active); [v0.37.0](https://github.com/catplay-labs/catplay/releases/tag/v0.37.0) 2026-12-05 | Recent work: RTSP feedback when UDP keep-alive unavailable; Audi MIB2 cluster info; **iAP2 SYN hardening** (reject accessory-initiated session setup, ignore stale packets while waiting for SYN); `suggestUI`/`showUI`/view-area/alt-screen URL recognition; 500 ms cached overlay keyframe repeat. [Issue #79](https://github.com/catplay-labs/catplay/issues/79) (open): community build on an **old i.MX6ULL Carlinkit U2W** unit (Jeep), fixes in [#78](https://github.com/catplay-labs/catplay/pull/78) for slow-i.MX6ULL session drop/missing invite/reverse camera — directly relevant to the "dongle in front of NAC W4" path; README claim of Peugeot 208 II / Continental NAC W4 support merged into [PR #43](https://github.com/catplay-labs/catplay/pull/43) (closed 2026-12-07) but still README-only evidence. |
| [f-io/LIVI](https://github.com/f-io/LIVI) | [v10.8.0](https://github.com/f-io/LIVI/releases/tag/v10.8.0) 2026-12-10 (nightly #2861); `35223bff` 2026-12-10 | Closed [#467](https://github.com/f-io/LIVI/issues/467)/[#468](https://github.com/f-io/LIVI/pull/468): **re-request lost CarPlay audio packets** (audible dropouts) — protocol detail our harness should exercise; open [#472](https://github.com/f-io/LIVI/issues/472): wireless CarPlay does **not reconnect** after phone leaves/returns (one StartSession attempt, no retry) — behaviour worth modelling in a wireless harness. |
| [shihabal3amri/DiPlay](https://github.com/shihabal3amri/DiPlay) | pushed 2026-12-04; no new commits/releases since | No change vs baseline. |
| [shilapi/xcertplay](https://github.com/shilapi/xcertplay) | pushed 2026-11-21 (unchanged) | No change. |
| [boa-z/rt-carplay](https://github.com/boa-z/rt-carplay) | pushed 2026-11-28 (unchanged) | No change. |
| [sbuysse/orangecar](https://github.com/sbuysse/orangecar) | pushed 2026-10-10 (unchanged) | Still the best phone-side harness candidate. |
| [vieiraricardo/carplay-rs](https://github.com/vieiraricardo/carplay-rs) | pushed 2026-11-08 (unchanged) | No change. |
| [ludwig-v/wireless-carplay-dongle-reverse-engineering](https://github.com/ludwig-v/wireless-carplay-dongle-reverse-engineering) | pushed 2026-07-23 (unchanged) | No change. |
| [antimof/UxPlay](https://github.com/antimof/UxPlay), [rhysmorgan134/node-CarPlay](https://github.com/rhysmorgan134/node-CarPlay), [electric-monk/pycarplay](https://github.com/electric-monk/pycarplay) | unchanged | No change. |
| [onekey-sec/ubi_reader](https://github.com/onekey-sec/ubi_reader) | `5f45e50` 2026-09-13 (unchanged; matches pin) | Journal-replay caveat ([#44](https://github.com/onekey-sec/ubi_reader/issues/44)) still open. |
| [zeld/psa-update](https://github.com/zeld/psa-update) | `503a08e` 2026-11-03 (unchanged); [#29](https://github.com/zeld/psa-update/issues/29) Homebrew request bumped 2026-12-11, still open | No change. |
| [hjertmann/nac-infotainment-updater](https://github.com/hjertmann/nac-infotainment-updater) | pushed 2026-03-30 (unchanged); 4 fix PRs still open | Archive/resume caveats stand. |
| [morcibacsi/psa-nac-browser-experiment](https://github.com/morcibacsi/psa-nac-browser-experiment) | `b5401de` 2026-11-19 (unchanged) | No change. |
| [jcmfernandes/psa-nac-usbserial-overflow](https://github.com/jcmfernandes/psa-nac-usbserial-overflow) | pushed 2026-10-19 (unchanged) | Superseded in practice by `open-my-nac` (§1.1), same bug. |
| [ludwig-v/psa-seedkey-algorithm](https://github.com/ludwig-v/psa-seedkey-algorithm), [ludwig-v/arduino-psa-diag](https://github.com/ludwig-v/arduino-psa-diag), [ludwig-v/arduino-psa-nac_rcc_cirocco](https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco) | unchanged since before 2026-11-20 | No change. |

---

## 3. Coverage limits

First-page review of default-branch commits plus up to ten open/all issue and
PR records per repo, filtered to activity since the 2026-12-06 refresh
(kapiszon53's 2026-11-04 issue comments are included because the 12-06
refresh recorded only that issues existed, not their content). Not an
all-branch, all-issue or commit-body audit; QEMU findings come from tag
dates and the merged FlexCAN series, not from running QEMU. No QEMU was
run for this scan, per instructions.

## 4. Priorities coming out of this watch

1. **Decide whether to pursue real-unit root via `open-my-nac`** (§1.1) — the
   single largest fidelity lever (real persistence/RCT dumps, real boot logs).
   Owner decision; safety rules apply.
2. **Verify our GPT clock rate** against §1.2 before trusting more boot-time
   benchmark numbers.
3. **Diff our sensor/unit/monitor stand-ins** against mxtpasontop's
   `nac-sensord`/`nac-unitd`/DistriDog-refusal patterns when opening the
   remaining G2 tile (Navigation) — their Nav autostart path
   (`unfocussed.target`) is an independent datapoint for our NavKit work.
4. Re-check cadence: monthly, plus before P1/P2 and any public release.
