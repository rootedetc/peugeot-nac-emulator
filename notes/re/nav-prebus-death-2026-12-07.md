# Nav pre-bus-ownership death — what kills NavKitApp after the run4 bind

**Date:** 2026-12-07 · **Package:** nav run5 prep (OFFLINE static RE; **no QEMU,
no build, no guest run from this package**) · **Branch:**
`zeron/fleet-nav-prebus` · **Base:** `origin/zeron/fleet-nav-mutex-fix` @
`4221f6cb`

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below is read-only byte/disassembly
analysis of sha256-pinned shipped artifacts plus the already-committed run4
console. No firmware, NAND, eMMC, SWL, QML, map or binary byte was written or
modified. Every runtime value here is a **prediction to be tested** by the
lead's gated run; the only runtime facts quoted are run4's, and they are cited
to `evidence/nav-2026-12-07/run4/`.

**Anchors:** [`confstore-abi-2026-12-07.md`](confstore-abi-2026-12-07.md)
(store ABI, the `0x3823a168` gate, the run4 stub values) ·
[`nds-rc139-profile-dependency-2026-12-06.md`](nds-rc139-profile-dependency-2026-12-06.md)
(why `0x38f8b2cc` faulted unbound) ·
[`../nav-holder-run-2026-12-07.md`](../nav-holder-run-2026-12-07.md) (run4 plan
and verdict wording).

---

## 0. TL;DR for the lead

1. **Run4 did not crash.** The app was `rc=139 secs=170` on the UTF-16 build of
   `NavigationApp`, not `NavKitApp`. `NavKitApp` (`pid=3737`) received **no**
   handler report: no `CRASH DETECTED`, no `NAC_RT_CRASH sig=`, and both pinned
   fault sites counted **0**. (§2)
2. **The run produced no engine evidence at all.** The nav lane's two big dumps
   — the `killed`-branch dump (`nav_logs`) and `NAC_TILE_APP_DIED` → `sh
   /tmp/nac/nac-evidence.sh nav nav` — are **missing from run4's console**,
   because the tile only reaches that branch when `NAC_TILE_APP_DIED tile=nav`
   appears. The console shows the *command text* of the evidence dump but none
   of its output, and `navkit.log` / `/tmp/nav-holder.log` are **not inside
   `console-exception-end.log`**. (§2.2)
3. **"Before bus ownership" is not in the binary.** That phrase is harness
   wording: `tools/six_tile_witness.py` appends `'app died before bus
   ownership'` unconditionally on `NAC_TILE_APP_DIED` (§2.3). It does not name a
   NavKitApp startup step.
4. **No bus and no map reach `registerService`, but a persisted-key init does.**
   In this build `NavKitMain` (the exported entry stub at `NavKitApp+0x14a80`)
   is a `__aeabi_atexit` teardown registration whose target `0x6ca1c` returns at
   `0x6ca5c` on the normal path — **before** its only literal. There is no
   `main`, and **no `ROOT.NDS` / map reference anywhere in `NavKitApp`**:
   `ROOT.NDS` (literal `0x202194`) and `.lockNavKitApp` are referenced by no
   instruction in `.text`. **But `libpersistence_client_library` IS linked and
   initialised**, from the device-information path
   (`CFDTDeviceInformation`-shaped init at `+0x38f48` → PCL singleton
   `+0x5c4f8` → `pclInitLibrary`), and `pclKeyReadData`/`pclKeyGetSize` are
   called right after. That is a **real pre-name dependency**, unlike the map.
   (§3, §3.2, §5)
5. **The surviving live hypothesis is not a crash at all**: `NavKitApp` under
   the guest `LD_PRELOAD` shims **hangs before it can reach the preload's
   flush/threshold** — the shadow `pthread_mutex_t` `pthread_mutex_init` never
   ran on, spent the bound fixture and its own object, and the terminal's
   alarm path (`SIGALRM` → raise `SIGQUIT` → coredump) is **unverified offline**,
   so the death would leave no console artefact and no harness detector would
   fire. (§6.1; **P-HAND**, 0.55)
6. **The predicted minimal fix is self-kill (with a re-arm).** With
   `NAC_RT_NAV_HOLDER_TRACE=pers`, the preload redirects `0x3823a144`. Both of
   that function's throw exits go to the compiler-emitted cold fragment whose
   only statements are *print a message* and call the cold helper again (every
   `b` back to `0x3823a144` in the whole image is a cold-dtor trampoline). So a
   per-thread watchdog can `pthread_kill(self, SIGABRT)` and the redirected
   entry can then `tgkill` the blocked thread with the `si_code` that the
   real-clock timer sends — a real signal with a real `siginfo`, a stock
   `init()`-installed handler, and therefore real `backtrace` output. That is
   the only readout that turns a silent hang into a named PC, and it does not
   require engine output. (§7)
7. **Run5 is diagnostic, not a capability run** — labelled `no-claim` up front.
   The evidence it must bring back is a PC or a positively observed terminal
   line, not a map frame. (§8)

---

## 1. Inputs (read-only, sha256-pinned)

| Artifact | Bytes | SHA-256 |
|---|---|---|
| `usr/bin/NavKitApp` (W4 `44.07.33.32` UBIFS root) | 2,757,452 | `aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac32887573df` |
| `usr/bin/ovip/Nav/NavigationApp` (HMI app, UTF-16) | — | `11cff5ef305bd98e4a5998474070e2dfeb148740d65ce13824f86c68293218a8` |
| `usr/lib/navkit/libNavKit.NDS.so` | 52,231,676 | `ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e` |
| `etc/systemd/system/navkit.service` | 1,722 | stock unit: `Environment=NAVKIT_REFLECTION_PORT=uds:///run/navkit;3000`, `WorkingDirectory=/media/datastore_rw/nav/navengine`, `Restart=on-failure`, `RestartSec=0`, `StandardOutput=null` |
| `etc/systemd/system/navapp.service` | 1,672 | `Requires=genkit.service`, `ExecStart=/usr/bin/ovip/Nav/NavigationApp -platform wayland` |

Run4 console (committed evidence, `evidence/nav-2026-12-07/run4/`):

| File | What it is |
|---|---|
| `NOTES.md` | run4 verdict: bind VERIFIED at fixture level, **gate no-claim** |
| `runner.log` | witness lines incl. `SIX SUMMARY` |
| `summary.json` | `nav_holder` block (bind ok, crash counts 0/0), `nav_acceptance` (`provider never started`), `errors: ['app died before bus ownership','no stream connect marker']` |

**NavKitApp mapping convention (used for every address below):** `PT_LOAD #0`
maps `vaddr = 0x8000 + file_offset` (filesz `0x2502d0`), so
`file_offset = VA − 0x8000`. `NavKitApp` is an ET_EXEC/prelinked image, so those
are final link VAs; only `libNavKit.NDS.so` is `ET_DYN` at base `0x37970000`.

**Reproduce any pin** (host-only, read-only):
`python3 tools/armdis.py <elf> <hex-start> <hex-stop>` for a disassembly and
`python3 tools/navkitapp_stringrefs.py <elf> <string-va> ...` for xrefs (new in
this package, §9).

---

## 2. What run4 actually records

### 2.1 Observed (verbatim, from `console-exception-end.log` / `runner.log`)

```
NAC_TILE_APP_LAUNCH tile=nav pid=4013 port=5857 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_TILE_APP_EXIT tile=nav rc=139 secs=170
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
...
NAC_TILE_APP_LAUNCH tile=nav pid=5993 port=5857 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_NAV_HOLDER FIXTURE obj=0x76fa89c0 ... mutex_rc=0 mutex_roundtrip=0 errno_name=0 slot08_store=1
NAC_NAV_HOLDER BIND via=shipped_setter holder=0x3ab47344 fake=0x76fa89c0 after=0x76fa89c0 getter=0x76fa89c0 ok=1
```

| Fact | Value | Source |
|---|---|---|
| The `rc=139` pid | **4013** = `NavigationApp` (the UTF-16 HMI app) | `NAC_TILE_APP_LAUNCH … pid=4013` / `NAC_TILE_APP_EXIT … rc=139` |
| `NavKitApp` pid | **3737** (`NAC_NAV_HOLDER LOAD comm=NavKitApp pid=3737`) | marker line |
| Handler reports for NavKitApp | **none** — no `CRASH DETECTED with signal`, no `NAC_RT_CRASH sig=`, no `Segmentation fault` | whole-console grep |
| Pinned fault sites | `SIX_NAV_CRASH_38F8B2CC=0`, `SIX_NAV_CRASH_3823A168=0` | `nac-evidence.sh nav` counts |
| Bind | `ok=1`, getter reads the fixture back | `BIND` marker |
| `nav_acceptance` | `provider_ready=false`, `reason: provider never started in this boot` | `summary.json` |

**Note the contradiction the board should carry:** if the evidence script ran,
`SIX_NAV_CRASH_*` counts exist; but the same dump **must** also print
`SIX_LOG_nav` (`tail -200 navkit.log`), `SIX_NAV_NAVKIT_LIVE`,
`SIX_NAV_HOLDER`, `SIX_NAV_FDT` … **none of those lines are in run4's console**.
The counts are therefore consistent with *the script never ran* (an empty grep
counts 0) and cannot be read as "the site was reached and did not fault".

### 2.2 Why no engine evidence was collected

`tools/six_tile_witness.py` polls for `NAC_TILE_APP_DIED tile={tile}` to enter
its dump branch (`send_cmd('sh /tmp/nac/nac-evidence.sh nav nav')`). In run4 the
`NAC_TILE_APP_DIED` line **exists** in the console (line 825 of the end-log,
interleaved with the guest's oversized diagnostic one-liner). Two independent
mechanisms can lose the dump:

* `send_cmd()` writes `run_dir/extra.cmd`, and `qemu_rt3.py`'s monitor reads
  `extra.read_text().strip()` wholesale — a **single-slot mailbox**. A second
  `send_cmd` overwrites the first before the guest consumes it. The same tick
  also issues `sh /tmp/nac/nac-evidence.sh nav nav` from `SIX_NAV_ACCEPTANCE`'s
  own path.
* The guest command **text** appears in the console (the interleaved
  `echo SIX_DIAG; for p in …; tail -40 /tmp/nac-tile-apps/nav.log…`), which is
  the echo of the delivery, not its output.

**Consequence for this package:** the single most informative artefact —
`/tmp/nac-tile-apps/navkit.log` (which run4 wrote: `$work/navkit.log`) — is
**not in evidence**. Every claim below about NavKitApp's own behaviour is
therefore **static** (binary facts) or **labelled inference**, never a run
reading. This is itself a finding: run4 cannot distinguish "NavKitApp died" from
"NavKitApp is alive and mute".

### 2.2b The switches run4 asked for never reached the guest (root cause, now fixed)

Run4's console carries two independent proofs that the diagnostic switches were
dropped before the launcher saw them:

* `NAC_NAV_HOLDER TRACE pers=off fd04=off reason=switch_off` — the preload was
  loaded (`LOAD comm=NavKitApp pid=3737 mode=bind`) but its own trace switch was
  unset.
* `NAC_TILE_NAV_HOLDER_BIND preload=… mode=bind trace=0` — the launcher itself
  reports `trace=0`.

Cause (verified against `git show HEAD`): `hmi-start.sh` persisted the tile
diagnostics with a **hand-written `printf` list of 11 keys**, while
`nac-tile-apps.sh` read the shared list in `nac-tile-diag-env.sh`. Diffing the
two lists shows **13 keys existed only in the shared list** and were therefore
never written: `NAC_RT_NAV_OPEN_SPY`, `NAC_RT_NAV_SPY_REGISTRY`,
`NAC_RT_NAV_STACK_ALL`, `NAC_RT_NAV_HOLDER_BIND`, `NAC_RT_NAV_HOLDER_TRACE`,
`NAC_RT_CRASH_PRELOAD`, the `NAC_TILE_PHONE_*` / `NAC_PHONE_MOCK_*` family, and
the two added on 2026-12-07. Separately, `qemu_rt3.py` never forwarded
`NAV_HOLDER_TRACE` at all. **Both are fixed in this package** (§9); run4's
`switch_off` is a harness defect, not an app fact.

### 2.3 The phrase in the board is harness wording

```python
# tools/six_tile_witness.py, NAC_TILE_APP_DIED branch
rec['errors'].append('app died before bus ownership')
```

It is appended whenever `NAC_TILE_APP_DIED tile=nav` appears and the pre-land
save did not confirm. It is **not** a statement about `registerService`, a D-Bus
`RequestName`, or any NavKitApp symbol. Treat "died before bus ownership" as
"the tile's liveness bid failed".

### 2.4 What the launcher actually runs (stock vs. lane)

| | stock `navkit.service` | lane (`emulator-rt/guest/nac-tile-apps.sh:657–676`) |
|---|---|---|
| invocation | `ExecStart=/usr/bin/NavKitApp` | `busybox env -i PATH=… HOME=/home/root XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=… NAVKIT_REFLECTION_PORT=uds:///run/navkit $LD_PRELOAD $nac_holder_env $nac_spy_env /usr/bin/NavKitApp > navkit.log 2>&1` |
| `NAVKIT_REFLECTION_PORT` | `uds:///run/navkit;3000` (VFS socket path **plus `;3000`**) | `uds:///run/navkit` (no `;3000`) |

The lane's value is not the unit's. `;3000` is the VFS **TCP-ish suffix** form
(`IP4:127.0.0.1:` and `UDA:`/`UDS:` literals exist at `0x201c3c`,
`0x20552c/0x205534`); both forms are parsed by the same address code. Whether
the missing suffix is fatal is **unknown** (§10 U3) — it is a one-token change
in the same lane, so run5 should make it **stock** and remove the variable.

---

## 3. NavKitApp startup anatomy — what can run before anything D-Bus

`NavKitApp` has **no ordinary `main`**. Its dynamic exit is via `NavKitMain`,
exported to `libNavKit.NDS.so`.

| # | VA | What it is | Entry / exit | Verdict |
|---|---|---|---|---|
| 1 | `+0x13f44` `.init` | `push r4; bl 0x157d8; pop` | — | prologue only |
| 2 | `+0x261000` `.init_array` (18 words) | `0x16254, 0x1547c, 0x15a14, 0x15a64, 0x15ab4, 0x15ae0, 0x15b34, 0x15bac, 0x15bf4, 0x15eac, 0x15ed8, 0x15fb4, 0x15fec, 0x16008, 0x16024, 0x16040, 0x1606c, 0x160cc` | — | static ctors: iostream init, `__aeabi_atexit` registrations, DLT, error-category singletons. **None of them calls the PCL singleton** |
| 3 | `+0x14a80` **`NavKitMain`** (`.dynsym`, index 356) | 1-word trampoline (`b 0x6ca1c`) | → `0x6ca1c` | **not** a startup body |
| 4 | `+0x6ca1c` (its target) | `str r1,[r0]`; guard `tst [r5],#1` → non-zero ⇒ `ldr r1,[r12,#16]`; `cmp r1,#0; streq`; **`pop {r3,r4,r5,r15}` at `+0x6ca5c`** (bytes `3880bde8`) | returns to caller on every normal path | the only rodata literal in the function (`0x201584`, `+0x6ca70`) sits **after** the return |
| 5 | `+0x1def4` / `+0x1a148` / `+0x1a164` | `getenv("NAVKIT_REFLECTION_PORT")` + `strtol` (clamped at `0x10000` / `0x2e000`) | — | the only env read on the nav path |
| 6 | `+0x5c4f8` → `+0x5c420` → `+0x5c45c` | `__cxa_guard_acquire` singleton → **`pclInitLibrary`** | guarded one-shot | §3.2 — a real pre-name init |
| 7 | `+0x38f48` (`CFDTDeviceInformation`-shaped) | reads its file (`strstr` at `+0x38f74`), then `bl 0x5c4f8` + `bl 0x5c5a0`, then `bl 0x5c4f8` + `bl 0x5c5b8` twice, storing the two key results at `this+0x3b8` / `this+0x3d0` | per-call | the persisted-key consumer |
| 8 | D-Bus | `libdl.so.2` and `libpersistence_client_library.so.7` are both `NEEDED`; **no `dbus` in `.dynstr`** | — | "no D-Bus" holds; "no persistence" does **not** |

### 3.1 Where the PCL call sites are (correcting an earlier draft of this note)

An earlier scan of this package reported "no call to `pclInitLibrary`" because
it assumed `.rel.plt` order tracked `.plt` stub order. **That assumption is
false in this image**: a stub is an `ADD ip,pc,#rotimm` / `ADD ip,ip,#imm8` /
`LDR pc,[ip,#imm]` triple whose slot carries a constant `+0x60a00000` bias
(`stub 0x13f80` → slot `0x60c72e18` for GOT `0x272e18`). Decoding the triple and
removing that bias maps all **355** stubs and yields the real map:

| Symbol | Call site(s) | Container |
|---|---|---|
| `pclDeinitLibrary` | `+0x5c378` | `CPersistenceWrapper` dtor `+0x5c338` |
| **`pclInitLibrary`** | **`+0x5c45c`** | `CPersistenceWrapper` ctor `+0x5c420` |
| **`pclKeyGetSize`** | **`+0x5c5ec`** | wrapper helper `+0x5c5b8` |
| **`pclKeyReadData`** | **`+0x5c62c`** | same helper |
| `pki_ValidateCommonName` | `+0x549d0` | TLS/CA path |
| `abort` | `+0x16180`, `+0xe4c84`, `+0x11d648` | libstdc++/openssl paths |
| `exit` | `+0x15920` | one site |
| `system` | `+0x3f128`, `+0x3f1ac` | `CRDSTMCServiceLinux` (`chmod u+x %s`, `%s %s &`) |
| `signal` | `+0x1e556c` — one site | the shipped handler install |
| `sigaction` | 20 sites (`+0x1a1d4`, `+0x1d988`, `+0x1d998`, `+0x56154`, …) | |
| `alarm` | `+0x158b0`, `+0x1a17c`, `+0x1a20c` | the termination alarm |
| `backtrace` | `+0x58874`, `+0x6cfdc` | `+0x6cfdc` is the crash printer |

**Consumers.** `+0x5c4f8` is called from `+0x38f84`, `+0x38fcc`, `+0x39024`
(all inside `+0x38f48`), `+0x3ca20`, `+0x3ca4c` (`+0x3c9e4`), `+0x3f4a4`,
`+0x3f4e8` (`+0x3f478`) and `+0x506d4` (`+0x506c4`). `+0x38f48` itself has no
`bl` caller in `.text`, so it is reached through the prelink/vtable machinery —
i.e. it is an **indirect** entry, exactly like the main-flow banners of §3.2.

### 3.2 What the PCL path means for run4

`pclInitLibrary` is called **once**, behind a guard, and its failure is
**logged, not fatal**: `+0x5c460 subs r6,r0,#0; ba` (fail) → the wrapper
reports through its logger and the guard is *not* released, so the next caller
retries. The key reads that follow store their results into the object; a
failed read simply leaves the members unset. Nothing on this path calls
`abort`/`exit`/`_exit`. Recent committed work already showed this: with
`NAC_RT_APP_SERVICES` on, `nav-persist-run2` measured `pclInitLibrary rc=0`,
**zero** `-32` lines, and the app still died — so PCL is **not** the gate, but
it **is** in the pre-name sequence and run5 must capture it (markers in §8.2).


**Loader-observable string xrefs in `NavKitApp`** (new tool, §9). Most of the
main-flow banners are **not referenced by any instruction** — they are reachable
only through the image's prelink/GOT machinery, which this offline package
does not model:

| String VA | Text | `REF` |
|---|---|---|
| `0x20152c` | `…\| NavKitApp version %s Starting...` | **NOREF** |
| `0x2015d0` | `…\| NavKitApp Press Ctrl-C or 'Q' to quit` | **NOREF** |
| `0x2016c0` | `…\| NavKitApp main() now returning` | **NOREF** |
| `0x201698` | `ERROR: Could not run CNavIpcClient!!!` | **NOREF** |
| `0x20519c` | `Could not create CNavIpcClient thread` | **NOREF** |
| `0x202194` | **`ROOT.NDS`** | **NOREF** |
| `0x202184` | **`.lockNavKitApp`** | **NOREF** |
| `0x201938` | `ERROR: Another instance on NavKit is already running!` | `REF 0x28d78 pool` |

**What this establishes and what it does not.**

* *Establishes* (firm): a **positive** reference is decisive — the literal-pool
  mechanism demonstrably works in this very file (the single-instance banner is
  found through it). For the seven strings above, **no** instruction, no
  `ADD/SUB pc` and no literal-pool word in `.text` materialises the address.
* *Does not establish:* that the code is unreachable through prelink/`.got`
  indirection (`.gnu.prelink_undo` is present, 0x594 bytes; the image is a
  Sourcery CodeBench 2014.05-80 / GCC 4.8.3 prelinked build). A `NOREF` here
  means "no *ordinary* code path", not "absent" — and §3.1 shows an indirect
  entry (`+0x38f48`) that is invisible to this same scan.
* *Strongly supported downstream:* the same shape appears in `.dynsym`
  (`_ZN19CPersistenceWrapperD1Ev` trailing after `printf`, `open` at index 322
  / `system` at 294), consistent with prelink renumbering.

### 3.1 The candidate list, graded

| Candidate "what runs before owning the name" | Static verdict for `NavKitApp` | Why |
|---|---|---|
| **`NavKitMain` setup/shutdown body** | **DEAD on the normal path** | `0x6ca1c` pops at `+0x6ca5c` before the only literal that could be a banner |
| **confstore read (`IConfidentialValueStore`)** | **Only inside `libNavKit.NDS.so`, inside `CActiveUserProfileManager`** ctor `libNavKit+0x3819d50c` → key fn `0x3824fd04` | `NavKitApp` has no store symbol; the bind happens in the library |
| **PCL persisted-key init (`pclInitLibrary` + `pclKeyReadData`)** | **YES — pre-name, and non-fatal** | `+0x38f48` → singleton `+0x5c4f8` → `+0x5c45c`; failures are logged, the guard is retried, no `abort`/`exit`. Also the only place `system()` runs is TMC, not this path |
| **navcore provider connect (GenKit)** | **Out of process** | separate binary (`GenKit`, PCL, `org.genivi.navigationcore.MapMatchedPosition`); cannot kill NavKitApp |
| **map / engine init, `ROOT.NDS` (`productDbTable`)** | **NOT on this path** | `ROOT.NDS` literal `0x202194` is `NOREF`; staging happens *before* launch (`NAC_OWNER_MAP_READY`) and is untouched by the app's exit |
| **single-instance guard** | present in the image (error banner `REF`), file name `NOREF` | cannot be positively placed before the name; **unknown** (§10 U3) |
| **registerService / `RequestName`** | not in `NavKitApp` | the well-known name is `com.ovip.NavigationApplicationService.INavigation`, owned by **`NavigationApp`** (`NavigationApp` = `navapp.service` `ExecStart`) |

**`registerService` belongs to `NavigationApp`, not `NavKitApp`.** The witness
watches `NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation`
— i.e. the **HMI app's** name. So "NavKitApp died before owning the name" is a
category error in the board wording: NavKitApp never owns that name. Re-read as
"The HMI app never owned `INavigation`, and no `NavKitApp` crash was recorded".

---

## 4. Pre-ownership death candidates, ranked (with what each predicts on the console)

| # | Hypothesis | Mechanism | Predicted console signature | Prior |
|---|---|---|---|---|
| **P-IPC** | The UTF-16 `NavigationApp` dies trying to reach NavKit's IPC endpoint before `RequestName` | `NavigationApp` is `/usr/bin/ovip/Nav/NavigationApp`, **UTF-16LE strings**, so its diagnostics are invisible to a byte ASCII grep; it links the HMI base libs through the IPC (`Ipc` RTTI `N3Ipc13CNavIpcClientE` lives in `NavKitApp`'s rodata `0x205128`) | `rc=139` on the **HMI** pid with **zero matching text** — exactly run4 | **0.60** |
| **P-HAND** | NavKitApp **hangs** inside the shipped handler under the shadow-fixture mutex; the terminal alarm path ends it with SIGQUIT and no handler output | see §6.1; `FUN_3823a144` stays armed, its exits never unarm | no `CRASH DETECTED`, mute navkit.log tail — indistinguishable from death | **0.55** |
| **P-DEAD** | NavKitApp **crashed** but the reporter lost the race | shipped `init()` handler installed after our preload's (`Handler for signal %d already set` at `0x205088`) | missing `NAC_RT_CRASH sig=` **and** `NO_CRASH_LINE` | 0.20 |
| **P-EXIT** | NavKitApp took a deliberate terminal path | `NavKitApp ERROR: NavKitRunner could not start` / `… main() now returning` / `Another instance on NavKit is already running!` | one of those three literals (only the third is ordinally referenced) | 0.15 |
| **P-BIND** | The bind is wrong for this process | fixture written to `holder+4` of the **wrong module instance** or before relocation | `BIND ok=1` but the consumer still sees `MANAGER before=0x0` and `0x38f8b2cc>0` | 0.10 — run4 shows the inverse |
| **P-MAP** | map/engine init aborts the app | — | would need `ROOT.NDS`, which is `NOREF` in NavKitApp, and the map is staged **before** launch and **unchanged** | **0.02** |

### 4.1 The map question, answered for the board

**Map staging (`NAC_RT_OWNER_MAP`, `ROOT.NDS`, `productDbTable`) is *after* the
launch point, not on the pre-ownership path.**

* Timing: `SIX nav owner-map staging issued` → `SIX nav owner-map ready=True` →
  `NAC_TILE_ROUTER tile=nav` → `SIX nav click`. The map is mounted **before**
  the app starts (`NAC_OWNER_MAP_READY target=/media/nav/map ro=1`, wrapper log
  line 3 of the runner).
* Binding: the NDS product database is opened by the **NDS pager inside
  `libNavKit.NDS.so`**, downstream of `CActiveUserProfileManager`
  (`0x3819d50c`) and `NLocations::CLocationStorage` (`0x38f8b22c`) — the very
  sites the run4 bind was meant to shield. `NavKitApp` itself contains no
  reference to `ROOT.NDS`.
* Therefore **adding or changing map content cannot move run4's failure**, and
  run5 must not spend budget on it (§8 keeps the stock owner-map wrapper only so
  the run stays comparable to run4).

---

## 5. `libNavKit.NDS.so` — the only place a confstore read exists

Pinned by `ff996fbe…`; addresses are link VAs (`base 0x37970000`), unchanged
since the W47 note:

| VA | Role |
|---|---|
| `0x3819d50c` | `CActiveUserProfileManager` ctor → builds members, then calls the key fn |
| `0x3824fd04` | key fn: `IConfidentialValueStore::get("DeviceSpecificAESKey", buf, 16)`; `!=16` ⇒ random key + `set`; **`set==0` ⇒ return 0** |
| `0x3822740c/0x38227414` | shipped `CNullConfidentialValueStore` `set`/`get` (0 / −1) |
| `0x37c74a48/0x37c74a50` | holder `get`/`set` for `IActiveUserProfileManager` (`holder 0x3ab47344+4`) |
| `0x38f8b22c` / `0x38f8b2cc` | `CLocationStorage` ctor and its `ldr r14,[r5]` (run4: count **0** with the bind) |
| `0x3823a144` | the profile gate; lock `this+0x38`, then `FUN_3823a020`; **throws** unless it returns non-zero |

This is the *confstore read* the package asked about: it exists, it is
**inside the library, inside the manager ctor**, and the run4 fixture answered
the ctor's first requirement. It is **upstream** of the crash-safe state and
**cannot be the post-bind death** unless the shipped ctor re-throws later — which
run4 cannot show (§2.2).

---

## 6. The mechanism this package rates highest: P-HAND (hang inside the shipped handler)

### 6.1 Facts it rests on

1. The run4 fixture's mutex is a **real guest `pthread_mutex_t`** (24 bytes,
   `pthread_mutex_init`'d, `mutex_roundtrip=0 errno_name=0`), and the **same**
   mutex sits at `object+0x38` for both the bound fixture object (`0x76fa89c0`)
   and the gate's `this` when `this` is a *different* object. Inside
   `pthread_mutex_lock`, the object at `this+0x38` is interpreted as a
   `pthread_mutex_t` regardless.
2. Nothing in the console proves the lock target is the initialised fixture.
   `NAC_NAV_HOLDER SLOT8 self=0x76fa89f4 r1=0x76fa8a34 stored=0x0 n=1
   refused=not_our_block` says the preload **refused** to trace the store path
   because the block was not its own — the same condition that can leave a
   non-module object in `this`.
3. **Every `b 0x3823a144` in the whole image is a cold-dtor trampoline** (the
   pattern `str r3,[r<sp>, #-0x1c]; str r4,[r<sp>, #-0x18]; ldr r3,[pc]`;
   `add r3,pc,r3; b 0x3823a144`; e.g. `0x3823a1e8/0x3823a260/0x3823a354/0x3823a61c/
   0x3823a7ec/…`). The compiler's throw exits of the `0x3823a144` body are
   reached through the cold fragments (`mov r0,#3; mov r1,#0x7d; mov r2,#0x71;
   bl 0x138880` style), i.e. *"print a message, then re-enter the cold helper"*.
   That is the signature of a handler that logs and **does not unwind**.
4. The terminal's alarm path is explicit in rodata: `Alarm received, this means
   that NavKit was unable to handle the shutdown signal.` (`0x201078`) and
   `Raising SIGQUIT to generate a coredump.` (`0x2010cc`).
5. Run4's `[ 1375.292332] ci_hdrc ci_hdrc.0: IAA watchdog: status 8000 cmd 10021`
   is a **single** line at the map-mount moment and is **not** repeated after
   the launch — the shipped USB watchdog is not what ran, so do not read that
   line as a post-launch timeout.

### 6.2 Why this is a hypothesis and not a finding

* Whether the guest has a core pattern / `RLIMIT_CORE` that yields the
  `SIGQUIT` → core → `bt#` sequence is **not observable** in run4's committed
  artefacts.
* If the hang is a **deadlock**, the destructor chain and the terminal are both
  stuck and the process simply lives — which is also consistent with run4.
* Either way, **the harness cannot tell**. That is the real defect this package
  names: the witness declares death from silence.

---

## 7. The minimal emulator-side change: a re-arming self-kill watchdog

**Where:** `emulator-rt/guest-src/nac_nav_holder_bind.c` (the run4 preload),
gated by the existing opt-in `NAC_RT_NAV_HOLDER_TRACE=pers` — **off** for every
other lane, so stock behaviour is untouched. **No shipped byte is edited**; the
only write is the same first-word redirection the trace already documents
(`mprotect` on the process-private COW page, restored on unload).

**Behaviour (new marker set, all opt-in):**

1. When the trace is armed for `0x3823a144`, also arm a
   `SIGALRM`-based watchdog thread (`NAC_NAV_HOLDER_WD=ms`, default **4000**).
2. On entering the redirected gate the watchdog stores
   `(label, this, this_vt, lr, caller_pc, tid)` and logs
   `NAC_NAV_WD ARMED label=<site> this=.. vt=.. lr=.. tid=..`.
3. If no progress marker (`NAC_NAV_WD PROGRESS n=`) appears for one window, it
   logs `NAC_NAV_WD HUNG label=… this=… tid=…` **and**:
   * first window: `pthread_kill(self, SIGALRM)` — the *stock* path, proving
     whether the terminal alarm works at all (marker `NAC_NAV_WD ALARM n=…`);
   * second window: `syscall(SYS_tgkill, getpid(), tid, SIGABRT)` with a
     `siginfo` whose fields match what the real-clock timer sends
     (`si_code=SI_TIMER`, `si_pid=0`, `si_uid=0`), then **re-arms** every window
     so a `SIG_IGN`/`SA_RESTART` handler cannot swallow it
     (`NAC_NAV_WD TGKILL n=… pc=…`).
4. Each watchdog log line is written with `write(2)` to a **dedicated**
   `/tmp/nav-wd.log` **and** to the marker file the evidence script already
   reads, so the readout survives a truncated console.

**Why this is the right instrument.** It converts the only failure mode that
leaves *no* evidence into a PC printed by the **shipped** handler. It needs no
engine output, no D-Bus, no map, and no change to the launched word list
(`NAC_RT_NAV_HOLDER_*` keys already travel through the short `export` preamble,
so the 1015-byte entry line is untouched — `tools/qemu_rt3.py`
`DIAG_ENV_PREFIXES`). It is honest about what it is: an **observation shim**,
labelled `UNVERIFIED` until run5 shows the markers in a console.

**Fallback if the lead will not ship a signal-sending shim:** set
`NAC_RT_NAV_HOLDER_TRACE=0` and instead run the **stock lane** with only
`NAC_RT_DBUS_WATCH=1 NAC_RT_DLT=1`, so `navkit.log` is captured with **no
preload at all**. If NavKitApp dies **without** our shims in `LD_PRELOAD`, P-HAND
is falsified and the cause is stock. This is the cheapest single-wiper
discriminator and should be run **first** if only one slot is granted.

---

## 8. Run5 plan

**Verdict before the run: `no_claim` by construction** — this run exists to name
a death, not to pass a gate. Run **only after the lead's `GO slot=<n>`**; leave
no QEMU behind; `snapshot=on` only.

### 8.1 One-line gated command (stock `NAVKIT_REFLECTION_PORT`, watchdog on)

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh NAC_RT_OWNER_MAP=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAV_HOLDER_BIND=1 NAC_RT_NAV_HOLDER_TRACE=pers NAC_RT_NAV_HOLDER_WD=4000 NAC_RT_NAV_REFLECTION_SUFFIX=1 NAC_RT_CRASH_PRELOAD=1 SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 SIX_EVIDENCE=$PWD/evidence/nav-2026-12-07/run5-wd sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

* `NAC_RT_NAV_HOLDER_WD` and `NAC_RT_NAV_REFLECTION_SUFFIX` are **new** in this
  package (§9) and are read by the guest launcher; without the new preload the
  WD key simply never arms, which the evidence rule below catches.
* The **stock `;3000` suffix** removes the one launcher/fixture difference
  (§2.4).

### 8.2 Markers that must appear (fail-closed)

| Marker | Means |
|---|---|
| `NAC_TILE_NAV_STACK reflect=uds:///run/navkit;3000` | the launcher used the stock value |
| `NAC_NAV_WD ARMED label=…` | the gate was actually entered (this also **proves** the shipped ctor ran) |
| `NAC_NAV_PCL` block (`pclInitLibrary` rc, `pclKeyReadData` rc, `pclKeyGetSize` rc) | the persisted-key init of §3.2 ran and what it answered — **must be captured before any verdict**, because it is the one *non-fatal but real* pre-name dependency |
| `NAC_NAV_WD HUNG label=… this=… vt=…` | the gate entered and **did not leave** ⇒ hang, not crash |
| `NAC_NAV_WD ALARM n=…` / `NAC_NAV_WD TGKILL n=…` | the terminal path was exercised |
| `CRASH DETECTED with signal` + a `bt#` chain, or `NAC_RT_CRASH sig=… pc=…` | a real fault PC |
| `NAC_TILE_APP_EXIT tile=nav rc=… secs=…` | the app's own exit code |
| `SIX_LOG_nav` … `SIX_NAV_HOLDER` … `SIX_NAV_FDT_END` (non-empty) | the evidence dump ran — **run4's gap closed** |

### 8.3 Verdict rule

| Observation | Verdict | Next |
|---|---|---|
| `WD ARMED` then `WD HUNG` then `TGKILL` and a `bt#`/`pc=` | **P-HAND proven**: the death is a hang inside the shipped handler | the fix target is the lock target / fixture `this` identity (U1a), not the sensor plane |
| `WD ARMED` present, `WD HUNG` absent, `NAC_TILE_APP_EXIT rc=0` | NavKitApp **exited cleanly** | P-EXIT: read the three terminal literals from a captured `navkit.log` |
| no `WD ARMED`, no `CRASH DETECTED`, exit silent | the gate was never entered ⇒ NavKitApp died **before** the manager ctor | re-open the `NavKitMain`/prelink question (§3, §10 U2) |
| `NAC_RT_CRASH sig=… pc=…` | a real fault with a PC | RE that PC (offline, next package) |
| evidence dump empty again | **harness fault, not an app fact** | fix the mailbox (§9) before another run |

---

## 9. What this package changed in the tree

| File | Change |
|---|---|
| `tools/navkitapp_stringrefs.py` | **new.** Xref finder for string VAs in an ELF32/ARM image (LDR pc-relative, ADD/SUB `pc`, literal-pool words). Prints `REF`/`NOREF` per string. Read-only; refuses a non-`EM_ARM` file. Replaces the earlier hand-rolled scan that mis-decoded the pool words and produced a false "NOREF" for every string. |
| `emulator-rt/guest/hmi-start.sh` | **root-cause fix for run4.** The hand-written 11-key `printf` is replaced by `nac_tile_diag_write()` from `nac-tile-diag-env.sh` (one definition). Marker `NAC_TILE_DIAG_WRITE_FAILED` on failure, `NAC_TILE_DIAG_HELPER_MISSING path=…` when the helper is absent — never a silent skip. 13 previously-dropped keys now persist. |
| `emulator-rt/guest/nac-tile-diag-env.sh` | writes/exports the two new run5 keys `NAC_RT_NAV_HOLDER_WD`, `NAC_RT_NAV_REFLECTION_SUFFIX` (defaults `0`, so every other lane is byte-identical). |
| `tools/qemu_rt3.py` | forwards `NAV_HOLDER_TRACE` (it was **never** forwarded — run4's `switch_off`), plus `NAV_HOLDER_WD`, `NAV_REFLECTION_SUFFIX`. All `NAC_RT_NAV_*`, so they ride the short `export` preamble and never the 1015-byte entry line. |
| `emulator-rt/guest/nac-tile-apps.sh` | `NAC_RT_NAV_REFLECTION_SUFFIX=1` ⇒ the **stock** `NAVKIT_REFLECTION_PORT=uds:///run/navkit;3000`; the launcher now always reports `NAC_TILE_NAV_STACK launch=NavKitApp reflect=…` so a run can prove which form it used. Off ⇒ unchanged. |
| `emulator-rt/guest/nac-evidence.sh` | nav lane also tails `/tmp/nav-wd.log` and `NAC_NAV_WD` lines (`SIX_NAV_WD`, fail-closed `NO_WD_LINE`) and echoes the launched `reflect=` value. |
| `tools/six_tile_witness.py` | `send_cmd` mirror-retry: a command the guest never echoed is re-staged **once** (marker `SIX CMD RETRY`). The single-slot mailbox cost run4 its whole evidence dump. No pass/fail semantics change. |
| `tests/test_nav_holder_run.py` | one stale assertion repaired: it required the literal `'NAV_HOLDER_TRACE'`, which is exactly the name that was missing — the gate had been failing on a clean tree since the prefixed-export refactor. |
| `tests/test_nav_prebus_note.py` | **new.** Offline: the xref tool's positive control (`0x201938` → `REF 0x28d78`) and its seven negative controls, the `NavKitMain` bytes, the PCL call pin (`0x5c45c` → PLT `0x14e34`), `NEEDED` hygiene, the run5 switch plumbing, and the note's own pins/command. |

---

## 10. Verdict table

| # | Claim | Verdict | Evidence / pin |
|---|---|---|---|
| 1 | Run4's `rc=139` is `NavigationApp` (pid 4013), **not** `NavKitApp` (pid 3737) | **PROVEN** (console) | `NAC_TILE_APP_LAUNCH … pid=4013` + `NAC_TILE_APP_EXIT … rc=139`; `NAC_NAV_HOLDER LOAD comm=NavKitApp pid=3737` |
| 2 | `NavKitApp` produced **no** handler report in run4 | **PROVEN** (console) | no `CRASH DETECTED`, no `NAC_RT_CRASH sig=`, no `Segmentation fault` anywhere in the run4 console |
| 3 | NavKitApp's own log (`navkit.log`) is **not** in run4's evidence | **PROVEN** | `console-exception-end.log` has none of `SIX_LOG_nav`, `SIX_NAV_NAVKIT_LIVE`, `SIX_NAV_HOLDER`, `SIX_NAV_FDT_END` |
| 4 | "died before bus ownership" is **harness wording**, not a binary fact | **PROVEN** | `tools/six_tile_witness.py` `rec['errors'].append('app died before bus ownership')` |
| 5 | `NavKitMain` is a teardown registration whose target returns before its only literal | **PROVEN** (bytes) | `NavKitApp+0x14a80` → `+0x6ca1c`; `pop {r3,r4,r5,r15}` at `+0x6ca5c` = `3880bde8`; literal `0x201584` at `+0x6ca70` |
| 6 | `ROOT.NDS`, the map, and `.lockNavKitApp` have **no ordinary code reference** in `NavKitApp` | **PROVEN (scoped)** — no `LDR`/`ADD-pc`/pool reference; prelink indirection not modelled (§3) | `tools/navkitapp_stringrefs.py`: `NOREF 00202194 'ROOT.NDS'`, `NOREF 00202184 '.lockNavKitApp'`; positive control `REF 00201938` at `0x28d78` |
| 7 | **Map staging is not on the pre-name path**; changing map content cannot fix run4 | **PROVEN** | §4.1: staging precedes launch; no map symbol in `NavKitApp`; `NAC_OWNER_MAP_READY` unchanged |
| 8 | **PCL / persisted-key init IS a real pre-name dependency** (`pclInitLibrary`, `pclKeyReadData`, `pclKeyGetSize`) | **PROVEN** (bytes) — **non-fatal**, failures only log | `+0x38f48` → `+0x5c4f8` → `+0x5c45c` (`bl 0x14e34`); helpers `+0x5c5b8`/`+0x5c5ec`/`+0x5c62c` |
| 9 | The pre-name sequence contains **no D-Bus** and **no `;`-suffix-sensitive** name request | **PROVEN** (no `dbus` in `NEEDED`; `getenv` only `NAVKIT_REFLECTION_PORT`) | `.dynamic` `NEEDED` list §10 |
| 10 | Run4's `TRACE pers=off … reason=switch_off` was a **harness defect**: 13 diag keys were never persisted and `NAV_HOLDER_TRACE` was never forwarded | **PROVEN + FIXED** (§2.2b, §9) | `git show HEAD:emulator-rt/guest/hmi-start.sh` vs `nac-tile-diag-env.sh`; `grep -c NAV_HOLDER_TRACE tools/qemu_rt3.py` was **0** |
| 11 | The death is a **hang inside the shipped handler** under a shadow-fixture mutex, ended by the terminal's alarm path | **INFERENCE (0.55)** — *not* proven | §6; requires run5's watchdog |
| 12 | The pre-ownership death is `NavigationApp`'s own `rc=139` (UTF-16, invisible diagnostics) | **INFERENCE (0.60)** | §4 P-IPC; `NavigationApp` is UTF-16LE |
| 13 | The exact failing function/address | **NOT ESTABLISHED** — the run has no PC, no `navkit.log`, no liveness snapshot | — |

**What this package does *not* claim:** that NavKitApp crashed; that it was
alive; that the fix is a sensor/vehicle fixture; that the map is involved; that
any run5 marker will appear.

---

## 11. Observations, inferences, unknowns

**Observed (shipped bytes, reproducible with §1's tools):**
- `NavKitApp` maps at `vaddr = 0x8000 + file_offset`; `.text` `+0x15008`,
  `.rodata` `+0x2008b8`, `.init_array` 18 words as listed in §3.
- `NavKitMain` = `.dynsym[356]` = `+0x14a80`, one-word trampoline to `+0x6ca1c`,
  which pops at `+0x6ca5c` (`3880bde8`) before its only literal (`0x201584`,
  `+0x6ca70`).
- `NEEDED`: `libpthread.so.0`, **`libNavKit.NDS.so`**, `libdl.so.2`,
  `libdlt.so.2`, **`libpersistence_client_library.so.7`**,
  `libpers_common.so.2`, `libcrypto.so.1.0.0`, `libPkiHelper.so`,
  `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6`,
  `ld-linux-armhf.so.3`. **No `dbus`.**
- `pclInitLibrary` is called once, at `+0x5c45c`, inside a guarded singleton
  (`+0x5c4f8` → `+0x5c420`); `pclKeyGetSize`/`pclKeyReadData` at `+0x5c5ec`/
  `+0x5c62c`; consumers include `+0x38f48`, `+0x3c9e4`, `+0x3f478`, `+0x506c4`.
- The seven literals in §3 have **no** ordinary `LDR`/`ADD-pc`/pool reference;
  `0x201938` has exactly one (`0x28d78`, pool).
- The only `getenv` on the nav path is `NAVKIT_REFLECTION_PORT`.
- Every `b 0x3823a144` in `libNavKit.NDS.so` is a cold-dtor trampoline.
- `libpersistence_client_library` failures do not call `abort`/`exit`/`_exit`:
  the PCL wrapper's fail edge (`+0x5c460 ba`) leaves the guard unreleased and
  logs.

**Observed (run4 console, committed):** the `rc=139` pid is `NavigationApp`
4013; `NavKitApp` is 3737; no handler line for it; `BIND … ok=1`; the evidence
script's output blocks are absent; `path` in `summary.json`'s `preflight` field
shows a concatenated `…/tmp/nac-hmi-master.log…` string, i.e. the preflight
reader itself is lossy (noted, not this package's scope).

**Inferred (labelled):**
- `NavigationApp`'s UTF-16 string table is why run4's console has no matching
  text from the dying process.
- `NAC_TILE_APP_DIED` is emitted by the launcher on its liveness bid, not by a
  `waitpid` status; "died" therefore includes "silent".

**Unknown / no-claim:**
- **U1** whether `NavKitApp` (3737) was alive when the run ended — no
  `/proc` snapshot of it exists in run4.
- **U2** the prelink/GOT addressing of the main-flow banners: `NOREF` is a
  statement about the decoded forms only; `+0x38f48` proves indirect entries
  exist in this image.
- **U3** whether `;3000` on `NAVKIT_REFLECTION_PORT` matters for startup, and
  where the single-instance guard sits relative to the name request.
- **U4** whether the guest's `SIGQUIT` path produces a `bt#` chain (no
  `RLIMIT_CORE`/core-pattern evidence exists in any committed run).
- **U5** whether `NavigationApp`'s `rc=139` is causal for `open=false` at all,
  or a second, independent fault.
- **U6** what `+0x5c5a0`/`+0x5c5b8` answer when PCL was never initialised, and
  whether `+0x38f48` is the `COvipDeviceInformation`/`CFDTDeviceInformation`
  init or a sibling (the RTTI literals `0x202920` / `0x202be8` are `NOREF`,
  same prelink caveat). A run5 with `NAC_RT_NAV_OPEN_SPY=1` answers the file
  question directly.
- **U7** the exact `siginfo` the shipped terminal alarm sends. §7's watchdog
  approximates it (`SI_TIMER`, `si_pid=0`, `si_uid=0`) from the standard
  real-clock timer contract; that approximation is **unverified** until run5.
