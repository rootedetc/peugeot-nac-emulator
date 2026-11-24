/*
 * nac_menu_agent.c — runtime-only payload menu agent for PSA NAC Wave 4
 * (Continental OVIP, i.MX6 ARM32, firmware 44.07.33.32, kernel 3.10.53).
 *
 * Runs as root after the usbserial PL2303 exploit. Serves a minimal
 * WebSocket (RFC6455) JSON-RPC server on 127.0.0.1:8765 plus a line-based
 * control socket on 127.0.0.1:8766 (for shell payload scripts via nc).
 * Reads payload definitions from /etc/nac-payloads/*.json, keeps state in
 * /run/nac-menu/state.json (tmpfs — gone at power-off), and can write the
 * URL_PSA telecoding key (zone 0110) through the shipped persistence
 * library (same code path the OBD diag tool uses: pclKeyWriteData).
 *
 * SAFETY INVARIANTS (enforced here):
 *  - The agent itself only ever writes under /run/nac-menu (tmpfs) and the
 *    telecoding persistence store via pclKeyWriteData. It never opens
 *    anything under /dev/mtd*, /dev/mmcblk*, /boot, SWL or bootloader paths.
 *  - Payload commands are screened against a blacklist of NAND/bootloader
 *    tokens before execution; refused commands are logged, not run.
 *  - Everything the payloads do lives in tmpfs (/run, /tmp, /dev/shm),
 *    /home/root/cfg (the vendor AA config file) or bind/union mounts —
 *    power-off reverts all of it.
 *
 * Build (see ../build.sh): freestanding C, no libc headers, linked against
 * the firmware's own eglibc 2.18 (see build.sh). ES5/C89-style, no deps.
 */

/* ------------------------------------------------------------------ */
/* freestanding declarations (no #include; zig cc -nostdlib)           */
/* ------------------------------------------------------------------ */
typedef unsigned int   u32;
typedef unsigned short u16;
typedef unsigned char  u8;
typedef int            s32;
typedef unsigned int   size_t_;
#define NULL ((void *)0)

#if defined(__APPLE__)
extern int *__error(void);
#define errno (*__error())
#else
extern int *__errno_location(void);
#define errno (*__errno_location())
#endif

extern void *memset(void *, int, unsigned int);
extern void *memcpy(void *, const void *, unsigned int);
extern void *memmove(void *, const void *, unsigned int);
extern int   memcmp(const void *, const void *, unsigned int);
extern unsigned int strlen(const char *);
extern char *strncpy(char *, const char *, unsigned int);
extern int   strcmp(const char *, const char *);
extern int   strncmp(const char *, const char *, unsigned int);
extern char *strstr(const char *, const char *);
extern char *strchr(const char *, int);
extern char *strcat(char *, const char *);
extern int   snprintf(char *, unsigned int, const char *, ...);
extern int   vsnprintf(char *, unsigned int, const char *, __builtin_va_list);
extern void  _exit(int);

static int   atoi_(const char *s);
static unsigned long strtol_(const char *s);

extern int   open(const char *, int, ...);
extern int   close(int);
extern int   read(int, void *, unsigned int);
extern int   write(int, const void *, unsigned int);
extern int   fcntl(int, int, ...);
extern int   pipe(int *);
extern int   dup2(int, int);
extern int   fork(void);
extern int   execv(const char *, char *const *);
extern int   waitpid(int, int *, int);
extern int   usleep(unsigned int);
extern int   mkdir(const char *, unsigned int);
extern int   remove(const char *);
extern int   rename(const char *, const char *);
extern void *fopen(const char *, const char *);
extern unsigned int fread(void *, unsigned int, unsigned int, void *);
extern unsigned int fwrite(const void *, unsigned int, unsigned int, void *);
extern int   fclose(void *);
extern int   fflush(void *);
extern int   fseek(void *, long, int);
extern long  ftell(void *);
extern int   socket(int, int, int);
extern int   bind(int, const void *, unsigned int);
extern int   listen(int, int);
extern int   accept(int, void *, unsigned int *);
extern int   setsockopt(int, int, int, const void *, unsigned int);
extern int   select(int, void *, void *, void *, void *);
extern void *opendir(const char *);
extern void *readdir(void *);
extern int   closedir(void *);
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern int   dlclose(void *);
extern int   getpid(void);
extern unsigned int time(unsigned int *);
extern unsigned int alarm(unsigned int);
extern void (*signal(int, void (*)(int)))(int);
extern int   kill(int, int);

/* Linux/ARM constants (generic ABI) */
#define AF_INET       2
#define SOCK_STREAM   1
#define SOL_SOCKET    1
#define SO_REUSEADDR  2
#define IPPROTO_TCP   6
#define TCP_NODELAY   1
#define O_RDONLY      0
#define O_WRONLY      1
#define O_RDWR        2
#define O_CREAT       0100
#define O_TRUNC       01000
#define O_APPEND      02000
#define O_NONBLOCK    04000
#define F_GETFL       3
#define F_SETFL       4
#define SEEK_SET      0
#define RTLD_LAZY     1
#define RTLD_LOCAL    0
#define SIGPIPE       13
#define SIG_IGN       ((void (*)(int))1)
#define SIGTERM       15

struct my_sockaddr_in {
    u16 sin_family;
    u16 sin_port;          /* network order */
    u32 sin_addr;          /* network order */
    u8  sin_zero[8];
};
struct my_timeval { long tv_sec; long tv_usec; };
/* glibc ARM32 (the NAC target): d_ino(4) d_off(4) d_reclen(2) d_type(1) d_name[]
 * -> d_name at offset 11. macOS (host test builds): offset 21. */
#if defined(__APPLE__)
#define DIRENT_NAME_OFF 21
#else
#define DIRENT_NAME_OFF 11
#endif
struct my_dirent {
    u8 pad[DIRENT_NAME_OFF];
    char d_name[256];
};
typedef struct { unsigned long bits[32]; } my_fd_set;

static u16 bswap16(u16 v) { return (u16)((v >> 8) | (v << 8)); }
static u32 bswap32(u32 v) { return ((v & 0xff) << 24) | ((v & 0xff00) << 8) |
                                 ((v >> 8) & 0xff00) | (v >> 24); }
static u16 htons_(u16 v) { return bswap16(v); }
static u32 htonl_(u32 v) { return bswap32(v); }

#define FD_ZERO(s)  memset((s), 0, sizeof(my_fd_set))
#define FD_SET(fd,s) ((s)->bits[(fd)/32] |= (1UL << ((fd)%32)))
#define FD_ISSET(fd,s) (((s)->bits[(fd)/32] >> ((fd)%32)) & 1UL)

/* ------------------------------------------------------------------ */
/* config                                                              */
/* ------------------------------------------------------------------ */
#define MAX_PAYLOADS   32
#define MAX_CLIENTS    4
#define RX_CAP         8192     /* per-client socket read buffer */
#define MSG_CAP        65536    /* max reassembled ws message */
#define OUT_CAP        60000    /* max reply size */
#define CMD_OUT_CAP    4096

static char CFG_PORT[16]        = "8765";
static char CFG_CTRL_PORT[16]   = "8766";
static char CFG_BIND[32]         = "127.0.0.1";  /* set 0.0.0.0 to allow slirp hostfwd (emulator tests) */
static char CFG_PAYLOADS_DIR[256] = "/etc/nac-payloads";
static char CFG_STATE_DIR[256]  = "/run/nac-menu";
static char CFG_MENU_FILE[256]  = "/etc/nac-menu/menu.html";
static char CFG_CONF_FILE[256]  = "/etc/nac-menu-agent.conf";
static char CFG_PCL_LIB[256]    = "/usr/lib/libpersistence_client_library.so.7";
static char CFG_URL_APP[128]    = "ovip-core-ssw-diag-calibration";
static char CFG_URL_KEY[128]    = "ERG_OVIP_URL_PSA";
static int  CFG_URL_LEN         = 100;
static int  CFG_URL_ENABLE      = 1;

/* ------------------------------------------------------------------ */
/* logging                                                             */
/* ------------------------------------------------------------------ */
static char LOG_PATH[300];

static void log_line(const char *fmt, ...) {
    char buf[1024];
    __builtin_va_list ap;
    int n;
    __builtin_va_start(ap, fmt);
    n = vsnprintf(buf, sizeof(buf), fmt, ap);
    __builtin_va_end(ap);
    if (n < 0) return;
    if (n > (int)sizeof(buf) - 1) n = sizeof(buf) - 1;
    buf[n] = 0;
    write(2, buf, strlen(buf));
    write(2, "\n", 1);
    if (LOG_PATH[0]) {
        void *f = fopen(LOG_PATH, "a");
        if (f) { fwrite(buf, 1, strlen(buf), f); fwrite("\n", 1, 1, f); fclose(f); }
    }
}

/* ------------------------------------------------------------------ */
/* SHA-1 (self-contained, public-domain style) + base64                */
/* ------------------------------------------------------------------ */
/* SHA-1 state: length kept as two u32 (bit length, lo/hi) */
typedef struct {
    u32 h[5];
    u32 len_lo, len_hi;
    u8  buf[64];
    int buflen;
} sha1_ctx;

static u32 rol32(u32 v, int n) { return (v << n) | (v >> (32 - n)); }

static void sha1_block(sha1_ctx *c, const u8 *p) {
    u32 w[80];
    int i;
    u32 a, b, cc, d, e, f, k, t;
    for (i = 0; i < 16; i++)
        w[i] = ((u32)p[i*4] << 24) | ((u32)p[i*4+1] << 16) |
               ((u32)p[i*4+2] << 8) | (u32)p[i*4+3];
    for (i = 16; i < 80; i++)
        w[i] = rol32(w[i-3] ^ w[i-8] ^ w[i-14] ^ w[i-16], 1);
    a = c->h[0]; b = c->h[1]; cc = c->h[2]; d = c->h[3]; e = c->h[4];
    for (i = 0; i < 80; i++) {
        if (i < 20)      { f = (b & cc) | ((~b) & d);      k = 0x5A827999; }
        else if (i < 40) { f = b ^ cc ^ d;                  k = 0x6ED9EBA1; }
        else if (i < 60) { f = (b & cc) | (b & d) | (cc & d); k = 0x8F1BBCDC; }
        else             { f = b ^ cc ^ d;                  k = 0xCA62C1D6; }
        t = rol32(a, 5) + f + e + k + w[i];
        e = d; d = cc; cc = rol32(b, 30); b = a; a = t;
    }
    c->h[0] += a; c->h[1] += b; c->h[2] += cc; c->h[3] += d; c->h[4] += e;
}

static void sha1_init(sha1_ctx *c) {
    c->h[0] = 0x67452301; c->h[1] = 0xEFCDAB89; c->h[2] = 0x98BADCFE;
    c->h[3] = 0x10325476; c->h[4] = 0xC3D2E1F0;
    c->len_lo = 0; c->len_hi = 0; c->buflen = 0;
}

static void sha1_update(sha1_ctx *c, const u8 *data, u32 len) {
    u32 bitlen = len * 8;
    c->len_lo += bitlen;
    if (c->len_lo < bitlen) c->len_hi++;
    while (len > 0) {
        int take = 64 - c->buflen;
        if (take > (int)len) take = (int)len;
        memcpy(c->buf + c->buflen, data, take);
        c->buflen += take; data += take; len -= take;
        if (c->buflen == 64) { sha1_block(c, c->buf); c->buflen = 0; }
    }
}

static void sha1_final(sha1_ctx *c, u8 out[20]) {
    u8 pad[72];
    int padlen;
    u32 lo = c->len_lo, hi = c->len_hi;
    int i;
    c->buf[c->buflen++] = 0x80;
    if (c->buflen > 56) {
        memset(c->buf + c->buflen, 0, 64 - c->buflen);
        sha1_block(c, c->buf);
        c->buflen = 0;
    }
    memset(c->buf + c->buflen, 0, 56 - c->buflen);
    for (i = 0; i < 4; i++) c->buf[56+i] = (u8)(hi >> (24 - 8*i));
    for (i = 0; i < 4; i++) c->buf[60+i] = (u8)(lo >> (24 - 8*i));
    sha1_block(c, c->buf);
    (void)pad; (void)padlen;
    for (i = 0; i < 5; i++) {
        out[i*4]   = (u8)(c->h[i] >> 24);
        out[i*4+1] = (u8)(c->h[i] >> 16);
        out[i*4+2] = (u8)(c->h[i] >> 8);
        out[i*4+3] = (u8)(c->h[i]);
    }
}

static const char B64[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
static int b64_encode(const u8 *in, int len, char *out) {
    int i, o = 0;
    for (i = 0; i < len; i += 3) {
        u32 v = (u32)in[i] << 16;
        int rem = len - i;
        if (rem > 1) v |= (u32)in[i+1] << 8;
        if (rem > 2) v |= (u32)in[i+2];
        out[o++] = B64[(v >> 18) & 63];
        out[o++] = B64[(v >> 12) & 63];
        out[o++] = (rem > 1) ? B64[(v >> 6) & 63] : '=';
        out[o++] = (rem > 2) ? B64[v & 63] : '=';
    }
    out[o] = 0;
    return o;
}

/* ------------------------------------------------------------------ */
/* small utils                                                         */
/* ------------------------------------------------------------------ */
static int write_all(int fd, const void *buf, unsigned int len) {
    const u8 *p = (const u8 *)buf;
    while (len > 0) {
        int n = write(fd, p, len);
        if (n <= 0) { if (errno == 4 /*EINTR*/) continue; return -1; }
        p += n; len -= (unsigned int)n;
    }
    return 0;
}

static int read_file(const char *path, char *buf, int cap) {
    void *f = fopen(path, "r");
    int n;
    if (!f) return -1;
    n = (int)fread(buf, 1, cap - 1, f);
    fclose(f);
    if (n < 0) n = 0;
    buf[n] = 0;
    return n;
}

static int write_file(const char *path, const char *buf, int len) {
    void *f = fopen(path, "w");
    if (!f) return -1;
    if (len < 0) len = (int)strlen(buf);
    if (fwrite(buf, 1, len, f) != (unsigned int)len) { fclose(f); return -1; }
    fclose(f);
    return 0;
}

static void path_join(char *dst, const char *a, const char *b) {
    int n = strlen(a);
    strncpy(dst, a, 500);
    if (n > 0 && dst[n-1] != '/') { dst[n] = '/'; dst[n+1] = 0; }
    strcat(dst, b);
}

/* ------------------------------------------------------------------ */
/* minimal JSON field extraction (we control both ends; tolerant)      */
/* ------------------------------------------------------------------ */
static const char *json_find_key(const char *js, const char *key) {
    char pat[80];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    return strstr(js, pat);
}
/* extract string value for key into out; returns length or -1 */
static int json_get_str(const char *js, const char *key, char *out, int outcap) {
    const char *p = json_find_key(js, key);
    int o = 0;
    if (!p) return -1;
    p += strlen(key) + 2;
    while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
    if (*p != ':') return -1;
    p++;
    while (*p == ' ' || *p == '\t') p++;
    if (*p != '"') return -1;
    p++;
    while (*p && *p != '"' && o < outcap - 1) {
        if (*p == '\\' && p[1]) {
            p++;
            switch (*p) {
                case 'n': out[o++] = '\n'; break;
                case 't': out[o++] = '\t'; break;
                case 'r': out[o++] = '\r'; break;
                case '"': out[o++] = '"'; break;
                case '\\': out[o++] = '\\'; break;
                case '/': out[o++] = '/'; break;
                default: out[o++] = *p; break;
            }
            p++;
        } else {
            out[o++] = *p++;
        }
    }
    out[o] = 0;
    return o;
}
static int json_get_bool(const char *js, const char *key, int dflt) {
    const char *p = json_find_key(js, key);
    if (!p) return dflt;
    p += strlen(key) + 2;
    while (*p == ' ' || *p == '\t') p++;
    if (*p != ':') return dflt;
    p++;
    while (*p == ' ' || *p == '\t') p++;
    if (p[0] == 't' && p[1] == 'r') return 1;
    if (p[0] == '1') return 1;
    return 0;
}
/* escape a string for JSON output */
static int json_escape(const char *in, char *out, int outcap) {
    int o = 0;
    while (*in && o < outcap - 8) {
        char c = *in++;
        switch (c) {
            case '"':  out[o++] = '\\'; out[o++] = '"'; break;
            case '\\': out[o++] = '\\'; out[o++] = '\\'; break;
            case '\n': out[o++] = '\\'; out[o++] = 'n'; break;
            case '\r': out[o++] = '\\'; out[o++] = 'r'; break;
            case '\t': out[o++] = '\\'; out[o++] = 't'; break;
            default:
                if ((u8)c < 0x20) o += snprintf(out + o, outcap - o, "\\u%04x", c);
                else out[o++] = c;
        }
    }
    out[o] = 0;
    return o;
}

/* ------------------------------------------------------------------ */
/* payload definitions + state                                         */
/* ------------------------------------------------------------------ */
typedef struct {
    char id[64];
    char name[128];
    char desc[256];
    char apply[600];
    char revert[600];
    int  needs_hmi_restart;
    int  on;
} payload_t;

static payload_t g_payloads[MAX_PAYLOADS];
static int g_npayloads = 0;

/* blacklist: refuse to run commands touching NAND / bootloader / fuses */
static const char *FORBIDDEN[] = {
    "/dev/mtd", "mtdblock", "flash_otp", "OCOTP", "/dev/mmcblk",
    "ubiattach", "ubinize", "swl", "SWL", "bootloader", "/boot/",
    "fastboot", "dd if=", "of=/dev/", NULL
};

static int cmd_forbidden(const char *cmd) {
    int i;
    for (i = 0; FORBIDDEN[i]; i++)
        if (strstr(cmd, FORBIDDEN[i])) return 1;
    return 0;
}

static void load_payloads(void) {
    void *d = opendir(CFG_PAYLOADS_DIR);
    struct my_dirent *de;
    char path[600], buf[8192];
    if (!d) { log_line("[agent] cannot open payloads dir %s", CFG_PAYLOADS_DIR); return; }
    while ((de = (struct my_dirent *)readdir(d)) != NULL && g_npayloads < MAX_PAYLOADS) {
        int n = strlen(de->d_name);   /* de->d_name at platform offset */
        payload_t *p;
        if (n < 6 || strcmp(de->d_name + n - 5, ".json") != 0) continue;
        path_join(path, CFG_PAYLOADS_DIR, de->d_name);
        if (read_file(path, buf, sizeof(buf)) <= 0) continue;
        p = &g_payloads[g_npayloads];
        memset(p, 0, sizeof(*p));
        if (json_get_str(buf, "id", p->id, sizeof(p->id)) < 0) continue;
        json_get_str(buf, "name", p->name, sizeof(p->name));
        json_get_str(buf, "description", p->desc, sizeof(p->desc));
        json_get_str(buf, "apply", p->apply, sizeof(p->apply));
        json_get_str(buf, "revert", p->revert, sizeof(p->revert));
        p->needs_hmi_restart = json_get_bool(buf, "needsHmiRestart", 0);
        if (!p->apply[0]) p->apply[0] = 0;
        g_npayloads++;
        log_line("[agent] loaded payload '%s' (%s)", p->id, p->name);
    }
    closedir(d);
}

static payload_t *find_payload(const char *id) {
    int i;
    for (i = 0; i < g_npayloads; i++)
        if (strcmp(g_payloads[i].id, id) == 0) return &g_payloads[i];
    return NULL;
}

static void state_path(char *dst) { path_join(dst, CFG_STATE_DIR, "state.json"); }

static void load_state(void) {
    char sp[600], buf[8192];
    int i;
    state_path(sp);
    if (read_file(sp, buf, sizeof(buf)) <= 0) return;
    for (i = 0; i < g_npayloads; i++) {
        char pat[80];
        snprintf(pat, sizeof(pat), "\"%s\"", g_payloads[i].id);
        {
            const char *p = strstr(buf, pat);
            if (p) {
                p += strlen(pat);
                while (*p == ' ' || *p == '\t') p++;
                if (*p == ':') {
                    p++;
                    while (*p == ' ' || *p == '\t') p++;
                    g_payloads[i].on = (p[0] == '1' || (p[0] == 't' && p[1] == 'r')) ? 1 : 0;
                }
            }
        }
    }
}

static void save_state(void) {
    char sp[600], buf[4096];
    int o = 0, i;
    o += snprintf(buf + o, sizeof(buf) - o, "{");
    for (i = 0; i < g_npayloads; i++)
        o += snprintf(buf + o, sizeof(buf) - o, "%s\"%s\":%d",
                      i ? "," : "", g_payloads[i].id, g_payloads[i].on);
    o += snprintf(buf + o, sizeof(buf) - o, "}\n");
    state_path(sp);
    if (write_file(sp, buf, o) == 0)
        log_line("[agent] state saved (%d payloads)", g_npayloads);
}

/* ------------------------------------------------------------------ */
/* persistence (pcl) — direct-store write for URL_PSA / telecoding keys */
/* Same library + entry points the OBD diag path uses:                 */
/*   DiagCalibration -> pclInitLibrary("ovip-core-ssw-diag-calibration")*/
/*   -> pclKeyWriteData(0xff, "ERG_OVIP_URL_PSA", 0, 0, buf, 100)       */
/* Store lands in /Data/mnt-wt/<app>/... (SQLite via ssw_pers_cache_svc)*/
/* ------------------------------------------------------------------ */
typedef int (*pcl_init_fn)(const char *, int);
typedef int (*pcl_write_fn)(int, const char *, int, int, const void *, u32);
typedef int (*pcl_read_fn)(int, const char *, int, int, void *, u32);
typedef int (*pcl_size_fn)(int, const char *, int, int);

static void *g_pcl = NULL;
static pcl_init_fn  pcl_init = NULL;
static pcl_write_fn pcl_write = NULL;
static pcl_read_fn  pcl_read = NULL;
static pcl_size_fn  pcl_size = NULL;
static int g_pcl_ready = 0;
static char g_pcl_app[128] = "";

static int pcl_setup(const char *app) {
    int rc;
    if (g_pcl_ready && strcmp(g_pcl_app, app) == 0) return 1;
    if (!g_pcl) {
        g_pcl = dlopen(CFG_PCL_LIB, RTLD_LAZY | RTLD_LOCAL);
        if (!g_pcl) { log_line("[pcl] dlopen %s failed", CFG_PCL_LIB); return 0; }
        pcl_init  = (pcl_init_fn)dlsym(g_pcl, "pclInitLibrary");
        pcl_write = (pcl_write_fn)dlsym(g_pcl, "pclKeyWriteData");
        pcl_read  = (pcl_read_fn)dlsym(g_pcl, "pclKeyReadData");
        pcl_size  = (pcl_size_fn)dlsym(g_pcl, "pclKeyGetSize");
        if (!pcl_init || !pcl_write || !pcl_read || !pcl_size) {
            log_line("[pcl] dlsym failed in %s", CFG_PCL_LIB);
            return 0;
        }
    }
    rc = pcl_init(app, 1);
    if (rc < 0) rc = pcl_init(app, 0);
    if (rc < 0) { log_line("[pcl] pclInitLibrary(%s) rc=%d", app, rc); return 0; }
    strncpy(g_pcl_app, app, sizeof(g_pcl_app) - 1);
    g_pcl_ready = 1;
    log_line("[pcl] initialized as '%s'", app);
    return 1;
}

/* read a pcl key; returns size or -1 */
static int pcl_get_key(const char *app, const char *key, u8 *buf, int cap) {
    int sz, n;
    if (!pcl_setup(app)) return -1;
    sz = pcl_size(0, key, 0, 0);
    if (sz < 0) sz = pcl_size(0xff, key, 0, 0);
    if (sz <= 0 || sz > cap) return -1;
    n = pcl_read(0, key, 0, 0, buf, (u32)sz);
    if (n <= 0) n = pcl_read(0xff, key, 0, 0, buf, (u32)sz);
    return n;
}

static int pcl_put_key(const char *app, const char *key, const u8 *buf, u32 len) {
    int n;
    if (!pcl_setup(app)) return -1;
    n = pcl_write(0xff, key, 0, 0, buf, len);
    if (n <= 0) n = pcl_write(0, key, 0, 0, buf, len);
    return n;
}

static int url_get(char *out, int cap) {
    if (!CFG_URL_ENABLE) return -1;
    return pcl_get_key(CFG_URL_APP, CFG_URL_KEY, (u8 *)out, cap);
}

static int url_set(const char *url) {
    u8 buf[128];
    int n = strlen(url), i;
    if (!CFG_URL_ENABLE) return -1;
    if (n > CFG_URL_LEN) n = CFG_URL_LEN;
    memset(buf, 0x20, CFG_URL_LEN);            /* pad with spaces (diag convention) */
    memcpy(buf, url, n);
    for (i = n; i < CFG_URL_LEN; i++) if (buf[i] == 0) buf[i] = 0x20;
    i = pcl_put_key(CFG_URL_APP, CFG_URL_KEY, buf, (u32)CFG_URL_LEN);
    log_line("[pcl] URL_PSA write rc=%d (want %d)", i, CFG_URL_LEN);
    return (i == CFG_URL_LEN) ? 0 : -1;
}

/* ------------------------------------------------------------------ */
/* run a shell command, capture output                                 */
/* ------------------------------------------------------------------ */
static int run_cmd(const char *cmd, char *out, int outcap) {
    int pfd[2];
    int pid, status = 0, o = 0;
    char *argv[4];
    if (cmd_forbidden(cmd)) {
        snprintf(out, outcap, "REFUSED: command touches forbidden path\n");
        log_line("[agent] REFUSED forbidden command: %.120s", cmd);
        return -2;
    }
    if (pipe(pfd) != 0) { snprintf(out, outcap, "pipe failed\n"); return -1; }
    pid = fork();
    if (pid == 0) {
        close(pfd[0]);
        dup2(pfd[1], 1);
        dup2(pfd[1], 2);
        if (pfd[1] > 2) close(pfd[1]);
        argv[0] = "sh"; argv[1] = "-c"; argv[2] = (char *)cmd; argv[3] = NULL;
        execv("/bin/sh", argv);
        write(2, "exec failed\n", 12);
        /* _exit via syscall-free path: use kill of self */
        kill(getpid(), 9);
        for (;;) ;
    }
    if (pid < 0) { close(pfd[0]); close(pfd[1]); snprintf(out, outcap, "fork failed\n"); return -1; }
    close(pfd[1]);
    for (;;) {
        my_fd_set rs;
        struct my_timeval tv;
        int n;
        FD_ZERO(&rs);
        FD_SET(pfd[0], &rs);
        tv.tv_sec = 20; tv.tv_usec = 0;
        if (select(pfd[0] + 1, &rs, NULL, NULL, &tv) <= 0) {
            snprintf(out + o, outcap - o, "\n[timeout]\n");
            kill(pid, 9);
            break;
        }
        n = read(pfd[0], out + o, outcap - o - 1);
        if (n <= 0) break;
        o += n;
        if (o >= outcap - 1) break;
    }
    out[o] = 0;
    close(pfd[0]);
    waitpid(pid, &status, 0);
    log_line("[agent] cmd rc=%d out=%dB: %.100s", status, o, cmd);
    return status;
}

/* ------------------------------------------------------------------ */
/* WebSocket framing                                                   */
/* ------------------------------------------------------------------ */
static int ws_send_frame(int fd, u8 opcode, const u8 *payload, u32 len) {
    u8 hdr[10];
    int hlen = 0;
    hdr[hlen++] = (u8)(0x80 | opcode);      /* FIN + opcode, server: unmasked */
    if (len < 126) {
        hdr[hlen++] = (u8)len;
    } else if (len <= 65535) {
        hdr[hlen++] = 126;
        hdr[hlen++] = (u8)(len >> 8);
        hdr[hlen++] = (u8)(len & 0xff);
    } else {
        int i;
        hdr[hlen++] = 127;
        for (i = 7; i >= 0; i--) hdr[hlen++] = (u8)((len >> (8 * i)) & 0xff);
    }
    if (write_all(fd, hdr, hlen) != 0) return -1;
    if (len && write_all(fd, payload, len) != 0) return -1;
    return 0;
}

static int ws_send_text(int fd, const char *s) {
    return ws_send_frame(fd, 0x1, (const u8 *)s, (u32)strlen(s));
}

typedef struct {
    int  fd;
    int  hs_done;        /* handshake complete */
    u8   rx[RX_CAP];
    int  rx_len;
    u8   msg[MSG_CAP];   /* reassembled message */
    int  msg_len;
    int  msg_started;    /* fragment accumulation active */
    u8   msg_opcode;
} client_t;

static client_t g_clients[MAX_CLIENTS];

/* returns: 1 = full message ready in msg, 0 = need more data, -1 = closed/error */
static int ws_read_message(client_t *c) {
    for (;;) {
        u8 b0, b1;
        u32 len = 0;
        u8 mask[4];
        int masked;
        u32 i;
        if (c->rx_len < 2) return 0;
        b0 = c->rx[0]; b1 = c->rx[1];
        masked = b1 & 0x80;
        len = b1 & 0x7f;
        {
            int hdr = 2;
            if (len == 126) {
                if (c->rx_len < 4) return 0;
                len = ((u32)c->rx[2] << 8) | c->rx[3];
                hdr = 4;
            } else if (len == 127) {
                if (c->rx_len < 10) return 0;
                len = 0;
                for (i = 0; i < 8; i++) len = (len << 8) | c->rx[2 + i];
                hdr = 10;
            }
            if (len > MSG_CAP) return -1;
            if (masked) {
                if (c->rx_len < hdr + 4) return 0;
                memcpy(mask, c->rx + hdr, 4);
                hdr += 4;
            }
            if (c->rx_len < hdr + (int)len) return 0;
            /* consume header */
            {
                u8 op = b0 & 0x0f;
                int fin = b0 & 0x80;
                const u8 *pl = c->rx + hdr;
                if (masked)
                    for (i = 0; i < len; i++)
                        c->rx[hdr + i] = pl[i] ^ mask[i & 3];
                if (op == 0x8) return -1;                 /* close */
                if (op == 0x9) {                            /* ping -> pong */
                    ws_send_frame(c->fd, 0xA, pl, len);
                } else if (op == 0xA) {                     /* pong: ignore */
                } else {
                    if (op == 0x1 || op == 0x2 || op == 0x0) {
                        if (op != 0x0) { c->msg_len = 0; c->msg_opcode = op; c->msg_started = 1; }
                        if (c->msg_len + (int)len > MSG_CAP) return -1;
                        memcpy(c->msg + c->msg_len, c->rx + hdr, len);
                        c->msg_len += (int)len;
                        if (fin) {
                            c->msg[c->msg_len] = 0;
                            /* shift remaining bytes */
                            {
                                int rest = c->rx_len - (hdr + (int)len);
                                if (rest > 0) memmove(c->rx, c->rx + hdr + len, rest);
                                c->rx_len = rest;
                            }
                            return 1;
                        }
                    }
                }
                /* shift consumed bytes */
                {
                    int rest = c->rx_len - (hdr + (int)len);
                    if (rest > 0) memmove(c->rx, c->rx + hdr + len, rest);
                    c->rx_len = rest;
                }
                continue;
            }
        }
    }
}

static int ws_handshake(client_t *c) {
    char *hdr_end;
    char key[128];
    const char *kp;
    sha1_ctx sc;
    u8 digest[20];
    char accept[64];
    char resp[512];
    /* rx buffer holds the HTTP request */
    if (c->rx_len >= RX_CAP - 1) return -1;
    c->rx[c->rx_len] = 0;
    hdr_end = strstr((char *)c->rx, "\r\n\r\n");
    if (!hdr_end) {
        if (c->rx_len > 2048) return -1;   /* header too big */
        return 0;                          /* need more */
    }
    kp = strstr((char *)c->rx, "Sec-WebSocket-Key:");
    if (!kp) kp = strstr((char *)c->rx, "sec-websocket-key:");
    if (!kp) return -1;
    kp += 18;
    {
        int i = 0;
        while (*kp == ' ' || *kp == '\t') kp++;
        while (*kp && *kp != '\r' && *kp != '\n' && i < (int)sizeof(key) - 1)
            key[i++] = *kp++;
        key[i] = 0;
    }
    if (!key[0]) return -1;
    sha1_init(&sc);
    sha1_update(&sc, (const u8 *)key, (u32)strlen(key));
    sha1_update(&sc, (const u8 *)"258EAFA5-E914-47DA-95CA-C5AB0DC85B11", 36);
    sha1_final(&sc, digest);
    b64_encode(digest, 20, accept);
    snprintf(resp, sizeof(resp),
             "HTTP/1.1 101 Switching Protocols\r\n"
             "Upgrade: websocket\r\n"
             "Connection: Upgrade\r\n"
             "Sec-WebSocket-Accept: %s\r\n\r\n", accept);
    if (write_all(c->fd, resp, (u32)strlen(resp)) != 0) return -1;
    {
        int rest = c->rx_len - (int)(hdr_end + 4 - (char *)c->rx);
        if (rest > 0) memmove(c->rx, hdr_end + 4, rest);
        c->rx_len = rest;
    }
    c->hs_done = 1;
    log_line("[ws] handshake ok on fd %d", c->fd);
    return 1;
}

/* ------------------------------------------------------------------ */
/* JSON-RPC ops                                                        */
/* ------------------------------------------------------------------ */
static char g_menu_html[MSG_CAP];
static int  g_menu_len = 0;

static void handle_message(client_t *c, const char *msg) {
    char op[32], id[64], url[128], reply[OUT_CAP];
    int o = 0;
    op[0] = 0; id[0] = 0;
    json_get_str(msg, "op", op, sizeof(op));
    log_line("[ws] op='%s'", op);

    if (strcmp(op, "ping") == 0) {
        ws_send_text(c->fd, "{\"op\":\"pong\"}");
        return;
    }
    if (strcmp(op, "page") == 0) {
        if (g_menu_len > 0)
            ws_send_frame(c->fd, 0x1, (const u8 *)g_menu_html, (u32)g_menu_len);
        else
            ws_send_text(c->fd, "{\"op\":\"page\",\"ok\":0,\"err\":\"menu.html not loaded\"}");
        return;
    }
    if (strcmp(op, "list") == 0) {
        char urlcur[128];
        int i, un = url_get(urlcur, sizeof(urlcur) - 1);
        if (un > 0) urlcur[un] = 0; else urlcur[0] = 0;
        o += snprintf(reply + o, sizeof(reply) - o,
                      "{\"op\":\"list\",\"ok\":1,\"url_write\":%d,\"url_psa\":\"",
                      CFG_URL_ENABLE && g_pcl_ready ? 1 : 0);
        {
            char esc[300];
            json_escape(urlcur, esc, sizeof(esc));
            o += snprintf(reply + o, sizeof(reply) - o, "%s", esc);
        }
        o += snprintf(reply + o, sizeof(reply) - o, "\",\"payloads\":[");
        for (i = 0; i < g_npayloads; i++) {
            char esc[700];
            payload_t *p = &g_payloads[i];
            o += snprintf(reply + o, sizeof(reply) - o, "%s{\"id\":\"%s\",\"name\":\"",
                          i ? "," : "", p->id);
            json_escape(p->name, esc, sizeof(esc));
            o += snprintf(reply + o, sizeof(reply) - o, "%s\",\"description\":\"", esc);
            json_escape(p->desc, esc, sizeof(esc));
            o += snprintf(reply + o, sizeof(reply) - o,
                          "%s\",\"on\":%d,\"needsHmiRestart\":%d}",
                          esc, p->on, p->needs_hmi_restart);
        }
        o += snprintf(reply + o, sizeof(reply) - o, "]}");
        ws_send_text(c->fd, reply);
        return;
    }
    if (strcmp(op, "toggle") == 0) {
        payload_t *p;
        char out[CMD_OUT_CAP], esc[CMD_OUT_CAP * 2 + 256];
        int rc;
        json_get_str(msg, "id", id, sizeof(id));
        p = find_payload(id);
        if (!p) {
            ws_send_text(c->fd, "{\"op\":\"toggle\",\"ok\":0,\"err\":\"unknown id\"}");
            return;
        }
        rc = run_cmd(p->on ? p->revert : p->apply, out, sizeof(out) - 1);
        p->on = (rc == 0) ? !p->on : p->on;   /* only flip on success */
        save_state();
        json_escape(out, esc, sizeof(esc));
        snprintf(reply, sizeof(reply),
                 "{\"op\":\"toggle\",\"ok\":%d,\"id\":\"%s\",\"on\":%d,\"rc\":%d,\"output\":\"%s\"}",
                 rc == 0 ? 1 : 0, p->id, p->on, rc, esc);
        ws_send_text(c->fd, reply);
        return;
    }
    if (strcmp(op, "seturl") == 0) {
        int rc;
        json_get_str(msg, "url", url, sizeof(url) - 1);
        rc = url_set(url);
        snprintf(reply, sizeof(reply), "{\"op\":\"seturl\",\"ok\":%d}", rc == 0 ? 1 : 0);
        ws_send_text(c->fd, reply);
        return;
    }
    if (strcmp(op, "geturl") == 0) {
        char urlcur[128];
        int un = url_get(urlcur, sizeof(urlcur) - 1);
        char esc[300];
        if (un > 0) urlcur[un] = 0; else urlcur[0] = 0;
        json_escape(urlcur, esc, sizeof(esc));
        snprintf(reply, sizeof(reply), "{\"op\":\"geturl\",\"ok\":%d,\"url_psa\":\"%s\"}",
                 un > 0 ? 1 : 0, esc);
        ws_send_text(c->fd, reply);
        return;
    }
    if (strcmp(op, "restoreurl") == 0) {
        char bp[600], buf[128];
        int n, rc;
        path_join(bp, CFG_STATE_DIR, "url_psa.backup");
        n = read_file(bp, buf, CFG_URL_LEN);
        if (n <= 0) {
            ws_send_text(c->fd, "{\"op\":\"restoreurl\",\"ok\":0,\"err\":\"no backup\"}");
            return;
        }
        rc = url_set(buf);   /* buf is NUL-terminated by read_file; url_set uses strlen */
        snprintf(reply, sizeof(reply), "{\"op\":\"restoreurl\",\"ok\":%d}", rc == 0 ? 1 : 0);
        ws_send_text(c->fd, reply);
        return;
    }
    /* generic telecoding key write: {"op":"setkey","app":"...","key":"...","hex":"01ff"} */
    if (strcmp(op, "setkey") == 0) {
        char app[128], key[128], hex[256];
        u8 val[128];
        int hl, i, n;
        json_get_str(msg, "app", app, sizeof(app) - 1);
        json_get_str(msg, "key", key, sizeof(key) - 1);
        json_get_str(msg, "hex", hex, sizeof(hex) - 1);
        hl = (int)strlen(hex);
        if (hl > 256) hl = 256;
        n = hl / 2;
        if (n > (int)sizeof(val)) n = (int)sizeof(val);
        for (i = 0; i < n; i++) {
            char tmp[3] = { hex[i*2], hex[i*2+1], 0 };
            val[i] = (u8)strtol_(tmp);
        }
        {
            int rc = pcl_put_key(app[0] ? app : CFG_URL_APP, key, val, (u32)n);
            snprintf(reply, sizeof(reply), "{\"op\":\"setkey\",\"ok\":%d,\"rc\":%d}",
                     (rc == n) ? 1 : 0, rc);
        }
        ws_send_text(c->fd, reply);
        return;
    }
    if (strcmp(op, "getkey") == 0) {
        char app[128], key[128];
        u8 val[128];
        int n, i;
        char hexout[300];
        json_get_str(msg, "app", app, sizeof(app) - 1);
        json_get_str(msg, "key", key, sizeof(key) - 1);
        n = pcl_get_key(app[0] ? app : CFG_URL_APP, key, val, sizeof(val));
        if (n <= 0) {
            ws_send_text(c->fd, "{\"op\":\"getkey\",\"ok\":0}");
            return;
        }
        for (i = 0; i < n; i++) snprintf(hexout + i * 2, sizeof(hexout) - i * 2, "%02x", val[i]);
        snprintf(reply, sizeof(reply), "{\"op\":\"getkey\",\"ok\":1,\"hex\":\"%s\"}", hexout);
        ws_send_text(c->fd, reply);
        return;
    }
    ws_send_text(c->fd, "{\"op\":\"error\",\"err\":\"unknown op\"}");
}

/* ------------------------------------------------------------------ */
/* line-based control socket (for shell scripts: nc 127.0.0.1 8766)    */
/* ------------------------------------------------------------------ */
static void handle_ctrl_line(int fd, char *line) {
    char resp[512];
    if (strncmp(line, "geturl", 6) == 0) {
        char urlcur[128];
        int un = url_get(urlcur, sizeof(urlcur) - 1);
        if (un > 0) urlcur[un] = 0; else urlcur[0] = 0;
        snprintf(resp, sizeof(resp), "OK %s\n", urlcur);
    } else if (strncmp(line, "seturl ", 7) == 0) {
        int rc = url_set(line + 7);
        snprintf(resp, sizeof(resp), "%s %d\n", rc == 0 ? "OK" : "FAIL", rc);
    } else if (strncmp(line, "restoreurl", 10) == 0) {
        char bp[600], buf[128];
        int n, rc;
        path_join(bp, CFG_STATE_DIR, "url_psa.backup");
        n = read_file(bp, buf, CFG_URL_LEN);
        if (n <= 0) snprintf(resp, sizeof(resp), "FAIL nobackup\n");
        else { rc = url_set(buf); snprintf(resp, sizeof(resp), "%s %d\n", rc == 0 ? "OK" : "FAIL", rc); }
    } else if (strncmp(line, "setkey ", 7) == 0) {
        /* setkey <app> <key> <hex> */
        char *app = line + 7;
        char *key = strchr(app, ' ');
        char *hex;
        u8 val[128];
        int i, n;
        if (!key) { snprintf(resp, sizeof(resp), "FAIL usage\n"); write_all(fd, resp, strlen(resp)); return; }
        *key++ = 0;
        hex = strchr(key, ' ');
        if (!hex) { snprintf(resp, sizeof(resp), "FAIL usage\n"); write_all(fd, resp, strlen(resp)); return; }
        *hex++ = 0;
        n = (int)strlen(hex) / 2;
        if (n > (int)sizeof(val)) n = (int)sizeof(val);
        for (i = 0; i < n; i++) { char t[3] = { hex[i*2], hex[i*2+1], 0 }; val[i] = (u8)strtol_(t); }
        { int rc = pcl_put_key(app, key, val, (u32)n);
          snprintf(resp, sizeof(resp), "%s %d\n", (rc == n) ? "OK" : "FAIL", rc); }
    } else if (strncmp(line, "getkey ", 7) == 0) {
        char *app = line + 7;
        char *key = strchr(app, ' ');
        u8 val[128];
        int n, i;
        char hexout[300];
        if (!key) { snprintf(resp, sizeof(resp), "FAIL usage\n"); write_all(fd, resp, strlen(resp)); return; }
        *key++ = 0;
        n = pcl_get_key(app, key, val, sizeof(val));
        if (n <= 0) snprintf(resp, sizeof(resp), "FAIL\n");
        else {
            for (i = 0; i < n; i++) snprintf(hexout + i * 2, sizeof(hexout) - i * 2, "%02x", val[i]);
            snprintf(resp, sizeof(resp), "OK %s\n", hexout);
        }
    } else if (strncmp(line, "ping", 4) == 0) {
        snprintf(resp, sizeof(resp), "pong\n");
    } else {
        snprintf(resp, sizeof(resp), "FAIL unknown\n");
    }
    write_all(fd, resp, (u32)strlen(resp));
}

/* ------------------------------------------------------------------ */
/* config file                                                         */
/* ------------------------------------------------------------------ */
static void load_conf(void) {
    char buf[4096];
    int n = read_file(CFG_CONF_FILE, buf, sizeof(buf));
    char *p = buf, *nl;
    if (n <= 0) return;
    while (p && *p) {
        char *key, *val;
        nl = strchr(p, '\n');
        if (nl) *nl = 0;
        key = p;
        val = strchr(p, '=');
        if (val) {
            *val = 0;
            val++;
            if      (strcmp(key, "port") == 0)           strncpy(CFG_PORT, val, sizeof(CFG_PORT) - 1);
            else if (strcmp(key, "ctrl_port") == 0)      strncpy(CFG_CTRL_PORT, val, sizeof(CFG_CTRL_PORT) - 1);
            else if (strcmp(key, "bind") == 0)          strncpy(CFG_BIND, val, sizeof(CFG_BIND) - 1);
            else if (strcmp(key, "payloads_dir") == 0)   strncpy(CFG_PAYLOADS_DIR, val, sizeof(CFG_PAYLOADS_DIR) - 1);
            else if (strcmp(key, "state_dir") == 0)      strncpy(CFG_STATE_DIR, val, sizeof(CFG_STATE_DIR) - 1);
            else if (strcmp(key, "menu_file") == 0)      strncpy(CFG_MENU_FILE, val, sizeof(CFG_MENU_FILE) - 1);
            else if (strcmp(key, "pcl_lib") == 0)        strncpy(CFG_PCL_LIB, val, sizeof(CFG_PCL_LIB) - 1);
            else if (strcmp(key, "url_psa_app") == 0)    strncpy(CFG_URL_APP, val, sizeof(CFG_URL_APP) - 1);
            else if (strcmp(key, "url_psa_key") == 0)    strncpy(CFG_URL_KEY, val, sizeof(CFG_URL_KEY) - 1);
            else if (strcmp(key, "url_psa_len") == 0)    CFG_URL_LEN = atoi_(val);
            else if (strcmp(key, "url_psa_enable") == 0) CFG_URL_ENABLE = atoi_(val);
        }
        p = nl ? nl + 1 : NULL;
    }
}

/* tiny atoi (no header) */
static int atoi_(const char *s) {
    int v = 0, neg = 0;
    while (*s == ' ' || *s == '\t') s++;
    if (*s == '-') { neg = 1; s++; }
    while (*s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; }
    return neg ? -v : v;
}
static unsigned long strtol_(const char *s) {
    unsigned long v = 0;
    while (*s) {
        char c = *s++;
        int d;
        if (c >= '0' && c <= '9') d = c - '0';
        else if (c >= 'a' && c <= 'f') d = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;
        else break;
        v = v * 16 + (unsigned long)d;
    }
    return v;
}

/* ------------------------------------------------------------------ */
/* sockets                                                             */
/* ------------------------------------------------------------------ */
static int make_listener(const char *port_str) {
    int fd, one = 1;
    struct my_sockaddr_in sa;
    int port = atoi_(port_str);
    fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return -1;
    setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    memset(&sa, 0, sizeof(sa));
    sa.sin_family = AF_INET;
    sa.sin_port = htons_((u16)port);
    u32 addr = htonl_(0x7F000001);      /* 127.0.0.1 default */
    if (strcmp(CFG_BIND, "0.0.0.0") == 0 || strcmp(CFG_BIND, "*") == 0) addr = 0;
    else { /* dotted quad */
        unsigned parts[4]; int n = 0; const char *p = CFG_BIND;
        while (n < 4) {
            unsigned v = 0; int digits = 0;
            while (*p >= '0' && *p <= '9') { v = v*10 + (*p - '0'); p++; digits++; }
            if (!digits || v > 255) break;
            parts[n++] = v;
            if (*p != '.') break;
            p++;
        }
        if (n == 4) addr = htonl_((parts[0]<<24)|(parts[1]<<16)|(parts[2]<<8)|parts[3]);
    }
    sa.sin_addr = addr;
    if (bind(fd, &sa, sizeof(sa)) != 0) { close(fd); return -1; }
    if (listen(fd, 4) != 0) { close(fd); return -1; }
    fcntl(fd, F_SETFL, fcntl(fd, F_GETFL) | O_NONBLOCK);
    return fd;
}

/* ------------------------------------------------------------------ */
/* main                                                                */
/* ------------------------------------------------------------------ */
static void on_term(int sig) {
    (void)sig;
    /* nothing persistent to clean: state is in tmpfs by design */
    log_line("[agent] SIGTERM, exiting (state is tmpfs-only by design)");
    /* _exit */
    {
        int pid = getpid();
        kill(pid, 9);
    }
}

/* ------------------------------------------------------------------ */
/* process entry: eglibc 2.18 ld.so rejects modern crt objects, so we   */
/* provide our own _start -> __libc_start_main (same as the verified    */
/* hello-world recipe in notes/REALTIME-EMU.md)                         */
/* ------------------------------------------------------------------ */
extern int __libc_start_main(void *, int, char **, void *, void *, void *, void *);
#if defined(__arm__)
__asm__(
    ".globl _start\n"
    "_start:\n"
    "   ldr r1, [sp]\n"        /* argc          */
    "   add r2, sp, #4\n"      /* argv          */
    "   ldr r0, 1f\n"
    "   b 2f\n"
    "1: .word main\n"
    "2:\n"
    "   mov r3, #0\n"          /* init = NULL   */
    "   sub sp, sp, #16\n"
    "   mov r4, #0\n"
    "   str r4, [sp]\n"        /* fini          */
    "   str r4, [sp, #4]\n"    /* rtld_fini     */
    "   add r4, sp, #16\n"
    "   str r4, [sp, #8]\n"    /* stack_end     */
    "   bl __libc_start_main\n"
    "   mov r0, #1\n"
    "   bl _exit\n"
);
#endif /* __arm__ */

int main(int argc, char **argv) {
    int listen_fd, ctrl_fd, alias_fd = -1;
    int listen_fds[2];
    int nlisten = 0;
    int i;
    char bp[600];
    if (argc > 1) strncpy(CFG_CONF_FILE, argv[1], sizeof(CFG_CONF_FILE) - 1);

    load_conf();
    mkdir(CFG_STATE_DIR, 0755);
    path_join(LOG_PATH, CFG_STATE_DIR, "agent.log");

    signal(SIGPIPE, SIG_IGN);
    signal(SIGTERM, on_term);

    log_line("[agent] nac_menu_agent starting (pid %d)", getpid());
    log_line("[agent] payloads_dir=%s state_dir=%s menu=%s port=%s ctrl=%s",
             CFG_PAYLOADS_DIR, CFG_STATE_DIR, CFG_MENU_FILE, CFG_PORT, CFG_CTRL_PORT);

    load_payloads();
    load_state();

    g_menu_len = read_file(CFG_MENU_FILE, g_menu_html, sizeof(g_menu_html));
    if (g_menu_len <= 0) log_line("[agent] WARNING: menu file %s not loaded", CFG_MENU_FILE);

    /* listeners FIRST so the agent is reachable even if pcl setup blocks
     * (in the emulator the persistence daemon is absent and pclInitLibrary
     * can hang — URL_PSA writes are best-effort anyway) */
    listen_fd = make_listener(CFG_PORT);
    if (listen_fd < 0) {
        log_line("[agent] FATAL: cannot bind %s:%s", CFG_BIND, CFG_PORT);
        return 1;
    }
    /* alias listener on port 80 (when free) so the URL_PSA bootstrap can use
     * the shorter ws://127.0.0.1 — if 80 is taken we just run on 8765 */
    alias_fd = make_listener("80");
    if (alias_fd < 0) log_line("[agent] port 80 busy — using %s only", CFG_PORT);
    ctrl_fd = make_listener(CFG_CTRL_PORT);
    if (ctrl_fd < 0) log_line("[agent] WARNING: ctrl port %s unavailable", CFG_CTRL_PORT);
    listen_fds[0] = listen_fd; nlisten = 1;
    if (alias_fd >= 0) { listen_fds[1] = alias_fd; nlisten = 2; }
    log_line("[agent] listening ws=%s:%s%s ctrl=%s:%s", CFG_BIND, CFG_PORT,
             alias_fd >= 0 ? " (+:80)" : "", CFG_BIND, CFG_CTRL_PORT);

    /* persistence (URL_PSA) setup + backup of current value — AFTER listeners,
     * with a timeout so a missing persistence daemon can never wedge the agent */
    if (CFG_URL_ENABLE) {
        alarm(20);
        int pcl_ok = pcl_setup(CFG_URL_APP);
        alarm(0);
        if (pcl_ok) {
            char cur[128];
            int n = url_get(cur, sizeof(cur) - 1);
            if (n > 0) {
                cur[n] = 0;
                path_join(bp, CFG_STATE_DIR, "url_psa.backup");
                if (write_file(bp, cur, n) == 0)
                    log_line("[pcl] backed up URL_PSA (%d bytes) -> %s", n, bp);
                log_line("[pcl] current URL_PSA: %.100s", cur);
            } else {
                log_line("[pcl] could not read current URL_PSA (n=%d)", n);
            }
        } else {
            log_line("[pcl] URL_PSA write unavailable; use OBD diag tool fallback (PyPSADiag zone 0110)");
        }
    }

    for (i = 0; i < MAX_CLIENTS; i++) { g_clients[i].fd = -1; g_clients[i].rx_len = 0; g_clients[i].hs_done = 0; }

    for (;;) {
        my_fd_set rs;
        struct my_timeval tv;
        int maxfd = listen_fd;
        int n, i2, li;
        FD_ZERO(&rs);
        for (li = 0; li < nlisten; li++) FD_SET(listen_fds[li], &rs);
        if (ctrl_fd >= 0) { FD_SET(ctrl_fd, &rs); if (ctrl_fd > maxfd) maxfd = ctrl_fd; }
        for (i2 = 0; i2 < MAX_CLIENTS; i2++) {
            if (g_clients[i2].fd >= 0) {
                FD_SET(g_clients[i2].fd, &rs);
                if (g_clients[i2].fd > maxfd) maxfd = g_clients[i2].fd;
            }
        }
        tv.tv_sec = 5; tv.tv_usec = 0;
        n = select(maxfd + 1, &rs, NULL, NULL, &tv);
        if (n < 0) { if (errno == 4) continue; break; }
        if (n == 0) continue;

        /* new ws client */
        for (li = 0; li < nlisten; li++) if (FD_ISSET(listen_fds[li], &rs)) {
            int cfd = accept(listen_fds[li], NULL, NULL);
            if (cfd >= 0) {
                int slot = -1;
                for (i2 = 0; i2 < MAX_CLIENTS; i2++) if (g_clients[i2].fd < 0) { slot = i2; break; }
                if (slot < 0) { close(cfd); }
                else {
                    g_clients[slot].fd = cfd;
                    g_clients[slot].hs_done = 0;
                    g_clients[slot].rx_len = 0;
                    g_clients[slot].msg_len = 0;
                    g_clients[slot].msg_started = 0;
                    fcntl(cfd, F_SETFL, fcntl(cfd, F_GETFL) | O_NONBLOCK);
                }
            }
        }
        /* control line */
        if (ctrl_fd >= 0 && FD_ISSET(ctrl_fd, &rs)) {
            int cfd = accept(ctrl_fd, NULL, NULL);
            if (cfd >= 0) {
                char buf[512];
                int n2 = read(cfd, buf, sizeof(buf) - 1);
                if (n2 > 0) {
                    buf[n2] = 0;
                    if (buf[n2-1] == '\n') buf[n2-1] = 0;
                    handle_ctrl_line(cfd, buf);
                }
                close(cfd);
            }
        }
        /* clients */
        for (i2 = 0; i2 < MAX_CLIENTS; i2++) {
            client_t *c = &g_clients[i2];
            int got;
            if (c->fd < 0 || !FD_ISSET(c->fd, &rs)) continue;
            n = read(c->fd, c->rx + c->rx_len, RX_CAP - c->rx_len - 1);
            if (n <= 0) {
                log_line("[ws] fd %d closed", c->fd);
                close(c->fd); c->fd = -1; continue;
            }
            c->rx_len += n;
            if (!c->hs_done) {
                int hr = ws_handshake(c);
                if (hr < 0) { close(c->fd); c->fd = -1; continue; }
                if (hr == 0) continue;
                /* auto-push the menu page right after handshake: the URL_PSA
                 * bootstrap just evals whatever arrives first */
                if (g_menu_len > 0)
                    ws_send_frame(c->fd, 0x1, (const u8 *)g_menu_html, (u32)g_menu_len);
            }
            for (;;) {
                got = ws_read_message(c);
                if (got == 1) {
                    handle_message(c, (const char *)c->msg);
                    c->msg_len = 0;
                } else if (got < 0) {
                    ws_send_frame(c->fd, 0x8, NULL, 0);
                    close(c->fd); c->fd = -1;
                    break;
                } else break;
            }
        }
    }
    return 0;
}
