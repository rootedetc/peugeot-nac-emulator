/* AudioSystemAdapter writes synchronously to a VUC audio encoder that the
 * native virtual board does not enable. Report the missing transport through
 * write(2), so the adapter can continue to serve its stock D-Bus objects. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

__attribute__((constructor))
static void nac_vuc_audio_offline_loaded(void)
{
    const char msg[] = "NAC_STOCK_VUC_AUDIO_OFFLINE loaded=1\n";
    ssize_t (*real_write)(int, const void *, size_t) = dlsym(RTLD_NEXT, "write");

    if (real_write)
        real_write(STDERR_FILENO, msg, sizeof msg - 1);
}

ssize_t write(int fd, const void *buf, size_t count)
{
    static int reported;
    const char device[] = "/dev/vuc_aud";
    char link[32], target[sizeof device];
    int saved_errno = errno;
    ssize_t (*real_write)(int, const void *, size_t) = dlsym(RTLD_NEXT, "write");

    snprintf(link, sizeof link, "/proc/self/fd/%d", fd);
    if (readlink(link, target, sizeof target) == sizeof device - 1 &&
        memcmp(target, device, sizeof device - 1) == 0) {
        if (!__atomic_exchange_n(&reported, 1, __ATOMIC_RELAXED)) {
            const char msg[] = "NAC_STOCK_VUC_AUDIO_OFFLINE tx=ENODEV\n";
            if (real_write)
                real_write(STDERR_FILENO, msg, sizeof msg - 1);
        }
        errno = ENODEV;
        return -1;
    }

    if (!real_write) {
        errno = ENOSYS;
        return -1;
    }
    errno = saved_errno;
    return real_write(fd, buf, count);
}
