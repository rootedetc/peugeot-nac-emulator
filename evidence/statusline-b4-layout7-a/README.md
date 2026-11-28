# B4 layout7-a — shared layout without the b4 flag: null result

`NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=0` (new knob that decouples
`nac.statusbar_b4=1` from the shared-layout env), internal-only plugins, 240 s.

- `nac.statusbar_b4=1` correctly absent from the kernel command line.
- HMI `main process exited, status=1` at console.log:1097, flood 4,384, no attach,
  no frames, no maps block.

# layout7-b — b4 without shared layout: null result

`NAC_RT_STATUSBAR_B4=1`, no shared-layout env, `--timeout 240`.

- `nac.statusbar_b4=1` present, shared-layout env absent.
- Same failure: exit 1 at console.log:1076, flood 4,364, no frames.

## Why both are void as attribution

`NAC_FULLOS_HMI_UNIT` in both runs shows the unit that actually started:

```
prop=ExecStart value={ ... argv[]=... -platform wayland ; ... status=1 }
prop=Environment value=QT_PLUGIN_PATH=... HOME=/home/root XDG_RUNTIME_DIR=/tmp OVIP_UIFWK_WELCOME_ANIMATION=0
prop=User value=stdOVIPuser
prop=StandardError value=inherit
```

That is the stock unit: no `-platform minimalegl`, no `LD_PRELOAD` bridge, no
`NotifyAccess=all`, stock `StandardError=inherit`. Our build-time drop-in
`ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-qemu.conf` is present in the packed
image (3,527 bytes, verified by parsing the cpio) but is not in effect at run
time. So the app tries the masked Vivante wayland platform, dies after ~120 s
with no output, and no preload — hence no maps, no bridge, no frames.

This, not the A/B flags, is why every stock-lane layout run fails while the older
`w6-stock-stable3` (different tree) worked. `report.sh` now prints `etc_mount`,
the drop-in directory listing, `dropin_present`/`bytes` and the drop-in's
`ExecStart` line so the next stock run decides between "copy/mount missing" and
"systemd ignored the drop-in".
