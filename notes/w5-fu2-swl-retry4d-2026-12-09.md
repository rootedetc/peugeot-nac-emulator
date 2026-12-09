# L1 SWL retry4d — the helper's fault is named (2026-12-09)

**Lane:** `zeron/w5-fu2-l1` · worktree `/private/tmp/nac-w5/fu2-l1` · base
`origin/main` `d096c96e` · QEMU slot 7 (`NAC_QEMU_SLOTS=10`,
`NAC_QEMU_SLOT_PREF=7`, one QEMU at a time).
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a P2(a) pass: the official
package is not installable (no PSA anchor in the image, broken official
signature — see [`re/swl-verifier-2026-12-07.md`](re/swl-verifier-2026-12-07.md)).

**Question this lane answers (cl-c follow-up):** retry4c mounted the package
medium fine but the helper segfaulted `rc=139` before any verifier call-site
marker, and `NAC_RT_CRASH_PRELOAD=1` does not reach that helper. Name the fault.

---

## 1. Headline: the retry4c SIGSEGV was a loader-less ELF, not a verifier crash

The helper `emulator-rt/guest/nac-swl-validate-probe` (retry4c sha256
`b83a09d6…d3feeb`) was linked **without `--dynamic-linker`**, so its ELF has
**no `PT_INTERP`**: the kernel starts it at `_start` without ever mapping
`ld.so`. The GOT/PLT is then unrelocated and the first call dies.

Static proof (old binary from `a8ff12d8`, re-checked this lane):

| fact | value |
|---|---|
| program headers | no `PT_INTERP` (the sibling `hello` in the same build tree has `/lib/ld-linux-armhf.so.3`) |
| `_start` | `0x20d8c`: `mov r0, sp` ; `b nac_swl_start` (`0x208c8`) |
| `nac_swl_start` tail | `0x208f0 mov lr, pc` (→ `lr=0x208f4`) ; `0x208f4 b 0x20dc0` = `__libc_start_main@plt` |
| PLT1 | `0x20dc0`: `add r12, r15, #0x20000` ; `ldr r15, [r12, #332]!` → GOT[3] `0x40f14` |
| GOT initial contents | GOT[0..2] = 0 (`dl_runtime_resolve` slot `0x40f10` = 0); GOT[3..] = `0x20da0` (PLT0) |
| PLT0 | `0x20da0`: push lr ; `add r14, r15, #0x20000` ; `ldr r15, [r14, #356]!` → `[0x40f10]` = **0** |

⇒ first PLT call → PLT1 → PLT0 → `pc = 0`: **fault PC `0x00000000`**,
`lr = 0x000208f4`, stack = original sp − 4. This is a named fault with full
provenance; a runtime backtrace is impossible by construction (the crash
handler is itself a preload, and the loader that would map it never ran).

Runtime confirmation (run1, same `--helper-preload /tmp/nac/libNacCrash.so
--helper-ld-debug libs` as every other run):

* no `NAC_RT_CRASH_HANDLER_ARMED` line (its ctor never ran),
* no `LD_DEBUG` output at all (the loader never ran),
* the shell prints `Segmentation fault` — i.e. real signal death, not the
  handler's `_exit(128+sig)`,
* `NAC_SWL_ENTRY_END helper_rc=139 mount_ro=1`.

**Fix (`emulator-rt/guest-src/build_swl_validate_probe.sh`):** link with
`--dynamic-linker /lib/ld-linux-armhf.so.3` (the interpreter `hello` and the
tile helpers already carry). A regression test parses `PT_INTERP` from the
tracked helper so this cannot silently regress.

## 2. After the fix: dlopen dependency read (the requested `ldd`)

Run2 (`rt.cpio.gz` `c2e335fc…`, helper `df54fde7…`, `LD_DEBUG=libs` from the
helper) shows the helper starting normally and `libswlprodext.so`'s whole
`DT_NEEDED` chain resolving from the chroot rootfs:

`libsecuUtils.so`, `libcurl.so.5`, `libpersistence_client_library.so.7`,
`libglib-2.0`, `libgio-2.0`, `libcrypto.so.1.0.0`, `libPkiHelper.so`,
`libSystemConfiguration.so`, `libstdc++.so.6`, `libm`, `libssl.so.1.0.0`,
`libarchive.so.12`, `libz`, `libpers_common.so.2`, `libssw_pers_cache_access.so.1`,
`libgobject-2.0`, `libgthread-2.0`, `libffi`, `libgmodule-2.0`, `libresolv`,
`libxml2`, `libsqlite3` (plus `libdlt`, `librt`, `libpthread`, `libgcc_s` loaded
at the top).

The only unresolved symbol was **`SwlCtx`**:

```
NAC_SWL_HELPER_DLOPEN path=/usr/lib/libswlprodext.so ok=0 err=/usr/lib/libswlprodext.so: undefined symbol: SwlCtx
```

**What `SwlCtx` is** (static): `swl-manager` exports it as a dynsym OBJECT,
20 bytes, value `0xaaa90`; `libswlprodext.so` has it undefined. In
`decomp/libswlprodext.c` every reference is
`dlt_user_log_write_start(&SwlCtx, …)`; `decomp/swl-manager.c:66` registers it
`dlt_register_context(SwlCtx, …, "SwLoading context")`. It is the **DLT logging
context of the daemon**, never verifier state.

**Stand-in (helper source, labelled):** the helper now defines
`unsigned char SwlCtx[20]` (zeroed = unregistered context) and links
`--export-dynamic`. Consequence: DLT detail rows stay invisible in this helper
exactly as before; the verifier's own logic is untouched. This is an
emulator-side shim (GOALS §5 rule 5), opt-in at lane level (only the SWL probe
runs this helper), not stock context.

## 3. Run3: the verifier is reached for the first time

Run3 (`rt.cpio.gz` `b4d0f1c5…`, helper `a1ab93d8…`, evidence
`evidence/wave5-swl-retry4d-2026-12-09/run3-console-verifier-reached.log`):

```
NAC_SWL_HELPER_DLOPEN path=/usr/lib/libswlprodext.so ok=1 err=none
NAC_SWL_HELPER_DLSYM name=SwlProdValidateMedia ok=1 err=none
NAC_SWL_HELPER_CALL_BEGIN index=1
[  534.788021]~DLT~ 1238~WARNING  ~No application registered while trying to register ContextID  52C!
[  536.618021]~DLT~ 1238~WARNING  ~No application registered while trying to register ContextID  529!
pExt: CN (expected:(null)) validation status=0
pExt: MediaHeader processing status = 0
NAC_SWL_HELPER_CALL index=1 rc=0 rc_hex=0x00000000 ok=0
```

The stock verifier ran and returned 0 (failure), no crash, no fault PC. The
one visible stock branch line is row-7-shaped (`CN (expected:(null))
validation status=0`): the pre-CMS CN check rejected, with the **expected CN
string NULL**. Rows 1–11 are DLT macros and remain invisible in this process
(`NAC_SWL_HELPER_DLT state=not-open`), so this is **no-claim for U7**, not a
package verdict.

Readout (`run3-readout.txt`): `ACCEPT none class=inconclusive
id=call-made-no-marker`.

## 4. Harness defect found (not fixed here)

`tools/swl_validate_readout.py` scans stock text only **after**
`NAC_SWL_HELPER_BUILD_END` (`classify()` slices `data[m.end():…]`). In practice
the stock `pExt:` lines are flushed **before** that marker: the helper's
`fflush` after the `NAC_SWL_HELPER_CALL` printf flushes the verifier's buffered
text first. The row-7-shaped line is therefore never classified
(`ladder=none`). Next discriminator: scan the `CALL_BEGIN … BUILD_END` span as
well, fail-closed, with a test built from this console.

## 5. Environment (all runs)

* Slot 7, gate-held; `NAC_RT_STREAM_PARK=0`, `NAC_RT_SMP=1`, `NAC_RT_MEM=1G`,
  `NAC_RT_DLT=1`, `NAC_RT_EXTRA_SD=<swl-pkg.ext4>`, `NAC_PROFILE_DET=1`.
* Transport image `swl-pkg.ext4` sha256
  `436fec08148c5a831dc31b320bc1f00d10071962a796db371cc0ad2c06053ccb`
  (9,339,666,432 B, `-O ^metadata_csum,^64bit,^large_dir` for the shipped 3.10
  ext4). Guest: `[sda] 9.33 GB`, `Write Protect is on`, ext4 mounted **ro**,
  `MediaVersion.ini bytes=4524 sha256=ad322b19…` (matches the card).
* B15 confirmed effective in this branch: `NAC_RT_PROFILE_MOCK_DET det=1
  single_client=1` in the console (not `det=0`), and
  `tools/swl_validate_session2.py` keeps `BARE_GUEST_ENV` with
  `NAC_PROFILE_DET`.
* No QEMU or slot lock left by this lane (gate released after each run).

## 6. What changed (this branch only)

1. `swl-probe.sh`: opt-in `NAC_SWL_HELPER_PRELOAD` / `NAC_SWL_HELPER_LD_DEBUG`
   applied to the helper process only; a requested-but-missing preload path
   fails closed (`helper_preload_missing`) before the verifier is called.
2. `tools/swl_validate_session2.py`: forwards both as extra mailbox
   assignments (`--helper-preload`, `--helper-ld-debug`); default text
   unchanged.
3. `emulator-rt/guest-src/build_swl_validate_probe.sh`: `--dynamic-linker`
   (the actual fault fix) + `--export-dynamic`.
4. `emulator-rt/guest-src/nac_swl_validate_probe.c`: labelled 20-byte `SwlCtx`
   DLT-context stand-in.
5. `tests/test_swl_session_extra_cmd.py`: PT_INTERP regression, preload
   opt-in/default tests.

## 7. Next discriminators

1. **Why `CN (expected:(null))`** — the expected-CN source is empty; find what
   should fill it (`dlsGetCodeSigningCertAndCA`, `0x173c4`) before touching the
   package. This is the first visible stock branch.
2. Readout span fix (§4) so the row-7-shaped line classifies.
3. DLT detail visibility for rows 1–11 (register a real DLT context in the
   helper, or capture via `dlt-receive`) if U7 must be read from DLT rows
   rather than the UART ones.

**Not a P2(a) pass under any outcome** (no PSA anchor, broken official
signature). `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.
