# W26 — `isDateTimeDisp()` gate: the exact PCL/telecoding key and read path (2026-12-06)

Offline static RE only. Nothing executed, no QEMU/gate slot, no firmware byte
written. `vehicle_tested=false`, `installable=false`.

## Verdict

`uifwk::InternalAppImpl::isDateTimeDisp()` (`libHmiAfwkService.so.1.0.0`
vaddr `0x376f0fa8`, size `0x10c`) **reads no key itself**. It reads one byte
from `SettingsSharedMemory` (`SettingsSharedMemory::getDateTimeDisp`,
`libHmiCommon.so.1.0.0` `0x375a1c78`) and returns it. That byte is fed, at HMI
master startup and on every change, from a real **PCL/telecoding Coding key**:

```
PCL / persistence key : ERG_DSN_BTEL_DATE_TIME_DISP_000
telecoding datagroup  : Telecoding_Fct_OBC (address 2125h)
coding location       : byte offset 03h, bit mask 02h, size 01h
default (unset)       : 00  -> "false"  -> availability 0 (clock/temp stay hidden)
read API              : CPersistence::CKey::load(bool&) -> pclKeyReadData()
PAS backend           : org.genivi.persistence.admin  (/usr/bin/pers_admin_svc)
```

`0`/absent therefore means **"date/time display disabled"**; any non-zero value
is logged as `true` and makes `isDateTimeDisp()` return 1.

It is **not** an RCT resource row and **not** a QSettings/INI value: it is a
SSW/PAS telecoding Coding key, read through the persistence client library
(`pclKeyReadData`) and cached in the HMI master's shared memory.

This corrects the earlier claim in `notes/re/status-datetimedisp-shm-2026-12-06.md`
that the gate is "not a telecoding key we can write": the app-side getter does
read shared memory, but that shared memory is initialised from this named PCL
key at master construction and refreshed on PCL change notifications. The key
literal and both telecoding definition files **do exist on the rootfs** (shown
below), so the earlier note missed them in the getter/ctor split.

## Artifacts

Paths under `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

| artifact | sha256 |
|---|---|
| `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0` | `b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607` |
| `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` |
| `usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1.0.0` | `2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8` |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` |
| `usr/lib/libpersistence_client_library.so.7.3.10` | `7efeed9a6bd8364f705e7a919beee3ae91a8996cb723be983acfd3a01a08255a` |
| `usr/lib/ovip/GroupsPlugins/libInternalApplicationGroupPlugin.so` | `c6b050004989b3e126b9583ae40cc00aa957775598cda959ce5681919b4f3282` |
| `etc/SysCfg/SysCfgMapCodingFile.xml` | `99158f334f7abf3619fedd2d1b8203809aedfa8258368c8740190646730bb4a8` |
| `etc/SysCfg/CodingCstCodingFile.xml` | `358091db0e28147692c4ec2a4d238318542d8168c97923324cd43c59e23ea59a` |
| `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` | `e83eca1d264a736ae21ac9fdec562474705986ee2666137327a2183587c3a820` |

Method note: the REA MCP server had **no usable provider** on this host
(`ghidra` 12.1.4 rejected, requires >= 12.2; `hopper` missing; `ida`/`kuna` not
configured), so no REA evidence ids are available. All disassembly below is
from Apple `llvm-objdump` on the exact sha256'd artifacts; vaddrs, file offsets
and the decoded bytes are given so the claims are independently checkable.

## 1. Observation — the impl reads shared memory, not a key

`_ZNK5uifwk15InternalAppImpl14isDateTimeDispEv` (vaddr `0x376f0fa8`, file
offset `0x20fa8`; instruction bytes at entry `f4 30 9f e5`):

- `0x376f100c`–`0x376f1018`: logger prefix only;
- `0x376f103c` `add r0, r7, #16` — `SettingsSharedMemory` subobject at
  `InternalAppImpl+0x10`;
- `0x376f1040` `bl SettingsSharedMemory::getDateTimeDisp@plt` — the only data
  access. There is no literal key, no QSettings, no PCL call here.

Vtable binding: `_ZTVN5uifwk15InternalAppImplE` at `0x3770e680`
(`.data.rel.ro`); entry **index 25** at vaddr `0x3770e6e4` (file offset
`0x366e4`, bytes `a8 0f 6f 37`) = `0x376f0fa8`, i.e. byte offset `+0x64` from
the vtable start — matches the W2 finding.

`SettingsSharedMemory::getDateTimeDisp` (`libHmiCommon` vaddr `0x375a1c78`,
file offset `0x31c78`): builds the 37-byte diagnostic literal
`SettingsSharedMemory::getDateTimeDisp` (vaddr `0x375be0d4`, file offset
`0x4e0d4`) and reads the byte at `[ [this+0xc] + 1392 + 8 ]`
(`0x375a1cac`/`0x375a1cb8`/`0x375a1cbc`; 1392 = `0x570`). The setter
`0x375a1b98` (file offset `0x31b98`) uses the **same slot** with the literal
`SettingsSharedMemory::setDateTimeDisp` (vaddr `0x375be0ac`, file offset
`0x4e0ac`). The literal is the accessor's diagnostic name, not the slot key —
proven by the fact that get/set names differ while the slot offset is identical,
and by other fields using different slots with the same pattern (e.g.
`getCarline` uses `1344+9`, `setAnimation` `1344+4`).

## 2. Observation — the key, its telecoding definition and its default

### 2.1 The literal used by the reader

`HMIMaster::HMIMaster()` (`libHMIMasterLib` vaddr `0x37766158`) constructs
`CSettingsManager` at `this+0x338` (`0x377663dc` `bl CSettingsManager::C1`).
`CSettingsManager::C1` (`0x377a0e3c`, size `0x848`, file offset `0x80e3c`)
builds, among its CKeys:

- `0x377a0ef0` `bl CPersistence::CKey::CKey(char const*, unsigned int)` with
  `r0 = this+0x48` (`r6`) and `r1 = 0x377d73bc`.
- The string at `0x377d73bc` (file offset `0xb73bc`, exactly the `strings -t x`
  offset) is **`ERG_DSN_BTEL_DATE_TIME_DISP_000`**.
- The value byte `mDateTimeDisp` is `[this+0x44]`; it is explicitly zeroed
  **before** the load (`0x377a0ee0` `strb r12,[r4,#0x44]`, `r12=0`).
- `0x377a114c` `bl CKey::load(bool&)` loads into `[this+0x44]`;
  success path logs `CSettingsManager::ctor mDateTimeDispKey = ` (vaddr
  `0x377d74b4`) followed by `true`/`false` (`0x377d28d4`/`0x377d28dc`);
  the load-failure path (`0x377a1154` -> `0x377a1360`) logs
  `CSettingsManager::ctor invalid mDateTimeDispKey value` (vaddr `0x377d74e0`)
  and leaves the byte at 0.
- `0x377a121c` `bl SharedMemoryManager::setDateTimeDisp` publishes the byte;
  `0x377a1228` registers the key listener for runtime changes.

The ctor sets three sibling defaults in the same block: animation `[+0xc]=1`,
scrolling `[+0x28]=1`, date/time display `[+0x44]=0` — only the date/time
display defaults off.

### 2.2 Rootfs telecoding definition (independent corroboration)

`etc/SysCfg/SysCfgMapCodingFile.xml` (lines 3019–3032):

```
<Function name="DSN_BTEL_DATE_TIME_DISP_000">
  <StorageInfo><Address>ERG_DSN_BTEL_DATE_TIME_DISP_000</Address>
                <Offset>00h</Offset><Size>01h</Size></StorageInfo>
```

`etc/SysCfg/CodingCstCodingFile.xml` (datagroup `Telecoding_Fct_OBC`,
address `2125h`, declared line 2507; function lines 2536–2549):

```
<Function comment="DSN_BTEL_DATE_TIME_DISP_000" ...>
  <StorageInfo><Start>03h</Start><End>03h</End><Size>01h</Size><Mask>02h, h</Mask></StorageInfo>
  <DefVal><Value>00</Value></DefVal>
```

`usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` line 436
(one `;`-separated record, wrapped here for width):

```
ERG_DSN_BTEL_DATE_TIME_DISP_000;0x0100a48d;1;1;;ovip-core-ssw-diag-telecoding;
SSW;PSA_NAC_WAVEX;uidw6369;;;Coding;Telecoding_Fct_OBC; --- ;default;;;
"ERG_DSN_BTEL_DATE_TIME_DISP_000":{"size":"1","data":"00"}
```

So the key is a 1-byte **Coding** key owned by `ovip-core-ssw-diag-telecoding`
(SSW/PAS), coding byte 3 bit 1, default `00`. The adjacent
`DSO_BTEL_DATE_TIME_MENU_000` is bit 0 of the same byte (the Settings date/time
**menu** toggle) and is a different gate.

## 3. Observation — the read path

```
HMIMaster ctor (libHMIMasterLib 0x37766158, call site 0x377663dc)
  -> CSettingsManager::C1 (0x377a0e3c)
       -> CPersistence::CKey("ERG_DSN_BTEL_DATE_TIME_DISP_000", 0)   [0x377a0ef0]
       -> CKey::load(bool&)                       libHMIUtils 0x3754d6a0 (file off 0xd6a0)
            -> pclKeyReadData(...)                 call at 0x3754d78c (file off 0xd78c)
                 -> libpersistence_client_library.so.7.3.10 pclKeyReadData
                    vaddr 0x356280c8 (file off 0x80c8)
                      -> PAS: org.genivi.persistence.admin (/usr/bin/pers_admin_svc)
       -> SharedMemoryManager::setDateTimeDisp     libHMIMasterLib 0x377ae314
            -> SettingsSharedMemory::setDateTimeDisp  libHmiCommon 0x375a1b98
                 -> shared-memory byte [[shm+0xc]+1392+8]
            -> NotificationCollector::notify(12)  0x377ae378
  -> app processes: InternalAppImpl::isDateTimeDisp 0x376f0fa8
       -> SettingsSharedMemory::getDateTimeDisp     libHmiCommon 0x375a1c78
```

Runtime change path (no restart needed):

```
PCL write/notify -> CKey listener -> CSettingsManager::onValueChanged (0x377a0988)
  reads the key into [this+0x44] (0x377a0b4c), stores it (0x377a0b90),
  calls SharedMemoryManager::setDateTimeDisp (0x377a0b98)
  -> notify(12) -> D-Bus SettingsValueChanged bitset<32> bit 12
  -> InternalAppImpl::sltSettingsValueChanged (0x376f2b04)
       (deserialises bitset at 0x376f2bec, calls 0x376f2c08)
  -> InternalAppImpl::settingsValueChanged (0x376f26e8)
       tests bit 12 (0x1000) at 0x376f2718
  -> emits IInternalApp::sgnDateTimeDispChanged (0x376f2880)
```

Consumer side (why `avail=0` was observed): `TimeGroup::getTime`
(`libInternalApplicationGroupPlugin` vaddr `0x79fc`, file offset `0x79fc`)
sets `this+0x45 = 1` at `0x7bb4`, calls the `IInternalApp` interface
(`GenericServiceClient::getInterface` + vtable offset `0x5c` at `0x7bc8`) and
overwrites `this+0x45` with the returned bool (`0x7bd0`). The plugin's own
strings name this interface: `IInternalApp not available! Time availability set
to true`, and it has a `sgnDateTimeDispChanged` slot, so the 0 comes from
`isDateTimeDisp()`, exactly as W2 inferred.

## 4. Sibling getters for the temperature label

`InternalAppImpl` has **no** `is*Disp` sibling for temperature; its only
adjacent getters are `getScreenResolution` (`0x376f0b78`) and
`getSystemTimeOffset` (`0x376f11c0`) plus the unexported
`displayDisclaimer` (`0x376f10b4`). The temperature status group is gated
differently, through `ISettings`:

- `TemperatureGroup::getTemperatureAvailability`
  (`libInternalApplicationGroupPlugin` `0x9b64`) calls the `ISettings`
  interface (vtable offset `0x60`, call at `0x9b9c`/`0x9ba0`) and returns
  `(value == 2)` (`0x9bc8`–`0x9bdc`), i.e. only `ExtTempAvailability::AVAILABLE`
  makes the label visible.
- `SettingsImpl::getExtTemperatureAvailability` (`libHmiAfwkService`
  `0x376e4c30`) returns a cache at `[this+0x30]`;
  `SettingsImpl::updateExtTemperatureAvailability` (`0x376e5ec8`) fills it from
  `SettingsSharedMemory::getExtTemperatureConfig()` (call `0x376e5ef0`).
- The enum is produced by `CExtTemperature::SM` in `libHMIMasterLib`:
  `ABSENT = 0` (`do_STATE_EXT_TEMP_ABS` `0x377b1418`, store const 0 at
  `0x377b1468`), `UNAVAILABLE = 1` (`..._UNAVAIL` `0x377b1488`, const 1 at
  `0x377b14d8`), `AVAILABLE = 2` (`..._AVAIL` `0x377b1a90`, const 2 at
  `0x377b1af0`).
- `CExtTemperature::SM` ctor (`0x377b201c`) also builds two PCL keys:
  `ERG_OVIP_AD4_BTEL_T_EXT_000` (vaddr `0x377d9128`, file offset `0xb9128`,
  ctor call `0x377b208c`) and
  `ERG_OVIP_HMI_DAT_DG_ICE_WARNING_TEMP` (vaddr `0x377d9144`, file offset
  `0xb9144`, ctor call `0x377b20a4`). The value is published separately through
  `SettingsSharedMemory::setExtTemperature` /
  `SettingsImpl::updateExternalTemperature` (`0x376e6010` -> `getExtTemperature`
  at `0x376e6038`, cached at `[this+0x3c]`).

So the temperature label is a shared-memory **enum** derived from the external
temperature signal keyed by `ERG_OVIP_AD4_BTEL_T_EXT_000` (Coding key, address
`0x01008880`, default data `00`, registry line 164), not a boolean
"...Disp" key like `DateTimeDisp`.

## 5. Why W2 saw `avail=0 valid=0`, and what will flip it

`isDateTimeDisp()` returns 0 whenever the PCL key is absent/default (`00`),
and the value in shared memory is only ever `0`/non-zero as read from that key.
The W2 runs booted with no such key set, so the master published 0 and every
`TimeGroup::getTime` overwrote its availability byte with 0 — the four
`TimeGroup::slt*` entries firing was never enough, because the display flag
itself was off. This is a data/key problem, not a transport problem and not a
defect in `getTime`.

## 6. Observations vs inferences

**Observations (static, address-level):**

- `isDateTimeDisp` reads only `SettingsSharedMemory::getDateTimeDisp` at
  `InternalAppImpl+0x10`; no key literal in the function.
- The key literal `ERG_DSN_BTEL_DATE_TIME_DISP_000` is constructed by
  `CSettingsManager::C1` into a `CPersistence::CKey`, whose value byte
  `[this+0x44]` defaults to 0 and is loaded with `CKey::load(bool&)`.
- `CKey::load(bool&)` calls `pclKeyReadData`; the PCL library in turn uses
  `pers_admin_service_*` IPC and `org.genivi.persistence.admin`.
- Three independent rootfs files define the key: 1 byte, datagroup
  `Telecoding_Fct_OBC` (`2125h`), offset `03h`, mask `02h`, default `00`,
  owner app `ovip-core-ssw-diag-telecoding`.
- The SHM write is followed by notification id 12, which the app decodes as
  bit 12 and turns into `sgnDateTimeDispChanged`.
- Temperature visibility is `(ExtTempAvailability == 2)`, with the enum coming
  from `CExtTemperature::SM`; no boolean `isTemperatureDisp` exists.

**Inferences (not runtime-proven):**

- Any non-zero PCL byte yields `true` (the ctor compares the loaded byte to 0
  and logs `true`/`false`); whether `pclKeyWriteData` expects the decoded
  `0/1` or the raw coding byte with bit `02h` set is not established here
  (that is the W27 write-path question; the write symbol is
  `pclKeyWriteData` in the same library, vaddr `0x356283bc`, file offset
  `0x83bc`).
- `mDateTimeDispKey.load(temp) = ` / `... FAILED` strings exist in the master
  library and are consistent with the `onValueChanged` reload path, but their
  exact call sites were not needed for this note.
- The process attribution (`UIFwkMasterProcess`) follows from `HMIMaster`
  being the master object and the binary containing the 87-key ERG manifest;
  the key list in the binary is data, the ctor code is in `libHMIMasterLib`.

## 7. No-claim

- No runtime claim: no boot was performed, no console was read, and it is not
  claimed that setting the key alone makes clock/temperature pixels appear.
  `NAC_RT_GRAB_STATUSLINE=1` (safe composited grab) is still needed to judge
  pixels.
- Not claimed: the exact semantics of `pclKeyWriteData` for a Coding key
  (masked bit vs raw byte); the exact PCL key namespace/prefix inside PAS; and
  whether PAS is up early enough for `HMIMaster`'s ctor read (ordering).

## 8. Single next observation that moves the blocker

Boot one gated guest with **PAS up** (`org.genivi.persistence.admin`) and the
key `ERG_DSN_BTEL_DATE_TIME_DISP_000` set to a non-zero value **before**
`UIFwkMasterProcess` constructs `HMIMaster` (or write it at runtime with
`pclKeyWriteData` and rely on the change notification), then grep the HMI
console for:

1. `CSettingsManager::ctor mDateTimeDispKey = true` (boot-time read) **or** the
   `onValueChanged` reload; and
2. the statusline readout changing from `avail=0` to `avail=1`.

If (1) appears but `avail` stays 0, the next discriminator is the
shared-memory map itself (master and app not sharing the block / wrong block
generation). If (1) never appears, PAS/`pclKeyReadData` did not return the key
and the write/ordering path (W27) is the blocker. Either way this is the first
run that can distinguish "key unset" from "key set but not propagated".

`vehicle_tested=false`, `installable=false`.
