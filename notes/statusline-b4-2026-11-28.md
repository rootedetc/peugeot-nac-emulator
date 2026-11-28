# B4 — WHD status-line delivery and capture

Static investigation for 44.07.33.32_NAC-r0. QEMU was not run in this lane.
`vehicle_tested=false`, `installable=false`. G3 remains open pending a PNG with
both the stock clock and temperature text.

## Delivery and item creation

- The master adapter `ClientBrokerAdapter::sltAddStatusLineGroup` at
  `0x377949ac` delegates to `ClientBroker::sltAddStatusLineGroup` at
  `0x3778a85c`. Its `sgnShowStatusLineGroup(v,i,s)` reaches the client's
  `ClientBrokerProxy::sltAddStatusLineGroup` and the shared-memory setter in
  `libHmiCommon`, `StatusLineSharedMemory::setGroupPath` at `0x375ab890`.
  The broker signals for areas 0 and 1 are in
  `evidence/p0-stock-mac7/console.txt:2047–2052`.
- The sidebar QML reads `GroupProviderApi` properties. The plugin initializes
  stock time and temperature components with areas 0 and 1 at `0x682c` and
  `0x68b8` (plugin-relative VMAs). The provider inserts only ready components
  (`libInternalAppApi:0x3795d590–0x3795d598`). The time getter starts at
  `0x3795ee10` and returns the hash value for key 0 or null if absent
  (`0x3795eec8–0x3795ef54`). The temperature getter starts at `0x3795ef84`
  and reads key 1. A broker signal or SHM path write alone does not establish
  that this provider hash has an entry.
- `GroupLoader::setGroup` stores the group at `0x379639f8`. The null-group
  branch and readiness check at `0x37963a24–0x37963a3c` skip creation when
  the group pointer is null or the component state is not Ready. The ready
  path creates via the component and casts the result to QQuickItem
  (`0x37963c4c–0x37963c78`), then parents the item to the loader at
  `0x37963cb0` and sets its visibility. The scene window follows this
  visual parent chain. The clock text itself has a separate stock QML
  `timeGroup.isTimeAvalaible` gate (WHD resource stream04, line 72).
  `TimeGroup::getTime` at plugin VMA `0x79fc` reads `ASN_getDateTime`
  at `0x7a30`. CarInfo and TimeGroup display-type events are recorded at
  `console.txt:3090–3109`.

## Why the column records were empty

- In `RWHDScreenUILogicZ5.qml:23–30`, the clock is column child 0 and
  right climate is child 2 (`:60–68`). The old positional probe printed
  `tag=col` only for column children with **zero** visual children.
  In `console.txt:2469–2488` the actual clock is `0x12dd7d0`, with
  `group=0x12c3bb0`, child `0x12e1920` and a descendant Label.
  `0x12e0560` is the empty climate loader. The newer combined run repeats
  the distinction in `evidence/runtime-2026-11-28/apps-smp1-a/console-final-end.log:1732–1756`.
- The left column empties are climate and phone/navigation
  (`LWHDScreenUILogicZ5.qml:140–158`). Recovered provider keys are 12
  and 13 for WHD climate, 5 for phone, and 8 for navigation. The
  `hmi-start.sh` internal-only plugin mount (and its stock-lane counterpart
  `stock-overlay/hmi-assets.sh`) stages the internal clock/temperature
  provider without those external group plugins. Consequently the climate
  and phone/nav bindings have no provider entry in this lane. The B0 branch
  can also directly bind null for navigation. The temperature is the
  first left row loader (`LWHDScreenUILogicZ5.qml:24–36`), with a visible
  item at `console.txt:2427`. The historical clock-nil inference came from
  the dump's selection rule.

## Patch under test

The existing opt-in reparent path places a live right sidebar at x=1600 in
the carousel scene. The compositor then shifts the entire role-2 capture by
`(1920 - 1280) / 2 = 320`, which clips source pixels x=1600..1919 and
shifts the left sidebar out of its slot. The old final frame has neither
top label. This offset defect is statically established. Its contribution
to that frame, the final label visibility and subsequent swaps need a
runtime witness.

`NAC_RT_STATUSBAR_SHARED_LAYOUT=1` centers the stock carousel item inside
the 1920-wide shared scene when it is already a child of that window's
content item and is 1280 pixels wide. The existing sidebar placement leaves
the left and right roots at x=0 and x=1600. Composition uses x=0 for that
window so the shared scene is presented once at its own coordinates. This
experiment can affect anchors, transitions and input routing if the stock
scene changes ownership or rewrites the carousel geometry. Inspect the
carousel and sidebars before using this mode in other witnesses.

The read-only group dump now uses Qt's metaclass cast before calling loader
getters. It logs side, sibling index, visual parent and both window pointers
even for loaders with existing items. ARM bridge compilation, Qt export
inspection and Python syntax checking can run offline.

## Runtime command for the gated lane

Run from this worktree on the owner Mac. The first step rebuilds both emulator
bridge copies that the stock harness can stage.

```sh
env -u NAC_RT_MINIMAL -u NAC_BRIDGE_DIAG_MENU python3 tools/prepare_rt.py --bridge-only
NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-b4-shared-layout
```

The display variant sets `NAC_RT_GROUP_DUMP=1` and
`NAC_RT_STATUSBAR_REPARENT=1`. The bridge should log
`NAC_RT_STATUSLINE_FORCE ... time=1 temp=1` on RW attach. Expect
`NAC_RT_STATUSBAR_ATTACH side=LW` and `side=RW`,
`NAC_RT_STATUSBAR_SHARED_LAYOUT window=... carousel_x=320`, both
`NAC_RT_STATUSBAR_REPARENT` lines, and a subsequent carousel-window swap.
In `NAC_RT_GROUP` records, RW depth=1 index=0 is the clock, and LW depth=2
index=0 is the temperature row's first loader. Require non-null group and
item, loader pointer equal to the item's parent, and item/loader window
equal to the shared window. Empty climate loaders are expected. Require
a later stock frame with legible HH:MM and temperature, and confirm the
carousel remains centered. The pointer markers alone cannot pass G3.

### Bounded evidence capture

The command above is unchanged. Shared-layout mode caps the entire QEMU
capture at the lesser of `--timeout`, `--frame-wait`, and 240 wall-clock
seconds. This budget starts at launch, including if the guest never reports
or swaps. QEMU teardown and evidence writing follow the bounded capture.

Each of the first 16 eligible shared-window swaps logs the group snapshot
and `NAC_RT_STATUSBAR_FRAME seq=… window=… size=1920x720`. The listener
requires an exact RGB24 payload and writes a lossless PPM/PNG pair. The
harness matches the frame sequence to both attached/reparented sidebars,
the force marker and the live clock/temperature group ownership. Read
`statusbar-markers.txt` for the extracted markers and
`statusbar-capture.json` for the selected pair or the reason no candidate
was found. Missing evidence yields a partial stock result and
`NO_CLAIM`. A matching pair remains `NO_CLAIM` until visual inspection
confirms readable HH:MM and temperature in that full PNG.

The combined lane can provide the same Qt pointers using
`NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_REPARENT=1 NAC_RT_GROUP_DUMP=1`
with tracing and composition on. Its HMI log and `SIX_DIAG=1` dump carry
the same frame sequence and pointer markers. A combined capture only
qualifies if its raw 1920×720 RGB24 frame (saved to PPM) and lossless PNG
match that sequence and the PNG passes the same visual check. The stock
command above wires those checks together.

Offline checks: `python3 -m unittest discover -s tests -p test_statusbar_capture.py`
and `python3 tools/test_qemu_rt3_stock.py`. The former checks sequence and
pointer rejection plus exact RGB preservation through the PPM/PNG writer.

### Follow-up on GLM RE and optional external groups

`notes/re/glm-re-2026-11-28.md` at `8683d95` corroborates the Ready/hash
gate. Its verdict also describes the clock component as never Ready,
but the same section identifies the live clock child in mac7. That child
and its Label establish that component creation succeeded in the recorded
run. `ASN_getDateTime` feeds the already-created TimeGroup, and
`stream04_at0x107b2.qml:74,135` binds **label visibility**, after QML
creation. The pins identify no dependency from the returned date-time
value to `QQmlComponent::status()`. Keep the existing CarInfo feed and
observe its status before changing data or ordering. Shared-layout stock
captures now request the existing CarInfo diagnostics. Look for
`NAC_MOCK_STATUSLINE_CLOCK_SET` (a send attempt) and
`NAC_MOCK_STATUSLINE_DATETIME_STATUS value=…` or `error=…`. A send attempt
alone does not establish a successful call or a readable clock.

The baseline command above leaves the unrelated external plugins out.
To exercise their stock bindings in a separate bounded capture using the
pre-staged default bridge:

```sh
NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  NAC_RT_STATUSBAR_COLUMNS=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-b4-whd-columns
```

The stock harness stages only the additional ClimateApplication,
PhoneApplication, and HMINavStatusLineExtension group plugins in the RAM
view. The Internet plugin stays excluded. Require three
`NAC_FULLOS_HMI_ASSETS_GROUP plugin=… staged=1` lines and
`NAC_FULLOS_HMI_ASSETS_GROUPS=whd-columns` for staging. Require actual
non-null group/item and matching parent/window on the corresponding
`NAC_RT_GROUP` entries for attachment. The left phone/nav slot follows
the stock conditional binding, including the B0 null route. The external
plugins' service dependencies and successful initialization remain
unverified. The clock and temperature PNG requirement is unchanged.
