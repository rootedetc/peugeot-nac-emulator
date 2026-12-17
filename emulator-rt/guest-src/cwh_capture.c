/*
 * cwh_capture.c — minimal AF_PACKET mDNS/AirPlay capture for the wireless-CarPlay
 * harness (guest side, stock-systemd lane).
 *
 * The NAC rootfs ships no tcpdump and no python, so a "nothing advertised"
 * result needs its own reader to answer: did the shipped stack put mDNS on the
 * wire at all, and did mdnsd answer it? This program only listens (never
 * sends) for a bounded time and prints one line per matching frame plus a final
 * COUNT line, so a silent wire and a drop at mdnsd are distinguishable.
 *
 * Output:
 *   SENT <src>:<sport> -> 224.0.0.251:5353 bytes=<n> dns=<summary>
 *   RCVD <src>:<sport> -> <dst>:<dport>      bytes=<n> dns=<summary>
 *   SYN  <src>:<sport> -> <dst>:<dport>
 *   COUNT sent=<n> rcvd=<n> syn=<n> other=<n> secs=<n> iface=<name>
 *
 * Built like the other guest helpers (zig cc, -nostdlib, linked against the
 * rootfs libc), so the handful of libc entry points are declared here with the
 * firmware's 32-bit ARM ABI instead of pulling in glibc 2.18 headers.
 * Read-only against the guest network; RAM-only output (stdout).
 */
typedef unsigned int u32;
typedef int s32;
typedef unsigned long usize;

/* The guest build is -nostdlib against the firmware's glibc 2.18 (no headers),
 * so the handful of libc entry points are declared here. CWH_HOST_TEST builds
 * the same parser on the host with real headers (test_cwh_capture_dns.c). */
#ifndef CWH_HOST_TEST
extern int printf(const char *, ...);
extern void *socket(int, int, int);
extern int bind(int, const void *, u32);
extern long recv(int, void *, usize, int);
extern int close(int);
extern int usleep(u32);
extern int snprintf(char *, usize, const char *, ...);
extern double atof(const char *);
extern int atoi(const char *);
extern int strcmp(const char *, const char *);
extern void *memset(void *, int, usize);
extern int if_nametoindex(const char *);
extern int clock_gettime(int, void *);
#endif /* !CWH_HOST_TEST */

#ifndef CWH_HOST_TEST
#define AF_PACKET 17
#define SOCK_RAW 3
#define ETH_P_ALL 0x0003
#define EAGAIN 11
#define EWOULDBLOCK 11
#define MSG_DONTWAIT 0x40
#define CLOCK_MONOTONIC 1
#endif /* !CWH_HOST_TEST */

#define MAX_LINES 40
#define MDNS_PORT 5353

#ifndef CWH_HOST_TEST
struct sockaddr_ll_hdr {
    unsigned short sll_family;
    unsigned short sll_protocol;
    int sll_ifindex;
    unsigned short sll_hatype;
    unsigned char sll_pkttype;
    unsigned char sll_halen;
    unsigned char sll_addr[8];
};

struct timespec32 {
    long tv_sec;
    long tv_nsec;
};
#endif /* !CWH_HOST_TEST */

static unsigned short be16(const unsigned char *p)
{
    return (unsigned short)((p[0] << 8) | p[1]);
}

static const char *type_name(unsigned t)
{
    if (t == 12) return "PTR";
    if (t == 33) return "SRV";
    if (t == 16) return "TXT";
    if (t == 1) return "A";
    if (t == 28) return "AAAA";
    if (t == 47) return "NSEC";
    return "?";
}

static void ip4(const unsigned char *p, char *out)
{
    snprintf(out, 20, "%u.%u.%u.%u", p[0], p[1], p[2], p[3]);
}

/* Best-effort DNS name at off; writes a NUL-terminated name and returns the
 * next offset, or -1 for a truncated message. Pointers are followed with a
 * bounded hop count. */
static int dns_name(const unsigned char *b, int len, int off, char *out, int outsz)
{
    int o = off, end = -1, hops = 0, w = 0;
    while (o >= 0 && o < len && hops < 32) {
        unsigned l = b[o];
        if (l == 0) {
            if (end < 0) end = o + 1;
            break;
        }
        if ((l & 0xC0) == 0xC0) {
            if (o + 1 >= len) return -1;
            int ptr = ((l & 0x3F) << 8) | b[o + 1];
            if (end < 0) end = o + 2;
            o = ptr;
            hops++;
            continue;
        }
        if (o + 1 + (int)l > len) return -1;
        if (w && w < outsz - 1) out[w++] = '.';
        {
            unsigned i;
            for (i = 0; i < l && w < outsz - 1; i++) {
                unsigned char c = b[o + 1 + i];
                out[w++] = (char)((c >= 32 && c < 127) ? c : '?');
            }
        }
        o += 1 + (int)l;
    }
    out[w] = 0;
    if (end < 0) end = o < 0 ? len : o;
    return end;
}

static void dns_summary(const unsigned char *b, int len, char *out, int outsz)
{
    int off = 12, w = 0;
    unsigned i;
    out[0] = 0;
    if (len < 12) { snprintf(out, outsz, "dns=short"); return; }
    w += snprintf(out + w, outsz - w, "qr=%u an=%u",
                  (b[2] >> 7) & 1, (unsigned)be16(b + 6));
    if (w >= outsz) return;
    for (i = 0; i < be16(b + 4) && w < outsz; i++) {
        char nm[128];
        int nx = dns_name(b, len, off, nm, sizeof nm);
        if (nx < 0 || nx + 4 > len) { snprintf(out + w, outsz - w, " trunc-q"); return; }
        w += snprintf(out + w, outsz - w, " q=%s/%s", nm, type_name(be16(b + nx)));
        off = nx + 4;
    }
    for (i = 0; i < be16(b + 6) && w < outsz; i++) {
        char nm[128];
        int nx = dns_name(b, len, off, nm, sizeof nm);
        int rdo, rdlen;
        unsigned rt;
        if (nx < 0 || nx + 10 > len) { snprintf(out + w, outsz - w, " trunc-rr"); return; }
        rt = be16(b + nx);
        rdlen = be16(b + nx + 8);
        rdo = nx + 10;
        if (rdo + rdlen > len) { snprintf(out + w, outsz - w, " trunc-rd"); return; }
        if (rt == 12) {
            char tgt[128];
            tgt[0] = 0;
            if (dns_name(b, len, rdo, tgt, sizeof tgt) < 0 || !tgt[0])
                snprintf(tgt, sizeof tgt, "(unparsable)");
            w += snprintf(out + w, outsz - w, " %s->PTR %s", nm, tgt);
        } else if (rt == 33 && rdlen >= 7) {
            char tgt[128];
            tgt[0] = 0;
            if (dns_name(b, len, rdo + 6, tgt, sizeof tgt) < 0 || !tgt[0])
                snprintf(tgt, sizeof tgt, "(unparsable)");
            w += snprintf(out + w, outsz - w, " %s->SRV %s:%u", nm, tgt,
                          (unsigned)be16(b + rdo + 4));
        } else if (rt == 1 && rdlen == 4) {
            char a[20];
            ip4(b + rdo, a);
            w += snprintf(out + w, outsz - w, " %s->A %s", nm, a);
        } else {
            w += snprintf(out + w, outsz - w, " %s->type%u", nm, rt);
        }
        if (w >= outsz) break;
        off = rdo + rdlen;
    }
}

#ifndef CWH_HOST_TEST
static double now(void)
{
    struct timespec32 ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}
#endif

#ifndef CWH_HOST_TEST
/*
 * Process entry point.  The kernel loads ld.so, and ld.so jumps to the ELF
 * e_entry with the argument vector on the STACK ([sp]=argc, sp+4=argv), not
 * in r0/r1.  The first build linked with `-e main`, so ld.so entered main()
 * directly: argc was ld.so's rtld_fini pointer and argv was whatever ld.so
 * left in r1, and the first strcmp(argv[i], ...) in the argument loop
 * dereferenced a wild pointer -- the signal 11 (exit 139) seen in the guest.
 *
 * The first fix handed the kernel stack to __libc_start_main (the
 * nac_ptrace.c idiom); the guest still SIGSEGV'd at entry, so this version
 * deliberately does NOT depend on libc initialization at all: it reads
 * argc/argv from the stack, calls main directly through a PC-relative
 * address (no PLT, no dynamic relocation), flushes stdio explicitly and
 * leaves through the raw exit_group syscall.  ld.so has already relocated
 * the image and set up TLS before e_entry, which is the same environment
 * the repo's preload helpers run in.
 *
 * CWH_S1/CWH_S2 are raw-syscall markers (fd 2, no libc): they localize any
 * residual crash -- no S1 means the loader never reached e_entry, S1 without
 * S2 means the crash is inside main, S2 plus the COUNT line means the capture
 * ran to completion.
 */
__asm__(
    ".arm\n"
    ".global _start\n"
    "_start:\n"
    "mov r0, #2\n"          /* fd 2 */
    "adr r1, 9f\n"
    "mov r2, #7\n"          /* strlen("CWH_S1\n") */
    "mov r7, #4\n"          /* __NR_write */
    "svc #0\n"
    "pop {r0}\n"            /* argc = [sp] */
    "mov r1, sp\n"          /* argv = sp+4 (after the pop) */
    "bic sp, sp, #7\n"      /* AAPCS 8-byte stack alignment */
    "8:\n"
    "adr r3, 8b\n"
    "ldr r12, =main-8b\n"
    "add r3, r3, r12\n"     /* r3 = &main (mode bit included) */
    "blx r3\n"              /* main(argc, argv) */
    "mov r4, r0\n"          /* save the return value */
    "mov r0, #2\n"
    "adr r1, 7f\n"
    "mov r2, #7\n"          /* strlen("CWH_S2\n") */
    "mov r7, #4\n"
    "svc #0\n"
    "mov r0, #0\n"
    "bl fflush\n"           /* fflush(NULL): printf is fully buffered to a file */
    "mov r0, r4\n"
    "mov r7, #248\n"        /* __NR_exit_group */
    "svc #0\n"
    "7: .ascii \"CWH_S2\\n\"\n"
    "9: .ascii \"CWH_S1\\n\"\n"
    ".ltorg\n");

static char buf[65536];

int main(int argc, char **argv)
{
    const char *iface = "eth0";
    double secs = 15.0;
    int tcp_lo = 7000, tcp_hi = 7100;
    unsigned long sent = 0, rcvd = 0, syn = 0, other = 0, printed = 0;
    struct sockaddr_ll_hdr sll;
    double t0, deadline;
    int fd, i;
    void *pfd_placeholder;

    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--iface") && i + 1 < argc) iface = argv[++i];
        else if (!strcmp(argv[i], "--secs") && i + 1 < argc) secs = atof(argv[++i]);
        else if (!strcmp(argv[i], "--tcp-portrange") && i + 2 < argc) {
            tcp_lo = atoi(argv[++i]);
            tcp_hi = atoi(argv[++i]);
        }
    }

    pfd_placeholder = socket(AF_PACKET, SOCK_RAW, (int)0x0300);  /* htons(ETH_P_ALL) */
    fd = (int)(long)pfd_placeholder;
    if (fd < 0) {
        printf("CAPTURE_ERROR af_packet=open-failed\n");
        printf("COUNT sent=0 rcvd=0 syn=0 other=0 secs=0 iface=%s\n", iface);
        return 2;
    }
    memset(&sll, 0, sizeof sll);
    sll.sll_family = AF_PACKET;
    sll.sll_protocol = (unsigned short)0x0300;
    sll.sll_ifindex = if_nametoindex(iface);
    if (!sll.sll_ifindex || bind(fd, &sll, sizeof sll) < 0) {
        printf("CAPTURE_ERROR af_packet=bind-failed iface=%s\n", iface);
        printf("COUNT sent=0 rcvd=0 syn=0 other=0 secs=0 iface=%s\n", iface);
        close(fd);
        return 2;
    }

    t0 = now();
    deadline = t0 + secs;
    while (now() < deadline) {
        long n = recv(fd, buf, sizeof buf, MSG_DONTWAIT);
        int ihl, l4;
        unsigned proto;
        char src[20], dst[20], line[640];
        if (n < 0) {
            usleep(20000);           /* EAGAIN: nothing yet, keep polling */
            continue;
        }
        line[0] = 0;
        if (n < 34 || buf[12] != 0x08 || buf[13] != 0x00) { other++; continue; }
        ihl = (buf[14] & 0x0F) * 4;
        proto = buf[23];
        ip4((const unsigned char *)buf + 26, src);
        ip4((const unsigned char *)buf + 30, dst);
        l4 = 14 + ihl;

        if (proto == 17 && n >= l4 + 8) {
            unsigned sport = be16((const unsigned char *)buf + l4);
            unsigned dport = be16((const unsigned char *)buf + l4 + 2);
            if (sport == MDNS_PORT || dport == MDNS_PORT) {
                int plen = (int)be16((const unsigned char *)buf + l4 + 4) - 8;
                char dns[380];
                if (plen < 0 || l4 + 8 + plen > (int)n) plen = (int)n - l4 - 8;
                dns_summary((const unsigned char *)buf + l4 + 8, plen, dns, sizeof dns);
                if (dport == MDNS_PORT) sent++; else rcvd++;
                snprintf(line, sizeof line, "%-4s %s:%u -> %s:%u bytes=%d %s",
                         dport == MDNS_PORT ? "SENT" : "RCVD",
                         src, sport, dst, dport, plen, dns);
            }
        } else if (proto == 6 && n >= l4 + 14) {
            unsigned sport = be16((const unsigned char *)buf + l4);
            unsigned dport = be16((const unsigned char *)buf + l4 + 2);
            if (((unsigned char)buf[l4 + 13] & 0x02) &&
                (int)dport >= tcp_lo && (int)dport <= tcp_hi) {
                syn++;
                snprintf(line, sizeof line, "SYN  %s:%u -> %s:%u", src, sport, dst, dport);
            }
        }
        if (!line[0]) { other++; continue; }
        if (printed < MAX_LINES) {
            printf("%s\n", line);
            printed++;
        }
    }
    printf("COUNT sent=%lu rcvd=%lu syn=%lu other=%lu secs=%.1f iface=%s group=224.0.0.251\n",
           sent, rcvd, syn, other, now() - t0, iface);
    close(fd);
    return 0;
}
#endif /* !CWH_HOST_TEST */
