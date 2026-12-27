/* nac_runup_hold.c - opt-in HMI timing shim for the run-up window.
 *
 * Why (apps-m5/m8/m10 vs m11/m13/m14): HMIMaster::notifyAlive only takes the
 * show branch when `this[0x1c9] == 0` (decomp 0x37764304:
 * `if (0x29c && 0x1c9 == 0) { if (mRequestedAppId.indexOf(name) != -1)
 * startLUCApp(); }`). The HMI's CHMIInternalApplicationMain calls
 * setRunupComplete() during its own startup, which flips that byte to 1, after
 * which a later app sltAlive can never start the LUC app. In the passing runs
 * the app's sltAlive arrived before that call; in the failing runs it arrived
 * after (runup_done after=1 precedes the app notify in the trace).
 *
 * This shim defers the FIRST CHMIInternalApplicationMain::setRunupComplete()
 * by NAC_RT_RUNUP_HOLD_SECS (default 20 s) with one helper thread, then calls
 * the original exactly once. While held, repeated calls are swallowed (a second
 * original call would defeat the purpose). It changes no pixels and no
 * firmware, and is inert unless NAC_RT_RUNUP_HOLD=1.
 *
 * Honest label: this is a TIMING ACCOMMODATION for the emulator, not the real
 * unit's steady-state switch (which uses a path we have not reconstructed).
 * The HK enable stays the explicit sltSetFirstTimeRunupIsDone call.
 *
 * Markers (HMI stderr -> /tmp/nac-combined-hmi.log):
 *   NAC_RUNUP_HOLD loaded=1
 *   NAC_RUNUP_HOLD defer_s=20 self=0x..
 *   NAC_RUNUP_HOLD swallowed self=0x..
 *   NAC_RUNUP_HOLD fired self=0x..
 *   NAC_RUNUP_HOLD missing_symbol (if dlsym fails: inert, no call)
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long write(int, const void *, unsigned long);
extern int pthread_create(unsigned long *, const void *, void *(*)(void *), void *);
extern int usleep(unsigned int);
extern int open(const char *, int);

#define RTLD_NEXT ((void *)-1l)
#define BUF 160
#define RUNUP_SYM "_ZN27CHMIInternalApplicationMain16setRunupCompleteEv"

static void *real_runup;
static int hold_state;   /* 0 = not seen, 1 = deferring, 2 = fired */

/* Write to stderr (the HMI log) AND /dev/console (the serial console), so the
 * markers survive even when the HMI-log tail is not dumped by a witness. */
static void emit(const char *b, int n)
{
    static int con = -2;
    if (n <= 0 || n >= BUF + 32) return;
    (void)write(2, b, (unsigned long)n);
    if (con == -2) con = open("/dev/console", 1 /* O_WRONLY */);
    if (con >= 0) (void)write(con, b, (unsigned long)n);
}

static int hold_enabled(void)
{
    static int cached = -1;
    if (cached < 0) {
        const char *e = getenv("NAC_RT_RUNUP_HOLD");
        cached = (e && e[0] == '1' && e[1] == '\0') ? 1 : 0;
    }
    return cached;
}

static int hold_seconds(void)
{
    const char *e = getenv("NAC_RT_RUNUP_HOLD_SECS");
    long v = e ? strtol(e, 0, 10) : 0;
    if (v <= 0) v = 20;
    if (v > 300) v = 300;
    return (int)v;
}

static void call_real(void *self)
{
    if (!real_runup)
        real_runup = dlsym(RTLD_NEXT, RUNUP_SYM);
    if (real_runup)
        ((void (*)(void *))real_runup)(self);
}

struct runup_hold {
    void *self;
    int secs;
};
static struct runup_hold pending;   /* one deferral per process */

static void *hold_thread(void *arg)
{
    struct runup_hold *h = (struct runup_hold *)arg;
    char b[BUF];
    int n;
    int left = h->secs;
    while (left > 0) {
        int step = left > 5 ? 5 : left;
        (void)usleep((unsigned int)step * 1000000u);
        left -= step;
    }
    n = snprintf(b, sizeof b, "NAC_RUNUP_HOLD fired self=%p\n", h->self);
    emit(b, n);
    hold_state = 2;
    call_real(h->self);
    return 0;
}

void nac_runup_hold(void *self) __asm__(RUNUP_SYM);
void nac_runup_hold(void *self)
{
    char b[BUF];
    int n;
    unsigned long tid;
    int secs;

    if (!hold_enabled()) {
        call_real(self);
        return;
    }
    if (!real_runup)
        real_runup = dlsym(RTLD_NEXT, RUNUP_SYM);
    if (!real_runup) {
        n = snprintf(b, sizeof b, "NAC_RUNUP_HOLD missing_symbol\n");
        emit(b, n);
        return;
    }
    if (hold_state == 0) {
        hold_state = 1;
        secs = hold_seconds();
        pending.self = self;
        pending.secs = secs;
        n = snprintf(b, sizeof b,
                     "NAC_RUNUP_HOLD defer_s=%d self=%p\n", secs, self);
        emit(b, n);
        if (pthread_create(&tid, 0, hold_thread, &pending) != 0) {
            n = snprintf(b, sizeof b,
                         "NAC_RUNUP_HOLD thread_failed self=%p\n", self);
            emit(b, n);
            hold_state = 2;
            call_real(self);
        }
        return;
    }
    if (hold_state == 1) {
        n = snprintf(b, sizeof b, "NAC_RUNUP_HOLD swallowed self=%p\n", self);
        emit(b, n);
        return;
    }
    call_real(self);
}

__attribute__((constructor)) static void nac_runup_hold_ctor(void)
{
    if (hold_enabled()) {
        char b[BUF];
        int n = snprintf(b, sizeof b, "NAC_RUNUP_HOLD loaded=1\n");
        emit(b, n);
    }
}
