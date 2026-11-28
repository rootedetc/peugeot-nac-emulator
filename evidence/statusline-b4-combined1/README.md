# B4 combined lane — status line attaches and reparents, but renders nothing

Command:

```sh
NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_REPARENT=1 \
  NAC_RT_GROUP_DUMP=1 NAC_RT_SMP=4 \
  sh tools/qemu_gate.sh python3 tools/combined_witness.py
```

## What worked (first run in this project to get this far)

- `NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_7 item=0x12d2d68 window=0x1031a90`
- `NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_26 item=0x13513d0 window=0x1358548`
- `NAC_RT_STATUSBAR_REPARENT side=LW item=0x12d2d68 parent=0x12cbf78` and the same for RW
- `NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x9d9dc0 carousel_x=320`
- `NAC_RT_STATUSBAR_FRAME seq=3 window=0x9d9dc0 size=1920x720`
- Real 1920x720 HMI stream frames saved as lossless PPM/PNG
  (`streams-*/hmi.ppm|png`, sequence 4), app stream live on 5556, witness reports
  `hmi_ready=True sidebar_ok=True app_ok=True`.

## What did not

- No clock. The right band `x=1600..1920` has **zero** non-dark pixels in every
  captured frame (`streams-01-carousel`, `-03-app-open`, `-04-final`).
- No temperature. The left band `x=0..320` contains carousel tile labels
  (Music/Navigation/Climate), not the left status-line row.
- No `NAC_RT_GROUP` rows at all, although `NAC_RT_GROUP_DUMP=1` was in the guest
  environment and did reach the launcher, so the group walk never logged and the
  per-loader group/item/parent/window state is unknown for this run.
- `NAC_RT_STATUSBAR_ATTACH_MISMATCH side=LW class=Image_QMLTYPE_0 item=0x92afa0
  window=0x936d08`: the LW resolver also matched an `Image` item rather than the
  sidebar root, which is consistent with the left band showing carousel art.
- Witness `pass=False` for an unrelated reason: `inject=False/True`, i.e. the
  post-click NACI delivery check failed, not the streams.

## Consequence for G3

The stock-lane variant is not the only blocker. In the lane that boots and
renders, the status-line items attach and reparent to the shared carousel window,
yet neither the clock nor the temperature reaches the framebuffer. Both readings
still need a rendering/visibility answer, not just a delivery one.
