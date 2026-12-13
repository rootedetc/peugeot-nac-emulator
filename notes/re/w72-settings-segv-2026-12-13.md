# Wave 72 Settings crash analysis (offline)

Wave 71 console logs for slots 3, 4 and 5 record signal 11 in SettingsApp
(PIDs 3933, 3977 and 4074). Stock 44.07.33.32 ARM disassembly places PC
0x34fe9e00 at libc-2.18 strlen's first ldrb r2,[r0]. The unreadable string
comes from libOvipLogger.so.1 logger::LogBuffer::operator<<(char*), which
moves r6 into r0 at 0x37072dcc and calls strlen@plt at 0x37072dd0.
LR 0x37072dd4 is the next mov r1,r6. The overlapping libNmeImage address
calls memcpy and that library is absent from the SettingsApp dependency walk.

The stock DT_NEEDED walk by basename resolved 69 ELF files including the
app. Four libraries import this logger overload. The strongest candidate is
libSettingsHMILib UserProfiles::CProfileConfiguration::getPersistenceProfilePicturesPath
calling CKey::getFilePath at 0x37855354, 0x378553d8 and 0x3785545c.
libHMIUtils calls pclFileCreatePath at 0x3754fd0c with path and size on
the stack, stores the handle, then loads *path at 0x3754fd74 and logs it
at 0x3754fd78 even on failure. An untouched output can contain stale data.
A null output is equally unsafe. The console lacks r0 and the next caller,
so neither this producer nor a particular key or PCL failure code is proven.

The shipped notify unit requires and follows Wayland and the UIFwk master.
It sets Wave1 QML imports, Qt plugin paths and XDG_RUNTIME_DIR, and launches
SettingsApp -platform wayland. These markers match Mesa discovery. Slot 3
shows broker language and settings signals before the crash. The temporary
Wave 71 boot image was gone, so its packed drop-in could not be verified.
No evidence singles out a missing Qt variable, bus service or device.

The shim overlay now always includes Settings in Mesa discovery and adds
a Settings-only RAM preload alongside the Wayland bridge. It forwards PCL
calls, preserves successful outputs and negative handles, and supplies a
readable empty string and zero length on error. Zig is needed at overlay
assembly. No broker suppression. Check NAC_SETTINGS_PCL_PATH on service
stderr, stable bus ownership, absence of SEGV and actual gear navigation
at (1809,141) in a future gated snapshot=on run. No runtime claim.

vehicle_tested=false, installable=false, installability_verified=false.
