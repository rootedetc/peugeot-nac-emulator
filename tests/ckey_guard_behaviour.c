/* ckey_guard_behaviour.c -- host driver for the REAL guest shim source.
 *
 * Links emulator-rt/guest-src/nac_ckey_guard.c against a stub dlsym (the fake
 * "next" CPersistence::CKey::getFilePath) and stub fprintf/stderr, then:
 *   1. gate ON  (arg "on"):  out-slots pre-set to garbage must reach the fake
 *      real as NULL / 0 / -1, the return value must pass through, and the
 *      NAC_CKEY_GUARD marker must be printed;
 *   2. gate OFF (arg "off"): the shim must be a pure pass-through (out-slots
 *      untouched, no marker);
 *   3. gate ON, 9000 further calls: the marker must stay bounded.
 *
 * Usage: ckey_guard_behaviour on|off
 * Build: cc -o /tmp/ckey-harness tests/ckey_guard_behaviour.c \
 *            emulator-rt/guest-src/nac_ckey_guard.c
 */
/* No libc headers: the harness must see the shim's declarations unshadowed
 * (the guest build has no glibc headers either). Declared by hand instead. */
extern int printf(const char *, ...);
extern int setenv(const char *, const char *, int);
extern int strcmp(const char *, const char *);
extern char *strstr(const char *, const char *);
typedef __SIZE_TYPE__ size_t;
extern int vsnprintf(char *, unsigned long, const char *, __builtin_va_list);

/* The shim declares its own fprintf/stderr (no libc headers in the guest
 * build); capture its stderr here instead of touching the host's. */
static char cap[16 * 1024];
static size_t cap_len;

int fprintf(void *stream, const char *fmt, ...)
{
    __builtin_va_list ap;
    int r;
    (void)stream;
    __builtin_va_start(ap, fmt);
    r = vsnprintf(cap + cap_len, sizeof cap - cap_len, fmt, ap);
    __builtin_va_end(ap);
    if (r > 0) cap_len = (cap_len + (size_t)r < sizeof cap)
                             ? cap_len + (size_t)r : sizeof cap - 1;
    return r;
}

void *stderr = (void *)0x2;

static int fake_real_calls;

static int fake_real_getFilePath(char **path, unsigned int *size, int *handle)
{
    fake_real_calls++;
    /* Record the out-slot VALUES without dereferencing them (a gate-off run
     * hands garbage pointer values straight through). */
    if (path) printf("REAL path=%p\n", (void *)*path);
    if (size) printf("REAL size=%u\n", *size);
    if (handle) printf("REAL handle=%d\n", *handle);
    return 42;
}

void *dlsym(void *handle, const char *symbol)
{
    (void)handle;
    if (symbol &&
        strcmp(symbol, "_ZN12CPersistence4CKey11getFilePathEPPcPjPi") == 0)
        return (void *)fake_real_getFilePath;
    return (void *)0;
}

extern int _ZN12CPersistence4CKey11getFilePathEPPcPjPi(char **path,
                                                       unsigned int *size,
                                                       int *handle);

int main(int argc, char **argv)
{
    int on = argc > 1 && strcmp(argv[1], "on") == 0;
    int gate_hits = 0, marker_lines = 0, fails = 0;
    char *path = (char *)0x1;
    unsigned int size = 7;
    int handle = 9;
    int i, rc;

    setenv("NAC_RT_CKEY_GUARD", on ? "1" : "0", 1);

    rc = _ZN12CPersistence4CKey11getFilePathEPPcPjPi(&path, &size, &handle);

    if (rc != 42) { fails++; printf("FAIL rc=%d want=42\n", rc); }
    if (fake_real_calls != 1) {
        fails++;
        printf("FAIL real_calls=%d want=1\n", fake_real_calls);
    }
    if (on) {
        if (path != (char *)0) { fails++; printf("FAIL path=%p want=NULL\n", (void *)path); }
        if (size != 0) { fails++; printf("FAIL size=%u want=0\n", size); }
        if (handle != -1) { fails++; printf("FAIL handle=%d want=-1\n", handle); }
        if (!strstr(cap, "NAC_CKEY_GUARD")) {
            fails++;
            printf("FAIL marker missing\n");
        }
        /* Bounded marker: the 9000 further calls below may add at most two
         * lines (hits 4096 and 8192) to the first one. */
        for (i = 0; i < 9000; i++) {
            char *p = (char *)0x1;
            unsigned int s = 7;
            int h = 9;
            _ZN12CPersistence4CKey11getFilePathEPPcPjPi(&p, &s, &h);
            if (p != (char *)0 || s != 0 || h != -1) gate_hits++;
        }
        if (gate_hits != 0) {
            fails++;
            printf("FAIL guard missed %d of 9000 repeated calls\n", gate_hits);
        }
        {
            const char *m = cap;
            while ((m = strstr(m, "NAC_CKEY_GUARD")) != 0) {
                marker_lines++;
                m += 14;
            }
        }
        if (marker_lines > 3) {
            fails++;
            printf("FAIL marker not bounded: %d lines\n", marker_lines);
        }
    } else {
        if (path != (char *)0x1) {
            fails++;
            printf("FAIL gate-off cleared path=%p\n", (void *)path);
        }
        if (size != 7) { fails++; printf("FAIL gate-off cleared size=%u\n", size); }
        if (handle != 9) { fails++; printf("FAIL gate-off cleared handle=%d\n", handle); }
        if (strstr(cap, "NAC_CKEY_GUARD")) {
            fails++;
            printf("FAIL gate-off printed a marker\n");
        }
    }

    printf("%s\n", fails ? "RESULT FAIL" : "RESULT PASS");
    return fails != 0;
}
