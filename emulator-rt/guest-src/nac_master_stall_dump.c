/* nac_master_stall_dump.c - SIGUSR1 thread dump inside the live master.
 *
 * Diagnostic observer for the intermittent master init stall. When the guard
 * sees that the master requested org.ovip.uifwk and has not taken ownership,
 * it sends SIGUSR1 to the master. This handler runs IN the master and records
 * the interrupted pc/lr/sp from the signal context plus the kernel's own view
 * of the thread (/proc/self/wchan, /proc/self/stack, /proc/self/stat) and of
 * every thread in the process (MS_DUMP_THREAD, wchan per tid). The dump is
 * written to stderr AND appended to /tmp/nac-master-dump.log, since the
 * emulated UART drops most of a multi-line burst (probe-a4, 2026-12-04: only
 * MS_DUMP_END survived). A compact MS_DUMP_ONE line is printed first so the
 * essential pc/lr/sp survives even when the rest is lost.
 *
 * Nothing is modified: no debugger, no ptrace, no signal side effects beyond
 * the dump, no reply is produced or faked. Inert unless NAC_MASTER_DUMP=1.
 * Bounded: NAC_MASTER_DUMP_MAX dumps per process (default 3).
 *
 * Output (one block per signal):
 *   MS_DUMP_BEGIN pid=<pid> sig=<n> n=<count> pc=0x<hex> lr=0x<hex> sp=0x<hex>
 *   MS_DUMP_ONE pid=<pid> pc=0x<hex> lr=0x<hex> sp=0x<hex>
 *   MS_DUMP_WCHAN <wchan of the thread that ran the handler>
 *   MS_DUMP_THREAD tid=<n> comm=<name> state=<S> wchan=<channel>
 *   MS_DUMP_STACK <kernel stack lines, when the kernel provides them>
 *   MS_DUMP_STAT  <thread state>
 *   MS_DUMP_END
 *
 * MS_DUMP_WCHAN is /proc/self/wchan of the handler's own thread, which is
 * running by definition while the handler executes, so it normally reads "0".
 * The per-thread MS_DUMP_THREAD rows are the authority on who is blocked and
 * where; MS_DUMP_STAT's first field names the handling tid.
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int getpid(void);
extern void *fopen(const char *, const char *);
extern int fclose(void *);
extern char *fgets(char *, int, void *);
extern int putc(int, void *);
extern void *opendir(const char *);
extern void *readdir(void *);
extern int closedir(void *);
typedef struct _IO_FILE FILE;
extern FILE *stderr;

#define SIGUSR1_NR 10
/* glibc ARM struct sigaction: handler, sigset_t (128 bytes), flags, restorer.
 * SA_SIGINFO is what makes the third handler argument a real ucontext_t; a
 * plain signal() handler gets only the signal number, so the old code's
 * "ucontext" pointer was whatever r1/r2 held (2026-12-06: it faulted at
 * 0x25c reading words[0x5c/4]). */
#define SA_SIGINFO 4

struct sigaction_abi {
    void *handler;
    unsigned long mask[32];
    int flags;
    void *restorer;
};
extern int sigaction(int, const struct sigaction_abi *,
                     struct sigaction_abi *);

/* glibc 2.18 armhf struct dirent (ino_t/off_t are 32-bit here). */
struct nac_dirent {
    unsigned long d_ino;
    long d_off;
    unsigned short d_reclen;
    unsigned char d_type;
    char d_name[256];
};

static int dump_count;

static void put_text(FILE *f, const char *s)
{
    while (*s) putc((int)(unsigned char)*s++, f);
}

static void put_dec(FILE *f, unsigned long value)
{
    char num[24];
    int k = 0;
    if (value == 0) num[k++] = '0';
    while (value > 0) { num[k++] = (char)('0' + value % 10); value /= 10; }
    while (k > 0) putc((int)(unsigned char)num[--k], f);
}

static void put_hex8(FILE *f, unsigned long value)
{
    static const char hex[] = "0123456789abcdef";
    char num[16];
    int k = 0, i;
    if (value == 0) num[k++] = '0';
    while (value > 0) { num[k++] = hex[value & 0xf]; value >>= 4; }
    for (i = 0; i < 8 - k; ++i) putc('0', f);
    while (k > 0) putc((int)(unsigned char)num[--k], f);
}

/* Print a bounded number of lines of one /proc/self/<file>. */
static void dump_proc(FILE *f, const char *label, const char *file)
{
    char path[64], line[512];
    FILE *in;
    int n = 0, o = 0;
    {
        const char *pre = "/proc/self/";
        while (*pre) path[o++] = *pre++;
    }
    while (*file && o < (int)sizeof path - 1) path[o++] = *file++;
    path[o] = 0;
    in = fopen(path, "r");
    if (!in) return;
    while (n < 14 && fgets(line, sizeof line, in)) {
        int l = 0;
        while (line[l] && line[l] != '\n') l++;
        line[l] = 0;
        if (!l) break;
        put_text(f, label);
        putc(' ', f);
        put_text(f, line);
        putc('\n', f);
        ++n;
    }
    fclose(in);
}

/* One MS_DUMP_THREAD line per /proc/self/task/<tid>, with wchan and state. */
static void dump_threads(FILE *f)
{
    void *dir = opendir("/proc/self/task");
    struct nac_dirent *de;
    if (!dir) return;
    while ((de = (struct nac_dirent *)readdir(dir)) != 0) {
        const char *name = de->d_name;
        char path[96], line[512], comm[64], wchan[64];
        FILE *in;
        int o;
        if (!(name[0] >= '0' && name[0] <= '9')) continue;
        o = 0;
        {
            const char *pre = "/proc/self/task/";
            while (*pre) path[o++] = *pre++;
        }
        while (*name && o < (int)sizeof path - 32) path[o++] = *name++;
        /* comm */
        {
            const char *suf = "/comm";
            int o2 = o;
            while (*suf) path[o2++] = *suf++;
            path[o2] = 0;
        }
        comm[0] = 0;
        in = fopen(path, "r");
        if (in) {
            if (!fgets(comm, sizeof comm, in)) comm[0] = 0;
            fclose(in);
        }
        /* wchan */
        {
            const char *suf = "/wchan";
            int o2 = o;
            while (*suf) path[o2++] = *suf++;
            path[o2] = 0;
        }
        wchan[0] = 0;
        in = fopen(path, "r");
        if (in) {
            if (!fgets(wchan, sizeof wchan, in)) wchan[0] = 0;
            fclose(in);
        }
        /* stat: report the whole bounded line; the state char is field 3 */
        {
            const char *suf = "/stat";
            int o2 = o;
            while (*suf) path[o2++] = *suf++;
            path[o2] = 0;
        }
        line[0] = 0;
        in = fopen(path, "r");
        if (in) {
            if (!fgets(line, sizeof line, in)) line[0] = 0;
            fclose(in);
        }
        put_text(f, "MS_DUMP_THREAD ");
        put_text(f, de->d_name);
        put_text(f, " comm=");
        {
            int i = 0;
            while (comm[i] && comm[i] != '\n') { putc((int)(unsigned char)comm[i], f); ++i; }
        }
        put_text(f, " wchan=");
        {
            int i = 0;
            while (wchan[i] && wchan[i] != '\n') { putc((int)(unsigned char)wchan[i], f); ++i; }
        }
        put_text(f, " stat=");
        {
            int i = 0;
            while (line[i] && line[i] != '\n') { putc((int)(unsigned char)line[i], f); ++i; }
        }
        putc('\n', f);
    }
    closedir(dir);
}

static void dump_to(FILE *f, int sig, unsigned long pc, unsigned long lr,
                    unsigned long sp)
{
    put_text(f, "MS_DUMP_BEGIN pid=");
    put_dec(f, (unsigned long)getpid());
    put_text(f, " sig=");
    put_dec(f, (unsigned long)sig);
    put_text(f, " n=");
    put_dec(f, (unsigned long)dump_count);
    put_text(f, " pc=0x");
    put_hex8(f, pc);
    put_text(f, " lr=0x");
    put_hex8(f, lr);
    put_text(f, " sp=0x");
    put_hex8(f, sp);
    putc('\n', f);
    put_text(f, "MS_DUMP_ONE pid=");
    put_dec(f, (unsigned long)getpid());
    put_text(f, " pc=0x");
    put_hex8(f, pc);
    put_text(f, " lr=0x");
    put_hex8(f, lr);
    put_text(f, " sp=0x");
    put_hex8(f, sp);
    putc('\n', f);
    dump_proc(f, "MS_DUMP_WCHAN", "wchan");
    dump_threads(f);
    dump_proc(f, "MS_DUMP_STACK", "stack");
    dump_proc(f, "MS_DUMP_STAT", "stat");
    put_text(f, "MS_DUMP_END\n");
}

static void dump_handler(int sig, void *info, void *uctx)
{
    long max = 3;
    const char *v = getenv("NAC_MASTER_DUMP_MAX");
    volatile unsigned *words = (volatile unsigned *)uctx;
    FILE *file;
    (void)info;
    if (!words) return;
    if (v && v[0]) max = strtol(v, 0, 10);
    if (max <= 0 || dump_count >= max) return;
    ++dump_count;
    /* ucontext_t, ARM EABI (4-byte words): uc_flags at +0, uc_link at +4,
     * stack_t at +8 (12 bytes), so uc_mcontext (struct sigcontext: trap_no,
     * error_code, oldmask, r0..r10, fp, ip, sp, lr, pc, cpsr, fault_address)
     * starts at +0x14 and arm_sp/arm_lr/arm_pc land at +0x54/+0x58/+0x5c.
     * Same offsets as libNacCrash.so (nac_crash.c u[21]/u[22]/u[23]); the
     * earlier +0x38/+0x40/+0x44 read arm_r6/r8/r9 and produced addresses
     * outside every executable mapping (probe-a5, 2026-12-04). */
    file = fopen("/tmp/nac-master-dump.log", "a");
    dump_to(stderr, sig, (unsigned long)words[0x5c / 4],
            (unsigned long)words[0x58 / 4], (unsigned long)words[0x54 / 4]);
    if (file) {
        dump_to(file, sig, (unsigned long)words[0x5c / 4],
                (unsigned long)words[0x58 / 4], (unsigned long)words[0x54 / 4]);
        fclose(file);
    }
}

__attribute__((constructor)) static void nac_stall_dump_init(void)
{
    const char *v = getenv("NAC_MASTER_DUMP");
    struct sigaction_abi sa;
    int i;
    if (!v || v[0] != '1' || v[1] != '\0') return;
    /* sigaction(SA_SIGINFO), not signal(): only then is the third argument a
     * genuine ucontext_t, which is the whole point of this observer. */
    sa.handler = (void *)dump_handler;
    sa.flags = SA_SIGINFO;
    sa.restorer = 0;
    for (i = 0; i < 32; ++i) sa.mask[i] = 0;
    sigaction(SIGUSR1_NR, &sa, 0);
    put_text(stderr, "NAC_MASTER_DUMP_READY pid=");
    put_dec(stderr, (unsigned long)getpid());
    putc('\n', stderr);
}
