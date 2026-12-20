/* AudioSystemAdapter writes synchronously to a VUC audio encoder that the
 * native virtual board does not enable. Report the missing transport through
 * write(2), so the adapter can continue to serve its stock D-Bus objects. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

/* Emit the load marker without calling into libc or dlsym during loader
 * init: dlsym(RTLD_NEXT, "write") from the constructor recursion-crashed the
 * adapter (SIGSEGV before main). The ARM EABI write syscall is 4. */
#ifdef NAC_VUC_AUDIO_RAW_WRITE
extern void NAC_VUC_AUDIO_RAW_WRITE(const char *, size_t);
static void nac_vuc_audio_raw_write(const char *buf, size_t len)
{
    NAC_VUC_AUDIO_RAW_WRITE(buf, len);
}
#elif defined(__arm__) && defined(__linux__)
static void nac_vuc_audio_raw_write(const char *buf, size_t len)
{
    register int r0 __asm__("r0") = STDERR_FILENO;
    register const char *r1 __asm__("r1") = buf;
    register size_t r2 __asm__("r2") = len;
    register int r7 __asm__("r7") = 4;

    __asm__ volatile("svc 0"
                     : "+r"(r0)
                     : "r"(r1), "r"(r2), "r"(r7)
                     : "memory");
}
#else
#error "NAC_VUC_AUDIO_RAW_WRITE must name the host test hook"
#endif

__attribute__((constructor))
static void nac_vuc_audio_offline_loaded(void)
{
    static const char msg[] = "NAC_STOCK_VUC_AUDIO_OFFLINE loaded=1\n";

    nac_vuc_audio_raw_write(msg, sizeof msg - 1);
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
