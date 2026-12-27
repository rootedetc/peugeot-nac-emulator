/* nac_radio_crash_trace.c — strictly opt-in SA_SIGINFO fault-PC logger for
 * ovip-sys-radio-app.service (RadioApp).
 *
 * Armed ONLY when NAC_RADIO_CRASH_TRACE=1 is present in the process
 * environment. When unset or != "1", the constructor returns immediately with
 * zero signal handler changes and zero output.
 *
 * Zero-header -nostdlib ABI matching emulator-rt/guest-src/nac_crash.c and
 * verified with _Static_assert against arm-linux.3.10.0-gnueabihf.2.18.
 *
 * On SIGSEGV/SIGBUS/SIGILL/SIGABRT, emits async-signal-safe register, fault
 * address, dladdr symbol/offset, and bounded frame-pointer stack lines to fd 2
 * (captured by systemd StandardError=journal+console), then restores SIG_DFL
 * and re-raises cleanly so the unit still exits with its real signal status.
 */
typedef unsigned long ulong;
typedef unsigned int uint;

extern char *getenv(const char *);
extern long write(int, const void *, ulong);
extern int getpid(void);
extern void _exit(int);
extern long syscall(long, ...);
extern void *dlsym(void *, const char *);

struct Dl_info {
    const char *dli_fname;
    void *dli_fbase;
    const char *dli_sname;
    void *dli_saddr;
};

struct sigaction_abi {
    void *handler;
    ulong mask[32];
    int flags;
    void *restorer;
};

struct stack_abi {
    void *ss_sp;
    int ss_flags;
    ulong ss_size;
};

extern int sigaltstack(const struct stack_abi *, void *);
extern int sigaction(int, const struct sigaction_abi *, void *);

#define RTLD_NEXT ((void *)-1)
#define STDERR_FD 2
#define SIG_IGN_PTR ((void *)0)
#define SA_SIGINFO_FLAG 4
#define SA_ONSTACK_FLAG 0x08000000
#define SIGILL_NUM  4
#define SIGABRT_NUM 6
#define SIGBUS_NUM  7
#define SIGSEGV_NUM 11
#define NR_GETTID 224
#define NR_TGKILL 268

static char g_altstack[65536];
static volatile int g_in_handler = 0;
static int (*g_real_sigaction)(int, const struct sigaction_abi *, void *) = 0;
static int (*g_real_dladdr)(const void *, struct Dl_info *) = 0;

static int is_enabled(void)
{
    const char *v = getenv("NAC_RADIO_CRASH_TRACE");
    return v && v[0] == '1' && v[1] == '\0';
}

static void raw_write_all(const char *buf, ulong len)
{
    ulong off = 0;
    while (off < len) {
        long n = write(STDERR_FD, buf + off, len - off);
        if (n <= 0) break;
        off += (ulong)n;
    }
}

static char *append_str(char *p, char *end, const char *s)
{
    if (!s) return p;
    while (*s && p < end) *p++ = *s++;
    return p;
}

static char *append_hex32(char *p, char *end, ulong v)
{
    static const char h[] = "0123456789abcdef";
    int shift;
    for (shift = 28; shift >= 0 && p < end; shift -= 4)
        *p++ = h[(v >> shift) & 0xf];
    return p;
}

static char *append_dec(char *p, char *end, ulong v)
{
    char tmp[24];
    int n = 0;
    if (v == 0) {
        if (p < end) *p++ = '0';
        return p;
    }
    while (v && n < (int)sizeof(tmp)) {
        tmp[n++] = (char)('0' + (v % 10));
        v /= 10;
    }
    while (n > 0 && p < end) *p++ = tmp[--n];
    return p;
}

static void emit_sym_line(const char *prefix, ulong addr)
{
    struct Dl_info info;
    char buf[512];
    char *p = buf;
    char *end = buf + sizeof(buf) - 1;

    p = append_str(p, end, prefix);
    p = append_hex32(p, end, addr);
    if (addr && g_real_dladdr && g_real_dladdr((const void *)addr, &info)) {
        if (info.dli_sname) {
            p = append_str(p, end, " sym=");
            p = append_str(p, end, info.dli_sname);
            p = append_str(p, end, "+0x");
            p = append_hex32(p, end, addr - (ulong)info.dli_saddr);
        } else {
            p = append_str(p, end, " sym=unknown");
        }
        if (info.dli_fname) {
            p = append_str(p, end, " in ");
            p = append_str(p, end, info.dli_fname);
            p = append_str(p, end, " base=0x");
            p = append_hex32(p, end, (ulong)info.dli_fbase);
            p = append_str(p, end, " off=0x");
            p = append_hex32(p, end, addr - (ulong)info.dli_fbase);
        }
    } else {
        p = append_str(p, end, " sym=unmapped");
    }
    *p++ = '\n';
    raw_write_all(buf, (ulong)(p - buf));
}

static void crash_handler(int sig, void *si, void *uc_raw)
{
    struct sigaction_abi dfl;
    char buf[384];
    char *p = buf;
    char *end = buf + sizeof(buf) - 1;
    ulong pc = 0, lr = 0, sp = 0, fp = 0;
    ulong r0 = 0, r1 = 0, r2 = 0, r3 = 0, fault = 0;
    ulong si_addr = si ? ((const ulong *)si)[3] : 0; /* ARM siginfo_t.si_addr */
    ulong pid = (ulong)getpid();
    long tid = syscall(NR_GETTID);
    int i;

    if (g_in_handler)
        _exit(128 + sig);
    g_in_handler = 1;

    if (uc_raw) {
        const ulong *u = (const ulong *)uc_raw;
        r0 = u[8];     /* uc_mcontext.arm_r0 (offset 32) */
        r1 = u[9];     /* uc_mcontext.arm_r1 (offset 36) */
        r2 = u[10];    /* uc_mcontext.arm_r2 (offset 40) */
        r3 = u[11];    /* uc_mcontext.arm_r3 (offset 44) */
        fp = u[19];    /* uc_mcontext.arm_fp (offset 76) */
        sp = u[21];    /* uc_mcontext.arm_sp (offset 84) */
        lr = u[22];    /* uc_mcontext.arm_lr (offset 88) */
        pc = u[23];    /* uc_mcontext.arm_pc (offset 92) */
        fault = u[25]; /* uc_mcontext.fault_address (offset 100) */
    }

    p = append_str(p, end, "NAC_RADIO_CRASH sig=");
    p = append_dec(p, end, (ulong)(sig > 0 ? sig : 0));
    p = append_str(p, end, " pid=");
    p = append_dec(p, end, pid);
    p = append_str(p, end, " tid=");
    p = append_dec(p, end, (ulong)(tid > 0 ? tid : 0));
    p = append_str(p, end, " pc=0x"); p = append_hex32(p, end, pc);
    p = append_str(p, end, " lr=0x"); p = append_hex32(p, end, lr);
    p = append_str(p, end, " sp=0x"); p = append_hex32(p, end, sp);
    p = append_str(p, end, " fp=0x"); p = append_hex32(p, end, fp);
    p = append_str(p, end, " r0=0x"); p = append_hex32(p, end, r0);
    p = append_str(p, end, " r1=0x"); p = append_hex32(p, end, r1);
    p = append_str(p, end, " r2=0x"); p = append_hex32(p, end, r2);
    p = append_str(p, end, " r3=0x"); p = append_hex32(p, end, r3);
    p = append_str(p, end, " si_addr=0x"); p = append_hex32(p, end, si_addr);
    p = append_str(p, end, " fault=0x"); p = append_hex32(p, end, fault);
    *p++ = '\n';
    raw_write_all(buf, (ulong)(p - buf));

    emit_sym_line("NAC_RADIO_CRASH_PC addr=0x", pc);
    emit_sym_line("NAC_RADIO_CRASH_LR addr=0x", lr);

    /* Bounded ARM frame-pointer walk. */
    if (fp && sp && fp > sp && fp < sp + 0x00800000UL && (fp & 3UL) == 0) {
        ulong cur = fp;
        for (i = 0; i < 12 && cur > sp && cur < sp + 0x00800000UL && (cur & 3UL) == 0; i++) {
            const ulong *fr = (const ulong *)cur;
            ulong nx = fr[0];
            ulong ret = fr[1];
            char prefix[64];
            char *q = prefix;
            char *qend = prefix + sizeof(prefix) - 1;
            if (!ret) break;
            q = append_str(q, qend, "NAC_RADIO_CRASH_STACK n=");
            q = append_dec(q, qend, (ulong)i);
            q = append_str(q, qend, " addr=0x");
            *q = '\0';
            emit_sym_line(prefix, ret >= 4 ? ret - 4 : ret);
            if (nx <= cur) break;
            cur = nx;
        }
    }

    /* Restore SIG_DFL and re-raise cleanly so exit status stays authentic. */
    dfl.handler = SIG_IGN_PTR;
    for (i = 0; i < 32; i++) dfl.mask[i] = 0;
    dfl.flags = 0;
    dfl.restorer = 0;
    (g_real_sigaction ? g_real_sigaction : sigaction)(sig, &dfl, 0);
    if (sig == SIGSEGV_NUM || sig == SIGBUS_NUM || sig == SIGILL_NUM)
        return; /* re-executes faulting instruction -> authentic kernel signal */
    syscall(NR_TGKILL, (long)pid, tid, (long)sig);
    _exit(128 + sig);
}

static void install_handlers(void)
{
    struct sigaction_abi sa;
    int sigs[4] = { SIGSEGV_NUM, SIGBUS_NUM, SIGILL_NUM, SIGABRT_NUM };
    int i;

    if (!g_real_sigaction)
        g_real_sigaction = (int (*)(int, const struct sigaction_abi *, void *))
            dlsym(RTLD_NEXT, "sigaction");
    if (!g_real_dladdr)
        g_real_dladdr = (int (*)(const void *, struct Dl_info *))
            dlsym(RTLD_NEXT, "dladdr");

    sa.handler = (void *)crash_handler;
    for (i = 0; i < 32; i++) sa.mask[i] = 0;
    sa.flags = SA_SIGINFO_FLAG | SA_ONSTACK_FLAG;
    sa.restorer = 0;
    for (i = 0; i < 4; i++)
        (g_real_sigaction ? g_real_sigaction : sigaction)(sigs[i], &sa, 0);
}

/* libHMIUtils may install its own backtracer after constructors run; re-arm
 * ours afterward only when NAC_RADIO_CRASH_TRACE=1. */
void nac_radio_crash_install_backtracer(void)
    __asm__("_ZN5uifwk5utils17installBacktracerEv");
void nac_radio_crash_install_backtracer(void)
{
    static void (*real_fn)(void);
    if (!real_fn)
        real_fn = (void (*)(void))dlsym(RTLD_NEXT,
                                        "_ZN5uifwk5utils17installBacktracerEv");
    if (real_fn)
        real_fn();
    if (is_enabled())
        install_handlers();
}

__attribute__((constructor))
static void nac_radio_crash_trace_ctor(void)
{
    struct stack_abi st;
    char msg[96];
    char *p = msg;
    char *end = msg + sizeof(msg) - 1;

    if (!is_enabled())
        return;

    st.ss_sp = g_altstack;
    st.ss_flags = 0;
    st.ss_size = sizeof(g_altstack);
    sigaltstack(&st, 0);
    install_handlers();

    p = append_str(p, end, "NAC_RADIO_CRASH_TRACE armed=1 pid=");
    p = append_dec(p, end, (ulong)getpid());
    *p++ = '\n';
    raw_write_all(msg, (ulong)(p - msg));
}
