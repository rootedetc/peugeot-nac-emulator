# `org.genivi.navigationcore.*` D-Bus interfaces — service-level mock spec (T-NAV-2)

**Session:** lane-re 2026-11-28 · **Scope:** static spec from the shipped
rootfs only. This is a **service-level mock specification** for lane-runtime:
it defines what a mock provider must implement at the D-Bus interface level so
`NavigationApp`/`GenKit` accept it. **Never fake map pixels** — mocks provide
data/services only, at the interfaces the stock code uses.

## Artifacts pinned (SHA-256, extracted rootfs `w4-44.07.33.32`)

| role | path in rootfs | SHA-256 |
|---|---|---|
| GenKit (navigation core daemon, owns `org.genivi.navigationcore.*`) | `usr/bin/GenKit` (7 737 272 B) | `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790` |
| NavKitApp | `usr/bin/NavKitApp` | `aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac32887573df` |
| core plugin (adaptor side) | `usr/lib/ovip/AppFwk/Domains/libNavigationCorePlugin.so.1.0.0` | `6aa96c72b59298a043937c92ed1a105124c93e3467386d5189a6fc3600d9036d` |
| HMI data provider | `usr/lib/ovip/Vehicle/CarEasyApps/plugins/libNavigationDataProvider.so.1.0.0` | `e6142b2d535d9534cfb739d3ddd8d7928eeadc88488f4d8e810ca5d40deb5d98` |

D-Bus activation files shipped:
`usr/share/dbus-1/system-services/org.genivi.navigationcore.Session.service`
(`Name=org.genivi.navigationcore.Session`, `SystemdService=genkit.service`,
`Exec=/bin/false`) plus `.service` files for `Configuration`, `Guidance`,
`LocationInput`, `MapMatchedPosition`, `Routing` — all pointing at
`genkit.service`.

## Bus names / object paths (static, from GenKit + plugin strings)

- Well-known name on the system bus: **`/org/genivi/navigationcore`**
  (GenKit registers the namespace root `/com/tomtom/navigationcore` internally;
  clients use the `/org/genivi/navigationcore/*` object paths).
- Interfaces present (strings): `org.genivi.navigationcore.Session`,
  `org.genivi.navigationcore.MapMatchedPosition`,
  `org.genivi.navigationcore.Routing`,
  `org.genivi.navigationcore.Configuration`,
  `org.genivi.navigationcore.Guidance`,
  `org.genivi.navigationcore.LocationInput`.
- Error names (static): `…Session.Error.NoMoreSessionHandles`,
  `…Session.Error.SessionNotAvailable`,
  `…LocationInput.Error.LocationInputNotAvailable`,
  `…LocationInput.Error.NoMoreLocationInputHandles`.

## What NavigationApp / GenKit need (mock contract)

A mock provider must, at minimum:

1. **Own the bus name** `org.genivi.navigationcore.Session`
   (activation file → `genkit.service`; the Session interface is the one
   `NavigationApp` requests first).
2. **Implement `Session`** with the two error returns GenKit checks:
   `Session.Error.SessionNotAvailable`, `Session.Error.NoMoreSessionHandles`.
3. **Implement `MapMatchedPosition`** — the interface whose *absence* is what
   currently aborts `NavigationApp` in the emulator lane
   (`org.genivi.navigationcore.MapMatchedPosition not provided`, B3). The
   plugin side (`libNavigationCorePlugin`) references it as a plain string
   `org.genivi.navigationcore.MapMatchedPosition`, i.e. the mock may satisfy
   it by **registering the name with an empty object** — data/service only.
4. Optionally implement `Routing`, `Guidance`, `Configuration`,
   `LocationInput` (same pattern; `LocationInput` errors:
   `LocationInputNotAvailable`, `NoMoreLocationInputHandles`).

### Session interface (reconstructed signature, service level)

```
org.genivi.navigationcore.Session            (bus name / activation name)
  methods:  (session handle allocation; GenKit-generated)
    - no explicit method names recoverable statically from the stripped
      binary beyond the generated dispatch in genivi-navigationcore.c
      (GenKit build path pinned above); the observable contract is:
      * return ≠ 0 ⇒ Session.Error.NoMoreSessionHandles
      * name not owned ⇒ Session.Error.SessionNotAvailable
  signals:  none observed statically
  properties: none observed statically
```

### MapMatchedPosition interface (reconstructed signature, service level)

```
org.genivi.navigationcore.MapMatchedPosition
  methods:  (position feedback; HMI consumes via libNavigationDataProvider)
    - statically unresolvable method names (stripped); contract:
      * provider must REGISTER the bus name / object path — registration
        alone satisfies NavigationApp's startup check (B3 abort happens
        when the name is absent, before any method call)
  signals:  none observed statically
  properties: none observed statically
```

**Honest limitation:** the shipped binaries are stripped; exact method/signals
signatures for `Session`/`MapMatchedPosition` beyond the error names cannot be
recovered statically. The mock contract above is therefore expressed at the
*registration + error* level, which is exactly what `NavigationApp`'s startup
path checks (and what unblocks B3 in the emulator). Any deeper behaviour
(matching coordinates, guidance callbacks) is **not** needed for
`NavigationApp` to stay alive — the abort is purely the missing name
registration.

## Mock implementation sketch (lane-runtime, data/services only)

```
# pseudo — mock provider (no pixels, no map data):
bus = session_bus()
bus.request_name("org.genivi.navigationcore.Session")
bus.request_name("org.genivi.navigationcore.MapMatchedPosition")
# export objects at /org/genivi/navigationcore/Session and
# /org/genivi/navigationcore/MapMatchedPosition with empty method tables;
# implement the two error returns above for any call GenKit makes.
```

Acceptance for T-NAV-2: `NavigationApp` no longer aborts (B3), i.e. it finds
both names owned on the system bus at start-up; `GenKit` proceeds past
`logCfg.xml` load (STATUS B3 note). No QEMU run in this pass (static only).
