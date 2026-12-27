// SPDX-License-Identifier: GPL-3.0-or-later
/* Adapted from DrumSlayers, cluster-media/erg/iio_shim.c.
 * Replace NAC ImageIO persistence devices with files for a guest without OIP. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define KERNEL "/proc/oip/ssw/shm_access/"
#define GET_SIZE 0x80045f02u

#ifdef O_TMPFILE
#define NEED_MODE(flags) (((flags) & O_CREAT) || (((flags) & O_TMPFILE) == O_TMPFILE))
#else
#define NEED_MODE(flags) ((flags) & O_CREAT)
#endif

#define OPEN(name) \
int name(const char *path, int flags, ...) { \
    static int (*real)(const char *, int, ...); \
    mode_t mode = 0; char *mapped = NULL; int result; \
    if (NEED_MODE(flags)) { \
        va_list ap; va_start(ap, flags); mode = va_arg(ap, int); va_end(ap); \
    } \
    if (!real) *(void **)(&real) = dlsym(RTLD_NEXT, #name); \
    if (!strncmp(path, KERNEL, sizeof KERNEL - 1)) { \
        const char *dir = getenv("IIO_DIR"); \
        if (asprintf(&mapped, "%s/%s", dir ? dir : "/var/lib/nac-iio", \
                     path + sizeof KERNEL - 1) < 0) { errno = ENOMEM; return -1; } \
        path = mapped; \
    } \
    result = real(path, flags, mode); \
    free(mapped); return result; \
}
OPEN(open)
OPEN(open64)

int ioctl(int fd, unsigned long request, ...)
{
    static int (*real)(int, unsigned long, void *);
    va_list ap; void *arg;
    va_start(ap, request); arg = va_arg(ap, void *); va_end(ap);
    if (request == GET_SIZE) {
        char link[64], target[4096]; struct stat st; ssize_t n;
        snprintf(link, sizeof link, "/proc/self/fd/%d", fd);
        n = readlink(link, target, sizeof target - 1);
        if (n > 0) {
            target[n] = '\0';
            if (strstr(target, "/iio_") && !fstat(fd, &st)) {
                if (!arg) { errno = EFAULT; return -1; }
                *(unsigned *)arg = (unsigned)st.st_size;
                return 0;
            }
        }
    }
    if (!real) *(void **)(&real) = dlsym(RTLD_NEXT, "ioctl");
    return real(fd, request, arg);
}
