# f3-carplay-b6 — why the shipped CarPlayApplication never reaches setClientProperties

Working log for this package (current truth for the board stays in
`notes/STATUS-2026-11-29.md`; this file is evidence + method only).

`vehicle_tested=false`, `installable=false`. No firmware, NAND, eMMC or SWL byte
is written by anything in here.

## 0. What the shipped code does — from the shipped image, not from a guess

| fact | source |
|---|---|
| `main()` starts `CCarPlayAppLogicMain`, moves it to a thread, starts it, then calls `CarPlayHMICore::CreateHMICoreInstance(ICarPlayAppLogic::getInstance(), getHMIAppFwkInterface())` and `QGuiApplication::exec()` | `CarPlayApplication` @0xaf88–0xb250 (exported `main`, `.text`) |
| `CCarPlayAppLogicMain::onStartApplication()` calls `CCarPlayDiagnosis::isCarPlayAvailable()`; **false** → `qWarning "CarPlay session is not enabled"` + `emitStopApplication()` | `libCarPlayAL.so.1.0.0` @0x37d49ca8, `decomp/libCarPlayAL.c` "onStartApplication" |
| **true** → `getHMIAppFwkInterface()->vtable[0x30]()` (the interface *start*) + `emitStartApplication()` | same, @0x37d49fbc |
| `isCarPlayAvailable()` returns `this+8` and selects its two log strings from that field | `libCarPlayAL` @0x37d831bc |
| `this+8` (`DIAG_DIPO_ON_OFF`) is written by the SSW/persistence read path: `readCarPlayAvailabilityKeyFromSSWConfig::appFwk_scGetFeature`, `"Carplay Feature coded available, checking persistency key"`, `"Carplay Feature NOT available"` | strings @0x37e20738 / 0x37e20780 / 0x37e207bc |
| telecoding key ships `00` | `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` (SysCfgMapCodingFile.xml), note `carplay-fleet-wrapup-2026-11-29.md` |

So `setClientProperties` is downstream of a gate the app evaluates **before it
builds any UI**. The question the task asks is whether the shipped image prints
that refusal in our guest (config/value bound) or never gets there (our lane).

## 1. Why the existing lane could not answer it

`evidence/carplay-fleet2-run3`: the app log held exactly the 8 bridge lines then
`QInotify…`; `app_log_lines: []`, `app_first_nonbridge_line: null`. The log is
written only by `qDebug`/`qWarning`, and the stock unit runs
`QT_QPA_PLATFORM=wayland` while the combined lane forces `minimalegl` — the
`QPA` difference invalidates "the log stops here, therefore the app stops here".

## 2. The two evidence windows (one gated boot each)

`sh evidence/carplay-2026-12-01/f3-combined-boot.sh 1` — **clean**: the shipped
`/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0`, untouched.

`sh evidence/carplay-2026-12-01/f3-combined-boot.sh 2` — **probe**: the same
binary with `/usr/lib/ovip/Conn/libCarPlayAL.so.1` bind-mounted over by
`libCarPlayAL.so.1.probe` (`prepare-probe.py`), a byte-copy whose only change is
`mov r0,#1` at 0x37d832c4, i.e. `isCarPlayAvailable()` returns **true**.
sha256 of both are in `f3-probe-sha256.txt`. Nothing is installed and no
telecoding value is written — this asks the embedded code "what comes after the
gate", which is the only way to separate *gate closed* from *lane broken*.

Guest-side probe (`emulator-rt/guest/f3-carplay-probe.sh`, packed into the
payload) prints one block: `F3_APP_PID`, `F3_APP_STATE`, `F3_APP_THREADS`,
`F3_MAPS` (filtered for CarPlay/AL/HMI/Qt), `F3_MAP_AL`, `F3_PRELOAD_MAPPED`,
`F3_QMLDIR`, `F3_APP_OPEN_QML`, `F3_LOG_BYTES/LINES`,
`F3_FIRST_NONBRIDGE_*`, the whole app log, then `F3_CAPP_END`.

## 3. Result

(pending — see NOTES.md at wrap)
