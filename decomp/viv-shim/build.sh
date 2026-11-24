#!/bin/sh
# build.sh — PROTOTYPE BUILD RECIPE.  NOT TO BE RUN IN THIS READ-ONLY TASK.
#
# Produces an ARM EABI5 shared object to be LD_PRELOAD-ed into usr/bin/winston
# inside the QEMU guest (firmware w4-44.07.33.32, eglibc 2.18, kernel 3.10).
#
# HARD REQUIREMENTS (from prior emulator work, notes/REALTIME-EMU.md):
#   * target: arm-linux.3.10.0-gnueabihf.2.18   (guest eglibc 2.18)
#   * -nostdlib : do NOT link a startup/crt or a second libc.  Undefined libc
#     symbols (open/ioctl/mmap/memcpy/calloc/dlsym/...) resolve at load time
#     from the process's ALREADY-loaded guest libc / libdl.
#   * NEVER -z now / -Wl,-z,now / BIND_NOW: lld's BIND_NOW segfaults the
#     eglibc 2.18 ld.so on these ARM targets.  Lazy PLT binding is required.
#   * -fPIC -shared, no -flto (keeps the 32 gco* symbols exported verbatim),
#     no version script that would hide the interposed names.
#
# The resulting libVivShim.so must be placed in the guest (initrd/overlay) and
# winston started with:
#   LD_PRELOAD=/path/libVivShim.so /usr/bin/winston -c /etc/wayland/compositor.conf
# plus the existing diagnostic env (QT_QPA_PLATFORM etc.) for the client apps.
set -eu

ZIG=${ZIG:-zig}
TARGET=arm-linux.3.10.0-gnueabihf.2.18
OUT=${OUT:-libVivShim.so}

SRCS="viv_shim.c viv_surf.c viv_2d.c viv_nacf.c"

# NOTE: intentional absence of -z now / -Wl,-z,now / -Wl,--no-as-needed with
# BIND_NOW.  -Wl,--exclude-libs is not used; the 32 gco* definitions must stay
# dynamically visible so they win over libGAL.so in the LD_PRELOAD lookup order.
"$ZIG" cc \
    -target "$TARGET" \
    -shared -fPIC -nostdlib \
    -O2 -fno-lto -fno-stack-protector \
    -Wl,-soname,libVivShim.so \
    -Wl,--no-undefined \
    -o "$OUT" $SRCS

# Verify (host, read-only):
#   file libVivShim.so                 -> ELF 32-bit LSB shared object, ARM, EABI5
#   llvm-readelf -d libVivShim.so      -> no BIND_NOW / FLAGS_1 NOW bit
#   nm -D libVivShim.so | grep gco     -> exactly 32 gco* defined symbols
#   nm -D libVivShim.so | grep -E ' (open|open64|ioctl|mmap|munmap|close|access)$'
#
# SYMBOL CHECKLIST (32 gco* — must all be T/W in nm -D):
#   gco2D_Blit gco2D_DisableAlphaBlend gco2D_EnableAlphaBlendAdvanced
#   gco2D_FilterBlitEx2 gco2D_Flush gco2D_SetClipping gco2D_SetGenericSource
#   gco2D_SetPixelMultiplyModeAdvanced gco2D_SetSource
#   gco2D_SetSourceGlobalColorAdvanced gco2D_SetTarget
#   gcoHAL_Commit gcoHAL_Get2DEngine gcoOS_DeviceControl
#   gcoOS_InitLocalDisplayInfo gcoSURF_Construct gcoSURF_ConstructWrapper
#   gcoSURF_CopyPixels gcoSURF_Destroy gcoSURF_GetAlignedSize
#   gcoSURF_GetColorType gcoSURF_GetFormat gcoSURF_GetSize gcoSURF_GetTiling
#   gcoSURF_Lock gcoSURF_MapUserSurface gcoSURF_QueryFormat
#   gcoSURF_ReferenceSurface gcoSURF_SetBuffer gcoSURF_SetColorType
#   gcoSURF_SetWindow gcoSURF_Unlock
