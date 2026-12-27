// SPDX-License-Identifier: GPL-3.0-or-later
/* Adapted from DrumSlayers, cluster-media/tools/fb2_shim.c.
 * Capture ExportProtocol frames when /dev/fb2 is unavailable. The protocol
 * fields contain 32-bit guest addresses and are intended for an ARM guest. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#define CREATE 0x40144641u
#define SEND 0x40144643u
#define BUFFER 0x400000u
#define PICTURE 1440000u

static int fb = -1;
#ifdef O_TMPFILE
#define NEED_MODE(flags) (((flags) & O_CREAT) || (((flags) & O_TMPFILE) == O_TMPFILE))
#else
#define NEED_MODE(flags) ((flags) & O_CREAT)
#endif

#define OPEN(name) \
int name(const char *path, int flags, ...) { \
    static int (*real)(const char *, int, ...); mode_t mode = 0; \
    if (NEED_MODE(flags)) { \
        va_list ap; va_start(ap, flags); mode = va_arg(ap, int); va_end(ap); \
    } \
    if (!real) *(void **)(&real) = dlsym(RTLD_NEXT, #name); \
    if (!strcmp(path, "/dev/fb2")) return fb = real("/dev/null", O_RDWR); \
    return real(path, flags, mode); \
}
OPEN(open)
OPEN(open64)

static void frame(const char *dir, const void *buffer, size_t size)
{
    static unsigned count;
    char *part = NULL, *path = NULL;
    FILE *f;
    if (asprintf(&part, "%s/.part", dir) < 0) return;
    if (asprintf(&path, "%s/%06u", dir, count++) < 0) { free(part); return; }
    f = fopen(part, "wb");
    if (f) {
        int whole = fwrite(buffer, 1, size, f) == size;
        if (fclose(f) == 0 && whole) rename(part, path);
    }
    free(path); free(part);
}

int ioctl(int fd, unsigned long request, ...)
{
    static int (*real)(int, unsigned long, void *);
    va_list ap; void *arg;
    va_start(ap, request); arg = va_arg(ap, void *); va_end(ap);
    if (fd == fb && fd >= 0 && (request == CREATE || request == SEND)) {
        uint32_t w[5];
        if (!arg) { errno = EFAULT; return -1; }
        if (request == CREATE) {
            void *buffer = mmap(NULL, BUFFER, PROT_READ | PROT_WRITE,
                                MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
            if (buffer == MAP_FAILED) return -1;
            if ((uintptr_t)buffer > UINT32_MAX) {
                munmap(buffer, BUFFER); errno = EOVERFLOW; return -1;
            }
            w[0] = BUFFER; w[1] = (uint32_t)(uintptr_t)buffer; w[2] = 0;
            memcpy((char *)arg + 4, w, 12);
        } else {
            const char *dir = getenv("NAC_FB2_DUMP_DIR");
            memcpy(w, arg, sizeof w);
            if (w[4] > BUFFER) { errno = EINVAL; return -1; }
            if (dir && *dir && w[4])
                frame(dir, (const void *)(uintptr_t)w[1], w[4]);
        }
        return 0;
    }
    if (!real) *(void **)(&real) = dlsym(RTLD_NEXT, "ioctl");
    return real(fd, request, arg);
}
