# Nav user-profile lane — offline status (T-NAV-4)

Scope: static/host work only. `vehicle_tested=false`, `installable=false`.
No shipped byte is modified by anything described here.

## Question asked offline

Which shipped unit references `ActiveUserProfileManager`, so the provider can be
placed where the engine actually looks?

## Answer: none at file level — the library is relocation-resolved

| Fact | Value | How |
|---|---|---|
| Standalone service-name literal | `libNavKit.NDS.so` + `0x26023a4` (VA `0x39f723a4`), NUL-terminated, byte before it is `0x00` | byte scan of the whole UBIFS root |
| Files containing it | **only** `usr/lib/navkit/libNavKit.NDS.so` (mangled-name occurrences plus the one standalone literal) | `grep -rla ActiveUserProfileManager <rootfs>` |
| ELF type | `ET_DYN` (`e_type=3`) | ELF header |
| `DT_RELACOUNT` | `0x1a2c0` = 107,200 `R_ARM_RELATIVE` slots | `.dynamic` |
| Word refs to the literal | 0 absolute, 0 base-relative, 0 GOT-delta, 0 literal-pool | array scans + `tools/armdis.py` control test |

**Conclusion.** This library resolves essentially every internal address at load
time (107,200 relative relocations). A reference that only exists after
relocation cannot be found by scanning the file, so "no reference found" is an
artifact of the method — **not** evidence that nothing references the name. My
own control (`malloc`'s PLT stub via `tools/find_plt_callers.py`) resolves
correctly, and the `ldr rX,[pc,#imm]` decoder in `tools/armdis.py` decodes the
known ctor literal at `0x38f8b31c`, so the tools work; the fault is in using
file-level scans for a load-time-resolved library.

Do not repeat file-level reference scans for this question. Two honest options:

1. **Runtime (cheap, decisive):** in the guest, `cat /proc/<NavKitApp pid>/maps`
   plus the relocated word, or watch `connect(2)` on the navkit sockets with the
   provider listening — `ss -lx` (now in the nav app-died dump) already answers
   "listener present / peer connected" without any static analysis.
2. **Provider placement (static, sound):** the finding above does not change the
   plan. `ActiveUserProfileManager` is published by the navkit *reflection*
   service, and the only consumer in the depot is this library, whose consumer
   side is a `LegacyServiceHolder`/`NKEServiceHolder` pair. Placement has to
   match the reflection transport, not a D-Bus name — which is exactly what the
   next run's `ss -lx` / provider-log evidence will show.

## State of the work package

- Round 1: **no-claim**. Hook sourced, helper produced no output — a `.so`
  linked `-e main` is entered at `_start`. Fixed in `a4884d8`; the build now
  fails if `e_entry == 0` or `_start` is missing.
- Nothing has yet been observed about whether the provider reaches the engine.
  The next boot must show `NAC_PROFILE_PROVIDER_READY` and then either NDS
  diagnostics or the unchanged `+0x38f8b2cc` frame.
