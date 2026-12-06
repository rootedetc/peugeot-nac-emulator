/* nac_master_fault.c - record the faulting pc/lr/sp behind the shipped
 * master's own crash backtracer.
 *
 * The shipped UIFwkMasterProcess installs a backtracer from libHMIUtils
 * (uifwk::utils::installBacktracer). Its SIGSEGV handler prints only a few
 * return addresses and no faulting pc (probe-a2/a5, 2026-12-04), and the
 * bridge's reporter is overridden by it. This observer interposes sigaction
 * (and signal) so it can remember the handler the shipped code installs,
 * install its own wrapper, print the ARM ucontext pc/lr/sp + siginfo fault
 * address, and then chain to the shipped handler so its backtrace still runs.
 *
 * Read-only: no reply, no name, no signal is sent to any other process. Inert
 * unless NAC_MASTER_FAULT=1. Marker:
 *   NAC_MASTER_FAULT pid=<n> sig=<n> pc=0x... lr=0x... sp=0x... addr=0x...
 */
typedef unsigned long ulong;
typedef unsigned int uint;

extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern int getpid(void);
extern int open(const char *, int, ...);
extern long write(int, const void *, ulong);
extern int close(int);
extern int kill(int, int);

#define RTLD_NEXT ((void *)-1)
#define SIGABRT_NR 6
#define SIGBUS_NR 7
#define SIGFPE_NR 8
#define SIGSEGV_NR 11
#define SIGILL_NR 4
#define SA_SIGINFO 4
#define SIG_DFL ((void *)0)
#define SIG_IGN ((void *)1)

struct sigaction_abi {
    void *handler;
    ulong mask[32];
    int flags;
    void *restorer;
};

struct saved {
    int used;
    void *handler;
    int flags;
};

static struct saved saved_abrt, saved_bus, saved_fpe, saved_segv, saved_ill;
static int (*real_sigaction)(int, const struct sigaction_abi *,
                             struct sigaction_abi *);
static int enabled;

static struct saved *slot(int sig)
{
    switch (sig) {
    case SIGABRT_NR: return &saved_abrt;
    case SIGBUS_NR: return &saved_bus;
    case SIGFPE_NR: return &saved_fpe;
    case SIGSEGV_NR: return &saved_segv;
    case SIGILL_NR: return &saved_ill;
    default: return 0;
    }
}

static void append(char *b, int *o, const char *s)
{
    while (*s) b[(*o)++] = *s++;
}

static void append_dec(char *b, int *o, unsigned long v)
{
    char n[24]; int k = 0;
    if (v == 0) n[k++] = '0';
    while (v > 0) { n[k++] = (char)('0' + v % 10); v /= 10; }
    while (k > 0) b[(*o)++] = n[--k];
}

static void append_hex(char *b, int *o, unsigned long v)
{
    static const char h[] = "0123456789abcdef";
    char n[16]; int k = 0, i;
    if (v == 0) n[k++] = '0';
    while (v > 0) { n[k++] = h[v & 0xf]; v >>= 4; }
    for (i = 0; i < 8 - k; ++i) b[(*o)++] = '0';
    while (k > 0) b[(*o)++] = n[--k];
}

static void emit(int sig, unsigned long pc, unsigned long lr,
                 unsigned long sp, unsigned long addr)
{
    char b[192]; int o = 0, fd;
    append(b, &o, "NAC_MASTER_FAULT pid=");
    append_dec(b, &o, (unsigned long)getpid());
    append(b, &o, " sig=");
    append_dec(b, &o, (unsigned long)sig);
    append(b, &o, " pc=0x");
    append_hex(b, &o, pc);
    append(b, &o, " lr=0x");
    append_hex(b, &o, lr);
    append(b, &o, " sp=0x");
    append_hex(b, &o, sp);
    append(b, &o, " addr=0x");
    append_hex(b, &o, addr);
    b[o++] = '\n';
    write(2, b, (ulong)o);
    fd = open("/tmp/nac-master-fault.log", 1 | 0x40 | 0x200, 0644);
    if (fd >= 0) { write(fd, b, (ulong)o); close(fd); }
}

static void fault_handler(int sig, void *info, void *uctx)
{
    volatile unsigned *w = (volatile unsigned *)uctx;
    struct saved *s = slot(sig);
    /* ARM EABI ucontext_t: uc_mcontext.arm_sp/arm_lr/arm_pc at
     * +0x54/+0x58/+0x5c, fault_address at +0x64 (same offsets as
     * libNacCrash.so). The earlier +0x38/+0x40/+0x44 read arm_r6/r8/r9. */
    unsigned long addr = (unsigned long)w[0x64 / 4];
    (void)info;
    emit(sig, (unsigned long)w[0x5c / 4], (unsigned long)w[0x58 / 4],
         (unsigned long)w[0x54 / 4], addr);
    if (s && s->used && s->handler != SIG_DFL && s->handler != SIG_IGN) {
        if (s->flags & SA_SIGINFO)
            ((void (*)(int, void *, void *))s->handler)(sig, info, uctx);
        else
            ((void (*)(int))s->handler)(sig);
        return;
    }
    /* Preserve the fatal default: reset and re-raise. */
    {
        struct sigaction_abi d;
        int i;
        d.handler = SIG_DFL;
        d.flags = 0;
        d.restorer = 0;
        for (i = 0; i < 32; ++i) d.mask[i] = 0;
        if (real_sigaction) real_sigaction(sig, &d, 0);
    }
    kill(getpid(), sig);
}

int sigaction(int signum, const struct sigaction_abi *act,
              struct sigaction_abi *oldact)
{
    struct saved *s;
    if (!real_sigaction)
        real_sigaction = dlsym(RTLD_NEXT, "sigaction");
    if (!real_sigaction) return -1;
    if (!enabled || !act || !(s = slot(signum)))
        return real_sigaction(signum, act, oldact);
    if (act->handler != SIG_DFL && act->handler != SIG_IGN) {
        struct sigaction_abi mine = *act;
        s->used = 1;
        s->handler = act->handler;
        s->flags = act->flags;
        mine.handler = (void *)fault_handler;
        mine.flags = (act->flags | SA_SIGINFO);
        return real_sigaction(signum, &mine, oldact);
    }
    return real_sigaction(signum, act, oldact);
}

void *signal(int signum, void *handler)
{
    struct sigaction_abi old, sa;
    struct saved *s;
    if (!real_sigaction)
        real_sigaction = dlsym(RTLD_NEXT, "sigaction");
    if (!real_sigaction) return (void *)-1;
    if (!enabled || !(s = slot(signum)))
        return real_sigaction(signum, 0, &old) == 0 ? old.handler : (void *)-1;
    real_sigaction(signum, 0, &old);
    sa = old;
    sa.handler = handler;
    sigaction(signum, &sa, 0);
    return old.handler;
}

__attribute__((constructor)) static void nac_master_fault_init(void)
{
    const char *v = getenv("NAC_MASTER_FAULT");
    if (!v || v[0] != '1' || v[1] != '\0') return;
    enabled = 1;
    real_sigaction = dlsym(RTLD_NEXT, "sigaction");
    write(2, "NAC_MASTER_FAULT_READY\n", 23);
}
