# M5 static evidence (no QEMU)

Produced by:

```sh
python3 tools/stock_full_boot.py --inventory
python3 tools/stock_full_boot.py --check
```

| file | contents |
|---|---|
| `m5-units.json` | every parsed stock unit (250) with type, ExecStart binary, presence, mask flag, `multi-user` closure membership, W5 start membership, hardware reasons, watchdog |
| `m5-units.tsv` | the same rows as a tab-separated table |
| `../m5-<stamp>/` | one runtime boot: `console.log`, `console.txt`, `markers.json`, `units.tsv`, `failed-units.txt`, `names.tsv`, `procs.tsv`, `qemu-argv.txt`, `summary.md` |

The counts in the first report: 201 `.service`, 76 `Type=notify`, 39 units in
the stock multi-user closure, 24 masked, 3 missing whole-tree ExecStart
binaries (`getty@.service` template + the two W3 radio units).

## Runtime evidence

| directory | result |
|---|---|
| `../m5-20261124-213206/` | negative: initramfs busybox lacked `[`/math/applets; rescue shell before switch_root |
| `../m5-20261124-213945/` | milestone markers reached; stock systemd multi-user, real bus, NSM/master/HMI processes; host PARTIAL only because of two probe bugs (bus GetId `^string`, `is-system-running=unknown`) |
| `../m5-20261124-214519/` | **FULL-OS WITNESS PASS** (no display): 0 failed units, multi-user active, 9 real bus names owned, NSM/NSC/ApplicationFwkCore/master/HMI/SystemApp/CarInfo/date-time processes alive |
| `../m5-20261124-225331/` | `--with-display` diagnostic: real stock HMI carousel frame; display-stack partial (SurfaceManager crash, DisplayManager names not owned) |
| `../m5-20261124-232743/` | crash map: `wl_proxy_add_listener` / `WaylandMonitor` in libZoneManagement; sidebars attach |
| `../m5-20261124-233616/` | **stable display PASS (software compositor)**: 0 failed units, both stock status sidebars + carousel frame; stock wayland display units condition-skipped |

`W5-FULL-OS.md` §5 is the runtime analysis; this directory is the design-time
snapshot. A runtime PASS is only ever claimed from the console log, never from
the inventory.
