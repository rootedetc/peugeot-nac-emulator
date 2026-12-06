# `afw::datetime::EStatus`: 0..3, identity-mapped; 1 = valid, 2/3 = "Invalid"

Offline RE only (static disassembly; no QEMU, no firmware edits). Answers the
2026-12-06 queue item "RE the `DATETIME_STATUS` 1-vs-3 enum (sha256+addresses)"
and closes the B3 status-value question.

`vehicle_tested=false`, `installable=false`.

## Artifacts (sha256)

| Artifact | sha256 |
|---|---|
| `usr/lib/ovip/AppFwk/Domains/libAfwDateTimeService.so` | `a82540ed4ea15e9c99ae8a0a428ddc8b48dc0b9a0788a64ffa4ba98e2194a57c` |
| `usr/lib/ovip/GroupsPlugins/libInternalApplicationGroupPlugin.so` | `c6b050004989b3e126b9583ae40cc00aa957775598cda959ce5681919b4f3282` |
| `usr/bin/CarInfo` | `62596a28d36f7cbc1e934ed1138ae0f6b86f60a388e3a0d705506869ec95b755` |

(pinned copies under `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`).

## 1. The HMI side keeps the raw byte; the enum is 4 wide

`libAfwDateTimeService.so`:

```
CDateTimeServiceImpl::onDateTimeStatusUpdated(unsigned char)   0x7ea0
  0x7ea0..0x7ee8  prologue + qDebug guard
  0x7ee4  cmp lr, #3 ; bgt 0x7f18      ; >3 is the "unexpected" log path
  0x7eec  str r4, [r6, #0x2c]           ; cache raw status at this+0x2c
  0x7ef0  mov r0, r6
  0x7ef4  mov r1, r4
  0x7ef8  bl 0x65a0                     ; QMetaObject::activate
                                        ;   business signal dateTimeStatusUpdated(EStatus)
CDateTimeServiceImpl::getDateTimeStatus()                      0x7904
  returns the cached byte (this+0x2c)
getDbusDateTimeStatus()                                        0x8780
  0x87cc  cmp fp, #3 ; bgt 0x89f0       ; same 0..3 domain on the wire byte
  stores the byte verbatim; no remap table exists in the range checks
```

Strings: `0x10e74 DateTimeService: onDateTimeStatusUpdated with value:`,
`0x10d04 DateTimeService: getDateTimeStatus returned:`,
`0x11050 ... getDateTimeStatus obtain:`.

**Conclusion:** the CarInfo `GetDateTimeStatus` byte is the `EStatus` value
(identity, 0..3). No 1→3 or 3→1 translation happens in the HMI service.

## 2. What TimeGroup does per value (`getTime`, a pull)

`libInternalApplicationGroupPlugin.so`, `TimeGroup::getTime` `0x79fc`:

```
0x7bdc  add r0, r4, #0x20            ; m_pDateTimeClient (GenericServiceClient)
0x7bf0  ldr r3, [sl, #0x50]          ; vptr+0x50 = vtable+0x58 = getDisplayTypeFormat
0x7bfc  ldr sb, [r1, #0x5c]          ; vptr+0x5c = vtable+0x64 = getDateTimeStatus
0x7c4c  cmp sl, #3
0x7c50  addls pc, pc, sl, lsl #2     ; switch on EStatus
0x7c58  b 0x7e94                     ; status 0
0x7c5c  b 0x7e60                     ; status 1
0x7c60  b 0x7e20                     ; status 2
0x7c64  b 0x7e20                     ; status 3
```

* **0** → `0x7e94`: `strb r0,[r4,#0x44]` and `[r4,#0x45]` = 0 → both
  availability bytes false (labels hidden).
* **1** → `0x7e60`: reads `getTimeDisplayFormat` (vtable `+0x54`), builds the
  clock text with the 24H literal `"hh"` (`.rodata 0xee78`, reached from
  `0x7e94 + 0x6fe4`) or the 12H branch; no "Invalid" extension.
* **2 and 3** → `0x7e20`: `extension` is set to the 7-char literal `"Invalid"`
  (`.rodata 0xeeb8`, reached from `0x7e34 + 0x7084`). The QML binds
  `text: extension !== "Invalid" ? hours + ":" + minutes : "--:--"`
  (`SETTINGS_0001_Group_TimeLogic_WHD.qml` in the plugin's qrc), so 2/3 render
  `--:--` regardless of the system time.

`TimeGroup::sltDateTimeStatusUpdated` `0x86f4` only logs the value and calls
`TimeGroup::getTime` (`bl 0x599c` → PLT → `0x79fc`); the same is true for the
other three slots (`sltSystemTimeChanged` `0x8458`, `sltTimeFormatReceived`
`0x8590`, `sltDisplayTypeUpdated` `0x8858`). **The signals are triggers; the
value is pulled through the IDateTimeService getters + `ASN_getDateTime`.**

## 3. Where 3 comes from in CarInfo

`usr/bin/CarInfo`:

```
SensorProxy::processBsiDateTime     0x2f874
  0x2f8e0 ldrh  r2, [r5]            ; uint16 year  (logged as uint16)
  0x2f8e8 ldrb  sl, [r4, #2]        ; month
  0x2f8f4 ldrb  lr, [r4, #3]        ; day
  0x2f8f0 ldrb  ip, [r4, #4]        ; hour
  0x2f8fc ldrb  r2, [r4, #5]        ; minute
  0x2f900 ldrb  r3, [r4, #6]        ; second
```

So the packed frame is **7 bytes**, not 5. The per-field validator
(`0x30458`, called by the five clock-field handlers, e.g. `0x30660` and
`0x308c4`) returns `1` for `0..125`, `2` for `0x7e`, `3` for `0x7f`, a
negative signed byte, or `>125`. The composite (`0x304d8`) stores status `1`
only when every field is `1`, `3` when any field is `3`, else `2`, and calls
the emit path (`0x30574` → `0x2fcc8` → `DateTimeStatusUpdated`).

With the mock's old 5-byte frame every clock id carried
`26.11.24.12.11` (run3 marker `NAC_MOCK_VEHICLE_SEND ... id=735 len=5
bytes=26.11.24.12.11`). The shipped per-id dispatch hands each clock handler
only the first payload byte (`SensorProxy` dispatch: `g_variant_iter_loop(...)`
then `ldrb r1, [sp, #3]` at `0x318dc/0x31900/0x31920/...`), so every field
saw `26`; the handler whose validator is `1..12` (`0x308c4`, month) rejected
it → field status `3` → composite `3` → `extension="Invalid"` → `--:--`. The
2026-12-01 run3 readout (`DATETIME_STATUS value=3`) is exactly this, not a
CarInfo refusal of `SetTime` (that run had `CLOCK_SET ok=1`).

Fix committed on `zeron/orch-status-d1` (`50e6f24`): the mock's packed frame
is 7 bytes (uint16 year + mo/da/hh/mm/ss), and the default per-id one-byte
path (year 26, month 11, day 24, hour 12, minute 11) is the valid one.

## 4. Consequences for the B3 acceptance

* The pixels need `EStatus == 1` **and** a `getTime` refresh after TimeGroup
  subscribes. Either condition alone is unobservable/no-claim.
* `status 2` is not "valid but unsynchronised"; like 3 it prints `--:--`. Only
  `1` prints the clock.
* The new guest probes log the post-slot availability bytes
  (`display_type_exit avail=? valid=?`, `status_updated_exit ...`), so one run
  separates "signal never reached the client" from "pull gated".
