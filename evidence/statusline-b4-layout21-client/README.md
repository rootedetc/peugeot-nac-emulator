# B4 layout21 — getInterface/connect probe: wrappers resolved NULL

Command adds NAC_RT_TIMEGROUP_PROBE=1. Attach LW/RW, frames=3.

## What the probe produced

- 1,011 `step=getinterface` lines (the API is generic: every service client calls
  it), **all with reconnect=0** - not one inside the reconnect call.
- `step=reconnect_entry` and `step=reconnect_exit avail=0 valid=0` with **no work
  between them**: nothing was forwarded.
- **Zero** `step=connect` lines, although the disassembly at 0x77a4/0x77d4 proves
  the plugin calls the string-based `QObject::connect` overload through its PLT -
  the one that was interposed.
- `step=availability_signal` fired once. Labels still `Label_QMLTYPE_8`, vis=0.

## Diagnosis

The internal group plugin is `dlopen`ed `RTLD_LOCAL`, so `dlsym(RTLD_NEXT, …)`
from this preload cannot see its symbols. The wrappers therefore resolved their
"real" pointer to NULL and did nothing - which is why the reconnect window is
empty and why the connects were never observed. This is a probe defect, not
evidence about the wiring, and it also means the probe could swallow the real
reconnect call.

## Fix applied before the next run

`hmi_tg_real()` resolves in order: `RTLD_NEXT`, then `RTLD_DEFAULT`, then the
already-loaded plugin handle (`dlopen(…, RTLD_LAZY|RTLD_NOLOAD)`), recording which
source worked. If nothing resolves, `step=reconnect_real_missing source=none` is
logged instead of silently doing nothing. `getinterface` logging is now restricted
to the reconnect window so a run cannot bury its own evidence again.
