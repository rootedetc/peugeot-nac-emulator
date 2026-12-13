# Wave 71 VUC persist root-cause and offline fix — 2026-12-13

## Slot 5 findings

The Slot 5 console log records the 8 MiB disk attaching as `sda` on
`usb-bus.0`, then the VUC module's `pers_vuc_init`, `amp_vuc_init`, and
`done init` messages. It does not contain any `NAC_VUC_PERSIST_*` markers,
`/dev/persist` mount result, or evidence that `wayland.service` started. The
stock HMI units fail and render zero pixels. The Slot 3 settings control has
the key service's startup before module initialization, later reports
`NAC_FULLOS_BROKER_MASTER owner=1`, and completes the HMI startup path.

The HMI regression was caused by cpio overlay order and content: the VUC
archive is appended after the GAL archive, and it carried a copy of the stock
`nac-full/mask.list` that still masked `wayland.service`. That later copy
overrode the GAL archive's unmask, so Wayland did not start. The VUC archive
builder now removes only `wayland.service` from its mask list when
`NAC_STOCK_GAL_SHIM=1`; without the GAL shim, the stock mask is retained.
Offline tests cover both the builder and hook-plumbed modes.

The earlier generated `After=nac-vuc-key.service` dependency combined with
the unit's `Before=local-fs-pre.target` and the key unit's default
`After=basic.target`, creating an early-boot ordering conflict. That generated
dependency is removed, and the persist unit now orders only before
`Data-mnt\\x2dwt.mount`; it does not order against the key unit or
`local-fs-pre.target`. The helper creates `/dev/persist` before checking VUC
readiness. It attempts to load `ntw.ko` only when `/dev/vuc_key` is already a
character device or FIFO; if neither exists, it reports VUC unavailable
without delaying storage setup or failing the service.

The absence of serial markers did not prove that the helper path was wrong.
`stage.sh` copies `/nac-full/scripts/.` into `/run/nac-full/`, so the unit's
`ExecStart=/bin/sh /run/nac-full/nac-vuc-persist.sh` and the helper's
`RULE_SRC=/run/nac-full/nac-vuc-persist.rules` match the staged paths. The
service now sets `StandardOutput=journal+console` and
`StandardError=journal+console`, making its single-line markers available in
the serial console log.

The Slot 5 log's `Data-mnt\\x2dwt.automount` and mount-unit messages establish
that systemd attempted the automount/mount path, not that `/dev/persist`
existed or that storage mounted successfully. The helper installs and reloads
the `/dev/sda` udev rule, waits for the block node, and retains an explicit
symlink fallback to `/dev/persist`. With console output enabled, a future
gated run can distinguish udev timing, node-type conflicts, and mount errors;
this offline change does not claim that runtime verification.

## Boundary and verification

No QEMU was run. Tests are offline and do not write firmware, NAND, eMMC, or
SWL; the copied `ntw.ko` bytes are unchanged. QEMU remains `snapshot=on`,
`vehicle_tested=false`, `installable=false`, and
`installability_verified=false`.
