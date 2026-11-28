# B7 fixed: the stock lane now runs the configured unit (drop-in loaded)

## Root cause (precise)

The image packed all 13 `zz-nac-qemu.conf` drop-ins as *file* entries but emitted
no directory entries for the `<unit>.service.d` directories that already exist in
the stock tree. The kernel's initramfs extractor does not `mkdir -p`: it drops a
file whose parent directory has no entry, with a warning that never reaches the
serial console. So `/run/systemd/system/<unit>.service.d/` was empty, systemd's
`DropInPaths` listed only the two stock drop-ins, and the HMI ran the stock
`-platform wayland` ExecStart with no `LD_PRELOAD`, no bridge and no status-line
environment. That is the whole of B7 and it also explains the CarPlay stock
capture and every stock-lane layout failure tonight.

## Fix

- `Builder.add_parents()` in `tools/stock_full_boot.py` emits a directory entry
  for every missing parent before a file or symlink, so no packed file can be
  dropped again.
- `stage.sh` merges the overlay tree file by file (busybox `cp -a` does not merge
  into an existing directory), without `$(( ))` (the initramfs ash has no math)
  and without `find -type` (returns nothing there), and prints
  `hmi_dropin=1|0` so the state is visible on the console.

## Verified in this run

```
NAC_FULLOS_STAGE_ETC src_unitd=zz-nac-qemu.conf,   hmi_dropin=1
NAC_FULLOS_HMI_UNIT dropin_present=1 bytes=3527
NAC_FULLOS_HMI_UNIT dropin_paths=.../00-...-cgroup.conf .../restrict.conf .../zz-nac-qemu.conf
NAC_FULLOS_HMI_UNIT prop=ExecStart value={ ... argv[]=... -platform minimalegl ... }
NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_25
NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_26
NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x1c16140 carousel_x=320
NAC_RT_STATUSLINE_FORCE api=0x22fe0d0 time=1 temp=1
NAC_RT_STATUSBAR_FRAME seq=3 window=0x1c16140 size=1920x720
stream connected=True frames=4
```

18 `NAC_RT_GROUP` rows, and the two required ones pass the B4 acceptance:

```
side=LW depth=2 index=0 loader=0x229daa0 visibility=1 group=0x2306c68 item=0x2308410
  item_vis=1 opacity=1.00 size=190x85 parent=0x229daa0
  item_window=0x1c16140 loader_window=0x1c16140
side=RW depth=1 index=0 loader=0x231c118 visibility=1 group=0x2301510 item=0x2320268
  item_vis=1 opacity=1.00 size=320x85 parent=0x231c118
  item_window=0x1c16140 loader_window=0x1c16140
```

## What is still wrong (B8)

The captured 1920x720 frame `frame-1920x720-seq3-seq3.png` shows carousel tiles
only: the left band `x=0..320` holds "Music / Navigation / Climate" labels, the
right band `x=1600..1920` is entirely black (ink = 0 of 230,400 pixels). No
HH:MM, no temperature, so G3 stays NO_CLAIM.

The group dump says both rows exist, are visible, opacity 1.00, parented to their
loader and living in the shared window, with sizes 190x85 (LW) and 320x85 (RW).
What it does not print is their x/y. That is the next measurement: log position
(and anchors) with the group row, then decide between "rows are placed outside
the captured frame" and "rows are in-frame but not painted".
