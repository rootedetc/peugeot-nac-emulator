# WIFI.MgrService mock — Run A / Run B plan (G6 Internet panel, one slot)

**Branch:** `zeron/fleet-wifi-mock` · **worktree** `b7cbce/fleet-wifi-mock`
**Package:** G6 — a real `com.contiautomotive.WIFI.MgrService` mock (offline
build; the LEAD runs the slot).
**Status of this note:** **offline prep. No QEMU ran for this note.** Nothing
below is a runtime observation.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No frame exists yet; no pixel claim is made.

Sources of truth for everything here:
[`re/wifi-mgrservice-contract-2026-12-07.md`](re/wifi-mgrservice-contract-2026-12-07.md)
(the wire contract) and
[`re/internet-features-u1-2026-12-07.md`](re/internet-features-u1-2026-12-07.md)
(U1: `available` has no static caller, so the panel must learn presence at
runtime).

---

## 1. What the two runs decide

| id | run | question | one run answers |
|---|---|---|---|
| **A** | control — PCL fixture only, **no** `MgrService` owner | Do the 9 seeded factory PCL keys alone light the primary panel? | If every button stays absent, U1's static verdict is confirmed at runtime and the mock (B) is the only remaining lever. If any button appears, `setAvailable` **is** reached at runtime by something the static census missed, and B's interpretation changes. |
| **B** | treatment — same setup **+** `NAC_WIFI_MOCK=1` | With a typed owner on the bus, does the panel light? | Buttons present in the captured frame ⇒ the mock's replies were accepted by `ICWifiManagerService` and the presence state machine turned on. Buttons absent ⇒ read the decisive console lines (§5) to see *where* it stopped. |

Run A must come first. It is the control for B: without it, a populated panel in
B cannot be attributed to the mock.

## 2. Precondition the runs share (both)

The 9 PCL keys of
[`re/internet-features-u1-2026-12-07.md`](re/internet-features-u1-2026-12-07.md)
§0.4 must be seeded in the **app's own** PCL context — the app seeds them, not
the HMI:

```
NAC_RT_PCL_FIXTURE=1
NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app
```

`NAC_RT_PCL_FIXTURE=1` is the opt-in the hook
(`emulator-rt/guest/services.d/17-pcl-fixture.sh`) actually checks; `_APPS`
alone is a silent no-op (`NAC_PCL_FIXTURE_SKIPPED`). Both must be present.

Accept line: `NAC_PCL_SEED_DONE … ok=9 fail=0` (as in
`evidence/app-internet2-2026-12-06/VERDICT.md`). If that line is missing, both
runs are void — the fixture did not land.

## 3. The commands (for the lead)

### 3.1 Build once, before the slot

`prepare_rt.py` now builds the mock next to the other mocks
(`build_wifi_mock()`), packing `emulator-rt/guest/libNacWifiMock.so` at
`/tmp/nac/libNacWifiMock.so` and the hook
`services.d/41-wifi-mock.sh` into the payload.

> **Worktree note:** `firmware/` and `tools/zig/` are gitignored, so a linked
> worktree has no copy. `build_wifi_mock.sh` honours `NAC_ROOT` for exactly
> that:

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-wifi-mock
NAC_ROOT=/Users/marko/Documents/peugeot NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

Build-time check (offline, ~0.4 s):

```sh
NAC_ROOT=/Users/marko/Documents/peugeot sh emulator-rt/guest-src/build_wifi_mock.sh
# -> libNacWifiMock built: …/emulator-rt/guest/libNacWifiMock.so (18700 bytes)
#    NEEDED: libdbus-1.so.3 libc.so.6
```

### 3.2 Run A — the control (PCL only, no MgrService owner)

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-wifi-mock && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app NAC_WIFI_MOCK=0 SIX_TILES=apps SIX_EVIDENCE=/tmp/nac-wifi-a<SLOT> sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

`NAC_WIFI_MOCK=0` is the explicit control: `40-nav-internet.sh` then starts
**no** WiFi owner at all (neither the typed mock nor the old empty-reply stub),
so Run A is a real no-owner baseline. `NAC_MOCK_NET_WIFI_MOCK` must not be
used: `qemu_rt3` does not forward it to the guest, so it silently changes
nothing.

### 3.3 Run B — the treatment (typed mock on the bus)

Identical to Run A except:

```sh
… NAC_WIFI_MOCK=1 NAC_WIFI_MOCK_VERBOSE=1 …
#   and a separate evidence dir: SIX_EVIDENCE=/tmp/nac-wifi-b<SLOT>
```

Everything else (slot, `NAC_RT_STREAM_PARK=0`, `NAC_RT_SMP=1`,
`NAC_RT_MEM=512M`, the PCL fixture, `SIX_TILES=apps`) stays **identical**, or B
is not comparable to A.

**Ports:** do **not** pass `NAC_RT_STREAM` or `--ports`. `six_tile_witness.py`
synthesises its own argv and resolves every port from the slot it is running in
(`tools/qemu_slots.py` `resolve_slot()` → `lane_args()`), so the `100*(slot-1)`
shift is automatic: slot 1 keeps 5555/5560, slot 2 is 5655, slot 3 is 5755. An
explicit `SIX_PORTS` overrides it if a collision ever needs it.

**Evidence dir:** `SIX_EVIDENCE` is the witness's evidence directory knob
(default `evidence/r25`). It is deliberately **not** `--run-dir`: the witness
replaces `sys.argv` before calling the launcher, so a `--run-dir` passed on the
command line is not read. `run-real.sh` (which the witness drives) creates its
own short `/tmp` run dir.

**Short `/tmp` paths:** QEMU opens its QMP socket with cwd `firmware/`, and unix
socket paths cap at 104 bytes — keep `SIX_EVIDENCE` (and any run dir you pass
the launcher yourself) short and **absolute** (`/tmp/nac-wifi-b3`). A relative
`--run-dir` to `run-real.sh` has already cost runs on the status-temp lane (the
2026-12-07 board), so never use one.

**Deadline:** `SIX_APP_WAIT` (default 260 s) + `SIX_SETTLE` (5 s) + boot ≈
**600 s** per run on a quiet host; give each run **900 s** and do not read a
result before `NAC_COMBINED_EXIT=` appears.

## 4. Decisive readouts

Read these in order. Each has a pass/fail meaning — none of them is "the pixels
look plausible".

### 4.1 Is the mock even on the bus? (Run B only)

Grep the guest console. The witness saves it as `<SIX_EVIDENCE>/console.log`
(and copies it per tile as `console-<tile>.log`), so both runs are greppable
after the fact:

```sh
A=/tmp/nac-wifi-a<SLOT>   # SIX_EVIDENCE of run A
B=/tmp/nac-wifi-b<SLOT>   # SIX_EVIDENCE of run B
grep -E "NAC_WIFI_MOCK|NAC_MOCK_NET_WIFI_MOCK" "$B/console.log"
grep -E "NAC_WIFI_MOCK|NAC_MOCK_NET_WIFI_MOCK" "$A/console.log"   # expectation: nothing owning
```

The hook mirrors the mock's own stderr onto the console, so these are console
lines, not log-file lines:

| line | meaning |
|---|---|
| `NAC_WIFI_MOCK_HOOK=skipped reason=knob_off` | the knob did not reach the guest — Run B is void |
| `NAC_WIFI_MOCK_HOOK=no_binary` | `prepare_rt` did not pack the `.so` — Run B is void |
| `NAC_WIFI_MOCK_HOOK=already` | something else owned the name first (a real `wifimgr`?); the typed mock did **not** run — investigate before reading anything else |
| `NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService … members=33` | **the mock owns the shipped triple** |
| `NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=<n>s` | the hook independently confirmed ownership through `NameHasOwner` |

Run A must show `NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off` (or no
WiFi line at all) and **no** `NAC_WIFI_MOCK_NAME_OWNED`. A
`NAC_MOCK_NET_WIFI_MOCK launch=libNacWifiMock.so` in Run A means the explicit
control did not reach the guest: discard the run.

### 4.2 Did the app talk to it, and did it accept the reply?

| console line | where it comes from | means |
|---|---|---|
| `NAC_WIFI_MOCK_CALL n=… member=GetStatus …` | the mock | `ICWifiManagerService` reached the bus and asked |
| `NAC_WIFI_MOCK_REPLY n=… member=GetStatus out=a{sv}` | the mock | a typed reply was sent (not an empty one) |
| `CWifiManagerService::sltGetStatusReplyReceived:emitting sgnGetStatus: status` | **the shipped client** (`libAfwWifiFrameworkService.so`) | **the reply was accepted and understood** — this is the decisive line for "typed reply accepted" |
| `CWifiManagerService::sltGetStatusReplyReceived Can't get wifi status since dbus reply for GetStatus() is invalid …` | the shipped client | the reply was **rejected**: wrong shape or wrong dict key. §6 says what to change next |
| `Failed to subscribe dbus signals since wifi proxy service is not available` | the shipped client | the proxy was built with no owner; the app started **before** the mock owned the name, or Run A |
| `CWifiManagerService::sltStatus …` with `value=24` / `37` | the shipped client | the `Status(uint)` event reached the state machine (`24` = `CLIENT_RDY`) |
| `NAC_WIFI_MOCK_UNHANDLED member=…` | the mock | the app called a member the mock has not learned — read the name, it is the next thing to implement |

### 4.3 Did the panel light?

The shipped QML gates every control on `InternetApi.features.<x>.available`
(`INTERNET_0006SkinLogic.qml`, sha256 `daa0fd9b…`). The three controls named in
the package come from these exact lines:

| control (in `text:`) | QML line | gate |
|---|---|---|
| `internet_2100_Button_SecondaryAccess` | 63 | `features.wifiAccessPoint.available \|\| features.wifiClient.available` (line 59) |
| `internet_2156_Button_WebbrowserAccessPrimary` | 158 | `features.internetBrowser.available` (162) |
| `internet_6101_Button_MirrorLink` | 175 | `features.mirrorLink.available` (172) |
| `apps_3237_RadioButton_ConnectedAppsTab` | tab button | `connectedCenterVisibility` (44–46) |

**Pixel readout.** Compare the same captured region in A and B:

```
SIX_TILE_APPS nonblack=<n>   (witness line; threshold for 'apps' is 2000)
```

and the frame `evidence/…/apps-open.png`. The honest rule:

* B `nonblack` **strictly greater** than A, **and** the extra pixels sit in the
  centre panel region (not the tab strip sides) ⇒ a provisional "content
  renders" observation, labelled as such;
* B ≈ A ⇒ **no claim**: the replies were accepted (4.2) but nothing lit, which
  points at `setAvailable` never being called (U1) rather than at the mock.

Do **not** call the buttons "present" from a pixel count alone. Whether a
2-D pixel cluster is that button is a separate check: crop the button rect and
diff A vs B, or re-run with the same tile on a stock build for a reference.

## 5. The two grep lines the package names

```
# Run A and Run B, same two greps:
grep -c "Successfully read value"  "$X/console.log"
grep -c "Cannot Spy persistence parameters as SEM service is not available" "$X/console.log"
# where X is /tmp/nac-wifi-a<SLOT> or /tmp/nac-wifi-b<SLOT>
```

These two are **not** about the mock: they are the `CWifiPersistenceClient`
readout from
[`re/internet-features-u1-2026-12-07.md`](re/internet-features-u1-2026-12-07.md)
§4b. `Successfully read value` ⇒ the app read its PCL parameters (so the 9
factory keys reached `setEnabled`); `Cannot Spy persistence parameters …` ⇒ the
SEM/persistence service was missing and **no** PCL value was read at all, in
which case a lit panel cannot be attributed to the fixture in either run. Read
them for **both** A and B: if both show the `Cannot Spy` line, the PCL half of
the experiment did not happen and the runs only test the mock.

## 6. If the reply is rejected (`… dbus reply for GetStatus() is invalid`)

The out **shape** is proven (one `a{sv}`, contract note §2), but two things are
**not** pinned statically and are the first suspects:

1. **the dict key names** — the owner builds its `GHashTable` in its handler and
   the key literals are not in `.rodata`. Change them in
   `wifi_mock_marshal.inc` (`nac_wifi_fill_state`), rebuild, rerun B. The
   client's own strings (`state= `, `available= `, `signalStrength= `) are the
   candidates to try first.
2. **the `WIFI_DBUS_T_*` numeric order** — read from Qt's string table, not
   cross-checked at a comparison site (contract note §3.3 caveat). One run with
   `NAC_WIFI_MOCK_ENABLE_CODE=…` / `NAC_WIFI_MOCK_READY_CODE=…` settles it: the
   client logs the value it received (`… notification changed with status :`).

Both are data changes in the mock, not in any shipped file.

## 7. Acceptance wording for the board

A G6 claim needs **both**:

1. Run B console: `NAC_WIFI_MOCK_NAME_OWNED`, ≥1 `NAC_WIFI_MOCK_CALL`/
   `NAC_WIFI_MOCK_REPLY` pair, **and** the shipped client's
   `sltGetStatusReplyReceived:emitting sgnGetStatus` (reply accepted);
2. Run B frame: the panel content present per §4.3, with Run A as the control.

Anything less is `no-claim` with the run dir recorded. The mock is a
service/data stand-in at the interface the stock code uses; **no shipped byte
changed, no UI drawn, nothing flashed.**
