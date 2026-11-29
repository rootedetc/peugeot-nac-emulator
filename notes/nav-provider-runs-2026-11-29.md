# Nav user-profile provider — run log (T-NAV-4)

All runs: `vehicle_tested=false`, `installable=false`. No shipped byte modified.
Each run is one gate slot, released at exit.

## Run 4 — 2026-11-29 23:17, slot 3 — HARNESS NO-CLAIM (never booted)

The FDT fixture boot aborted **before the guest started**: no QEMU, no boot.
Evidence: `evidence/nav-fleet-fdt-1/` contains **only** `summary.json` — no
`console.log`, `queued=false`, `launched=false`, `pixels=0`, empty `errors`.
The launcher reported `SIX guest exited before a verdict (rc=1)`.

Reported error (the reason QEMU was never launched):

```
guest entry line is 1036 bytes; the serial shell accepts about 1015. Trim
NAC_RT_*/NAC_MOCK_* env (the longest entries are listed first)
```

This is the documented serial-entry limit, not a guest, port, image or
`prepare_rt` fault: `emulator-rt/images/rt.cpio.gz` (49,649,650 B),
`rt-stock.cpio.gz` and `firmware/.../rootfs-sd.img` were all present and built.

**Nothing about NavKitApp, the FDT parse, the provider or the crash site was
observable in this run.** It must not be counted as evidence for or against any
of them.

Next action (2026-11-30, not yet done): rebuild the payload in this worktree
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`), then one slot-3 boot with
`NAC_RT_NAV_FDT=1` + the three-outcome readout described in
`notes/nav-emulator-fdt-2026-11-29.md`.

## Round 3 — 2026-11-29, slot 3, ports 5755–5761

Evidence: `evidence/nav-fleet-profile-provider-3/` (`EXCERPTS.md` holds the
verbatim lines quoted below).

### What ran

`NAC_RT_PROFILE_PROVIDER=1 NAC_RT_PROFILE_PROVIDER_TRACE=1 NAC_RT_NAV_CANARY=1`,
nav-only witness. Boot fine (`boot_time_s=88.1`, master owned, carousel drawn,
`bridge_loaded=true`).

### The canary did NOT run — and that is the answer

Hook order is in the console:

```
NAC_RT_SERVICE_HOOK 42-nav-profile-provider.sh
NAC_RT_SERVICE_HOOK 43-nav-provider-canary.sh
```

The loader sourced **both**. The canary's first action is `echo … >> /tmp/nac-canary.log`,
and the dump later reports:

```
cat: can't open '/tmp/nac-canary.log': No such file or directory
```

So the canary body never executed even though the loader printed its name —
the hook returns before writing anything. The same is true of the provider hook.

### Correction to rounds 1/2

Earlier I reported "hook sourced but helper printed nothing" as if that were
ambiguous. Line 998 shows the provider hook's *first* line always was upstream
redirection, and round 3 adds:

```
NAC_MOCK_PROFILE_PROVIDER_HOOK start=/tmp/nac/libNacProfileProvider.so sock=/run/navkit/activeuserprofilemanager
```

That line exists in the provider log, so the hook's inner block **did** start
in round 3. What the helper printed is not visible: `NAC_PROFILE_PROVIDER_READY`
never appears, and the log file is idle.

### Facts that narrow the problem

| Observation | Meaning |
|---|---|
| `NO_NAVKIT_SOCKET`, `ls: /run/navkit: No such file or directory`, `ls: /tmp/navkit: No such file or directory` | the reflection endpoint directory **does not exist** in this lane at dump time; the provider cannot have bound anything there |
| `ls: /media/datastore_rw/nav/navengine/logging: No such file or directory` | NavKit never created its log dir, so it did not get far enough to log |
| `NAC_TILE_APP_EXIT tile=nav rc=139 secs=120` | unchanged crash |
| backtrace `NavKitApp() [0x6cfe0]` → `libc __default_sa_restorer_v2` → 43× `libNavKit.NDS.so() [0x38f8b2cc]` | the same profile-dependency site, and the first frame is now explicitly NavKitApp's **own fatal signal handler** (`0x6cfe0`), not libGAL |
| `CTextFactoryDataTree::Open : file emulator-fdt.txt does not exist` | NavKitApp starts and immediately looks for factory data |

### Verdict: no-claim

The provider has still never been observed serving a request. The blocking
fact is now concrete rather than vague: **the endpoint the engine would use
(`/run/navkit`) does not exist in this lane at all**, so the provider's socket
path is not merely a wrong guess — there is no transport to put it on until
NavKitApp creates it, and NavKitApp dies before doing so.

### Next discriminating step (not tried)

Start the provider **after** NavKitApp has created `/run/navkit` and let it
create the directory itself, then check `ss -lx` for the provider's own socket
and whether any peer connects. If `/run/navkit` never appears before the crash,
the dependency is resolved before the crash site, and the provider approach is
in the wrong place entirely — which would retire this lane in favour of making
NavKitApp reach its own NDS init.
