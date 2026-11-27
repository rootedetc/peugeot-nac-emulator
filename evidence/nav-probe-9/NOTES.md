# nav-probe-9 — nav stack after PCL fix: what GenKit/NavKit do next, and the NDS crash pins

**Date:** 2026-11-27 ~14:20–17:40 UTC · **Host:** 5-vCPU Debian-13 sandbox, QEMU 7.2.22, `NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 NAC_RT_NAV_WAIT_SECS=900 NAC_RT_STAT_SPY=1 NAC_RT_DLT=1 NAC_RT_DBUS_WATCH=1`, interactive combined lane via extra.cmd. snapshot=on. **vehicle_tested=false, installable=false.**

## Observed (key-lines.txt / console.log)

GenKit (sha256 `3d58c6ad…3790`, extracted from rootfs-sd.img read-only) startup sequence with the PCL fix:

```
NAC_FAKE_UNIT ok unit=genkit.service pid=8452
pclInitLibrary app=genkit shutdown=0 rc=0
RegisterPersAdminNotification (org.genivi.persistence.admin) ok=0x74c01460
persIpcRegisterToPAS app=genkit rc=0
g_bus_own_name name=com.tomtom.lifecyclemanager.Consumer id=1
g_bus_own_name name=com.tomtom.weather.WeatherInfo id=2
```

- GenKit **never** calls `g_bus_own_name` for `org.genivi.navigationcore.*` — it stops after the two TomTom names; genkit.log ends at `logCfg.xml … Loading..`. Main thread in `poll_schedule_timeout`, PCL loops (`pcom_pcl_loop`) alive. So the navigationcore name ownership is gated on a later init step (TomTom lifecycle / NDS engine — i.e. on NavKitApp, which crashes).
- NavKitApp (sha256 `aed78b5b…73df`) now also gets `pclInitLibrary app=navkit rc=0` (PAS register ok) but then **SIGSEGV in libNavKit.NDS.so**: `bt#2..#39 libNavKit.NDS.so [0x38f8b2cc]` — a repeated frame: at 0x38f8b2cc the code does `ldr lr,[r5]; ldr ip,[lr,#8]; blx ip` with `r5=r1` (first arg) — a virtual call through a bad/looping pointer. libNavKit.NDS.so sha256 `ff996fbe…9510` (52 MB, .text vaddr 0x37bb0290).
- Preceding log line: `CTextFactoryDataTree::Open : file emulator-fdt.txt does not exist`. The NDS lib strings say `Ensure working folder is set and emulator-fdt.txt is present in it!` / `No device code! Gonna crash now!` — the crash is the missing device FDT file (provisioned per unit on the real car's RW partition; not in the boot bundle).
- Live test: wrote the FDT blob embedded in NavKitApp (base64 `MIIBIj…QAB`) as `/media/datastore_rw/nav/navengine/emulator-fdt.txt` and relaunched — **same crash at 0x38f8b2cc**. So the file content format is not just that blob (or the crash is elsewhere); needs Ghidra REA of the CFDTDeviceInformation parse + the 0x38f8b2cc caller.
- NSM state at the time: GetNodeState (5,1), GetApplicationMode (0,4); watch log shows NodeState i2→i5 and LUC session signals — NSM is not the gate.
- `/media/nav/map/PSA.NKS` present (16 KB stub from nav-app-data-resource.tar.gz); genkit config points map_base_path=/media/nav/map — fine.

## Conclusion / next

PCL -32 fully fixed (both GenKit and NavKit rc=0). The nav tile is now blocked by the NavKit NDS crash (missing device FDT / 0x38f8b2cc), and behind that by GenKit's navigationcore name ownership. Next: REA the FDT parse + crash caller (Ghidra on libNavKit.NDS.so sha ff996fbe…), or stage a correctly-formatted emulator-fdt.txt (opt-in lane fixture, emulator-only), or fall back to T-NAV-2 mock `org.genivi.navigationcore.*` providers (services only, never fake map pixels).
