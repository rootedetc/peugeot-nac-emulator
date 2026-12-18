/* nac_boot_splash.c --- interactive-only early-boot progress splash on /dev/fb0.
 *
 * WHY THIS EXISTS
 * ---------------
 * A cold QEMU boot of the stock NAC tree takes roughly two minutes before
 * `winston` produces the first frame, and an interactive SDL/Cocoa window shows
 * nothing but black for that whole stretch. This helper gives the headed
 * operator a fake-free boot readout: it owns /dev/fb0 strictly BEFORE Wayland
 * exists, draws a progress bar plus the latest real boot milestone, and hands
 * the framebuffer back the instant the compositor comes up.
 *
 * HARD BOUNDARIES (see AGENTS.md, GOALS.md G8)
 * -------------------------------------------
 *   * It is a PRE-Wayland boot indicator, never an HMI screen. It never draws
 *     a carousel, sidebar, app or any other shipped-UI page, and it never
 *     replaces a stock UI frame: it exits before winston starts.
 *   * Interactive lanes only. run-native-qemu.sh packs the unit only for
 *     headed runs (display=sdl/cocoa); every --headless / display=none lane
 *     keeps boot_splash=0, so P0 and snapshot witnesses that measure
 *     lit-vs-black /dev/fb0 frames can never see this splash.
 *   * Clean handoff: the moment /tmp/wayland-0 appears (or a `winston`
 *     process exists, or SIGTERM/timeout), it stops writing, unmaps and exits
 *     0 without touching the framebuffer again.
 *   * RAM-only guest tooling for the QEMU lane: no shipped/firmware byte is
 *     read-modify-written, no NAND/eMMC/SWL is touched, nothing is flashed.
 *     vehicle_tested=false, installable=false.
 *   * It starts as early as systemd allows (wanted by sysinit.target and
 *     nac-full-os.target, no ordering after nac-prepare.service), so it polls
 *     briefly (--fb-wait, default 15 s) for /dev/fb0 while devtmpfs and the
 *     mxsfb probe finish; the sentinels are honoured during that wait too.
 *
 * Modes
 * -----
 *   Guest:   nac_boot_splash --fb /dev/fb0 --sentinel /tmp/wayland-0 \
 *                --milestones /run/nac-boot/milestones --kmsg /dev/kmsg
 *   Offline: the same binary built for the host, pointed at a plain raw
 *            1920x720 32bpp file (FBIOGET_* are unavailable, so --width /
 *            --height / --bpp supply the geometry). tests/test_nac_boot_splash.py
 *            executes exactly that and asserts on the NAC_BOOT_SPLASH lines.
 *
 * Markers (stdout, one line each):
 *   NAC_BOOT_SPLASH BEGIN fb=.. width=.. height=.. bpp=.. line_length=..
 *   NAC_BOOT_SPLASH DRAW frame=N percent=P milestone=...
 *   NAC_BOOT_SPLASH state=skipped reason=wayland-already-up
 *   NAC_BOOT_SPLASH state=fb-ready path=.. waited_ms=..
 *   NAC_BOOT_SPLASH state=no-fb path=.. err=..
 *   NAC_BOOT_SPLASH EXIT reason=wayland|sentinel|sigterm|timeout|frames|fb-error \
 *       frames=N percent=P
 *
 * Exit codes: 0 clean (including every skip/timeout path), 2 usage,
 * 3 cannot open mmap the framebuffer.
 */
/* POSIX declarations (clock_gettime, mmap, ftruncate, sigaction) under a strict
 * -std=c99 build; macOS exposes them without the feature-test macro. */
#if !defined(__APPLE__) && !defined(_POSIX_C_SOURCE)
#define _POSIX_C_SOURCE 200809L
#endif

#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

#include "nac_menu_font.h"

/* Frozen ARM32 Linux fb ABI (include/uapi/linux/fb.h, kernel 3.10). Declared
 * locally so the same source builds for the guest (zig, kernel 3.10 headers)
 * and for the host replay build, where <linux/fb.h> does not exist.
 *
 * The layout is NOT negotiable: FBIOGET_VSCREENINFO/FSCREENINFO are
 * copy_to_user(&info->var/fix, sizeof(kernel struct)), so a short user struct
 * is a kernel-side stack smash of our object and a misread field is garbage
 * geometry. Both of those crashed the helper on the real mxsfb /dev/fb0
 * (PID 1544, live ARMv7 3.10.53): `xpanstep/ypanstep/ywrapstep` are __u16 in
 * the kernel, so declaring them as __u32 moved `line_length` 4 bytes forward
 * onto `mmio_start` (a physical address) and made `stride` ~0x2188000 -- one
 * row of writes landed megabytes past the mapping. The 32-bit ARM layouts
 * below match decomp/viv-shim/viv_shim.c and nac_native_fb.h. */
#define NAC_FBIOGET_VSCREENINFO 0x4600u
#define NAC_FBIOGET_FSCREENINFO 0x4602u

struct nac_fb_bitfield {
    uint32_t offset, length, msb_right;
};
struct nac_fb_var_screeninfo {          /* 160 bytes = 0xa0 */
    uint32_t xres, yres, xres_virtual, yres_virtual, xoffset, yoffset;
    uint32_t bits_per_pixel, grayscale;
    struct nac_fb_bitfield red, green, blue, transp;
    uint32_t nonstd, activate, height, width, accel_flags;
    uint32_t pixclock, left_margin, right_margin, upper_margin, lower_margin;
    uint32_t hsync_len, vsync_len, sync, vmode, rotate, colorspace, reserved[4];
};
struct nac_fb_fix_screeninfo {          /* 68 bytes = 0x44 */
    char id[16];
    uint32_t smem_start;                /* physical address (32-bit ARM) */
    uint32_t smem_len;
    uint32_t type, type_aux, visual;
    uint16_t xpanstep, ypanstep, ywrapstep;
    uint32_t line_length;
    uint32_t mmio_start, mmio_len, accel;
    uint16_t capabilities, reserved[2];
};

/* Compile-time proof the hand-written ABI matches the kernel's; a mismatch is
 * a build error here instead of a userspace exception on the guest. */
typedef char nac_fb_var_size_check[(sizeof(struct nac_fb_var_screeninfo) == 160) ? 1 : -1];
typedef char nac_fb_fix_size_check[(sizeof(struct nac_fb_fix_screeninfo) == 68) ? 1 : -1];
typedef char nac_fb_fix_line_length_check[(offsetof(struct nac_fb_fix_screeninfo, line_length) == 44) ? 1 : -1];
typedef char nac_fb_fix_smem_len_check[(offsetof(struct nac_fb_fix_screeninfo, smem_len) == 20) ? 1 : -1];
typedef char nac_fb_var_bpp_check[(offsetof(struct nac_fb_var_screeninfo, bits_per_pixel) == 24) ? 1 : -1];

#define NAC_MAX_SENTINELS 8
#define NAC_MAX_MILESTONES 24
#define NAC_MAX_TEXT 96
#define NAC_MAX_SHOWN 6

static volatile sig_atomic_t nac_stop;

static void on_signal(int sig)
{
    (void)sig;
    nac_stop = 1;
}

/* nanosleep instead of usleep: declared by plain POSIX.1-2008, no
 * _DEFAULT_SOURCE/_XOPEN_SOURCE dependency on either the guest musl or glibc. */
static void sleep_ms(int ms)
{
    struct timespec req;
    if (ms <= 0) return;
    req.tv_sec = ms / 1000;
    req.tv_nsec = (long)(ms % 1000) * 1000000L;
    while (nanosleep(&req, &req) != 0 && errno == EINTR && !nac_stop) { }
}

static long long now_ms(void)
{
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) return 0;
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

/* ------------------------------------------------------------------ drawing */

struct canvas {
    uint32_t *px;
    int width;
    int height;
    int stride;   /* pixels per line */
    int roff, goff, boff;
};

static uint32_t pack_rgb(const struct canvas *c, unsigned r, unsigned g,
                         unsigned b)
{
    return ((r & 0xffu) << c->roff) | ((g & 0xffu) << c->goff) |
           ((b & 0xffu) << c->boff);
}

static void fill_rect(struct canvas *c, int x, int y, int w, int h, uint32_t col)
{
    int yy, xx;
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x >= c->width || y >= c->height || w <= 0 || h <= 0) return;
    if (x + w > c->width) w = c->width - x;
    if (y + h > c->height) h = c->height - y;
    for (yy = y; yy < y + h; ++yy) {
        uint32_t *row = c->px + (size_t)yy * c->stride;
        for (xx = x; xx < x + w; ++xx) row[xx] = col;
    }
}

/* 5x7 bitmap font from nac_menu_font.h, scaled by `scale`. Lowercase and any
 * non-ASCII separators collapse to the uppercase/dash glyphs the table has. */
static void draw_text(struct canvas *c, int x, int y, int scale,
                      const char *text, uint32_t col)
{
    int cx = x;
    const unsigned char *s = (const unsigned char *)text;
    for (; *s; ++s) {
        int ch = *s;
        int row, glyph_row, glyph_col;
        if (ch >= 'a' && ch <= 'z') ch -= 32;
        if (ch < 32 || ch > 126) ch = '-';
        for (glyph_row = 0; glyph_row < 7; ++glyph_row) {
            unsigned char bits = nac_menu_font[ch][glyph_row];
            for (glyph_col = 0; glyph_col < 5; ++glyph_col) {
                if (!(bits & (1u << glyph_col))) continue;
                for (row = 0; row < scale; ++row) {
                    int py = y + glyph_row * scale + row;
                    int px = cx + glyph_col * scale;
                    fill_rect(c, px, py, scale, 1, col);
                }
            }
        }
        cx += 6 * scale;
    }
}

static int text_width(int scale, const char *text)
{
    return (int)strlen(text) * 6 * scale;
}

/* ---------------------------------------------------------------- milestones */

struct milestone {
    int order;
    char text[NAC_MAX_TEXT];
};

static struct milestone nac_ms[NAC_MAX_MILESTONES];
static int nac_ms_count;

static void milestone_add(int order, const char *text)
{
    char clean[NAC_MAX_TEXT];
    int i, n = 0;
    /* Sanitiser: the framebuffer font only has the printable ASCII range. */
    for (i = 0; text[i] && n < NAC_MAX_TEXT - 1; ++i) {
        unsigned char ch = (unsigned char)text[i];
        if (ch == '\t') ch = ' ';
        if (ch < 32 || ch > 126) continue;
        clean[n++] = (char)ch;
    }
    clean[n] = 0;
    while (n > 0 && clean[n - 1] == ' ') clean[--n] = 0;
    while (clean[0] == ' ') memmove(clean, clean + 1, strlen(clean));
    if (!clean[0]) return;
    /* De-duplicate so a repeated kmsg line never fills the screen. */
    for (i = 0; i < nac_ms_count; ++i)
        if (!strcmp(nac_ms[i].text, clean)) return;
    if (nac_ms_count >= NAC_MAX_MILESTONES) {
        memmove(nac_ms, nac_ms + 1, sizeof(nac_ms[0]) * (NAC_MAX_MILESTONES - 1));
        nac_ms_count = NAC_MAX_MILESTONES - 1;
    }
    nac_ms[nac_ms_count].order = order;
    memcpy(nac_ms[nac_ms_count].text, clean, (size_t)n + 1);
    ++nac_ms_count;
}

static int cmp_ms(const void *a, const void *b)
{
    const struct milestone *x = a, *y = b;
    if (x->order != y->order) return x->order < y->order ? -1 : 1;
    return strcmp(x->text, y->text);
}

static void milestone_sort(void)
{
    if (nac_ms_count > 1)
        qsort(nac_ms, (size_t)nac_ms_count, sizeof(nac_ms[0]), cmp_ms);
}

/* Milestone files: /run/nac-boot/milestones/NN-label. Cheap and race-free,
 * but note the helper only reads - it never creates its milestone files. */
static void poll_milestone_dir(const char *dir)
{
    DIR *d;
    struct dirent *e;
    if (!dir || !dir[0]) return;
    d = opendir(dir);
    if (!d) return;
    while ((e = readdir(d)) != NULL) {
        const char *name = e->d_name;
        int order = 0;
        const char *p = name;
        char label[NAC_MAX_TEXT];
        if (name[0] == '.') continue;
        while (*p >= '0' && *p <= '9') { order = order * 10 + (*p - '0'); ++p; }
        if (*p == '-' || *p == '_') ++p;
        if (!*p) continue;
        snprintf(label, sizeof(label), "%.*s", NAC_MAX_TEXT - 1, p);
        {
            int i;
            for (i = 0; label[i]; ++i) {
                if (label[i] == '-' || label[i] == '_') label[i] = ' ';
            }
        }
        milestone_add(order, label);
    }
    closedir(d);
}

/* /dev/kmsg: the kernel + systemd console records the real boot writes.
 * Best-effort (root may be restricted); the splash still animates without it. */
static void kmsg_record(char *line, int *seq)
{
    const char *msg = strchr(line, ';');
    msg = msg ? msg + 1 : line;
    if (strstr(msg, "nac-boot-splash")) return;
    milestone_add(1000 + (*seq)++, msg);
}

static int kmsg_drain(int fd, int *seq)
{
    char buf[1024];
    int got = 0;
    if (fd < 0) return 0;
    for (;;) {
        ssize_t n = read(fd, buf, sizeof(buf) - 1);
        char *p;
        if (n <= 0) break;
        buf[n] = 0;
        got = 1;
        p = buf;
        while (*p) {
            char *nl = strchr(p, '\n');
            if (nl) *nl = 0;
            kmsg_record(p, seq);
            if (!nl) break;
            p = nl + 1;
        }
    }
    return got;
}

/* ---------------------------------------------------------------- sentinels */

static int file_exists(const char *path)
{
    struct stat st;
    return path && path[0] && stat(path, &st) == 0;
}

/* winston is the stock compositor; if it is already running the framebuffer is
 * no longer ours. /proc is only present on Linux, so absence is not an error. */
static int winston_running(void)
{
    DIR *d = opendir("/proc");
    struct dirent *e;
    int found = 0;
    if (!d) return 0;
    while (!found && (e = readdir(d)) != NULL) {
        char path[300], comm[64];
        int fd;
        ssize_t n;
        if (e->d_name[0] < '0' || e->d_name[0] > '9') continue;
        snprintf(path, sizeof(path), "/proc/%s/comm", e->d_name);
        fd = open(path, O_RDONLY);
        if (fd < 0) continue;
        n = read(fd, comm, sizeof(comm) - 1);
        close(fd);
        if (n <= 0) continue;
        comm[n] = 0;
        if (strstr(comm, "winston")) found = 1;
    }
    closedir(d);
    return found;
}

/* ------------------------------------------------------------------- driver */

struct opts {
    const char *fb;
    const char *sentinels[NAC_MAX_SENTINELS];
    int nsentinels;
    const char *milestones;
    const char *kmsg;
    int width, height, bpp;
    int interval_ms;
    int timeout_s;
    int fb_wait_s;
    int frames;
    int estimate_s;
    int use_proc;
};

static void usage(void)
{
    fprintf(stderr,
            "usage: nac_boot_splash [--fb PATH] [--sentinel PATH]...\n"
            "       [--milestones DIR] [--kmsg PATH] [--width N] [--height N]\n"
            "       [--bpp N] [--interval-ms N] [--timeout S] [--fb-wait S]\n"
            "       [--frames N]\n"
            "       [--estimate-seconds N] [--no-proc]\n");
}

static int parse_int(const char *s, int *out)
{
    char *end = NULL;
    long v;
    if (!s || !*s) return -1;
    v = strtol(s, &end, 10);
    if (!end || *end) return -1;
    if (v < 0 || v > 100000000L) return -1;
    *out = (int)v;
    return 0;
}

static int parse_args(int argc, char **argv, struct opts *o)
{
    int i;
    memset(o, 0, sizeof(*o));
    o->fb = "/dev/fb0";
    o->milestones = "";
    o->kmsg = "";
    o->width = 1920;
    o->height = 720;
    o->bpp = 32;
    o->interval_ms = 200;
    o->timeout_s = 900;
    o->fb_wait_s = 15;
    o->frames = 0;
    o->estimate_s = 120;
    o->use_proc = 1;
    for (i = 1; i < argc; ++i) {
        const char *a = argv[i];
        const char *val = NULL;
        if (!strcmp(a, "--help") || !strcmp(a, "-h")) { usage(); return 1; }
        if (!strcmp(a, "--no-proc")) { o->use_proc = 0; continue; }
        if (i + 1 >= argc) { usage(); return -1; }
        val = argv[++i];
        if (!strcmp(a, "--fb")) o->fb = val;
        else if (!strcmp(a, "--sentinel")) {
            if (o->nsentinels >= NAC_MAX_SENTINELS) return -1;
            o->sentinels[o->nsentinels++] = val;
        } else if (!strcmp(a, "--milestones")) o->milestones = val;
        else if (!strcmp(a, "--kmsg")) o->kmsg = val;
        else if (!strcmp(a, "--width")) { if (parse_int(val, &o->width)) return -1; }
        else if (!strcmp(a, "--height")) { if (parse_int(val, &o->height)) return -1; }
        else if (!strcmp(a, "--bpp")) { if (parse_int(val, &o->bpp)) return -1; }
        else if (!strcmp(a, "--interval-ms")) { if (parse_int(val, &o->interval_ms)) return -1; }
        else if (!strcmp(a, "--timeout")) { if (parse_int(val, &o->timeout_s)) return -1; }
        else if (!strcmp(a, "--fb-wait")) { if (parse_int(val, &o->fb_wait_s)) return -1; }
        else if (!strcmp(a, "--frames")) { if (parse_int(val, &o->frames)) return -1; }
        else if (!strcmp(a, "--estimate-seconds")) { if (parse_int(val, &o->estimate_s)) return -1; }
        else { usage(); return -1; }
    }
    if (o->bpp != 32) { fprintf(stderr, "nac_boot_splash: only 32bpp is supported\n"); return -1; }
    if (o->width < 320 || o->height < 200) {
        fprintf(stderr, "nac_boot_splash: geometry too small (%dx%d)\n", o->width, o->height);
        return -1;
    }
    if (o->estimate_s < 1) o->estimate_s = 1;
    return 0;
}

/* Draw one frame: near-black page, title, progress bar + percentage, and the
 * last milestones the real boot published. Deliberately unlike any stock HMI
 * frame, so even an accidentally-enabled lane cannot read as a lit UI page. */
static void draw_frame(struct canvas *c, int percent, int frame)
{
    char line[32];
    int bar_x = c->width / 12;
    int bar_w = c->width - 2 * bar_x;
    int bar_y = c->height * 48 / 100;
    int bar_h = c->height / 26;
    int filled = bar_w * percent / 100;
    int i, shown;

    fill_rect(c, 0, 0, c->width, c->height, pack_rgb(c, 0x0b, 0x0d, 0x10));

    draw_text(c, c->width / 12, c->height * 20 / 100, c->height / 160,
              "PEUGEOT NAC WAVE 4 - NATIVE BOOT", pack_rgb(c, 0xe6, 0xec, 0xf4));
    draw_text(c, c->width / 12, c->height * 20 / 100 + c->height * 8 / 100,
              c->height / 320, "STOCK SYSTEMD SYSTEM - PRE-WAYLAND BOOT",
              pack_rgb(c, 0x72, 0x80, 0x8f));

    /* Progress bar: trough, fill, then a 2px border so it stays crisp. */
    fill_rect(c, bar_x, bar_y, bar_w, bar_h, pack_rgb(c, 0x1b, 0x20, 0x28));
    if (filled > 0) fill_rect(c, bar_x, bar_y, filled, bar_h,
                              pack_rgb(c, 0xd8, 0xe2, 0xf0));
    fill_rect(c, bar_x, bar_y - 2, bar_w, 2, pack_rgb(c, 0x33, 0x3c, 0x48));
    fill_rect(c, bar_x, bar_y + bar_h, bar_w, 2, pack_rgb(c, 0x33, 0x3c, 0x48));
    fill_rect(c, bar_x - 2, bar_y, 2, bar_h, pack_rgb(c, 0x33, 0x3c, 0x48));
    fill_rect(c, bar_x + bar_w, bar_y, 2, bar_h, pack_rgb(c, 0x33, 0x3c, 0x48));

    snprintf(line, sizeof(line), "%d%%", percent);
    draw_text(c, bar_x, bar_y + bar_h + c->height / 40, c->height / 200, line,
              pack_rgb(c, 0xe6, 0xec, 0xf4));
    snprintf(line, sizeof(line), "FRAME %d", frame);
    draw_text(c, bar_x + bar_w - text_width(c->height / 400, line),
              bar_y + bar_h + c->height / 40, c->height / 400, line,
              pack_rgb(c, 0x72, 0x80, 0x8f));

    if (!nac_ms_count) {
        draw_text(c, bar_x, bar_y + bar_h + c->height / 16, c->height / 320,
                  "WAITING FOR FIRST BOOT MILESTONE", pack_rgb(c, 0x72, 0x80, 0x8f));
        return;
    }
    shown = nac_ms_count < NAC_MAX_SHOWN ? nac_ms_count : NAC_MAX_SHOWN;
    for (i = 0; i < shown; ++i) {
        const struct milestone *m = &nac_ms[nac_ms_count - shown + i];
        int y = bar_y + bar_h + c->height / 16 + i * (c->height / 24);
        int latest = (i == shown - 1);
        draw_text(c, bar_x, y, c->height / 400, m->text,
                  pack_rgb(c, latest ? 0xc8 : 0x72, latest ? 0xd4 : 0x80,
                           latest ? 0xe2 : 0x8f));
    }
}

/* Clamp a driver-reported geometry to something we can safely write, so a bad
 * or half-valid ioctl can never turn into an out-of-bounds framebuffer write.
 *
 *   * the pitch must cover one visible row and be 32-bit aligned;
 *   * pitch*yres must fit the driver's own buffer (`smem_len`), otherwise the
 *     window shrinks (a yres_virtual < yres mode reports more rows than it has
 *     memory for); a packed pitch is the last resort, never a huge one. */
static void clamp_geometry(int *pw, int *ph, int *pstride, uint32_t smem_len)
{
    int w = *pw, h = *ph, s = *pstride;
    const uint64_t packed = (uint64_t)w * 4u;

    if (s <= 0 || (uint64_t)s < packed || (s & 3)) s = (int)packed;
    if (smem_len && (uint64_t)s * (uint64_t)h > (uint64_t)smem_len) {
        s = (int)packed;
        if ((uint64_t)s * (uint64_t)h > (uint64_t)smem_len) {
            uint64_t rows = (uint64_t)smem_len / (uint64_t)s;
            if (rows >= 1 && rows < (uint64_t)h) h = (int)rows;
        }
    }
    *pw = w;
    *ph = h;
    *pstride = s;
}

int main(int argc, char **argv)
{
    struct opts o;
    struct nac_fb_var_screeninfo var;
    struct nac_fb_fix_screeninfo fix;
    struct canvas canvas;
    struct sigaction sa;
    int rc, fd, have_var = 0, frame = 0, percent = 0, reason_skip = 0;
    int fb_wait_ms = 0, fb_errno = 0;
    int kmsg_fd = -1, kmsg_seq = 0;
    int width, height, stride, bpp = 32;
    size_t bytes;
    long long started;
    const char *reason = "frames";
    void *map = NULL;

    rc = parse_args(argc, argv, &o);
    if (rc != 0) return rc < 0 ? 2 : 0;

    /* Never draw if the compositor already owns the screen: not even a single
     * background fill, so a witness that samples this framebuffer sees exactly
     * what winston put there. */
    {
        int i;
        for (i = 0; i < o.nsentinels; ++i)
            if (file_exists(o.sentinels[i])) reason_skip = 1;
        if (!o.nsentinels) {
            if (file_exists("/tmp/wayland-0") || file_exists("/run/wayland-0"))
                reason_skip = 1;
        }
        if (o.use_proc && winston_running()) reason_skip = 1;
    }
    if (reason_skip) {
        printf("NAC_BOOT_SPLASH state=skipped reason=wayland-already-up\n");
        fflush(stdout);
        return 0;
    }

    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = on_signal;
    sigaction(SIGTERM, &sa, NULL);
    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGHUP, &sa, NULL);

    /* devtmpfs and the mxsfb probe can land AFTER systemd starts this unit, so
     * wait briefly for /dev/fb0 instead of reporting state=no-fb on the first
     * ENOENT. The wait is bounded (--fb-wait, default 15 s) and it keeps
     * watching the sentinels, so a compositor that comes up during the wait
     * still wins: the helper then skips without writing a single byte. */
    {
        long long wait_started = now_ms();
        fd = -1;
        for (;;) {
            int i, hit = 0;
            fd = open(o.fb, O_RDWR);
            if (fd >= 0) break;
            fb_errno = errno;
            fb_wait_ms = (int)(now_ms() - wait_started);
            if (nac_stop) break;
            if (fb_wait_ms >= o.fb_wait_s * 1000) break;
            for (i = 0; i < o.nsentinels; ++i)
                if (file_exists(o.sentinels[i])) hit = 1;
            if (!o.nsentinels &&
                (file_exists("/tmp/wayland-0") || file_exists("/run/wayland-0")))
                hit = 1;
            if (!hit && o.use_proc && winston_running()) hit = 1;
            if (hit) { reason_skip = 1; break; }
            sleep_ms(100);
        }
        if (reason_skip) {
            printf("NAC_BOOT_SPLASH state=skipped reason=wayland-already-up\n");
            fflush(stdout);
            return 0;
        }
        if (fd < 0) {
            printf("NAC_BOOT_SPLASH state=no-fb path=%s err=%d waited_ms=%d\n",
                   o.fb, fb_errno, fb_wait_ms);
            fflush(stdout);
            return 3;
        }
        if (fb_wait_ms > 0) {
            printf("NAC_BOOT_SPLASH state=fb-ready path=%s waited_ms=%d\n",
                   o.fb, fb_wait_ms);
            fflush(stdout);
        }
    }
    memset(&var, 0, sizeof(var));
    memset(&fix, 0, sizeof(fix));
    if (ioctl(fd, NAC_FBIOGET_VSCREENINFO, &var) == 0 &&
        ioctl(fd, NAC_FBIOGET_FSCREENINFO, &fix) == 0 &&
        var.xres >= 320 && var.yres >= 200 && var.bits_per_pixel == 32) {
        have_var = 1;
    }
    if (have_var) {
        width = (int)var.xres;
        height = (int)var.yres;
        bpp = (int)var.bits_per_pixel;
        stride = (int)fix.line_length;
        clamp_geometry(&width, &height, &stride, fix.smem_len);
        canvas.roff = (int)var.red.offset;
        canvas.goff = (int)var.green.offset;
        canvas.boff = (int)var.blue.offset;
        if (canvas.roff > 31 || canvas.goff > 31 || canvas.boff > 31) {
            canvas.roff = 16; canvas.goff = 8; canvas.boff = 0;
        }
    } else {
        /* Offline replay against a plain raw file (tests), streaming shell,
         * or a driver that refuses the ioctls: the argv geometry wins. */
        width = o.width;
        height = o.height;
        bpp = o.bpp;
        stride = width * 4;
        canvas.roff = 16; canvas.goff = 8; canvas.boff = 0;
    }
    canvas.width = width;
    canvas.height = height;
    canvas.stride = stride / 4;
    if (canvas.stride < width) canvas.stride = width;
    bytes = (size_t)canvas.stride * (size_t)height * 4;

    {
        struct stat st;
        if (fstat(fd, &st) == 0 && !S_ISCHR(st.st_mode) && (size_t)st.st_size < bytes) {
            if (ftruncate(fd, (off_t)bytes) != 0) {
                printf("NAC_BOOT_SPLASH state=no-fb path=%s err=%d\n", o.fb, errno);
                close(fd);
                return 3;
            }
        }
    }
    map = mmap(NULL, bytes, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (map == MAP_FAILED || map == NULL) {
        printf("NAC_BOOT_SPLASH state=no-fb path=%s err=%d\n", o.fb, errno);
        close(fd);
        return 3;
    }
    canvas.px = map;
    printf("NAC_BOOT_SPLASH BEGIN fb=%s width=%d height=%d bpp=%d line_length=%d\n",
           o.fb, width, height, bpp, stride * 4);
    fflush(stdout);

    if (o.kmsg[0]) {
        kmsg_fd = open(o.kmsg, O_RDONLY | O_NONBLOCK);
    }

    started = now_ms();

    for (;;) {
        int i;
        long long elapsed;
        if (frame > 0 && o.interval_ms > 0) sleep_ms(o.interval_ms);

        /* Handoff first: the compositor owns the framebuffer from here on, so
         * this frame is not drawn and nothing below ever writes again. */
        {
            int hit = 0;
            for (i = 0; i < o.nsentinels; ++i)
                if (file_exists(o.sentinels[i])) hit = 1;
            if (!o.nsentinels &&
                (file_exists("/tmp/wayland-0") || file_exists("/run/wayland-0")))
                hit = 1;
            if (!hit && o.use_proc && winston_running()) hit = 1;
            if (hit) { reason = "wayland"; break; }
        }
        if (nac_stop) { reason = "sigterm"; break; }
        elapsed = now_ms() - started;
        if (elapsed >= (long long)o.timeout_s * 1000) { reason = "timeout"; break; }
        if (o.frames > 0 && frame >= o.frames) { reason = "frames"; break; }

        poll_milestone_dir(o.milestones);
        if (kmsg_fd >= 0) kmsg_drain(kmsg_fd, &kmsg_seq);
        milestone_sort();

        {
            long long p = 100 * elapsed / ((long long)o.estimate_s * 1000);
            if (p > 99) p = 99;
            if ((int)p > percent) percent = (int)p;
        }
        draw_frame(&canvas, percent, frame);
        ++frame;
        if (frame == 1 || frame % 5 == 0 || o.frames > 0) {
            printf("NAC_BOOT_SPLASH DRAW frame=%d percent=%d milestone=%s\n",
                   frame - 1, percent,
                   nac_ms_count ? nac_ms[nac_ms_count - 1].text : "none");
            fflush(stdout);
        }
    }

    if (reason[0] == 'w' /* wayland */) percent = 100;
    printf("NAC_BOOT_SPLASH EXIT reason=%s frames=%d percent=%d\n", reason, frame,
           percent);
    fflush(stdout);
    if (kmsg_fd >= 0) close(kmsg_fd);
    /* The handoff is explicitly "stop writing, unmap, exit": no final clear,
     * no cursor restore, no further ioctl on /dev/fb0. */
    if (munmap(map, bytes) != 0) { /* best effort */ }
    close(fd);
    return 0;
}
