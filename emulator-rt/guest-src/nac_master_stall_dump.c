/* nac_master_stall_dump.c - SIGUSR1 thread dump inside the live master.
 *
 * Diagnostic observer for the intermittent master init stall. When the guard
 * sees that the master requested org.ovip.uifwk and has not taken ownership,
 * it sends SIGUSR1 to the master. This handler runs IN the master and records
 * the interrupted pc/lr/sp from the signal context plus the kernel's own view
 * of the thread (/proc/self/wchan, /proc/self/stack, /proc/self/stat). The
 * dump is written to stderr, i.e. into the guard's /tmp/nac-hmi-master.log.
 *
 * Nothing is modified: no debugger, no ptrace, no signal side effects beyond
 * the dump, no reply is produced or faked. Inert unless NAC_MASTER_DUMP=1.
 * Bounded: NAC_MASTER_DUMP_MAX dumps per process (default 3).
 *
 * Output (one block per signal):
 *   MS_DUMP_BEGIN pid=<pid> sig=<n> n=<count> pc=0x<hex> lr=0x<hex> sp=0x<hex>
 *   MS_DUMP_WCHAN <kernel wait channel>
 *   MS_DUMP_STACK <kernel stack lines, when the kernel provides them>
 *   MS_DUMP_STAT  <thread state>
 *   MS_DUMP_END
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int getpid(void);
extern int signal(int, void *);
extern void *fopen(const char *, const char *);
extern int fclose(void *);
extern int fgets(char *, int, void *);
extern int putc(int, void *);
typedef struct _IO_FILE FILE;
extern FILE *stderr;

#define SIGUSR1_NR 10

static int dump_count;

static void put_text(const char *s)
{
    while (*s) putc((int)(unsigned char)*s++, stderr);
}

static void put_dec(unsigned long value)
{
    char num[24];
    int k = 0;
    if (value == 0) num[k++] = '0';
    while (value > 0) { num[k++] = (char)('0' + value % 10); value /= 10; }
    while (k > 0) putc((int)(unsigned char)num[--k], stderr);
}

static void put_hex8(unsigned long value)
{
    static const char hex[] = "0123456789abcdef";
    char num[16];
    int k = 0, i;
    if (value == 0) num[k++] = '0';
    while (value > 0) { num[k++] = hex[value & 0xf]; value >>= 4; }
    for (i = 0; i < 8 - k; ++i) putc('0', stderr);
    while (k > 0) putc((int)(unsigned char)num[--k], stderr);
}

/* Print a bounded number of lines of one /proc/self/<file>. */
static void dump_proc(const char *label, const char *file)
{
    char path[64], line[512];
    FILE *f;
    int n = 0, o = 0;
    {
        const char *pre = "/proc/self/";
        while (*pre) path[o++] = *pre++;
    }
    while (*file && o < (int)sizeof path - 1) path[o++] = *file++;
    path[o] = 0;
    f = fopen(path, "r");
    if (!f) return;
    while (n < 14 && fgets(line, sizeof line, f)) {
        int l = 0;
        while (line[l] && line[l] != '\n') l++;
        line[l] = 0;
        if (!l) break;
        put_text(label);
        putc(' ', stderr);
        put_text(line);
        putc('\n', stderr);
        ++n;
    }
    fclose(f);
}

static void dump_handler(int sig, void *info, void *uctx)
{
    long max = 3;
    const char *v = getenv("NAC_MASTER_DUMP_MAX");
    volatile unsigned *words = (volatile unsigned *)uctx;
    (void)info;
    if (v && v[0]) max = strtol(v, 0, 10);
    if (max <= 0 || dump_count >= max) return;
    ++dump_count;
    /* ucontext_t, ARM EABI (4-byte): uc_mcontext.arm_sp has no VFP padding
     * here, so sp is at +0x38, lr at +0x40 and pc at +0x44 of the context. */
    put_text("MS_DUMP_BEGIN pid=");
    put_dec((unsigned long)getpid());
    put_text(" sig=");
    put_dec((unsigned long)sig);
    put_text(" n=");
    put_dec((unsigned long)dump_count);
    put_text(" pc=0x");
    put_hex8((unsigned long)words[0x44 / 4]);
    put_text(" lr=0x");
    put_hex8((unsigned long)words[0x40 / 4]);
    put_text(" sp=0x");
    put_hex8((unsigned long)words[0x38 / 4]);
    putc('\n', stderr);
    dump_proc("MS_DUMP_WCHAN", "wchan");
    dump_proc("MS_DUMP_STACK", "stack");
    dump_proc("MS_DUMP_STAT", "stat");
    put_text("MS_DUMP_END\n");
}

__attribute__((constructor)) static void nac_stall_dump_init(void)
{
    const char *v = getenv("NAC_MASTER_DUMP");
    if (!v || v[0] != '1' || v[1] != '\0') return;
    signal(SIGUSR1_NR, (void *)dump_handler);
    put_text("NAC_MASTER_DUMP_READY pid=");
    put_dec((unsigned long)getpid());
    putc('\n', stderr);
}
