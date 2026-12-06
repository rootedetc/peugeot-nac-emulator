# B3 status-line availability gate — `DateTimeDisp` is shared-memory settings (2026-12-06)

> **Correction 2026-12-06 (W26/W27 reconciliation):** the app-side getter
> reads shared memory (this note), but the shared-memory byte is loaded at
> master construction from the PCL resource
> `ERG_DSN_BTEL_DATE_TIME_DISP_000` in the **master's** namespace
> (`ovip-sys-hmi-uifwkmasterprocess`) by
> `CSettingsManager::C1 -> CKey::load(bool&) -> pclKeyReadData`. The sentence
> in §3 below (“not a telecoding key we can write”) is therefore too strong:
> it is not writable from the host directly, but it is writable in-guest
> through the real PCL client, with an RCT row declaring the resource first.
> The SSW Coding registry and the PCL RCT row are two different layers, not
> alternatives. Verified addresses and the implemented opt-in fixture:
> `notes/re/statusline-datetimedisp-reconcile-2026-12-06.md`.

Addendum to `evidence/statusline-2026-12-06/README.md` (§2 "availability is
gated") and board §7.12. Host-side static read only; nothing executed, no
firmware byte written.

**Artifacts (repo paths under
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`):**

| file | sha256 |
|---|---|
| `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` |
| `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0` | `b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607` |

## 1. The getter reads SettingsSharedMemory, not a PCL key

`_ZNK5uifwk15InternalAppImpl14isDateTimeDispEv` (`0x376f0fa8`, ARM, size 268)
loads `_ZNK20SettingsSharedMemory15getDateTimeDispEv` — the string pair
`"virtual bool uifwk::InternalAppImpl::isDateTimeDisp() const"` /
`"_ZNK20SettingsSharedMemory15getDateTimeDispEv"` is present in the same
library. The bytes at the head do not load a literal settings key: they resolve
a GOT-style slot (`r3 = pc + 0x1da70` → `0x3770ea28`, `LDR r5,[r3,#0x100c8]`)
and read a byte from the shared-memory block. So the pull's `valid` byte is
zeroed by a **shared-memory flag**, not by a QSettings/PCL lookup inside this
function.

## 2. Writers and the value name

`libHMIMasterLib.so.1.0.0` exports both setters and logs the value name:

- `_ZN19SharedMemoryManager15setDateTimeDispEb` (`0x377ae314`, size 116) and
  `_ZN20SettingsSharedMemory15setDateTimeDispEb` — set the same shared-memory
  flag the getter reads;
- `CSettingsManager::ctor mDateTimeDispKey =` / `mDateTimeDisp:` /
  `mDateTimeDispKey.load(temp) =` / `mDateTimeDispKey.load(temp) FAILED` —
  the ctor builds a shared-memory key at runtime (no literal key file on the
  rootfs; a full-rootfs grep finds `DateTimeDisp` only inside `.so` files);
- `SettingsImpl::sltSettingsValueChanged DateTimeDisp` — the master reacts to a
  settings **value** named `DateTimeDisp` and calls the setter;
- `sgnDateTimeDispChanged` (`uifwk::IInternalApp`) is emitted after the set.

## 3. Consequence for G3/D1

The remaining gate is therefore: make the master observe a real settings value
change `DateTimeDisp` (the same path the shipped Settings UI toggle would use),
so `SettingsSharedMemory::getDateTimeDisp()` returns 1 and
`TimeGroup::getTime` leaves `this[0x45]` at 1. This is **not** a D-Bus signal
problem and **not** a telecoding key we can write from the host; the next
discriminating observation is the D-Bus/PCL source that emits
`SettingsImpl::sltSettingsValueChanged("DateTimeDisp", …)` (REA pass on the
master's `CSettingsManager` ctor / `SettingsImpl`), then an opt-in guest-side
that drives that exact path and a run where `display_type_exit valid=1`
(run3 shows `valid=0` on all 453 display-type exits).

`vehicle_tested=false`, `installable=false`.
