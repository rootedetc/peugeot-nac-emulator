# HOME closure — offline analysis before m22 (2026-11-29, fleet-home)

`vehicle_tested=false`, `installable=false`. No QEMU was run for this file; every
claim below is a read of the shipped bytes/decompile plus the existing evidence.

Shipped target: `libHMIMasterLib.so` sha256
`0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec`
(44.07.33.32), `libHMIInternalApplication.so` (same tree).

## 1. Why the m21b probe could not answer: the hooks are in the wrong process

`apps-m21b` (evidence `evidence/apps-2026-11-28/apps-m21b`) shows the master
ladder stopping after `trigger_filters`, with **no** `emit_entry`, `emit_words`,
`emit_input_cmd` or `reg_input` line. That absence is not evidence about
dispatch:

- `_ZN14CommandManager19sgnInputCmdReceivedE...` (0x377c382c),
  `_ZN14CommandManager27sltEmitInputCommandReceivedEi` and
  `_ZN9HMIMaster19sltInputCmdReceivedE...` are **signal emitters**
  (`__thiscall CommandManager::sgnInputCmdReceived(...)`, body: `void`).
  Nothing in the shipped master calls them on this path — `triggerFilters`
  reaches the HMI through `connect(&CommandManager::sgnInputCmdReceived, ...)`
  and `triggerFilters` itself calls it only through
  `QMetaObject::activate`-style delivery (0x3775bf00), i.e. the **slot body**,
  not the emitter.
- `sltRegisterInputCommand` lives in the **master**, but the HMI registers its
  carousel line through a different object — `registro` never logged
  `reg_input` either, so the registered line may be in a third place
  (`Launcher::registeredInputEvent`).
- The command the HMI actually receives is
  `CCarouselHandler::sltInputCommandReceived(SOutputLine, SExtraParam)`
  @0x3790ca04, in **HMIInternalApplication**, reached through the
  `QSlotObject` at 0x37911584 — not through any symbol the master shim hooks.

So `m22` with the old probe would have produced the same "nothing" and proved
nothing new. The probe now interposes the HMI-side entry (commit `8685de1`).

## 2. The real dispatch (disassembly, not decomp heuristics)

`CommandManager::triggerFilters` @0x37770b24:

| addr | instruction | meaning |
|---|---|---|
| 0x37770dd8 | `ldr r1,[sl,sb,lsl#2]` | `sl = mCommandLineList->array`, `sb = begin + 1 + i` → the i-th `SCommandLine*` |
| 0x37770ddc | `bl 0x3775b5ac` | **`QString` copy-ctor** → `SCommandLine+0` is a `QString *`, not the vtable header |
| 0x37770e0c | `add r2,r0,#4` | `r2 = *(QList*)this+0xc` (the QList object at `this+0xc`) |
| 0x37770e14 | `ldr ip,[lr,r2,lsl#2]` | `SCommandLine->d` |
| 0x37770e18 | `add r8,ip,#0x20` | `iVar10 = line+0x20` = address of the stored `SOutputLine` |
| 0x37770e2c-0e3c | `... [r7,lr,lsl#2]` | same line again |
| 0x37770e40 | `add sb,sl,#4` | `uVar11 + 4` = address of the stored `SInputLine` |
| 0x37770e58 | `bl 0x3775bf00` | `sgnInputCmdReceived(this, cid, line+0x20, &extra, line+4)` |

So the decomp `piVar13 = (int*)puVar6[iVar10+uVar11+4]` is **the `SCommandLine
object itself**; `*(int*)(*piVar13 + 0xc)` is a slot **inside the
`SInputLine`**, and it is called as `ret = slot(this=piVar13, arg1=line+4,
arg2=line+0x20)`. That signature is exactly a Qt signal connection slot.

`CommandManager::SCommandLine::SCommandLine` @0x377700e4 confirms the layout:

```
+0x00 QString (ClientId)        +0x0c QList<QString> display contexts
+0x04..0x10 SInputLine copy     +0x1c SInputLine+0x18
+0x14 = SInputLine+0x14         +0x20.. SOutputLine copy
```

and the filters agree (`SInputLine` getters are inlined `ldr->ldr` on the same
words):

| method | field read | ctor arg (HMI, `decomp/HMIInternalApplication.c:12931`) |
|---|---|---|
| `getSteeringwheelType` | `+4` | `0xf` |
| `getHnetFlux` | `+8` | `0` |
| `getPressType` | `+0xc` | `0x24` |
| `getDisplayContext` | `+0x10` | `5` |
| `getFaceplateType` | `+0x14` | `0` |
| `getAudioContextType` | `+0x18` | `QList` (empty) |

`SSWFilter::acceptInput` sits in the same library: for `getFaceplateType()==0`
it needs `getPressType()` ∈ {0x1a, 0x1e} (decomp 0x3776e1d0).

## 3. What still gates the show, and why it is not the input code

Every chat-filter registered by the HMI matches on `getSteeringwheelType()==0xf
|| ==value` (`decomp/hmimaster-full.c:26876`), so **0x20 and 0x24 both match**.
Reaching `CCarouselHandler` is therefore not what selects HOME:

```
if (this[0x54] != 0)                         // CCarouselHandler+0x54
    if (SOutputLine::getHmiCommand() == 0x20)
        ScreenManager::requestShow(HMI_2115)  // the counted popup
```

`onEnterUserOnState` @0x3790d2f0 writes `this[0x54] = 1` (lsl#2 of 0x15 at
file offset 0x2d34c), `onEnterVisualOffState` sets 0 (`decomp:12458`), the
constructor sets 0 (`decomp:13410`). The byte itself IS at +0x54; what is still
**unknown** is which member feeds the gate the constructor writes (the
constructor body covering the `+0x54` write was not in the decompile, so the
`strb` instruction was not read back). That unknown is why `m22` logs
`carousel_cmd cmd=.. gate=..` as a labelled guess instead of trusting it.

## 4. Conclusion for m22 (what it can and cannot prove)

- **Proves** (new): whether `sltForceInputNotification(0x20)` — after the HK
  enable — is delivered into the HMI as an `SOutputLine` and with which
  `getHmiCommand()` value, or whether the master-side filter chain still drops
  it (then `carousel_cmd` stays absent and that is the finding).
- **Does not prove** HOME on its own: a `cmd=32 gate=0` line is ambiguous until
  the gate's source field is pinned; the acceptance stays the strictly larger
  counted `MenuPopup_GeneralMenuLogic` requestShow.
- `0x24` remains the documented fallback candidate; `NAC_HOME_CMD_CANDIDATES`
  must become a recognised diag-env name before it can be measured (it is
  currently split from the entry line and never exported).

## 5. Next offline probe if the gate field is the blocker

Read the `CCarouselHandler` constructor: find the `strb`/`str` whose literal
offset is 0x54 inside the constructor range and follow the source member. That
is a disassembly read of the same shipped file — no runtime needed.
