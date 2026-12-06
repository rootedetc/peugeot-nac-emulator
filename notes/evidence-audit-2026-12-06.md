# Evidence audit — 2026-12-06 (W30, OFFLINE)

**Scope.** Read-only audit of every capability/blocker claim in `GOALS.md` §0/§2
and `notes/STATUS-2026-11-29.md` §1 and §7.5 that cites an `evidence/...` path.
The question asked was narrow: does the cited artifact exist on the cited branch
(or `main`), and do the cited marker lines actually occur in the cited log/JSON?

**Auditor state.** Worktree `b7cbce/orch-evidence-audit`, branch
`zeron/orch-evidence-audit`, audit base `00dfc8e`; `main` tip at audit time
`a51958b`. `GOALS.md` is byte-identical between the two; `STATUS-2026-11-29.md`
differs only by the later §7.14 append (the audited §1/§7.5 text is the same).

**Honesty.** `vehicle_tested=false`, `installable=false`. This pass started no
QEMU, took no gate slot, wrote no evidence file and opened no shipped/firmware
byte. All checks are `git cat-file -e`, `git show`, `git grep` and reads of
committed evidence. No claim below is relabelled — this note only reports what
the artifact says.

---

## 1. Method

1. Extract the full `evidence/...` tokens from `GOALS.md` lines 14–38 / 72–94
   and `notes/STATUS-2026-11-29.md` lines 16–34 / 509–526. Abbreviated tokens
   such as `.../layout13b-retry` were resolved only when the intended sibling
   path was unambiguous, and the resolution is called out.
2. Resolve each path on the ref the claim names (commit/branch) or on `main`
   when no branch is named. For §7.5 the cited worker branches were used:
   `zeron/orch-nav-fdt`, `zeron/orch-climate`, `zeron/orch-b8-stall`,
   `zeron/orch-boot45`, `zeron/orch-status-d1`, `zeron/orch-carplay-init`,
   `zeron/orch-home12`; `zeron/falcon-apps` for the `apps-m20` artifact.
3. Grep the cited marker substrings in the cited file and record the exact
   line numbers. JSON claims are checked as key/value (the board's `KEY=66.0`
   notation is not literal JSON text; see F5).
4. Run the committed checker (`tools/check_evidence_links.py`) over 10 small
   manifests (one per ref) for 122 exact marker checks, plus a deliberate
   strict-quote probe for the abridged board quotes.

**Refs checked (local head = `origin` head at audit time):**

| ref | head | role |
|---|---|---|
| `main` | `a51958b` | board/goals, main evidence |
| `zeron/orch-nav-fdt` | `80d87cd` | W3 + W16 run2 evidence |
| `zeron/orch-climate` | `1cac2c4` | W5 run8 |
| `zeron/orch-b8-stall` | `01bdd2e` | W9 probe-a1 |
| `zeron/orch-boot45` | `8eb25d0` | W8 pairs |
| `zeron/orch-status-d1` | `0f6942a` | W2 status runs, W2-enum note |
| `zeron/orch-carplay-init` | `7041c49` | W7 runs + static note |
| `zeron/orch-home12` | `846d5cf` | W1 run2 |
| `zeron/falcon-apps` | `ef3c63e` | `apps-m20` evidence (unmerged) |

**Status legend.** `FOUND` = path resolves and the cited marker(s) occur;
`FOUND*` = resolves only after an unambiguous abbreviation/typo fix;
`MISMATCH` = cited path or marker does not match as written; `MISSING` = no
such artifact on any checked ref; `NOT CHECKED` = out of this repository.

---

## 2. Summary

- **21 claim rows audited** (3 in `GOALS.md` §0, 2 in §2, 8 in STATUS §1,
  8 in STATUS §7.5).
- **17 `FOUND`, 1 `FOUND*`, 2 `MISMATCH`, 1 `NOT CHECKED`.**
- **122 marker checks across 10 ref-specific manifests: 0 failed.**
- **Headline:** W3, W9, W8, W1, W2, W7 and the W2 enum note are exact — every
  cited line resolves. W5's substance is present but one quoted marker is
  misquoted and attributed to the wrong file (F3). STATUS §1's master-guard row
  names two artifacts that do not resolve on `main` (`apps-m20`, `apps-m23`;
  F2). STATUS §1's sidebar row has an ambiguous `.../` path (F1).
- **Structural finding:** G2/G3 and all §7.5 runtime evidence live on worker
  branches, not on `main` (`6cadd3b` is the one runtime artifact cited by G3
  that *is* on `main`). That is consistent with the board's "pushed" wording,
  but a `main`-only reader will see many §7.5 paths as missing (F4).

---

## 3. `GOALS.md` §0 — G-list

| # | Claim (source line) | Evidence path (ref) | Marker lines found | Verdict | Notes |
|---|---|---|---|---|---|
| G1 | Boot + carousel/sidebars; 90 s floor met at 65.5/78.1 s, owner-Mac baseline 66.6 s, best pair 64.7/63.4 s; stage-1 ≤45 s UNMET (line 25) | `evidence/boot-bench/mac-d0-boot{1,2}.json` (`main`)<br>`evidence/boot-bench/falcon-base-smp4.json` (`main`)<br>`evidence/p0-stock-mac7/` (`main`)<br>`evidence/boot-bench/boot45-settle-r{1,2}.json` (`zeron/orch-boot45` `8eb25d0`) | boot1 line 15 = 65.5; boot2 line 15 = 78.1; falcon line 15 = 66.6; p0 `summary.md` lines 3 (`PASS`) and 12 (`failed units: 0`); `markers.json` lines 104–105 / 496–497 = both WHD groups; settle-r1 line 50 = 64.7, lines 65/67/71 = 466755/168267/167624 nonblack; settle-r2 line 50 = 63.4 | **FOUND** | The 7/7 marker set is present in each boot JSON. The "UNMET ≤45 s" wording matches the 64.7/63.4 numbers. |
| G2 | Apps open; HOME dispatch unmet; B1 five filters `ret=1`, stock `0x20` emit, B2 `runup_cleared`, exit 139, witness rejects `home_proof` (line 26) | `evidence/home-2026-12-06/orch-home12-run2/` (`zeron/orch-home12`; not on `main`)<br>`evidence/apps-2026-11-28/apps-m5`, `apps-m10` (`main`)<br>`apps-m20` (`zeron/falcon-apps`, unmerged) | home12 `console-final.log`: 2240/2250/2254/2256/2258 (five `NAC_HOME_FILTER … ret=1`), 2266 (`out=20000000,00000000,b2000000…`), 1813 & 3545 (`runup_cleared prev=1 now=0`), 2160 (`BASE_COUNT=1`), 2458 (`EXIT=139`), 3580/4004 (`HOME_COUNT=1`); `summary.json` line 26 `"home_proof": "host-focus-only (rejected)"`, line 15 `"pixels": 4316`; m5/m10/m20 `summary.json` lines 13 (`open: true`) and 15 (`pixels: 4316`) | **FOUND** | Path resolves on the W1 lane, not `main`. `m20` is only on the unmerged `zeron/falcon-apps` (F2/F4). The literal marker is `NAC_HOME_FILTER … ret=1`; `InputEventsFilter::acceptInput` itself is shim prose (F5). |
| G3 | Push channel proven; all four `TimeGroup::slt*` slots fire ~920/440/450/9; every exit `avail=0 valid=0`; 0 bright pixels; fail-closed `NO_CLAIM` (line 27) | `evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck-run3/` (`main`, committed `6cadd3b`)<br>`evidence/statusline-2026-12-06/` (`zeron/orch-status-d1`; not on `main`) | 12-01 `console.log` lines 3064/3069/3074/3079 (`DisplayTypeUpdate with format: 9`), 3066/3071/3076/3081 (`TimeGroup::sltDisplayTypeUpdated(afw::datetime::EDisplayType) 9`); 12-06 run3 `statusline-readout.txt` = 920 `system_time_entry`, 439 `time_format_entry`, 450 `display_type_entry`, 9 `status_updated_entry` (5×1, 4×3), 1852 × `avail=0 valid=0`; run3 `console.log` 562 (`ECHO_FIRE id=736 value=9`), 4598–4615 (`DisplayTypeUpdate` + `sltDisplayTypeUpdated … 9`), 829 + 1059/1499/1671/1800/2422/2685 (7× `DATETIME_STATUS value=1`); `statusbar-capture.json` lines 2–3 (`NO_CLAIM`, reason); `README.md` lines 90 (`this[0x45]`), 94 (`0x3770e680`), 97/140 (`0x376f0fa8`), 115 (`0 bright pixels in both`) | **FOUND** | `TimeGroup::sltDisplayTypeUpdated(9)` is an abridged board quote; the artifact has the full `(afw::datetime::EDisplayType) 9` signature (F5). The 12-06 tree exists only on the W2 branch. |
| G4–G8 | Climate/Media/Apps/Settings/stand-ins | — | — | **NOT CHECKED** | These rows cite no `evidence/...` path; out of this audit's defined scope. |

---

## 4. `GOALS.md` §2 — D-list

| # | Claim (source line) | Evidence path (ref) | Marker lines found | Verdict | Notes |
|---|---|---|---|---|---|
| D0 | Cold boot to carousel in 65.5/78.1 s (90 s floor), 66.6 s baseline, settled pair 64.7/63.4 s, stage-1 ≤45 s UNMET; QEMU 11.1.3; env field only records `NAC_RT_SMP` (line 80) | `evidence/boot-bench/mac-d0-boot{1,2}.json` (`main`)<br>`evidence/boot-bench/falcon-base-smp4.json` (`main`)<br>`evidence/boot-bench/boot45-settle-r{1,2}.json` (`zeron/orch-boot45` `8eb25d0`) | Same as G1: boot1/boot2/falcon line 15; settle-r1 line 50 + frame lines 65/67/71; settle-r2 line 50. `env` in the mac JSONs contains only `NAC_RT_SMP=4`, matching the parenthetical. | **FOUND** | The "run 1 sidebars byte-match 466,755" claim is the settle-r1 frame record (168,267 + 167,624 + 130,864 centre = 466,755). |
| D1 | Carousel real, both status-line groups delivered by the real broker, text still not visible (line 81) | `evidence/p0-stock-mac7/` (`main`) | `summary.md` lines 3 (`result: **PASS**`), 12 (`failed units: 0`), 17 (`statusbar attach LW/RW: True/True`); `markers.json` lines 104–105 / 496–497 = `SETTINGS_0001_Group_TimeLogic_WHD.qml` + `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml` | **FOUND** | Also matching: `NOTES.md` states the centre status-line text is still not visible. |
| D2–D10 | Tile/vehicle/radio/Phone/Nav/no-fake-render/witness/snapshot rows | — | — | **NOT CHECKED** | No `evidence/...` path in those rows. (D7 mentions a provider run but no path.) |

---

## 5. `STATUS-2026-11-29.md` §1 — proven-capability rows

Only rows that cite an evidence path are listed. Rows 2, 5, 9, 11, 12, 13 and 15
cite commits/markers/log names but no `evidence/...` path and are outside the
defined scope.

| # | Claim (line) | Evidence path (ref) | Marker lines found | Verdict | Notes |
|---|---|---|---|---|---|
| 1.1 | Stock boot → carousel + both sidebars, 0 failed units (line 20) | `evidence/statusline-b4-layout12-restore` (`main`)<br>`.../layout13b-retry` (resolved to `evidence/statusline-b4-layout13b-retry`, `main`) | Each `summary.md`: line 12 (`failed units: 0`), line 17 (`statusbar attach LW/RW: True/True`); carousel capture at layout12 `console.log:2643` and layout13b `console.log:2570` (`carousel_capture_window=… size=1280x720`) | **FOUND*** | The `.../` token does not resolve under `layout12-restore/`; it is a sibling `evidence/statusline-b4-layout13b-retry` (F1). Both runs say `result: **PARTIAL**` (line 3) because of `statusbar-frame-timeout`; the row's specific "0 failed units + both sidebars" claim is still true. |
| 1.3 | Apps open deterministically: `open=true pixels=4316`, real swap/stream, `sgnShowMainScreen` (line 22) | `evidence/apps-2026-11-28/apps-m5`<br>`evidence/apps-2026-11-28/apps-m10` (`main`) | `summary.json` lines 13 (`"open": true`) and 15 (`"pixels": 4316`) in both; `console-final*.log` has the signal at m5 903/989/1096 and m10 900/966/1033 (`sgnShowMainScreen`) | **FOUND** | — |
| 1.4 | Master owns `org.ovip.uifwk` under the guard: `NAC_MASTER_WAIT owned=1` in `apps-m17/m20/m23` (28–35 s) (line 23) | `evidence/apps-2026-11-28/apps-m17` (`main`)<br>`apps-m20` (`zeron/falcon-apps`, unmerged)<br>`apps-m23` (**missing everywhere**) | m17 `console-final.log:523` = `owned=1 wait=35s`; m20 `console-final.log:522` = `owned=1 wait=28s`; `apps-m23` has no object on `main` or any well-formed local/remote ref. `home-fleet-m23` (`main`) `console-final.log:532` = `owned=1 wait=33s`. | **MISMATCH** | `apps-m20` is branch-only; `apps-m23` appears to be a typo for `home-fleet-m23` (33 s, inside the stated range). The capability is evidenced, but not by the three names as written (F2). |
| 1.6 | HOME blocked by run-up byte: m25 opened (`runup=0`), m27 not (`runup=1`); `notifyAlive +0x1c9` branch (line 25) | `evidence/apps-2026-11-28/home-fleet-m25`<br>`evidence/apps-2026-11-28/home-fleet-m27` (`main`) | m25 `console-final-end.log:817` = `notify_req … runup=0`, 700/769 = `runup_done … after=0`; m27 `console-final-end.log:811` = `notify_req … runup=1`; m27 `NO-CLAIM.md:37` = `runup_done after=1`; m25 `NO-CLAIM.md:13/16` = `pixels=4316 open=True` | **FOUND** | — |
| 1.7 | Status-line `SetTime` marshalling fixed: `CLOCK_SET ok=1`, `DATETIME_STATUS value=1` (`layout24`) (line 26) | `evidence/statusline-fleet-layout24/` (`main`) | `console.log:894` = `NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:13:03 ok=1`; `:899` = `NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1`; `README.md:19–21` repeats them | **FOUND** | Board quote `CLOCK_SET ok=1` is an abridged form of `NAC_MOCK_STATUSLINE_CLOCK_SET … ok=1` (F5). |
| 1.8 | Combined lane reaches a real HMI frame: `DSC_FIRST_SWAP=1`, `DSC_CAROUSEL_WIN=1`, 466,755 non-black px (line 27) | `evidence/carplay-fleet2-run3/` (`main`) | `console-guest-exit.log:635/636` (and repeated) = `DSC_FIRST_SWAP=1`, `DSC_CAROUSEL_WIN=1`; `NOTES.md:53` = `466,755 non-black pixels`; `NOTES.md:46–47` names both markers | **FOUND** | — |
| 1.10 | Media app opens via stock path: `NAC_TILE_APP_SHOW … sltOpenMediaScreen`, `APP_SHOW_SENT`, `swap#` (line 29) | `evidence/data-fleet-2`<br>`evidence/data-fleet-3` (`main`) | `data-fleet-2/console-pass.log:629` = `sltOpenMediaScreen`, `:630` = `NAC_TILE_APP_SHOW_SENT tile=media`, `:728` = `swap#0`; `data-fleet-3/console-no-show.log:627/628/724` = same three | **FOUND** | — |
| 1.14 | Native payload menu (sister repo) (line 33) | `nac-exploit-lab/evidence/native-menu-qemu-2026-11-28/run4-layout-pass.png` | — | **NOT CHECKED** | Out of this repository and explicitly out of scope (`AGENTS.md`); not opened. |

---

## 6. `STATUS-2026-11-29.md` §7.5 — verified worker completions

| Worker | Claim | Evidence path (ref) | Marker lines found | Verdict | Notes |
|---|---|---|---|---|---|
| W3 nav B5 | FDT parsed (outcome C); data-only navcore provider leg works; nav frame no-claim (`rc=139`, crash signal 11) | `evidence/nav-2026-12-06/orch-nav-fdt-run1-attempt2/console-final.log` (`zeron/orch-nav-fdt`) | `:557` `NAC_FDT_FIXTURE_STAGED … bytes=1418 sha256=938369b8148da895…`; `SIX_NAV_FDT` block `:1011–1017` = `0/0/0/1`; `:1079`,`:1347` `NAC_NAVCORE_NAME_OWNED … MapMatchedPosition rc=1`; `:1087`,`:1355` `NAC_NAVCORE_CALL … MapMatchedPosition member=GetPosition`; `ServiceUnknown` = 0; `:737` `NAC_TILE_APP_LAUNCH tile=nav`; `:749` `NAC_TILE_APP_EXIT tile=nav rc=139 secs=111`; `:964`,`:1232` `CRASH DETECTED with signal 11` | **FOUND** | The exit line is prefixed by the witness's `tail -` echo in the log, but the marker is present verbatim. Outcome C is the four-line `0/0/0/1` block. |
| W5 climate B4 | Run8 no-claim: B8 master stall, no AC screen/frame; ~4150 `setSignals` is not app liveness | `evidence/climate-2026-12-06/run8/console-exit.log` (`zeron/orch-climate`); `NO-CLAIM.md` | `:718`,`:865` `NAC_MASTER_WAIT owned=0`; `:867` `NAC_MASTER_START_FAILED attempts=2`; `:2583` `NAC_RT_COMBINED_CAROUSEL_READY`; `:9238` `NAC_MOCK_VEHICLE_SET call=4150`; `NAC_TILE_CLIMATE_OWNER` 0 hits; `NO-CLAIM.md:51` = `CLIMATE SNAPSHOT timeout nonblack=0 size=0x0`; no PNG in `run8/` | **MISMATCH** | Five of six claims are exact. The board quotes **`CLIMATE SNAPSHOT nonblack=0 size=0x0`** and attributes it to `console-exit.log`; the artifact says **`CLIMATE SNAPSHOT timeout nonblack=0 size=0x0`** and it lives in `NO-CLAIM.md`, not `console-exit.log`. A strict check misses in both files (F3). Substance unchanged. |
| W9 B8 | B8 reproduced; stable loader `sig=11 pc=34f49eac` in `ld-2.18.so+0x9eac`; maps sampler worked; `probe.json` + README present | `evidence/master-stall-2026-12-06/probe-a1/guest-console.log` (`zeron/orch-b8-stall`); `probe.json` | `:505`,`:548` `NAC_MASTER_WAIT owned=0`; `:545` `NAC_MASTER_DUMP_EARLY gone pid=1328`; `:501`,`:521`,`:615` `NAC_RT_CRASH sig=11 pc=34f49eac … fault=000001ce`; `:546` `NAC_MASTER_MAPS_GONE pid=1328`; `probe.json:2` `"alternative": "A"`; README present | **FOUND** | Attribution/`pc/wchan` remains no-claim exactly as the row says. |
| W8 boot ≤45 s | Admissible SMP=2 pair 66.0/68.9 s, `gate_wait_seconds=0.0`, 7/7 markers, park off; phase split 14.6/14.1 s HMI init and 15.2/17.6 s dead waits | `evidence/boot-bench/boot45-smp2-r1.json`, `-r2.json`, `.console.log`, `.png`, `.witness.log`, `BOOT45-NOTES.md` (`zeron/orch-boot45`) | r1 line 50 `"NAC_RT_COMBINED_CAROUSEL_READY": 66.0`, line 5 `"gate_wait_seconds": 0.0`, 7 marker keys (`NET_READY` 22.7 … `CAROUSEL` 66.0); r2 line 50 = 68.9, line 5 = 0.0; all companion files exist | **FOUND** | The board writes `KEY=66.0`; the JSON stores key/value (strict literal misses — F5). The settled pair was also checked: r1 = 64.7 (line 50) with 466,755/168,267/167,624 (lines 65/67/71), r2 = 63.4 (line 50). |
| W2 status enum (offline) | `afw::datetime::EStatus` 0..3 (no remap); `TimeGroup::getTime` 0→0/1→`hh`/2–3→`Invalid`; all sha256 + addresses | `notes/re/status-etime-enum-2026-12-06.md` (`zeron/orch-status-d1`, commit `efdd8c4`) | `:13` `a82540ed…`, `:14` `c6b05000…`, `:15` `62596a28…`; `0x7ea0`/`:25`, `0x7ee4`/`:26`, `0x7eec`/`:27`, `0x7ef8`/`:30`, `0x8780`/`:34`, `0x79fc`/`:48,74`, `0x7c4c`/`:54`, `0xeeb8`/`:68`, `0x2f874`/`:84`, `0x30458`/`:94`, `0x304d8`/`:96` | **FOUND** | Note is on the W2 branch, not `main` (F4). Commit `efdd8c4` is an ancestor of `zeron/orch-status-d1`. |
| W7 CarPlay B6 | Static stop-point gate traced; runtime gate values no-claim; three B8 boots | `notes/re/carplay-init-gate-2026-12-06.md` + `evidence/carplay-init-2026-12-06/run{1,2a,2b}-slot3-nomaster/console.log` (`zeron/orch-carplay-init`) | note `:13` `d413022b0a324ac1…`, `:27` `0x37d49ca8`, `:40` `0x37d869f0`, `:56` `0x37d831bc`, `:100` `0x010088b4`; run1 log `:925` `CAPP_MASTER=0`, `:442/:457` `NAC_MASTER_WAIT owned=0`, `:996` `CAPP_OPEN_QML_COUNT=0`, `:926` `CAPP_SVC name=pers_admin_svc pid=` (empty), `:1003` `NAC_CAPP_PCL_INIT … rc=-36`; run2a `:943`/`:1043`; run2b `:945`/`:1042` | **FOUND** | The three `console.log`s all resolve; `CAPP_GATE_CAP`/`CAPP_GATE_DIPO` remain absent/no-claim as stated. |
| W1 HOME B1+B2 | B1 five filter returns `ret=1` for `0f,00,24,05,00`, stock `0x20` emit; B2 `runup_cleared` on a real app frame; HOME no-claim (exit 139 before `requestShow`) | `evidence/home-2026-12-06/orch-home12-run2/console-final.log`, `summary.json`, `B1-B2-VERDICT.md`, PNGs (`zeron/orch-home12`) | `:2240/:2250/:2254/:2256/:2258` = `NAC_HOME_FILTER name=faceplate/ssw/audio/displayctx/steering ret=1 line=0000000f,00000000,00000024,00000005,00000000`; `:2266` = `emit_words out=20000000,00000000,b2000000…`; `:1813`,`:3545` = `runup_cleared prev=1 now=0 name='ovip-sys-conn-internet-app.service'`; `:2160` `SIX_HMI_BASE_COUNT=1`; `:2458` `NAC_RT_COMBINED_EXIT=139`; `:3580`,`:4004` `SIX_HMI_HOME_COUNT=1`; `summary.json:26` `"home_proof": "host-focus-only (rejected)"`; `:15` `"pixels": 4316` | **FOUND** | All five filter returns and the emit are present. The literal `InputEventsFilter::acceptInput` does not occur; the shim logs `NAC_HOME_FILTER`. The board's emit quote omits the zero word between the two outputs (F5). |
| W2 status B3 | All four `TimeGroup::slt*` slots fire (920/439/450/9), all exits `avail=0 valid=0`; push echo → format 9; `CLOCK_SET ok=1`; `DATETIME_STATUS value=1` 7/7; availability `this[0x45]` overwritten by `isDateTimeDisp()`; 0 bright pixels; `NO_CLAIM` | `evidence/statusline-2026-12-06/` (`zeron/orch-status-d1`): `README.md`, `orch-status-d1-run{1,2,3}/console.log`, `statusline-readout.txt`, `statusbar-capture.json`, PNGs, `summary.md` | run3 `statusline-readout.txt`: 920/439/450/9 entries, 1852 × `avail=0 valid=0`; run3 `console.log`: `:562` `ECHO_FIRE id=736 value=9`, `:4598–4615` `DisplayTypeUpdate with format: 9` + `TimeGroup::sltDisplayTypeUpdated(afw::datetime::EDisplayType) 9`, `:829` `NAC_MOCK_STATUSLINE_CLOCK_SET … ok=1`, `:831/1059/1499/1671/1800/2422/2685` `DATETIME_STATUS value=1` (7); `statusbar-capture.json:2–3` `NO_CLAIM` + `missing visible clock or temperature group on the shared window`; `README.md:90` `this[0x45]`, `:94` `0x3770e680`, `:97/140` `0x376f0fa8`, `:115` `0 bright pixels in both` | **FOUND** | Counts are exact. `CLOCK_SET ok=1`, `TimeGroup::sltDisplayTypeUpdated(9)` and `cache 0x45` are abridged forms (F5). The 4 `status=3` entries are the deliberate bounded pulse, not the old 5-byte-frame defect; the row's "defect is gone" wording matches 7/7 `DATETIME_STATUS=1`. |

---

## 7. Findings for the lead (report only — nothing relabelled)

### F1 — STATUS §1 row 1 path is ambiguous/wrong as written

`evidence/statusline-b4-layout12-restore, .../layout13b-retry` — the second
token resolves to `evidence/statusline-b4-layout13b-retry` (a sibling), not a
child of `layout12-restore`. Both artifacts exist on `main`; only the link form
is wrong. Also, both `summary.md` files say `result: **PARTIAL**`
(`statusbar-frame-timeout`), not PASS; the row's narrower "0 failed units + both
sidebars" claim is supported.

### F2 — STATUS §1 row 4 names artifacts that do not resolve

- `apps-m17` → `main:evidence/apps-2026-11-28/apps-m17` (line 523, 35 s). OK.
- `apps-m20` → **not on `main`**; exists on unmerged `zeron/falcon-apps`
  (`ef3c63e`, line 522, 28 s).
- `apps-m23` → **no object on any well-formed local/remote ref**. The same
  marker is in `main:evidence/apps-2026-11-28/home-fleet-m23/console-final.log:532`
  (`owned=1 wait=33s`), so `m23` is most likely a typo for `home-fleet-m23`.

The capability is evidenced; the row's path list is not. GOALS G2 has the same
branch-only `apps-m20` dependency (`apps-m5/m10/m20`).

### F3 — W5 marker is misquoted and mis-filed

Board: `CLIMATE SNAPSHOT nonblack=0 size=0x0` in `console-exit.log`.
Artifact: `CLIMATE SNAPSHOT timeout nonblack=0 size=0x0` in `NO-CLAIM.md:51`.
Exact-substring checks miss in both files. The rest of W5 (B8 markers, 4150
sets, no owner, no PNG) is exact.

### F4 — Branch-only evidence (expected, but worth tracking)

`main` does **not** contain `evidence/home-2026-12-06/`,
`evidence/statusline-2026-12-06/`, `evidence/nav-2026-12-06/`,
`evidence/climate-2026-12-06/`, `evidence/master-stall-2026-12-06/`,
`evidence/carplay-init-2026-12-06/` or `evidence/boot-bench/boot45-*`. They are
on the worker branches listed in §1. GOALS G2/G3 do not name a branch for their
paths, so a `main`-only reader sees them as missing. Only `6cadd3b` (G3's
2026-12-01 run3) is merged.

### F5 — Abridged quotes (not false, but not exact-substring matches)

The board often quotes a shorter form than the artifact. A deliberate
strict-quote probe (7 checks) missed all of them; the exact forms are:

| Board quote | Actual artifact |
|---|---|
| `CLOCK_SET ok=1` | `NAC_MOCK_STATUSLINE_CLOCK_SET … ok=1` |
| `TimeGroup::sltDisplayTypeUpdated(9)` | `TimeGroup::sltDisplayTypeUpdated(afw::datetime::EDisplayType) 9` |
| `NAC_RT_COMBINED_CAROUSEL_READY=66.0` | JSON `"NAC_RT_COMBINED_CAROUSEL_READY": 66.0` |
| `InputEventsFilter::acceptInput` | shim marker `NAC_HOME_FILTER name=… ret=1` |
| `out=20000000,b2000000…` | `out=20000000,00000000,b2000000…` |
| `CLIMATE SNAPSHOT nonblack=0 size=0x0` | `CLIMATE SNAPSHOT timeout nonblack=0 size=0x0` |

This is why `tools/check_evidence_links.py` uses exact substrings and reports
MISS rather than silently normalising: the reviewer decides whether an
abridgement is acceptable.

### F6 — Out-of-repo claim

STATUS §1 row 14 cites `nac-exploit-lab/evidence/...`. It was not checked and
not opened, per `AGENTS.md` and the spawn prompt.

### F7 — Non-blocking ref hygiene

`git for-each-ref` warns about a broken ref name
`refs/remotes/origin/zeron/orch-instant-release 2` (with a literal space). It
does not affect this audit; flagged for whoever cleans refs.

---

## 8. Reproduce

```sh
# tool self-test (extraction, brace expansion, marker/absence, deliberate MISS)
python3 tools/check_evidence_links.py --selftest        # -> SELFTEST PASS
python3 -m py_compile tools/check_evidence_links.py

# extraction-only (branch-only paths will show MISSING on main, by design)
python3 tools/check_evidence_links.py --root . --ref main \
  GOALS.md notes/STATUS-2026-11-29.md

# marker manifests used for the 122 exact checks (one per ref):
python3 tools/check_evidence_links.py --root . --ref main \
  --manifest /tmp/w30-main.tsv                 # 32 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-nav-fdt \
  --manifest /tmp/w30-nav.tsv                  # 7 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-climate \
  --manifest /tmp/w30-climate.tsv              # 6 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-b8-stall \
  --manifest /tmp/w30-b8.tsv                   # 5 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-boot45 \
  --manifest /tmp/w30-boot45.tsv               # 11 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-status-d1 \
  --manifest /tmp/w30-status.tsv               # 17 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-carplay-init \
  --manifest /tmp/w30-carplay.tsv              # 14 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-home12 \
  --manifest /tmp/w30-home.tsv                 # 12 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/falcon-apps \
  --manifest /tmp/w30-falcon-apps.tsv          # 4 markers, 0 failed
python3 tools/check_evidence_links.py --root . --ref zeron/orch-status-d1 \
  --manifest /tmp/w30-enum.tsv                 # 14 markers, 0 failed
```

The manifests are simple `path | substring` files derived row-for-row from the
"Marker lines found" column above; `!substring` asserts absence (used for
`ServiceUnknown` and `NAC_TILE_CLIMATE_OWNER`). Each manifest was run against
the ref named in its command; `--ref` also works on directory paths.

**Commit ids checked as ancestors of their cited lane (all present):** W3
`5647ac2`/`9162bd3`/`81b3e95`/`3020699`; W5 `77b14e3`/`1cac2c4`; W9 `01bdd2e`;
W8 `3e138cf`/`16822b4`/`aa46e91`/`6de4534`/`8eb25d0`; W1
`308442a`/`2524066`/`ffae737`; W2
`50e6f24`/`1ef1ef7`/`45de99d`/`efdd8c4`/`0f6942a`; W7
`8f67be9`/`678a3bd`/`42d937a`/`e60a357`/`7041c49`; G3 `6cadd3b` is on `main`.

---

## 9. What this audit does not do

- It does not re-run any QEMU, re-render a frame, reproduce a D-Bus reply or
  re-derive any RE address. It checks the committed artifact that the claim
  cites.
- It does not judge whether a run's *interpretation* is correct beyond the
  cited markers (e.g. whether a `ret=1` is causally the HOME dispatch), and it
  does not relabel any claim.
- It did not inspect uncommitted/untracked files in other worktrees, except
  where the cited branch has no such object at all (the `apps-m23` case).
- It did not open `REPORT.md`, `notes/EXPLOIT-AND-PAYLOADS.md` or the
  `nac-exploit-lab` repository.
