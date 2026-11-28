# B4 layout4-nokick — mock clock kick disabled: NO_CLAIM

Same bounded command as layout4 plus `NAC_MOCK_VEHICLE_CLOCK=0`.

- G3 NO_CLAIM: no attach/reparent/shared-layout markers, no `NAC_RT_GROUP` rows,
  `frames=0`, no PNG.
- The stock clock kick is not the flood: 4,171 `Time has been changed` lines with
  the kick disabled (layout4: 4,350). The mock publishes the clock inside its 2 s
  sensor notify, and a client writes it back; the one-shot kick is irrelevant.
- HMI still exits 1 with no crash report (`ovip-sys-hmi-uifwkappprocess.service:
  main process exited, code=exited, status=1/FAILURE`), as in layout2/3/4.
