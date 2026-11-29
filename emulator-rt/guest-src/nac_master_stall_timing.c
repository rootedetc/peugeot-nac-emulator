/* nac_master_stall_timing.c - wall-clock ms on the master's D-Bus calls.
 *
 * Diagnostic observer for the intermittent master init stall (a master that is
 * alive but never owns org.ovip.uifwk). The committed offline diff
 * (evidence/apps-2026-11-28/home-fleet-m24/ROOT-CAUSE-PROBE.md) compared the
 * two boots' call ORDER, which is identical up to the master's registration
 * round; the missing dimension is time. This preload stamps the monotonic ms of
 * every QDBusMessage::createMethodCall in the process that loads it, so a gap
 * before or after RequestName becomes visible.
 *
 * Read-only: the original is called immediately with the original arguments,
 * no message is altered and none is answered. Loaded only by
 * tools/master_stall_probe.py (the guard appends it to the master's own
 * LD_PRELOAD); inert unless NAC_MASTER_TIMING=1.
 *
 * ABI (the same one the tracked bridge observer in nac_stream_bridge.c uses):
 * QDBusMessage::createMethodCall returns through a hidden sret pointer and
 * takes four QString const references.
 *
 * Output: NAC_MASTER_CALL_MS t=<ms> pid=<pid> svc=<s> iface=<i> method=<m>
 */
extern void *dlsym(void *, const char *);
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern int getpid(void);
extern long syscall(long, ...);
typedef void *pointer;
typedef struct _IO_FILE FILE;
extern FILE *stderr;
#define RTLD_NEXT ((void *)-1L)

static long call_ms(void)
{
    /* __NR_clock_gettime is 263 on ARM EABI; CLOCK_MONOTONIC is 1. */
    struct nac_timespec { long tv_sec; long tv_nsec; } ts[1];
    if (syscall(263L, 1L, ts) != 0) return 0;
    return ts[0].tv_sec * 1000L + ts[0].tv_nsec / 1000000L;
}

/* QString private layout: d-pointer at +0, size at +4, UTF-16 data at d+16.
 * Decoded only for the log line; the original receives the untouched object. */
static const char *qs_label(const void *qs, char *buf, int cap)
{
    const char *d;
    const unsigned short *data;
    int len, i, n = 0;
    if (!qs) return "-";
    d = *(const char *const *)qs;
    if (!d) return "-";
    data = *(const unsigned short *const *)(d + 16);
    len = *(const int *)(d + 4);
    if (!data || len < 0 || len > 256) return "-";
    for (i = 0; i < len && n < cap - 1; ++i) {
        unsigned us = data[i];
        buf[n++] = (us >= 0x20 && us < 0x7f) ? (char)us : '?';
    }
    buf[n] = 0;
    return buf;
}

static int timing_on(void)
{
    static int cached = -1;
    if (cached < 0) {
        const char *e = getenv("NAC_MASTER_TIMING");
        cached = (e && e[0] == '1' && e[1] == '\0') ? 1 : 0;
    }
    return cached;
}

void *_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_(
    void *out, const void *service, const void *path, const void *iface,
    const void *method) __asm__("_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_");

void *_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_(
    void *out, const void *service, const void *path, const void *iface,
    const void *method)
{
    static void *real;
    if (!real)
        real = dlsym(RTLD_NEXT, "_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_");
    if (timing_on()) {
        char b1[96], b2[96], b3[96];
        long t = call_ms();
        const char *s = qs_label(service, b1, sizeof b1);
        const char *i = qs_label(iface, b2, sizeof b2);
        const char *m = qs_label(method, b3, sizeof b3);
        fprintf(stderr, "NAC_MASTER_CALL_MS t=%ld pid=%d svc=%s iface=%s method=%s\n",
                t, getpid(), s, i, m);
    }
    return real ? ((void *(*)(void *, const void *, const void *, const void *,
                              const void *))real)(out, service, path, iface, method)
                : 0;
}

__attribute__((constructor)) static void nac_stall_timing_init(void)
{
    if (timing_on())
        fprintf(stderr, "NAC_MASTER_TIMING_READY pid=%d\n", getpid());
}
