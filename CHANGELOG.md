# Changelog

## 2026-11-29 — fleet push (three-QEMU windows)

**Fixed**
- Gate: numbered slots (`NAC_QEMU_SLOTS`, `NAC_QEMU_SLOT_PREF`) with live-QEMU
  capacity cap, legacy/slot mutual exclusion, nested-gate deadlock fix
  (`NAC_QEMU_GATE_HELD` + slot pid scan).
- One port map for every lane (`tools/qemu_slots.py`), park probe offset `+50`
  in host and guest; all other lanes set `NAC_RT_STREAM_PARK=0`.
- CarInfo `SetTime` takes a bare `(qyyyyy)` struct (was a variant →
  `InvalidArgs`); `DATETIME_STATUS` now answers `1`.
- `stock_full_boot`/`six_tile_witness`: diag env split out of the 1015-byte
  guest entry line; boot retry labelled; fail-closed media/settings verdicts.
- Media witness no longer claims a carousel frame as "media".
- Gate-deadlock and qemu_slots default-slot bugs found by the fleet and fixed.

**Proven**
- Master guard owns `org.ovip.uifwk` in 28–35 s; combined lane reaches a real
  HMI frame (`DSC_FIRST_SWAP=1`, carousel window).
- HK path: `setHksEnabled(true)` shim → `hks=1` → `trigger_filters` executes.
- Apps open deterministically on healthy boots (`pixels=4316`).
- Media tile opens through the stock `sltOpenMediaScreen` path.
- Screen inventory: all 505 manifest rows / 485 SkinLogic mapped.
- Save/restore: `savevm 0.37–0.46 s`, VMState ~418 MiB, `loadvm 0.18 s`.

**Discovered**
- HOME is blocked by the force-input command's 4-byte shape vs the carousel's
  registered 5-word `SInputLine(0x0f,0,0x24,5,0)`.
- App presentation races the HMI's `setRunupComplete` (`HMIMaster+0x1c9`).
- Nav requires TomTom's emulator factory-data tree `emulator-fdt.txt`.
- Climate telecoding cannot enable controls (no PCL/`ERG_*` imports in the app).
- Media track rows are in-process CAS (`MMS_DB_*`), not D-Bus.

**No-claim**
- HOME dispatch, status-line pixels, AC screen, CarPlay geometry, usable
  <30 s resume, media/settings content.

