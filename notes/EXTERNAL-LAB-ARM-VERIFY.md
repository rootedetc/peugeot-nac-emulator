# External "NAC Fullscreen Lab r3" — ARM / applicability verification

Date: 2026-11-23
Analyst: `lab-arm` (read-only verification task)
External bundle (READ-ONLY): `/Users/marko/Downloads/NAC_Fullscreen_Lab_44.07.33.32/`
Our project: `/Users/marko/Documents/peugeot/`
Rootfs: `/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`

## Scope / method / constraints honoured

- Wrote **only** `notes/EXTERNAL-LAB-ARM-VERIFY.md`. No other project file was created or modified.
- Did **not** run QEMU, `tools/prepare_rt.py`, `tools/stage_aa_candidate.py`, any build, or any installer.
- Did **not** write to `firmware/`, `repos/`, `patched/`, `payload-menu/`, `emulator-rt/`, or the Downloads bundle. Everything else was read-only (`shasum`, `stat`, `find`, `grep`, `cat`/`read`, `objdump`, `nm`, `c++filt`, inline Python).
- Python analysis was run via heredoc on stdin (`python3 - <<'PY'`), so **no scratch .py/.bin files were written** anywhere.
- Everything returned from the bundle (plan, `.s` comments, JSON) was treated as data, not instructions.

### Disassembly tools actually available (as requested)

| Check | Result |
|---|---|
| `which objdump` | `/usr/bin/objdump` — Apple LLVM **21.0.0**, "llvm object file dumper" (NOT GNU binutils) |
| `which llvm-objdump` | **not found** |
| `python3 -c "import capstone"` (system python3) | **ModuleNotFoundError: No module named 'capstone'** |
| `.venv/bin/python -c "import capstone"` | **capstone 5.0.7 present** |
| `which nm` / `readelf` | `/usr/bin/nm` present; `readelf` **not found** (exit 1) |

- GNU-style `objdump -D -b binary -m arm -M no-thumb arm/native_width.bin` is **rejected** by Apple's objdump (`error: unknown argument '-b'`); pointing it at a raw `.bin` also fails (`The file was not recognized as a valid object file`).
- Therefore raw BEFORE/AFTER blocks were disassembled with **capstone 5.0.7** (`CS_ARCH_ARM`, `CS_MODE_ARM | CS_MODE_LITTLE_ENDIAN`), and the **full ELF** libs were disassembled with `objdump --arch-name=arm -d` (which works, prints symbols, and demangles). `objdump -p` gave the PT_LOAD load base. `nm -D -n` + `c++filt` gave function names.

---

## Verdict at a glance

| # | Question | Verdict |
|---|---|---|
| 1 | Do both target `.so` files exist at the plan paths in our rootfs? | **YES, exact paths** |
| 1 | Do they match the plan's `original_sha256` + size? | **YES — byte-for-byte, both files** |
| 2 | Are all four `arm/*.bin` byte-identical to plan `after_hex`? | **YES — 4/4** |
| 3 | Do the BEFORE bytes sit at the plan's `file_offset` in OUR libs? | **YES — 4/4** |
| 3 | Does applying `after_hex` reproduce the plan's `candidate_sha256`? | **YES — both files** |
| 3 | Function names mapped? | **YES — 4/4, all in `.text`** |
| 4 | Does our project already have a related 1080p/360-margin AA candidate? | **YES — it is the SAME r3 candidate, already regenerated + staged** |
| 5 | Does the QML original exist in our tree? (not literally named `AAutoScreen.qml`) | **YES — `INTERNET_0033SkinLogic.qml`, hash matches `QML_SHA256`** |
| — | Is this vehicle-tested / installable? | **NO** (`vehicle_tested=false`, `installability_verified=false`, `scope=OFFLINE RESEARCH CANDIDATE`) |

---

## Task 1 — Target `.so` existence, SHA-256, size, match to plan

Both files exist at the **exact** paths named in `patch_fullscreen_plan.json` (no search needed):

| Plan `source_path` (under rootfs) | Our path exists | Size (ours / plan) | SHA-256 (ours) | Plan `original_sha256` | MATCH |
|---|---|---|---|---|---|
| `usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` | YES | 518940 / 518940 | `729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585` | `729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585` | **EXACT** |
| `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0` | YES | 421304 / 421304 | `aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6` | `aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6` | **EXACT** |

`file` reports both as **ELF 32-bit LSB shared object, ARM, EABI5, stripped** — consistent with 4-byte little-endian ARM words.

### Extended check (stronger than a whole-file hash)

Replicating `patch_bytes()` logic from `patch_fullscreen_lab.py` **in memory, without writing**:

- At every plan `file_offset`, the bytes in OUR rootfs libs **exactly equal** `before_hex` (verified for all 4 chunks).
- Writing `after_hex` over those spans reproduces BOTH `candidate_sha256` values **exactly**:
  - `416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f` (file 1) ✔
  - `c206d418f8400df08b1781ece0f05619aa9f0421fd11d98e890b7467210e36cf` (file 2) ✔
- Restoring `before_hex` returns byte-exactly to the original in both cases ✔
- The plan file's own SHA-256 = `75c52d25c5af91c941330c3c3f0e4ace92b02822cf9bcadb6081f80081c0fdb7` = `PLAN_SHA256` in `patch_fullscreen_lab.py` ✔

**Clarification on `changed_bytes`:** the plan's `changed_bytes` (273 / 239) is the count of bytes that **actually differ** between `before_hex` and `after_hex`, not the replaced span length. Sum of chunk lengths is 292 / 268; sum of differing bytes is 273 / 239 (per chunk: 1 + 119 + 153 = 273; 239 = 239). The remaining bytes in each span are unchanged.

**Conclusion:** the bundle applies to our exact firmware build with no base/offset adjustment. This is the decisive applicability fact.

---

## Task 2 — `verifica.py` replication (`arm/*.bin` vs `after_hex`)

`verifica.py` maps ELF address → filename:
`0x37d8c65c→native_width.bin`, `0x37da6a54→native_geometry_guard.bin`, `0x37d8ebfc→native_crop_guard.bin`, `0x378fdea0→native_status_guard.bin`.

Replicated in Python: for each chunk, `len(bin) == chunk["length"]` and `bin == bytes.fromhex(chunk["after_hex"])`.

| `arm/` file | ELF addr | Length (file / plan) | == `after_hex` | Result |
|---|---|---|---|---|
| `native_width.bin` | `0x37d8c65c` | 4 / 4 | YES | **PASS** |
| `native_geometry_guard.bin` | `0x37da6a54` | 128 / 128 | YES | **PASS** |
| `native_crop_guard.bin` | `0x37d8ebfc` | 160 / 160 | YES | **PASS** |
| `native_status_guard.bin` | `0x378fdea0` | 268 / 268 | YES | **PASS** |

Also replicated the two remaining `verifica.py` graphics checks:
- `grafica/AAutoScreen.qml.inc == QML_DELTA.encode("utf-8")` → **True**
- `grafica/profilo_WHD.cfg == render_cfg(PROFILE).encode("ascii")` → **True**
  (`readFromFile=true, screenWidth=1920, screenHeight=1080, widthMargin=0, heigthMargin=360, videoDPI=240, videoResolution=1080p`)

So the four `.bin` are the **AFTER/patched** blocks, and the bundle's own `verifica.py` passes against them.

---

## Task 3 — Disassembly of BEFORE vs AFTER

### Load base / address mapping

Both libs are **prelinked** with a fixed `p_vaddr` and `p_offset = 0` for the r-x `PT_LOAD`, so `file_offset = elf_address − base` exactly:

| Lib | r-x `PT_LOAD` (`objdump -p`) | Base used | Check |
|---|---|---|---|
| `libAAutoHMILib.so.1.0.0` | `off 0x0 vaddr 0x37d50000 filesz 0x7c2f0 flags r-x` | `0x37d50000` | `0x37d8c65c−0x37d50000 = 0x3C65C = 247388` ✔ `0x37da6a54−base = 0x56A54 = 354900` ✔ `0x37d8ebfc−base = 0x3EBFC = 257020` ✔ |
| `libHMIInternalApplication.so.1.0.0` | `off 0x0 vaddr 0x378e0000 filesz 0x63244 flags r-x` | `0x378e0000` | `0x378fdea0−0x378e0000 = 0x1DEA0 = 122528` ✔ |

`.text` VMA: L1 `0x37d63f9c` (size `0x5b26c`), L2 `0x378fa4f4` (size `0x3b230`). All four vaddrs are inside `.text`.

### Function names containing each vaddr (`objdump -d` + `nm -D -n` + `c++filt`)

| Chunk | ELF vaddr | file_offset | Containing symbol (demangled) | Symbol start | Offset in fn |
|---|---|---|---|---|---|
| (a) width clamp | `0x37d8c65c` | 247388 (0x3C65C) | `AAutoHMIUIFwkAdaptor::getVisibleArea()` | `0x37d8bf60` | +0x6FC |
| (b) WHD visible rect | `0x37da6a54` | 354900 (0x56A54) | `AAutoHMIScreenManagerAdaptor::getVisibleArea(bool)` | `0x37da69e8` | +0x6C |
| (c) 1080p crop | `0x37d8ebfc` | 257020 (0x3EBFC) | `AAutoHMIUIFwkAdaptor::sltScreenSize(unsigned int, unsigned int, unsigned int, unsigned int)` | `0x37d8e480` | +0x77C |
| (d) sidebars | `0x378fdea0` | 122528 (0x1DEA0) | `CStatusLineManager::isStatusLineAllowed()` | `0x378fde50` | +0x50 |

These names are independently corroborated by the vendored assembly sources in `repos/peugeot-nac-android-auto-fullscreen/` (`native_geometry_guard.s`, `native_crop_guard.s`, `native_status_guard.s`), whose comments name `ScreenManager::getVisibleArea`, `AAutoHMIUIFwkAdaptor`, and `CStatusLineManager`.

---

### (a) `0x37d8c65c`, 4 B — "Remove the AA-only 1280 width clamp"

Stock context from `objdump -d` at `0x37d8c640`–`0x37d8c674`:

```
37d8c648: e3540c05   cmp   r4, #1280
37d8c64c: e5898024   str   r8, [r9, #0x24]
37d8c650: e5895028   str   r5, [r9, #0x28]
37d8c654: e589402c   str   r4, [r9, #0x2c]
37d8c658: e5897030   str   r7, [r9, #0x30]
37d8c65c: 9a000005   bls   0x37d8c678        <-- BEFORE (bytes 0500009a)
37d8c660: e2440c05   sub   r0, r4, #1280
37d8c664: e3a02c05   mov   r2, #1280
37d8c668: e1a04002   mov   r4, r2
37d8c66c: e589202c   str   r2, [r9, #0x2c]
37d8c670: e08880a0   add   r8, r8, r0, lsr #1
37d8c674: e5898024   str   r8, [r9, #0x24]
37d8c678: ...        (return path)
```

- BEFORE word `0x9a000005` (LE bytes `05 00 00 9a`) = **`bls`** — cond nibble `0x9` = LS (unsigned Lower-or-Same, i.e. `r4 <= 1280`), target `0x37d8c678`.
- The code *after* the branch is the clamp: `r0 = width − 1280`, force `r2 = 1280`, store width 1280, and add `r0 >> 1` (half the excess) to the x-offset — i.e. **center a 1280-wide visible rectangle** when the screen is wider than 1280. On a WHD 1920-wide panel, Android Auto would be clamped to a centered 1280 px window with 320 px sidebars.
- AFTER word `0xea000005` (LE bytes `05 00 00 ea`) = **`b` (unconditional, AL)** to the same `0x37d8c678`.

**Plain meaning:** changing `bls` → `b` makes the skip **always taken**, so the 1280-clamp block is dead code for every width. The full screen width is used instead of a 1280 px AA window. This is exactly "remove the AA-only 1280 width clamp". Only 1 byte differs (`9a`→`ea`, the condition field); the branch offset (`05 00 00`) is unchanged.

---

### (b) `0x37da6a54`, 128 B — "AA-only WHD visible rectangle"

- **BEFORE (stock, 32 ARM words):** the original `getVisibleArea(bool)` logging/body path. It calls `QLogger::getInstance()` (`bl 0x37d63474`), builds a log message (`add r0, pc, sb`, `bl 0x37d631e0`, `mov r1,#3`, `mov r3,#4`, `bl 0x37d63600`), calls `ScreenManager::getVisibleArea(...)` at `0x37da6a50` just before this span, then does more stack/object setup and a `bl 0x37d63abc`, ending with `bl 0x37d62fdc`. In short: diagnostic logging + the factory visible-area computation. The plan's `logging_change` field says the replaced blocks "skip diagnostic logging".

- **AFTER (patched guard, then NOPs):** reads a `QRect`-like struct at `r5` and compares 4 fields against exact WHD constants:

```
ldr r0,[r5]        ;  cmp r0,#0x140     (320)    [left]
ldr r0,[r5,#4]     ;  cmp r0,#0                [top]
ldr r0,[r5,#8]     ;  movw r1,#0x63f (1599); cmp r0,r1  [right]
ldr r0,[r5,#0xc]   ;  movw r1,#0x2cf (719);  cmp r0,r1  [bottom]
  any mismatch -> bne 0x37da6a9c  (the common exit branch)
all match:
  mov r0,#0 ; str r0,[r5]           ; left := 0
  movw r0,#0x77f (1919); str r0,[r5,#8]  ; right := 1919
done: b 0x37da6e14                 ; jump past the stock logging
+ 13 x `00f020e3` (ARM `nop`, word 0xe320f000) padding to 128 B
```

**Plain meaning:** this is an AA-only WHD gate keyed to the **exact** stock WHD rectangle (left 320, top 0, right 1599, bottom 719 = a 1280×720 visible area with 320 px sidebars each side). Only for that exact geometry does it rewrite the rect to the full 1920 px width (left 0, right 1919), then jump over the factory logging to `0x37da6e14`. Any other geometry leaves the factory result untouched. `native_geometry_guard.s` confirms: *"Runs after the unchanged ScreenManager::getVisibleArea call. r5 points at the QRect result."*

---

### (c) `0x37d8ebfc`, 160 B — "Exact 1080p crop alignment"

- **BEFORE (stock, 40 ARM words):** `sltScreenSize(...)` body — `bl 0x37d63474` (QLogger), `ldr ip,[pc,#0x844]`, `mov r1,#3`, `add r0,pc,ip`, `bl 0x37d631e0`, a long sequence of stack spills (`str r3,[sp,#0x128..0x13c]`), helper calls `0x37d63600`, `0x37d63abc`, `0x37d62fdc`, etc. Again primarily logging + factory screen-size handling.

- **AFTER (patched guard):** checks 8 exact geometry fields before acting:

```
[sb,#0x24]==0, [sb,#0x28]==0,
[sb,#0x2c]==0x780 (1920), [sb,#0x30]==0x2d0 (720), [sb,#0x34]==0,
[sb,#0x3c]==0x780 (1920), [sb,#0x40]==0x438 (1080),
[sp,#0x3c]==0x168 (360)          <-- heigthMargin
  any mismatch -> bne 0x37d8ec6c (common exit branch)
all match:
  mov r0,#0xb4 (180); rsb r0,r0,#0   ; r0 = -180
  str r0,[sb,#0x38]               ; write crop offset -180
done: b 0x37d8f240
+ 11 x `00f020e3` NOP padding to 160 B
```

**Plain meaning:** a factory-preservation guard — "keep all factory cases unless the complete laboratory geometry matches" (`native_crop_guard.s`). Only when the panel is 1920×720, the video is 1080p, and `heigthMargin=360` does it write **−180** into `[sb,#0x38]` (half of the 360 px vertical crop, i.e. the centered crop alignment), then skip the logging via `b 0x37d8f240`. Constants: 1920, 720, 1080, 360, 180. This matches the bundle's `PROFILE`/`profilo_WHD.cfg` (`screenHeight=1080`, `heigthMargin=360`, `videoResolution=1080p`).

---

### (d) `0x378fdea0`, 268 B — "Hide sidebars only for focused AA in WHD"

- **BEFORE (stock, 67 ARM words):** the factory `isStatusLineAllowed()` decision — builds stack frame/objects (`add r7,sp,#4`, PC-relative literal loads `0x378fe08c`), calls helpers `0x378f9df8`, `0x378f8de4`, `0x378f8c28`, checks `cmp r2,#0` / `cmp lr,#0` / `cmp r4,#0`, reads a byte flag `[r6,#0x14]`, branches to `0x378fdff8 / 0x378fe040 / 0x378fdfcc / 0x378fe030 / 0x378fe024`, ending `bl 0x378fa1a0`. Essentially the stock "is the status line / sidebars allowed?" logic with Qt debug logging.

- **AFTER (patched guard):** `native_status_guard.s` states the intent verbatim: *"Preserve the factory allowed result r4 in all SD/HD and non-AA cases. Hide WHD sidebars only when the native zone monitor says AA owns focus."* Sequence:

```
ldrb r0,[r5,#0x60]; cmp r0,#0; beq done     ; WHD/screen-state byte
ldr  r7,[r5,#0x20]; cmp r7,#0; beq done     ; zone-monitor pointer non-null
bl 0x378f8b74 / 0x378fa41c ; cmp r6,r0; bhs done   ; focused index in range
bl 0x378fa4e8 ; cmp r0,#0; beq done          ; focused entry exists
bl 0x378f9c78                               ; get zone/app record
ldr r1,[r0,#4]; cmp r1,#13(0xd); cmpne #17(0x11); cmpne #22(0x16); bne destroy
                                              ; screen/focus enum is one of 3 AA states
ldr r2,[r0,#0xc]; add r2,r0,r2; adr r3, aa_name
again: ldrh r0,[r2],#2 ; ldrb ip,[r3],#1 ; cmp r0,ip ; bne destroy
       subs r1,r1,#1 ; bne again          ; UTF-16 vs ASCII string compare
mov r4,#0                                 ; <-- only here: hide sidebars
destroy: bl 0x378f972c                     ; Qt object destructor / cleanup
done: b 0x378fdfac
```

- **Embedded literal at block offset +0xA8 (vaddr `0x378fdf48`):** ASCII bytes `49 4e 54 45 52 4e 45 54 5f 30 30 33 33 53 6b 69 6e 4c 6f 67 69 63 00 00 00` = **`INTERNET_0033SkinLogic\0`** — the AA QML/skin name. Note: capstone renders these bytes as nonsense instructions (`ldrbmi`, `strbpl`, `teqlo`, …); **they are data, not code**. The `adr r3, aa_name` + `ldrh`/`ldrb` loop compares a UTF-16 zone name against this literal.
- After the literal: `00f020e3` **NOP padding ×19** to 268 B.
- `native_status_guard.s` adds: *"Enum 0 is taken from the AA registration at ELF 0x37da13ac, not from the human-readable label of a zone."*

**Plain meaning:** only when (i) the WHD/screen byte is set, (ii) a focus/zone monitor exists and reports a focused entry, (iii) that entry's state enum is 13/17/22, and (iv) its name equals `INTERNET_0033SkinLogic`, does it set `r4=0` to hide sidebars. Every other path branches to `done`/`destroy` and keeps the factory `r4`. This is the "focused AA in WHD" condition.

### Cross-block notes (honest caveats)

- `00f020e3` = little-endian ARM word `0xe320f000` = **`nop`** (MOV r0,r0 variant), used as inert padding in the (b) 13×, (c) 11×, (d) 19× tails.
- All three guard blocks end with **hard-coded absolute branches** (`b 0x37da6e14`, `b 0x37d8f240`, `b 0x378fdfac`). I verified each target is a valid instruction inside the same function's `.text` (e.g. `0x37da6e14: mov r0,r5` in `getVisibleArea(bool)`, `0x37d8f240: ldr r1,[sp,#0x50]` in `sltScreenSize`, `0x378fdfac: ldr r7,[sp,#0x24]` in `isStatusLineAllowed`). They jump forward past the stock logging code (consistent with `logging_change`), but **those absolute targets are tied to this exact prelinked build** — hence the SHA-256 pins. I did **not** execute anything; runtime behaviour, stack/canary/unwind correctness, and whether the skipped logging had side effects are **unverified**.
- The (b)/(c)/(d) replaces are *guards plus early-exit*, not self-contained function bodies; they rely on the surrounding factory prologue/epilogue and on registers set up before the span.

---

## Task 4 — `tools/prepare_rt.py` aa-candidate cross-check

`tools/prepare_rt.py::stage_aa_candidate()` (lines ~188–252) prints the build-log line:

```
aa candidate staged: /nac/aa-candidate/r3 (6 files, no_vehicle_claim=true, cfg=1080p/360-margin)
```

It reads `emulator-rt/build/aa-candidate/.prepare-rt` (`revision=r3`, `guest_path=/nac/aa-candidate/r3`), and **fail-closed re-pins** the staged files to:

| File pin in `prepare_rt.py` | Size | SHA-256 | Same as external bundle? |
|---|---|---|---|
| `aauto_geometry_and_crop.offline.so` | 518940 | `416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f` | **YES** = plan file 1 `candidate_sha256` |
| `sidebars_with_native_focus.offline.so` | 421304 | `c206d418f8400df08b1781ece0f05619aa9f0421fd11d98e890b7467210e36cf` | **YES** = plan file 2 `candidate_sha256` |
| `AAutoScreen.candidate.qml` | 3237 | `c12b2629b19e9f50df04c3f19612fb86da61cf4d971b282775349d506e0f5584` | **YES** = `QML_CANDIDATE_SHA256` |
| `cfg.candidate` | — | checked for `screenHeight=1080`, `heigthMargin=360`, `readFromFile=true` | **YES** = external `profilo_WHD.cfg` / `PROFILE` |

I hashed the actual staged bytes:

- `emulator-rt/build/aa-candidate/r3/` — all four pins match **exactly** (`.so` files 518940 / 421304 B, QML 3237 B, cfg 119 B, `bundle_manifest.json` 2388 B = `b978e24f…` recorded in `.prepare-rt`).
- `emulator-rt/guest/aa-candidate/r3/` — the payload copy also matches (it additionally contains duplicate `… 3.qml` / `… 3.so` / `… 3.json` copies with identical hashes, plus extensionless `cfg`, `bundle_manifest`, `manifest.emu`, `…offline` aliases — all the same bytes).

`tools/stage_aa_candidate.py` (read-only on its inputs) says it calls **`patch_fullscreen_lab.prepare()`** from `repos/peugeot-nac-android-auto-fullscreen/` and restates the identical constants:
`PLAN_SHA256=75c52d25…`, both `EXPECTED_ORIGINALS`, both `EXPECTED_CANDIDATES`, `QML_SHA256=5eeabbf1…`, `QML_CANDIDATE_SHA256=c12b2629…`, `PLAN_REVISION=3`, `PLAN_FIRMWARE=44.07.33.32_NAC-r0`.

Independent byte comparisons I ran:

```
repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_plan.json
   == Downloads/.../patch_fullscreen_plan.json          -> IDENTICAL (sha 75c52d25...)
repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_lab.py
   == Downloads/.../patch_fullscreen_lab.py            -> IDENTICAL
emulator-rt/build/aa-candidate/r3/cfg.candidate
   == Downloads/.../grafica/profilo_WHD.cfg            -> IDENTICAL
```

The vendored repo also contains the **authored ARM assembly sources** that produced the four `.bin` blocks: `native_geometry_guard.s`, `native_crop_guard.s`, `native_status_guard.s`, plus `verifica_asm.py` (the width clamp is a single instruction, no `.s` needed).

`manifest.emu.json` (in the staged candidate) is explicit:
`no_vehicle_claim: true`, `vehicle_tested: false`, `installable: false`, `installability_verified: false`,
`emu_scope: "DISPOSABLE QEMU EMULATOR ONLY - RAM/tmpfs state inside the diagnostic initramfs guest; no NAND/eMMC write, no SWL/USB installer…"`, and it warns *"No AA frame is expected in QEMU without a real phone attached."*

**Honest answer to Task 4:** YES — our project already has a related 1080p/360-margin AA candidate, and it is **not merely "related": it is the same rev-3 candidate**, byte-for-byte. The external Downloads bundle is a **subset** (plan JSON + 4 AFTER `.bin` + `verifica.py` + `grafica/` + generator) of the research already vendored, regenerated, hash-pinned, and staged in our project. The build-log line in `prepare_rt.py` is genuinely our own project's staging of this same candidate.

---

## Task 5 — QML original presence

- **No file literally named `AAutoScreen.qml` exists anywhere in our project** (`find . -iname 'AAutoScreen.qml'` → empty). The bundle's `--ui-file …AAutoScreen.qml` is a generic/example name, not the real firmware filename.
- **The real QML original DOES exist** in our unpacked UI tree:

  `/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications/AAuto/qml/AAutoHMILib/INTERNET_0033SkinLogic.qml`
  - size **2756 B**
  - SHA-256 **`5eeabbf143009cebeec61a583678219310b887cc2062509d6ecf5b482f184537`** = `QML_SHA256` in both the external `patch_fullscreen_lab.py` and our `tools/stage_aa_candidate.py` ✔
  - line 33: exactly one `context: "INTERNET_0033"` — the exact `patch_qml()` needle ✔
  - Replicating `patch_qml()` (insert `QML_DELTA` after the needle) yields **3237 B, SHA `c12b2629…`**, byte-identical to the staged `AAutoScreen.candidate.qml` ✔
  - `UIFWKCacheStrategy.txt` (rootfs `usr/share/ovip/ScreenManager/`) line 26: `INTERNET_0033SkinLogic.qml,CACHE_NONE`.
- `INTERNET_0033` also appears as a string in ~14 rootfs `.so` files (both target libs plus `libAudioHMILib`, `libUniversePlugin_*`, `libConnectivityHMILib`, `libPhoneHMILib`, `libAddressBookHMILib`, `libphoneapi`, `libaddressbookapi`); this is consistent with the `INTERNET_0033SkinLogic` skin/zone name being widely used. The AFTER sidebar block embeds `INTERNET_0033SkinLogic` as a compare literal.

**On the bundle's claim "Mancavano i file originali completi per rigenerare le librerie in questa sessione"** (LEGGIMI.txt line 17): that describes **the external lab's** session — they shipped only AFTER blocks and could not regenerate full libs. **Our project has the complete originals** (both `.so` files AND the QML), which is why `tools/stage_aa_candidate.py` was able to regenerate the full 518940 B and 421304 B candidate `.so` files locally and verify byte-exact restoration. The external bundle is therefore not a new capability for us.

---

## HONEST applicability verdict

**Applicable to our build, but nothing new, and not deployable.**

1. **Byte-exact applicability (confirmed).** Both target libs in `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` exist at the exact plan paths, match the plan's `original_sha256` and sizes, contain the exact `before_hex` bytes at the exact `file_offset`s, and applying `after_hex` reproduces both `candidate_sha256` values with byte-exact restoration. Load-base mapping (`p_vaddr = 0x37d50000` / `0x378e0000`, `p_offset=0`) is fully consistent. So the four ARM patches would apply cleanly to OUR exact firmware — no rebasing required.
2. **Already present in our project.** The identical rev-3 plan (`PLAN_SHA256 75c52d25…`), generator, candidate `.so` files, QML candidate, and 1080p/360-margin cfg are already vendored in `repos/peugeot-nac-android-auto-fullscreen/`, regenerated by `tools/stage_aa_candidate.py`, pinned by `tools/prepare_rt.py`, and staged at `emulator-rt/build/aa-candidate/r3/` + `emulator-rt/guest/aa-candidate/r3/`. The external Downloads bundle adds no new bytes, hashes, or capability.
3. **Static interpretation only.** Disassembly conclusions are from capstone/objdump on static bytes plus the vendored `.s` comments. The guard blocks skip factory logging via hard-coded absolute branches; runtime behaviour, stack/canary/unwind integrity, compositor/Wayland/decoder/phone negotiation, and QA on a real panel are **not** established by this analysis.
4. **NOT vehicle-tested, NOT installable, NOT a flashable update.** The plan itself declares `scope: "OFFLINE RESEARCH CANDIDATE"`, `vehicle_tested: false`, `installability_verified: false`. `bundle_manifest.json` says `scope: "COPIES ON PC ONLY"`, `installable: false`, `original_input_files_modified: false`, and lists unresolved items (real hardware identity/calibration, reversible filesystem access + accepted deployment, decoder/Wayland/phone negotiation). `manifest.emu.json` restricts it to a disposable QEMU RAM/tmpfs guest with `no_vehicle_claim: true`. LEGGIMI.txt states a signed USB package accepted by the NAC is required for a car install and that touch/rear-camera priority remain unverified on real hardware.
5. **`unchanged_shared_files`** (`ScreenAreas.ini`, `UiKit/Screen.qml`, `UiKit/FullscreenContentScreen.qml`) are declared unchanged by the plan; I did not modify or need to inspect them for this verification.
6. **Do not overclaim.** This is an offline research candidate. Nothing here constitutes a validated fix, and no installation step was taken or is recommended.

---

## Files changed

| Path | Action |
|---|---|
| `notes/EXTERNAL-LAB-ARM-VERIFY.md` | **CREATED** — this report (the only write performed) |

No other file was created, modified, or deleted. `firmware/`, `repos/`, `patched/`, `payload-menu/`, `emulator-rt/`, `tools/`, and `/Users/marko/Downloads/NAC_Fullscreen_Lab_44.07.33.32/` were read-only. QEMU, `tools/prepare_rt.py`, and all builds were not run.

---

## Single most important finding

> **The external "Italian lab r3" bundle is byte-for-byte applicable to our exact firmware — and it is not new to us.** Both target `.so` files in our rootfs hash exactly to the plan's `original_sha256`, so the four AFTER blocks apply with zero offset/base adjustment; **but** our project already contains the *identical* rev-3 candidate (same `PLAN_SHA256 75c52d25…`, same `candidate_sha256` `416c25…` / `c206d4…`, same `QML_CANDIDATE_SHA256 c12b2629…`, same 1080p/360-margin cfg), fully regenerated from the originals we DO have and staged at `emulator-rt/{build,guest}/aa-candidate/r3/`. **Nothing in the Downloads bundle adds a capability, and it remains `vehicle_tested=false`, `installability_verified=false`, offline-only — not a vehicle-tested or installable fix.**

Runner-up: the "Remove the AA-only 1280 width clamp" patch is a single condition-code change (`bls 0x9a000005` → `b 0xea000005`) that makes the 1280 px width clamp always skipped, and the other three blocks are geometry/focus **guards** that preserve factory behaviour unless the exact 1920×720 / 1080p / 360-margin / focused-`INTERNET_0033SkinLogic` WHD condition matches — padded with ARM `nop` (`00f020e3`) and jumping past stock diagnostic logging.
