/* nac_master_gate_probe.c - the B8 gate, observed from INSIDE the master.
 *
 * What this answers (notes/re/b8-master-stall-2026-12-07.md, §2-§3):
 *   ~half the boots leave UIFwkMasterProcess alive but never owning
 *   org.ovip.uifwk.  The gate is a no-retry AND inside the shipped library:
 *
 *     HMIMaster::notifyHMIMasterInitialized   libHMIMasterLib.so.1.0.0
 *     sha256 0af842e0…, module offset 0x61a08, ARM (not Thumb):
 *
 *        if (this[0xf7] == 0 && this[0xf5] != 0 && this[0xf6] != 0)
 *            emit sgnHMIMasterInitialized();  this[0xf7] = 1;
 *
 *   [0xf5] is set ONLY by HMIMaster::onUserChangeDetected  (strb @ 0x61ed4)
 *   [0xf6] is set ONLY by HMIMaster::sltNSMSyncFinished    (strb @ 0x61c68)
 *   [0xf7] is set ONLY by notifyHMIMasterInitialized       (strb @ 0x61bf4)
 *   (exhaustive strb/str sweep over .text/.plt/.init of the pinned library.)
 *
 * What this does - an OBSERVER, opt-in, default OFF
 *   Loaded into UIFwkMasterProcess only, via NAC_MASTER_PRELOAD (the opt-in
 *   path the stall-timing observer already uses; hmi-start.sh
 *   master_preload_env).  The constructor resolves the live library base from
 *   /proc/self/maps, verifies five pinned instruction words, then places a
 *   branch at the head of notifyHMIMasterInitialized into a trampoline that
 *   (a) logs the gate bytes read from the live HMIMaster object and (b)
 *   reproduces the shipped prologue's effect before continuing at fn+16.
 *
 *   Prologue handling (why it is safe): the four words at the new entry are
 *
 *       0x61a08 ldr  r3, [pc, #0x200]     ; pool word  = &GOT-ish base
 *       0x61a0c ldr  r2, [pc, #0x200]     ; pool word  = -.L.got offset
 *       0x61a10 add  r3, pc, r3           ; r3 = pool_value + pc
 *       0x61a14 ldr  ip, [pc, #0x1fc]     ; pool word  = _ZTV sanity / ptr
 *
 *   These are position dependent, so the trampoline does NOT copy them.  It
 *   reads the SAME three literal words from the ORIGINAL pool (addresses are
 *   known: fn+8+0x200, fn+8+0x200, fn+12+0x1fc) and re-computes r3 = lit +
 *   (fn + 0x18), r2 = lit2, ip = lit3 with plain movw/movt-free sequences
 *   (absolute ldr from our own literal pool).  The moment both `ldr`s run they
 *   are at fn's pc, so `fn + 0x18` is the exact original value.  Anything that
 *   does not decode to this pinned 4-word shape is REFUSED (no patch at all).
 *
 * Honesty
 *   * It never writes [0xf5]/[0xf6]/[0xf7], never emits the init signal,
 *     never owns a name, never answers a D-Bus call, never fakes a reply.
 *   * Every printed field is read from the live object.  `state=` is derived
 *     and its inputs (f5/f6/f7) are printed in the same line.
 *   * Inert unless NAC_RT_MASTER_GATE=1.  Any mismatch logs
 *     NAC_MASTER_GATE_PATCH_REFUSED and installs nothing, so a different
 *     library build can never be corrupted by this shim.
 *   * The trampoline is built only from a verified shape; the shipped body
 *     from fn+16 onward runs from the shipped pages, unmodified.
 *
 * Pins (objdump -d on the pinned sha256; independently reproduced with
 * capstone 5.0.7):
 *   0x61a08 e59f3200  0x61a0c e59f2200  0x61a10 e08f3003  0x61a14 e59fc1fc
 *   0x61a80 e5d420f7 (ldrb r2,[r4,#0xf7])   0x61b50 e5d400f5 (ldrb r0,[r4,#0xf5])
 *   0x61b5c e5d410f6 (ldrb r1,[r4,#0xf6])   0x61bf4 e5c450f7 (strb r5,[r4,#0xf7])
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern int getpid(void);
extern long syscall(long, ...);
extern void *fopen(const char *, const char *);
extern int fclose(void *);
extern int fgets(char *, int, void *);
extern int getpagesize(void);
extern int mprotect(void *, unsigned long, int);
typedef void *pointer;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

#define PROT_READ 1
#define PROT_WRITE 2
#define PROT_EXEC 4

#define GATE_FN_OFF    0x61a08u
#define GATE_PROBE_OFF 0x61a80u
#define GATE_F5_OFF    0x61b50u
#define GATE_F6_OFF    0x61b5cu
#define GATE_F7_OFF    0x61bf4u

/* Literal-pool sites, expressed as the pc the ldr itself uses (pc = insn+8):
 *   0x61a08 ldr r3,[pc,#0x200]  ->  fn+8  + 0x200
 *   0x61a0c ldr r2,[pc,#0x200]  ->  fn+12 + 0x200
 *   0x61a14 ldr ip,[pc,#0x1fc]  ->  fn+20 + 0x1fc      (NOT fn+16!)
 * Decoded from the pinned file: 0x8f524, 0x16d8, 0x70d5c. */
#define POOL_A 0x200u    /* from fn+8  */
#define POOL_B 0x200u    /* from fn+12 */
#define POOL_C 0x1fcu    /* from fn+20 */

#define W_LDR_R3_PC  0xe59f3200u
#define W_LDR_R2_PC  0xe59f2200u
#define W_ADD_R3_PC  0xe08f3003u
#define W_LDR_IP_PC  0xe59fc1fcu
#define W_LDRB_R2_F7 0xf720d4e5u
#define W_LDRB_R0_F5 0xf500d4e5u
#define W_LDRB_R1_F6 0xf610d4e5u
#define W_STRB_R5_F7 0xf750c4e5u

/* HMIMaster field offsets the gate reads. */
#define F_F5   0xf5
#define F_F6   0xf6
#define F_F7   0xf7
#define F_F95  0xf95
#define F_F250 0x280
#define F_F4D2 0x4d2

/* The trampoline: 8 instruction slots + 4 literal slots. */
#define STUB_WORDS 12
static unsigned char g_stub[STUB_WORDS * 4] __attribute__((aligned(16)));
static unsigned g_calls;
static volatile unsigned g_armed;

static long now_ms(void)
{
    struct { long tv_sec; long tv_nsec; } ts[1];
    if (syscall(263L, 1L, ts) != 0) return 0;
    return ts[0].tv_sec * 1000L + ts[0].tv_nsec / 1000000L;
}

static int env_is(const char *name, const char *want)
{
    const char *v = getenv(name);
    if (!v) return 0;
    while (*want && *v == *want) { ++v; ++want; }
    return *v == 0 && *want == 0;
}

static void put_word(unsigned char *p, unsigned w)
{
    p[0] = (unsigned char)(w & 0xff);
    p[1] = (unsigned char)((w >> 8) & 0xff);
    p[2] = (unsigned char)((w >> 16) & 0xff);
    p[3] = (unsigned char)((w >> 24) & 0xff);
}

static unsigned get_word(const unsigned char *p)
{
    return (unsigned)p[0] | ((unsigned)p[1] << 8) | ((unsigned)p[2] << 16)
        | ((unsigned)p[3] << 24);
}

/* ---- /proc/self/maps ---------------------------------------------------- */
static int hexval(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static unsigned long parse_hex(const char **pp)
{
    unsigned long v = 0;
    int d;
    const char *p = *pp;
    while ((d = hexval((unsigned char)*p)) >= 0) { v = (v << 4) | (unsigned long)d; ++p; }
    *pp = p;
    return v;
}

static int has_suffix(const char *s, const char *suf)
{
    int n = 0, m = 0;
    while (suf[m]) ++m;
    while (s[n]) ++n;
    if (n < m) return 0;
    s += n - m;
    while (*suf) { if (*s != *suf) return 0; ++s; ++suf; }
    return 1;
}

static int find_base(unsigned long *out)
{
    FILE *f = fopen("/proc/self/maps", "r");
    char line[512];
    int n = 0;
    if (!f) return 0;
    while (n++ < 4096 && fgets(line, sizeof line, f)) {
        const char *p = line;
        unsigned long start = parse_hex(&p), off;
        if (*p != '-') continue;
        ++p;
        (void)parse_hex(&p);
        while (*p == ' ') ++p;
        if (p[0] != 'r' || p[1] != '-' || p[2] != 'x' || p[3] != 'p') continue;
        p += 4;
        while (*p == ' ') ++p;
        off = parse_hex(&p);
        while (*p && *p != '/') ++p;
        if (!*p) continue;
        if (has_suffix(p, "libHMIMasterLib.so.1.0.0") ||
            has_suffix(p, "libHMIMasterLib.so.1") ||
            has_suffix(p, "libHMIMasterLib.so")) {
            *out = start - off;
            fclose(f);
            return 1;
        }
    }
    fclose(f);
    return 0;
}

/* ---- the probe body ---------------------------------------------------- */
static int c_gate_probe(unsigned this_ptr)
{
    const volatile unsigned char *t = (const volatile unsigned char *)(unsigned long)this_ptr;
    unsigned b_f5 = t[F_F5], b_f6 = t[F_F6], b_f7 = t[F_F7];
    unsigned b_f95 = t[F_F95], b_f250 = t[F_F250], b_f4d2 = t[F_F4D2];
    const char *state;
    ++g_calls;
    if (b_f7)              state = "latch_held";
    else if (b_f5 && b_f6) state = "fired";
    else if (b_f5)         state = "waiting_f6";
    else if (b_f6)         state = "waiting_f5";
    else                   state = "waiting_both";
    fprintf(stderr,
            "NAC_MASTER_GATE_BEGIN n=%u pid=%d t=%ld\n"
            "NAC_MASTER_GATE_THIS this=0x%08x f5=%u f6=%u f7=%u f95=%u f250=%u f4d2=%u state=%s\n",
            g_calls, getpid(), now_ms(), (unsigned)this_ptr,
            b_f5, b_f6, b_f7, b_f95, b_f250, b_f4d2, state);
    return 0;
}

/* Absolute-branch helper: `ldr pc,[pc,#-4]` + .word target.  Two slots. */
static void put_far_branch(unsigned char *at, unsigned target, unsigned *slot)
{
    put_word(at, 0xe51ff004u);      /* ldr pc, [pc, #-4] */
    put_word(at + 4, target);       /* .word target      */
    *slot += 2;
}

/* b/bl with a 24-bit reach; returns 0 on success, -1 when out of range. */
static int put_rel(unsigned char *at, unsigned from, unsigned to, int link)
{
    long d = (long)to - (long)from - 8;
    if (d < -0x7fffffL || d > 0x7fffffL) return -1;
    if (d & 3) return -1;
    put_word(at, (link ? 0xeb000000u : 0xea000000u) | (unsigned)((d >> 2) & 0x00ffffffu));
    return 0;
}

static int install(unsigned long base)
{
    unsigned fn = (unsigned)(base + GATE_FN_OFF);
    unsigned stub = (unsigned)(unsigned long)g_stub;
    unsigned pagesz = (unsigned)getpagesize();
    unsigned pool_a = fn + 8 + POOL_A;
    unsigned pool_b = fn + 12 + POOL_B;
    unsigned pool_c = fn + 20 + POOL_C;
    unsigned lit_a = get_word((const unsigned char *)(unsigned long)pool_a);
    unsigned lit_b = get_word((const unsigned char *)(unsigned long)pool_b);
    unsigned lit_c = get_word((const unsigned char *)(unsigned long)pool_c);
    /* Original r3 = pool_a_value + pc, where pc = fn+16 at the `add`. */
    unsigned want_r3 = lit_a + (fn + 16);
    unsigned s = 0;        /* slot index */
    int rc;
    /* Reachability: the entry patch and the `b fn+16` are 24-bit ARM branches
     * (+-32 MiB).  A preloaded .so is mapped near the library, but the check
     * is mandatory: an unreachable stub must be refused, not patched in. */
    if ((long)fn - (long)stub > 0x7fffffL || (long)stub - (long)fn > 0x7fffffL)
        return -4;

    /* trampoline (the exact sequence verified by execution in
     * tests/test_master_gate_probe.py, which runs both paths in Unicorn):
     *   s+0  push {r4-r12, lr}                 (r4 = this, must survive)
     *   s+1  mov  r0, r4
     *   s+2  bl   c_gate_probe                 (observer, returns 0)
     *   s+3  pop  {r4-r12, lr}
     *   s+4  ldr  r3, [pc, #pool_slot_a]      ; want_r3
     *   s+5  ldr  r2, [pc, #pool_slot_b]      ; lit_b
     *   s+6  ldr  ip, [pc, #pool_slot_c]      ; lit_c
     *   s+7  b    fn+16
     *   then the three literals, then nothing.
     */
    put_word(g_stub + 4 * (s + 0), 0xe92d5ff0u);       /* push {r4-r12, lr}  */
    put_word(g_stub + 4 * (s + 1), 0xe1a00004u);       /* mov  r0, r4        */
    rc = put_rel(g_stub + 4 * (s + 2), stub + 4 * (s + 2),
                 (unsigned)(unsigned long)c_gate_probe, 1);
    if (rc != 0) return -1;
    put_word(g_stub + 4 * (s + 3), 0xe8bd5ff0u);       /* pop  {r4-r12, lr}  */
    /* literals live at s+8, s+9, s+10; compute the pc-relative immediates. */
    {
        unsigned la = stub + 4 * (s + 8), lb = stub + 4 * (s + 9), lc = stub + 4 * (s + 10);
        long d3 = (long)la - (long)(stub + 4 * (s + 4)) - 8;
        long d2 = (long)lb - (long)(stub + 4 * (s + 5)) - 8;
        long dic = (long)lc - (long)(stub + 4 * (s + 6)) - 8;
        if (d3 < 0 || d3 > 0xfff || d2 < 0 || d2 > 0xfff || dic < 0 || dic > 0xfff)
            return -1;
        put_word(g_stub + 4 * (s + 4), 0xe59f3000u | (unsigned)d3);   /* ldr r3,[pc,#d] */
        put_word(g_stub + 4 * (s + 5), 0xe59f2000u | (unsigned)d2);   /* ldr r2,[pc,#d] */
        put_word(g_stub + 4 * (s + 6), 0xe59fc000u | (unsigned)dic);  /* ldr ip,[pc,#d] */
        put_word(g_stub + 4 * (s + 8), want_r3);
        put_word(g_stub + 4 * (s + 9), lit_b);
        put_word(g_stub + 4 * (s + 10), lit_c);
        put_word(g_stub + 4 * (s + 11), 0);
    }
    rc = put_rel(g_stub + 4 * (s + 7), stub + 4 * (s + 7), fn + 16, 0);
    if (rc != 0) return -1;

    if (mprotect((void *)(unsigned long)(stub & ~(pagesz - 1)), pagesz * 2,
                 PROT_READ | PROT_WRITE | PROT_EXEC) != 0) return -2;
    if (mprotect((void *)(unsigned long)(fn & ~(pagesz - 1)), pagesz,
                 PROT_READ | PROT_WRITE | PROT_EXEC) != 0) return -3;
    rc = put_rel((unsigned char *)(unsigned long)fn, fn, stub, 0);
    if (rc != 0) return -1;
    g_armed = 1;
    fprintf(stderr, "NAC_MASTER_GATE_ARMED stub=0x%08x fn=0x%08x r3=0x%08x\n",
            stub, fn, want_r3);
    return 0;
}

__attribute__((constructor)) static void nac_master_gate_init(void)
{
    unsigned long base = 0;
    unsigned fn;
    int hits = 0, i, rc;
    static const struct { unsigned off, want; } pins[] = {
        {GATE_FN_OFF, W_LDR_R3_PC},
        {GATE_FN_OFF + 4, W_LDR_R2_PC},
        {GATE_FN_OFF + 8, W_ADD_R3_PC},
        {GATE_FN_OFF + 12, W_LDR_IP_PC},
        {GATE_PROBE_OFF, W_LDRB_R2_F7},
        {GATE_F5_OFF, W_LDRB_R0_F5},
        {GATE_F6_OFF, W_LDRB_R1_F6},
        {GATE_F7_OFF, W_STRB_R5_F7},
    };
    const int npins = (int)(sizeof pins / sizeof pins[0]);

    if (!env_is("NAC_RT_MASTER_GATE", "1"))
        return;
    if (!find_base(&base)) {
        fprintf(stderr, "NAC_MASTER_GATE_PATCH_REFUSED reason=no_maps\n");
        return;
    }
    fn = (unsigned)(base + GATE_FN_OFF);
    fprintf(stderr, "NAC_MASTER_GATE_READY pid=%d base=0x%08lx off=0x%05x mode=lib\n",
            getpid(), base, GATE_FN_OFF);
    for (i = 0; i < npins; ++i) {
        const unsigned char *p = (const unsigned char *)(unsigned long)(base + pins[i].off);
        if (get_word(p) == pins[i].want) ++hits;
    }
    fprintf(stderr, "NAC_MASTER_GATE_OPCODES ok=%d n=%d/%d\n",
            hits == npins, hits, npins);
    if (hits != npins) {
        fprintf(stderr, "NAC_MASTER_GATE_PATCH_REFUSED reason=byte_mismatch\n");
        return;
    }
    rc = install(base);
    if (rc != 0) {
        fprintf(stderr, "NAC_MASTER_GATE_PATCH_REFUSED reason=install rc=%d fn=0x%08x\n",
                rc, fn);
        return;
    }
}
