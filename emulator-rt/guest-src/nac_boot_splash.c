/* nac_boot_splash.c --- interactive-only early-boot verbose console on /dev/fb0.
 *
 * WHY THIS EXISTS
 * ---------------
 * A cold QEMU boot of the stock NAC tree takes several minutes before the
 * shipped HMI (`HMIInternalApplication`) paints its first real frame:
 * `wayland.service` (`winston`) starts partway through boot and clears /dev/fb0
 * to black long before `UIFwkMasterProcess`, `SurfaceManager` and
 * `HMIInternalApplication` finish initializing. Without this helper an
 * interactive SDL/Cocoa window shows nothing but black for that whole stretch.
 * This helper gives the headed operator a fake-free boot readout that reads
 * like a classic Linux verbose console: a black page with monospace log lines,
 * a green `[  OK  ]` badge for a completed boot step, a red `[FAILED]` badge for
 * a failed one, plain indented text for work in progress, and a slim progress
 * bar at the bottom.
 *
 * APPEND-ONLY RENDERING
 * ---------------------
 * The page is cleared exactly once at startup. After that the helper is a
 * terminal, not an animator:
 *
 *   * new records are appended in batches with at most one scroll per tick;
 *   * the progress bar is only extended, and only when the percentage actually
 *     changes (`console_bar`);
 *   * a tick that brings no new line and no new percentage performs ZERO
 *     framebuffer writes (`drew` stays 0 in the main loop) -- it just polls,
 *     sleeps and re-checks the handoff sentinels / framebuffer state.
 *
 * WHERE THE PERCENTAGE COMES FROM
 * -------------------------------
 * The bar shows max(clock estimate, milestone prefix), capped at 95% until the
 * final handoff: the clock keeps it moving on a phase that writes no milestone,
 * the milestone's own numeric prefix (10-prepare, 30-dbus, 40-assets,
 * 50-wayland, 70-hmi-master, 75-broker, 85-hmi-internal, 90-status-line,
 * 95-hmi-apps) keeps it honest, and 100% is only ever reported on the handoff
 * exit. It is a readout of progress the boot reported, never a claim about a
 * phase that has not run.
 *
 * HARD BOUNDARIES (see AGENTS.md, GOALS.md G8)
 * -------------------------------------------
 *   * It is a boot indicator, never an HMI screen. It never draws a carousel,
 *     sidebar, app or any other shipped-UI page, and it never replaces or draws
 *     over a stock UI frame.
 *   * Interactive lanes only. run-native-qemu.sh packs the unit only for
 *     headed runs (display=sdl/cocoa); every --headless / display=none lane
 *     keeps boot_splash=0, so P0 and snapshot witnesses that measure
 *     lit-vs-black /dev/fb0 frames can never see this console.
 *   * Clean handoff:
 *     - Pre-Wayland sentinel mode (default without `--wait-hmi-frame`): the
 *       moment a `--sentinel` path (or `/tmp/wayland-0` / `winston`) appears,
 *       the console appends one green `[  OK  ]` handoff line, fills the bar to
 *       100%, stops writing, unmaps and exits 0 without touching the
 *       framebuffer again.
 *     - HMI-frame handoff mode (`--wait-hmi-frame`, used by
 *       `nac-boot-splash.service`): when the Wayland compositor starts and
 *       flips `/dev/fb0` to an empty black page, the console logs the Wayland
 *       milestone, cleans its old pixels off the off-screen backbuffer, and
 *       follows the blank scanout page through `UIFwkMasterProcess`,
 *       `nac-broker`, and `HMIInternalApplication` startup. A scanout page
 *       that already carries a few non-splash pixels (below the genuine-HMI
 *       threshold) is never overwritten: the helper holds its pen there until
 *       the page is blank again or becomes a real HMI frame. The instant
 *       genuine non-black compositor/HMI pixels appear on `/dev/fb0`, it
 *       leaves every HMI pixel untouched, erases only intact leftover splash
 *       spans on off-screen/undamaged regions, unmaps and exits 0
 *       (`reason=hmi-frame`).
 *   * During quiet periods an elapsed-time line reports the current wait.
 *     For real console records, the structured-dictionary
 *     continuation lines `/dev/kmsg` returns (leading-space ` SUBSYSTEM=` /
 *     ` DEVICE=` metadata) and QEMU's benign `imx-sdma` register-dump spam are
 *     dropped, because they are record metadata and driver internals, not boot
 *     progress.
 *   * RAM-only guest tooling for the QEMU lane: no shipped/firmware byte is
 *     read-modify-written, no flash device is touched, nothing is installed.
 *   * It starts as early as systemd allows (wanted by sysinit.target and
 *     nac-full-os.target, no ordering after nac-prepare.service), so it polls
 *     briefly (--fb-wait, default 15 s) for /dev/fb0 while devtmpfs and the
 *     mxsfb probe finish; the sentinels are honoured during that wait too.
 *
 * Modes
 * -----
 *   Guest:   nac_boot_splash --fb /dev/fb0 --wait-hmi-frame \
 *                --wayland-socket /tmp/wayland-0 --wayland-socket /run/wayland-0 \
 *                --milestones /run/nac-boot/milestones --kmsg /dev/kmsg
 *   Offline: the same binary built for the host, pointed at a plain raw
 *            1920x720 (or 1920x1440 double-buffered with --pan-file) 32bpp file
 *            (FBIOGET_* are unavailable, so --width / --height / --bpp supply
 *            the geometry). tests/test_nac_boot_splash.py executes exactly that
 *            and asserts on the NAC_BOOT_SPLASH lines.
 *
 * Markers (stdout, one line each):
 *   NAC_BOOT_SPLASH BEGIN fb=.. width=.. height=.. bpp=.. line_length=..
 *   NAC_BOOT_SPLASH CONSOLE rows=.. scale=.. line_height=.. cols=..
 *   NAC_BOOT_SPLASH LINE row=N kind=ok|fail|start|raw text=...
 *   NAC_BOOT_SPLASH BAR percent=P
 *   NAC_BOOT_SPLASH WAYLAND state=ready
 *   NAC_BOOT_SPLASH PAN yoffset=Y action=follow|hold
 *   NAC_BOOT_SPLASH state=skipped reason=wayland-already-up|hmi-already-up
 *   NAC_BOOT_SPLASH state=fb-ready path=.. waited_ms=..
 *   NAC_BOOT_SPLASH state=no-fb path=.. err=..
 *   NAC_BOOT_SPLASH EXIT reason=wayland|hmi-frame|sentinel|sigterm|timeout|frames|fb-error \
 *       frames=N percent=P lines=N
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
#if defined(__linux__) && defined(__LP64__)
struct nac_fb_fix_screeninfo {          /* 80 bytes = 0x50 (64-bit Linux) */
    char id[16];
    uint64_t smem_start;
    uint32_t smem_len;
    uint32_t type, type_aux, visual;
    uint16_t xpanstep, ypanstep, ywrapstep;
    uint16_t _pad0;
    uint32_t line_length;
    uint32_t _pad1;
    uint64_t mmio_start;
    uint32_t mmio_len, accel;
    uint16_t capabilities, reserved[2];
    uint16_t _pad2;
};
typedef char nac_fb_fix_size_check[(sizeof(struct nac_fb_fix_screeninfo) == 80) ? 1 : -1];
typedef char nac_fb_fix_line_length_check[(offsetof(struct nac_fb_fix_screeninfo, line_length) == 48) ? 1 : -1];
typedef char nac_fb_fix_smem_len_check[(offsetof(struct nac_fb_fix_screeninfo, smem_len) == 24) ? 1 : -1];
#else
struct nac_fb_fix_screeninfo {          /* 68 bytes = 0x44 (32-bit ARM) */
    char id[16];
    uint32_t smem_start;                /* physical address (32-bit ARM) */
    uint32_t smem_len;
    uint32_t type, type_aux, visual;
    uint16_t xpanstep, ypanstep, ywrapstep;
    uint32_t line_length;
    uint32_t mmio_start, mmio_len, accel;
    uint16_t capabilities, reserved[2];
};
typedef char nac_fb_fix_size_check[(sizeof(struct nac_fb_fix_screeninfo) == 68) ? 1 : -1];
typedef char nac_fb_fix_line_length_check[(offsetof(struct nac_fb_fix_screeninfo, line_length) == 44) ? 1 : -1];
typedef char nac_fb_fix_smem_len_check[(offsetof(struct nac_fb_fix_screeninfo, smem_len) == 20) ? 1 : -1];
#endif

/* Compile-time proof the hand-written ABI matches the kernel's; a mismatch is
 * a build error here instead of a userspace exception on the guest. */
typedef char nac_fb_var_size_check[(sizeof(struct nac_fb_var_screeninfo) == 160) ? 1 : -1];
typedef char nac_fb_var_bpp_check[(offsetof(struct nac_fb_var_screeninfo, bits_per_pixel) == 24) ? 1 : -1];

#define NAC_MAX_SENTINELS 8
#define NAC_MAX_TEXT 96
#define NAC_QUEUE_LEN 128
#define NAC_MAX_MS_FILES 64
#define NAC_MAX_MS_SEEN 128

/* Console cell geometry. The shipped menu font is 5x7; a lowercase cell needs
 * one descender row, so every glyph box is 5x8 with one column of spacing. */
#define NAC_CELL_W 6
#define NAC_CELL_H 8
#define NAC_BADGE_CHARS 9            /* width of "[  OK  ] " in characters */
/* The bar never reads 100% before the handoff: 100 is the compositor's state,
 * not an estimate. It only reaches it from the Wayland exit path. */
#define NAC_BAR_MAX_PCT 95

/* The single line appended at the pre-Wayland handoff, alongside the bar at
 * 100%: the console's last words before it gives /dev/fb0 back in legacy mode. */
#define NAC_HANDOFF_TEXT \
    "Handing display to Wayland compositor (starting NAC HMI...)"

/* Logged once in --wait-hmi-frame mode when the Wayland compositor comes up
 * while the HMI has not yet painted its first real frame. */
#define NAC_WAYLAND_READY_TEXT \
    "Wayland compositor ready; waiting for NAC HMI first frame"
#define NAC_WAYLAND_READY_PCT 60
#define NAC_HMI_MIN_PIXELS_DEFAULT 64

/* Line kinds, i.e. the systemd-style prefix the operator recognises. */
#define NAC_KIND_OK 0                /* green "[  OK  ]" + message */
#define NAC_KIND_FAIL 1              /* red   "[FAILED]" + message */
#define NAC_KIND_START 2             /* plain indented in-progress message */
#define NAC_KIND_RAW 3               /* left-margin kernel/console message */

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

/* Lowercase glyphs for the classic console look. nac_menu_font.h only carries
 * the 5x7 uppercase table the shipped menus use; a verbose boot log needs
 * "Started stock dbus.service", not "STARTED STOCK DBUS.SERVICE". Boxes are
 * 5x8 (row 7 holds the descenders of g/j/p/q/y), bit 0 = leftmost column. */
static const unsigned char nac_console_lower[26][NAC_CELL_H] = {
    {0x00, 0x00, 0x0e, 0x10, 0x1e, 0x11, 0x1e, 0x00}, /* a */
    {0x01, 0x01, 0x0d, 0x13, 0x11, 0x11, 0x0f, 0x00}, /* b */
    {0x00, 0x00, 0x0e, 0x11, 0x01, 0x11, 0x0e, 0x00}, /* c */
    {0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1e, 0x00}, /* d */
    {0x00, 0x00, 0x0e, 0x11, 0x1f, 0x01, 0x0e, 0x00}, /* e */
    {0x0c, 0x12, 0x02, 0x07, 0x02, 0x02, 0x02, 0x00}, /* f */
    {0x00, 0x00, 0x1e, 0x11, 0x1e, 0x10, 0x10, 0x0e}, /* g */
    {0x01, 0x01, 0x0d, 0x13, 0x11, 0x11, 0x11, 0x00}, /* h */
    {0x04, 0x00, 0x06, 0x04, 0x04, 0x04, 0x0e, 0x00}, /* i */
    {0x08, 0x00, 0x0c, 0x08, 0x08, 0x08, 0x09, 0x06}, /* j */
    {0x01, 0x01, 0x09, 0x05, 0x03, 0x05, 0x09, 0x00}, /* k */
    {0x06, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0e, 0x00}, /* l */
    {0x00, 0x00, 0x0b, 0x15, 0x15, 0x11, 0x11, 0x00}, /* m */
    {0x00, 0x00, 0x0d, 0x13, 0x11, 0x11, 0x11, 0x00}, /* n */
    {0x00, 0x00, 0x0e, 0x11, 0x11, 0x11, 0x0e, 0x00}, /* o */
    {0x00, 0x00, 0x0f, 0x11, 0x0f, 0x01, 0x01, 0x01}, /* p */
    {0x00, 0x00, 0x16, 0x19, 0x1e, 0x10, 0x10, 0x10}, /* q */
    {0x00, 0x00, 0x0d, 0x13, 0x01, 0x01, 0x01, 0x00}, /* r */
    {0x00, 0x00, 0x0e, 0x01, 0x0e, 0x10, 0x0f, 0x00}, /* s */
    {0x02, 0x02, 0x07, 0x02, 0x02, 0x12, 0x0c, 0x00}, /* t */
    {0x00, 0x00, 0x11, 0x11, 0x11, 0x19, 0x16, 0x00}, /* u */
    {0x00, 0x00, 0x11, 0x11, 0x11, 0x0a, 0x04, 0x00}, /* v */
    {0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0a, 0x00}, /* w */
    {0x00, 0x00, 0x11, 0x0a, 0x04, 0x0a, 0x11, 0x00}, /* x */
    {0x00, 0x00, 0x11, 0x11, 0x1e, 0x10, 0x10, 0x0e}, /* y */
    {0x00, 0x00, 0x1f, 0x08, 0x04, 0x02, 0x1f, 0x00}, /* z */
};

/* One monospace glyph, `scale` device pixels per font pixel. Anything the two
 * tables do not carry (including the separators a sanitiser rewrote) is blank,
 * never a substitute glyph, so a log line can never read as something else. */
static void draw_char(struct canvas *c, int x, int y, int scale, int ch,
                      uint32_t col)
{
    int row, bit;
    for (row = 0; row < NAC_CELL_H; ++row) {
        unsigned char bits;
        if (ch >= 'a' && ch <= 'z') {
            bits = nac_console_lower[ch - 'a'][row];
        } else if (row < 7 && ch > 32 && ch < 127) {
            bits = nac_menu_font[ch][row];
        } else {
            bits = 0;
        }
        if (!bits) continue;
        for (bit = 0; bit < 5; ++bit)
            if (bits & (1u << bit))
                fill_rect(c, x + bit * scale, y + row * scale, scale, scale, col);
    }
}

/* Draws at most `max_chars` characters: the console never lets a long kernel
 * line wrap into the next row, because that row is owned by the next event. */
static void draw_text(struct canvas *c, int x, int y, int scale,
                      const char *text, int max_chars, uint32_t col)
{
    int cx = x, n = 0;
    const unsigned char *s = (const unsigned char *)text;
    for (; *s && (max_chars < 0 || n < max_chars); ++s, ++n) {
        int ch = *s;
        if (ch == '\t') ch = ' ';
        if (ch < 32 || ch > 126) ch = ' ';
        draw_char(c, cx, y, scale, ch, col);
        cx += NAC_CELL_W * scale;
    }
}

/* ----------------------------------------------------------- line plumbing */

/* Sanitiser: the console font only carries printable ASCII, and a kernel
 * record may arrive with a tab, a control byte or an embedded source prefix. */
static int clean_line(char *dst, const char *src)
{
    int i, n = 0;
    for (i = 0; src[i] && n < NAC_MAX_TEXT - 1; ++i) {
        unsigned char ch = (unsigned char)src[i];
        if (ch == '\t') ch = ' ';
        if (ch < 32 || ch > 126) continue;
        dst[n++] = (char)ch;
    }
    dst[n] = 0;
    while (n > 0 && dst[n - 1] == ' ') dst[--n] = 0;
    {
        int lead = 0;
        while (dst[lead] == ' ') ++lead;
        if (lead) memmove(dst, dst + lead, (size_t)(n - lead) + 1);
    }
    return (int)strlen(dst);
}

/* Bounded copy: dirent names and record text are attacker-sized, the console
 * buffers are not. */
static void copy_str(char *dst, size_t cap, const char *src)
{
    size_t n = strlen(src);
    if (n >= cap) n = cap - 1;
    memcpy(dst, src, n);
    dst[n] = 0;
}

static int starts_with_ci(const char *s, const char *prefix)
{
    for (; *prefix; ++s, ++prefix) {
        int a = (unsigned char)*s, b = (unsigned char)*prefix;
        if (a >= 'A' && a <= 'Z') a += 32;
        if (a != b) return 0;
    }
    return 1;
}

static int contains_ci(const char *s, const char *needle)
{
    for (; *s; ++s)
        if (starts_with_ci(s, needle)) return 1;
    return 0;
}

/* Classify a console record into the systemd-style prefix the operator knows.
 * Only the record's own words are used, so the badge never claims more than
 * the boot actually reported; this is a readout. */
static int classify(const char *text)
{
    static const char *const failures[] = {
        "fail", "error", "panic", "fatal", "denied", "timeout", "emerg", 0
    };
    static const char *const done[] = {
        "started ", "reached ", "mounted ", "created ", "listening on",
        "inserted ", "found device", "stopped ", "unmounted ", 0
    };
    static const char *const busy[] = {
        "starting ", "stopping ", "reloading ", "mounting ", "creating ",
        "listening", "waiting ", "expecting ", "dependency ", 0
    };
    int i;
    for (i = 0; failures[i]; ++i)
        if (contains_ci(text, failures[i])) return NAC_KIND_FAIL;
    for (i = 0; done[i]; ++i)
        if (starts_with_ci(text, done[i])) return NAC_KIND_OK;
    for (i = 0; busy[i]; ++i)
        if (starts_with_ci(text, busy[i])) return NAC_KIND_START;
    return NAC_KIND_RAW;
}

static const char *kind_name(int kind)
{
    switch (kind) {
    case NAC_KIND_OK: return "ok";
    case NAC_KIND_FAIL: return "fail";
    case NAC_KIND_START: return "start";
    default: return "raw";
    }
}

/* Pending console lines. Producers append in arrival order; the main loop
 * drains one tick at a time, so a burst of kernel records becomes a burst of
 * lines instead of one line overwriting another. */
struct qline {
    int kind;
    char text[NAC_MAX_TEXT];
};

static struct qline nac_q[NAC_QUEUE_LEN];
static int nac_q_head;
static int nac_q_count;
static int nac_last_pushed_kind = -1;
static char nac_last_pushed_text[NAC_MAX_TEXT];

static void queue_push(int kind, const char *text)
{
    char clean[NAC_MAX_TEXT];
    int slot;
    if (clean_line(clean, text) == 0) return;
    if (kind == nac_last_pushed_kind && strcmp(clean, nac_last_pushed_text) == 0)
        return;
    nac_last_pushed_kind = kind;
    memcpy(nac_last_pushed_text, clean, strlen(clean) + 1);
    if (nac_q_count >= NAC_QUEUE_LEN) {   /* oldest first: drop the stalest */
        nac_q_head = (nac_q_head + 1) % NAC_QUEUE_LEN;
        --nac_q_count;
    }
    slot = (nac_q_head + nac_q_count) % NAC_QUEUE_LEN;
    nac_q[slot].kind = kind;
    memcpy(nac_q[slot].text, clean, strlen(clean) + 1);
    ++nac_q_count;
}

static int queue_pop(struct qline *out)
{
    if (nac_q_count <= 0) return 0;
    *out = nac_q[nac_q_head];
    nac_q_head = (nac_q_head + 1) % NAC_QUEUE_LEN;
    --nac_q_count;
    return 1;
}

/* ---------------------------------------------------------------- milestones */

struct ms_file {
    int order;
    char name[NAC_MAX_TEXT];
};

static char nac_ms_seen[NAC_MAX_MS_SEEN][NAC_MAX_TEXT];
static int nac_ms_seen_count;

/* Highest numeric milestone prefix seen so far, or -1 before the first one.
 * The guest scripts name their milestones after their own progress estimate
 * (10-prepare, 30-dbus, 40-assets, 50-wayland, 70-hmi-master, 75-broker,
 * 85-hmi-internal, 90-status-line, 95-hmi-apps), so the prefix IS a real
 * progress report from the boot -- not a guess about it. */
static int nac_ms_percent = -1;

static void ms_note_percent(int order)
{
    if (order > 100) order = 100;          /* never a number the bar can't hold */
    if (order > nac_ms_percent) nac_ms_percent = order;
}

static int ms_already_seen(const char *name)
{
    int i;
    for (i = 0; i < nac_ms_seen_count; ++i)
        if (!strcmp(nac_ms_seen[i], name)) return 1;
    return 0;
}

static void ms_mark_seen(const char *name)
{
    if (nac_ms_seen_count >= NAC_MAX_MS_SEEN) return;   /* never grows */
    copy_str(nac_ms_seen[nac_ms_seen_count], NAC_MAX_TEXT, name);
    ++nac_ms_seen_count;
}

static int cmp_ms_file(const void *a, const void *b)
{
    const struct ms_file *x = a, *y = b;
    if (x->order != y->order) return x->order < y->order ? -1 : 1;
    return strcmp(x->name, y->name);
}

/* Milestone files: /run/nac-boot/milestones/NN-label, written by the guest
 * scripts only when the directory exists. Each file is turned into exactly one
 * console line, in numeric order, and never twice: the parse of the name (not
 * a guess about the boot) decides both the order and the wording. */
static void poll_milestone_dir(const char *dir)
{
    DIR *d;
    struct dirent *e;
    struct ms_file files[NAC_MAX_MS_FILES];
    int count = 0, i;
    if (!dir || !dir[0]) return;
    d = opendir(dir);
    if (!d) return;
    while ((e = readdir(d)) != NULL) {
        int order = 0;
        if (e->d_name[0] == '.') continue;
        if (ms_already_seen(e->d_name)) continue;
        /* The NN- prefix orders the milestones; the rest is the label. */
        {
            const char *p = e->d_name;
            while (*p >= '0' && *p <= '9') { order = order * 10 + (*p - '0'); ++p; }
            if (*p == '-' || *p == '_') ++p;
            if (!*p) continue;
        }
        if (count >= NAC_MAX_MS_FILES) break;
        files[count].order = order;
        copy_str(files[count].name, NAC_MAX_TEXT, e->d_name);
        ms_note_percent(order);
        ++count;
    }
    closedir(d);
    if (count > 1) qsort(files, (size_t)count, sizeof(files[0]), cmp_ms_file);
    for (i = 0; i < count; ++i) {
        char label[NAC_MAX_TEXT];
        const char *p = files[i].name;
        int j;
        while (*p >= '0' && *p <= '9') ++p;
        if (*p == '-' || *p == '_') ++p;
        copy_str(label, sizeof(label), p);
        for (j = 0; label[j]; ++j)
            if (label[j] == '-' || label[j] == '_') label[j] = ' ';
        ms_mark_seen(files[i].name);
        queue_push(NAC_KIND_OK, label);
    }
}

/* Records that must never reach /dev/fb0.
 *
 * /dev/kmsg returns ONE record per read(): `<prio>,<seq>,<ts>,<flags>;<msg>`
 * plus, when the record carries one, a structured dictionary whose
 * continuation lines start with a space (` SUBSYSTEM=platform`,
 * ` DEVICE=+platform:20ec000.sdma`). Splitting on '\n' turned each of those
 * metadata lines into a console line, so the page filled with raw `SUBSYSTEM=`
 * / `DEVICE=` noise. They are part of the previous record, not a new one.
 *
 * QEMU does not emulate every imx-sdma register, so the driver periodically
 * dumps its register state (`imx-sdma ... dump:`, `SDMA registers dump:`).
 * That is driver internals on a healthy boot, not boot progress, and it
 * scrolls the real systemd milestones off the page. */
static int kmsg_ignored(const char *msg)
{
    if (msg[0] == ' ' || msg[0] == '\t') return 1;   /* dict continuation */
    if (contains_ci(msg, "sdma registers dump")) return 1;
    if (contains_ci(msg, "imx-sdma") && contains_ci(msg, "dump")) return 1;
    if (contains_ci(msg, "rx fifo has overflowed")) return 1;
    return 0;
}

/* /dev/kmsg: the kernel + systemd console record the real boot writes.
 * Best-effort (root may be restricted); the console still works without it. */
static void kmsg_record(char *line)
{
    const char *msg = strchr(line, ';');
    msg = msg ? msg + 1 : line;
    if (kmsg_ignored(msg) || kmsg_ignored(line)) return;
    if (strstr(msg, "nac-boot-splash") || strstr(msg, "NAC_BOOT_SPLASH")) return;      /* never echo ourselves */
    queue_push(classify(msg), msg);
}

static void kmsg_drain(int fd)
{
    /* One kernel record (including escaped metadata) must fit in one
     * read. Nonblocking alone does not bound a continuously busy writer. */
    char buf[8193];
    int budget = 16;
    static int last_error;
    while (budget-- > 0 && !nac_stop) {
        ssize_t n = read(fd, buf, sizeof(buf) - 1);
        char *p;
        if (n < 0) {
            if (errno == EINTR || errno == EPIPE) continue; /* ring overrun */
            if (errno != EAGAIN && errno != EWOULDBLOCK && errno != last_error) {
                last_error = errno;
                printf("NAC_BOOT_SPLASH KMSG read_err=%d\n", last_error);
            }
            break;
        }
        if (!n) break;
        last_error = 0;
        buf[n] = 0;
        p = buf;
        while (*p) {
            char *nl = strchr(p, '\n');
            if (nl) *nl = 0;
            kmsg_record(p);
            if (!nl) break;
            p = nl + 1;
        }
    }
}

/* ---------------------------------------------------------------- sentinels */

static int file_exists(const char *path)
{
    struct stat st;
    return path && path[0] && stat(path, &st) == 0;
}

/* winston / wayland-viv-compositor is the stock compositor (Linux truncates
 * /proc/<pid>/comm to 15 chars: "wayland-viv-com"). /proc is only present on
 * Linux, so absence is not an error. */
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
        if (strstr(comm, "winston") || strstr(comm, "wayland-viv-com"))
            found = 1;
    }
    closedir(d);
    return found;
}

/* Compact 20x24 classic Linux Tux penguin bitmap drawn once in the top-left
 * header band (like kernel fbcon CONFIG_LOGO). Drawn into the shadow canvas so
 * HMI handoff cleans it automatically alongside the console text and bar. */
#define NAC_TUX_W 20
#define NAC_TUX_H 24

static const char *const nac_tux_art[NAC_TUX_H] = {
    ".......KKKKKK.......",
    "......KKGGGGKK......",
    ".....KKGKKKKGKK.....",
    ".....KKWWKKWWKK.....",
    ".....KKWEKKEWKK.....",
    ".....KKWWYYWWKK.....",
    ".....KKKYYYYKKK.....",
    "......KKYYYYKK......",
    ".....KKKWWWWKKK.....",
    "....KKKWWWWWWKKK....",
    "...KKGKWWWWWWKGKK...",
    "..KKGGKWWWWWWKGGKK..",
    "..KKGKWWWWWWWWKGKK..",
    "..KKGKWWWWWWWWKGKK..",
    "..KKKWWWWWWWWWWKKK..",
    "...KKWWWWWWWWWWKK...",
    "...KKKWWWWWWWWKKK...",
    "....KKKWWWWWWKKK....",
    "....KKKKWWWWKKKK....",
    "...YYKKKKKKKKKKYY...",
    "..YYYYYKKKKKKYYYYY..",
    ".YYYYYYYKKKKYYYYYYY.",
    ".YYYYYYY....YYYYYYY.",
    "..YYYYY......YYYYY.."
};

static void draw_tux(struct canvas *c, int x, int y, int scale)
{
    uint32_t col_k = pack_rgb(c, 0x1e, 0x22, 0x28);
    uint32_t col_g = pack_rgb(c, 0x4a, 0x52, 0x5e);
    uint32_t col_w = pack_rgb(c, 0xf0, 0xf4, 0xf8);
    uint32_t col_e = pack_rgb(c, 0x0c, 0x10, 0x14);
    uint32_t col_y = pack_rgb(c, 0xf5, 0xb8, 0x2e);
    int r, col;
    for (r = 0; r < NAC_TUX_H; ++r) {
        for (col = 0; col < NAC_TUX_W; ++col) {
            uint32_t px;
            switch (nac_tux_art[r][col]) {
            case 'K': px = col_k; break;
            case 'G': px = col_g; break;
            case 'W': px = col_w; break;
            case 'E': px = col_e; break;
            case 'Y': px = col_y; break;
            default: continue;
            }
            fill_rect(c, x + col * scale, y + r * scale, scale, scale, px);
        }
    }
}

/* ------------------------------------------------------------- the console */

struct console {
    struct canvas c;
    uint32_t *mirror_px;   /* optional live /dev/fb0 page when c.px is shadow */
    int scale, char_w, line_h;
    int mx, header_y, tux_w, tux_h;
    int top, rows, max_chars;
    int next_row;          /* rows already printed; == rows means "full" */
    int bar_x, bar_y, bar_w, bar_h;
    int bar_fill;          /* pixels currently filled, never shrinks */
    int percent;           /* last percentage actually drawn, -1 = none yet */
};

/* Mirror a horizontal band [y0, y1) from the shadow canvas to the active fb0
 * scanout page. No-op in direct mode (mirror_px == NULL). */
static void console_mirror_rows(const struct console *k, int y0, int y1)
{
    size_t row_bytes;
    if (!k->mirror_px) return;
    if (y0 < 0) y0 = 0;
    if (y1 > k->c.height) y1 = k->c.height;
    if (y1 <= y0) return;
    row_bytes = (size_t)k->c.stride * 4u;
    memcpy(k->mirror_px + (size_t)y0 * (size_t)k->c.stride,
           k->c.px + (size_t)y0 * (size_t)k->c.stride,
           row_bytes * (size_t)(y1 - y0));
}

static void console_layout(struct console *k)
{
    struct canvas *c = &k->c;
    int scale = c->height / 240;
    int text_bottom;

    if (scale < 1) scale = 1;
    if (scale > 4) scale = 4;
    k->scale = scale;
    k->char_w = NAC_CELL_W * scale;
    k->line_h = (NAC_CELL_H + 2) * scale;

    k->mx = c->width / 24;
    if (k->mx < 4) k->mx = 4;
    k->header_y = c->height / 32;
    if (k->header_y < 2) k->header_y = 2;
    k->tux_w = NAC_TUX_W * scale;
    k->tux_h = NAC_TUX_H * scale;
    k->top = k->header_y + k->tux_h + 4 * scale;

    k->bar_h = c->height / 96;
    if (k->bar_h < 3) k->bar_h = 3;
    k->bar_x = k->mx;
    k->bar_w = c->width - 2 * k->mx;
    k->bar_y = c->height - c->height / 24;
    if (k->bar_y + k->bar_h > c->height) k->bar_y = c->height - k->bar_h;

    text_bottom = k->bar_y - k->top - k->header_y;
    if (text_bottom < k->line_h) text_bottom = k->line_h;
    k->rows = text_bottom / k->line_h;
    if (k->rows < 1) k->rows = 1;

    k->max_chars = (c->width - 2 * k->mx) / k->char_w;
    if (k->max_chars < NAC_BADGE_CHARS + 8) k->max_chars = NAC_BADGE_CHARS + 8;
}

/* The ONE full-screen write of the whole run: black console page, Tux header,
 * slim progress trough. Everything after this is append-only. */
static void console_clear(struct console *k)
{
    struct canvas *c = &k->c;
    int tx = k->mx + k->tux_w + 5 * k->scale;
    int title_budget = (c->width - k->mx - tx) / k->char_w;

    fill_rect(c, 0, 0, c->width, c->height, pack_rgb(c, 0x00, 0x00, 0x00));
    draw_tux(c, k->mx, k->header_y, k->scale);
    if (title_budget > 0) {
        draw_text(c, tx, k->header_y + 4 * k->scale, k->scale,
                  "PSA NAC Linux Boot", title_budget,
                  pack_rgb(c, 0xe6, 0xec, 0xf2));
        draw_text(c, tx, k->header_y + 14 * k->scale, k->scale,
                  "Verbose boot console & progress", title_budget,
                  pack_rgb(c, 0x8c, 0x96, 0xa4));
    }
    /* Trough + hairline border: drawn once, only the fill is ever updated. */
    fill_rect(c, k->bar_x, k->bar_y, k->bar_w, k->bar_h,
              pack_rgb(c, 0x14, 0x18, 0x1c));
    fill_rect(c, k->bar_x, k->bar_y - 1, k->bar_w, 1,
              pack_rgb(c, 0x2c, 0x33, 0x3a));
    fill_rect(c, k->bar_x, k->bar_y + k->bar_h, k->bar_w, 1,
              pack_rgb(c, 0x2c, 0x33, 0x3a));
    k->bar_fill = 0;
    k->percent = -1;
    k->next_row = 0;
    console_mirror_rows(k, 0, c->height);
}

/* Draws one line into row `row` (already cleared). Only this row is written. */
static void console_draw_row(struct console *k, int row, int kind,
                             const char *text)
{
    struct canvas *c = &k->c;
    int y = k->top + row * k->line_h;
    int x = k->mx;
    int budget = k->max_chars;
    uint32_t msg_col;

    if (kind == NAC_KIND_OK || kind == NAC_KIND_FAIL) {
        uint32_t badge = (kind == NAC_KIND_OK)
                             ? pack_rgb(c, 0x3f, 0xc4, 0x5c)   /* green */
                             : pack_rgb(c, 0xdf, 0x4a, 0x4a);   /* red   */
        draw_text(c, x, y, k->scale,
                  kind == NAC_KIND_OK ? "[  OK  ]" : "[FAILED]", budget, badge);
        x += NAC_BADGE_CHARS * k->char_w;
        budget -= NAC_BADGE_CHARS;
        msg_col = pack_rgb(c, 0xd6, 0xdc, 0xe3);
    } else if (kind == NAC_KIND_START) {
        x += NAC_BADGE_CHARS * k->char_w;
        budget -= NAC_BADGE_CHARS;
        msg_col = pack_rgb(c, 0xd6, 0xdc, 0xe3);
    } else {
        msg_col = pack_rgb(c, 0xa8, 0xb0, 0xb9);   /* kernel console grey */
    }
    if (budget < 1) return;
    draw_text(c, x, y, k->scale, text, budget, msg_col);
}

/* Reserve a whole burst in one scroll. Under ARM emulation a separate
 * multi-megabyte scroll and framebuffer copy for each kernel message can
 * starve the next scanout poll for seconds. */
static void console_scroll(struct console *k, int rows)
{
    size_t pitch = (size_t)k->c.stride * k->line_h;
    uint32_t *area = k->c.px + (size_t)k->top * k->c.stride;
    k->next_row -= rows;
    if (k->next_row)
        memmove(area, area + pitch * rows, pitch * k->next_row * sizeof(*area));
}

static void console_put(struct console *k, int kind, const char *text)
{
    struct canvas *c = &k->c;
    int y, scrolled = k->next_row >= k->rows;
    if (scrolled) console_scroll(k, 1);
    y = k->top + k->next_row * k->line_h;
    /* Clear just this row so scrolled-in stale pixels cannot survive. */
    fill_rect(c, k->mx, y, k->max_chars * k->char_w, k->line_h,
              pack_rgb(c, 0x00, 0x00, 0x00));
    console_draw_row(k, k->next_row, kind, text);
    ++k->next_row;
    if (scrolled) console_mirror_rows(k, k->top, k->top + k->rows * k->line_h);
    else console_mirror_rows(k, y, y + k->line_h);
}

/* Progress bar: written only when the percentage changes, and then only the
 * segment that grew. Returns 1 when it wrote something. */
static int console_bar(struct console *k, int percent)
{
    struct canvas *c = &k->c;
    int want;
    if (percent < 0) percent = 0;
    if (percent > 100) percent = 100;
    if (percent <= k->percent) return 0;         /* monotonic, no repaint */
    k->percent = percent;
    want = k->bar_w * percent / 100;
    if (want <= k->bar_fill) return 0;           /* nothing new to draw */
    fill_rect(c, k->bar_x + k->bar_fill, k->bar_y, want - k->bar_fill,
              k->bar_h, pack_rgb(c, 0xcf, 0xd8, 0xe2));
    k->bar_fill = want;
    console_mirror_rows(k, k->bar_y, k->bar_y + k->bar_h);
    return 1;
}

/* ----------------------------------------------------- compositor / fb scan */

/* Count visually non-black RGB pixels on a single framebuffer page (stopping
 * early at `limit`). Alpha/padding bits are masked out so opaque black
 * (0xFF000000, written by winston's background tile) counts as black. */
static int page_nonblack_count(const uint32_t *page, int width, int height,
                               int stride, uint32_t rgb_mask, int start_row,
                               int row_step, int limit)
{
    int y, x, count = 0;
    if (!page || limit <= 0) return 0;
    if (row_step < 1) row_step = 1;
    if (start_row < 0) start_row = 0;
    for (y = start_row; y < height; y += row_step) {
        const uint32_t *row = page + (size_t)y * (size_t)stride;
        for (x = 0; x < width; ++x) {
            if ((row[x] & rgb_mask) != 0) {
                ++count;
                if (count >= limit) return count;
            }
        }
    }
    return count;
}

/* Compare against the last image actually published on this page. A
 * blacked-out glyph is damage even if the rest of the text/bar survives.
 * Check both row parities so a thin horizontal line cannot be missed. */
static int page_foreign_pixels(const uint32_t *page, const uint32_t *shadow,
                               int width, int height, int stride,
                               uint32_t rgb_mask, int limit, int *damaged)
{
    int y, x, foreign = 0;
    for (y = 0; y < height; ++y) {
        for (x = 0; x < width; ++x) {
            size_t i = (size_t)y * stride + x;
            uint32_t fp = page[i] & rgb_mask;
            if (fp == (shadow[i] & rgb_mask)) continue;
            if (!fp) *damaged = 1;
            else if (++foreign >= limit) return foreign;
        }
    }
    return foreign;
}

/* Erase ONLY intact splash pixels from `page`: process each row in 16-pixel
 * horizontal spans and zero non-black shadow pixels in a span ONLY when every
 * pixel in that span still matches `shadow`'s RGB identically. Any span
 * touched by compositor/HMI output is left completely untouched. */
static void clean_splash_page(uint32_t *page, const uint32_t *shadow,
                              int width, int height, int stride,
                              uint32_t rgb_mask)
{
    int y, x;
    if (!page || !shadow) return;
    for (y = 0; y < height; ++y) {
        uint32_t *prow = page + (size_t)y * (size_t)stride;
        const uint32_t *srow = shadow + (size_t)y * (size_t)stride;
        for (x = 0; x < width; x += 16) {
            int end = x + 16;
            int xx, any_shadow = 0, foreign = 0;
            if (end > width) end = width;
            for (xx = x; xx < end; ++xx) {
                uint32_t sp = srow[xx] & rgb_mask;
                uint32_t fp = prow[xx] & rgb_mask;
                if (sp != 0) {
                    any_shadow = 1;
                    if (fp != sp) { foreign = 1; break; }
                } else if (fp != 0) {
                    foreign = 1;
                    break;
                }
            }
            if (any_shadow && !foreign) {
                for (xx = x; xx < end; ++xx) {
                    if ((srow[xx] & rgb_mask) != 0) prow[xx] = 0;
                }
            }
        }
    }
}

/* ------------------------------------------------------------------- driver */

struct opts {
    const char *fb;
    const char *sentinels[NAC_MAX_SENTINELS];
    int nsentinels;
    const char *wayland_sockets[NAC_MAX_SENTINELS];
    int nwayland_sockets;
    const char *milestones;
    const char *kmsg;
    const char *pan_file;
    int width, height, bpp;
    int interval_ms;
    int timeout_s;
    int fb_wait_s;
    int frames;
    int estimate_s;
    int use_proc;
    int wait_hmi_frame;
    int hmi_min_pixels;
};

static void usage(void)
{
    fprintf(stderr,
            "usage: nac_boot_splash [--fb PATH] [--sentinel PATH]...\n"
            "       [--wait-hmi-frame] [--wayland-socket PATH]...\n"
            "       [--hmi-min-pixels N] [--pan-file PATH]\n"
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
    o->pan_file = "";
    o->width = 1920;
    o->height = 720;
    o->bpp = 32;
    o->interval_ms = 200;
    o->timeout_s = 900;
    o->fb_wait_s = 15;
    o->frames = 0;
    o->estimate_s = 120;
    o->use_proc = 1;
    o->wait_hmi_frame = 0;
    o->hmi_min_pixels = NAC_HMI_MIN_PIXELS_DEFAULT;
    for (i = 1; i < argc; ++i) {
        const char *a = argv[i];
        const char *val = NULL;
        if (!strcmp(a, "--help") || !strcmp(a, "-h")) { usage(); return 1; }
        if (!strcmp(a, "--no-proc")) { o->use_proc = 0; continue; }
        if (!strcmp(a, "--wait-hmi-frame")) { o->wait_hmi_frame = 1; continue; }
        if (i + 1 >= argc) { usage(); return -1; }
        val = argv[++i];
        if (!strcmp(a, "--fb")) o->fb = val;
        else if (!strcmp(a, "--sentinel")) {
            if (o->nsentinels >= NAC_MAX_SENTINELS) return -1;
            o->sentinels[o->nsentinels++] = val;
        } else if (!strcmp(a, "--wayland-socket")) {
            if (o->nwayland_sockets >= NAC_MAX_SENTINELS) return -1;
            o->wayland_sockets[o->nwayland_sockets++] = val;
        } else if (!strcmp(a, "--milestones")) o->milestones = val;
        else if (!strcmp(a, "--kmsg")) o->kmsg = val;
        else if (!strcmp(a, "--pan-file")) o->pan_file = val;
        else if (!strcmp(a, "--width")) { if (parse_int(val, &o->width)) return -1; }
        else if (!strcmp(a, "--height")) { if (parse_int(val, &o->height)) return -1; }
        else if (!strcmp(a, "--bpp")) { if (parse_int(val, &o->bpp)) return -1; }
        else if (!strcmp(a, "--interval-ms")) { if (parse_int(val, &o->interval_ms)) return -1; }
        else if (!strcmp(a, "--timeout")) { if (parse_int(val, &o->timeout_s)) return -1; }
        else if (!strcmp(a, "--fb-wait")) { if (parse_int(val, &o->fb_wait_s)) return -1; }
        else if (!strcmp(a, "--frames")) { if (parse_int(val, &o->frames)) return -1; }
        else if (!strcmp(a, "--estimate-seconds")) { if (parse_int(val, &o->estimate_s)) return -1; }
        else if (!strcmp(a, "--hmi-min-pixels")) { if (parse_int(val, &o->hmi_min_pixels)) return -1; }
        else { usage(); return -1; }
    }
    if (o->bpp != 32) { fprintf(stderr, "nac_boot_splash: only 32bpp is supported\n"); return -1; }
    if (o->width < 320 || o->height < 200) {
        fprintf(stderr, "nac_boot_splash: geometry too small (%dx%d)\n", o->width, o->height);
        return -1;
    }
    if (o->estimate_s < 1) o->estimate_s = 1;
    if (o->hmi_min_pixels < 1) o->hmi_min_pixels = 1;
    return 0;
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

/* Read the current scanout yoffset (in rows) from either FBIOGET_VSCREENINFO
 * or an offline test pan file. Always clamped into [0, map_rows - height]. */
static int read_yoffset(int fd, const struct opts *o, int have_var,
                        int height, int map_rows, int fallback)
{
    int yoff = fallback;
    if (have_var) {
        struct nac_fb_var_screeninfo cur;
        memset(&cur, 0, sizeof(cur));
        if (ioctl(fd, NAC_FBIOGET_VSCREENINFO, &cur) == 0 &&
            cur.yoffset <= (uint32_t)map_rows) {
            yoff = (int)cur.yoffset;
        }
    } else if (o->pan_file && o->pan_file[0]) {
        int pfd = open(o->pan_file, O_RDONLY);
        if (pfd >= 0) {
            char buf[32];
            ssize_t n = read(pfd, buf, sizeof(buf) - 1);
            close(pfd);
            if (n > 0) {
                char *end = NULL;
                long v;
                buf[n] = 0;
                v = strtol(buf, &end, 10);
                if (end && end != buf && v >= 0 && v <= map_rows)
                    yoff = (int)v;
            }
        }
    }
    if (yoff < 0 || yoff + height > map_rows) yoff = 0;
    return yoff;
}

/* True once the Wayland compositor socket (or process) is up. Used as a
 * milestone observer in --wait-hmi-frame mode, not an immediate exit trigger. */
static int wayland_ready(const struct opts *o)
{
    int i;
    for (i = 0; i < o->nwayland_sockets; ++i)
        if (file_exists(o->wayland_sockets[i])) return 1;
    if (!o->nwayland_sockets &&
        (file_exists("/tmp/wayland-0") || file_exists("/run/wayland-0")))
        return 1;
    if (o->use_proc && winston_running()) return 1;
    return 0;
}

/* Resolves the hard handoff sentinels:
 *   * in --wait-hmi-frame mode, ONLY explicit --sentinel paths trigger an
 *     immediate sentinel exit (Wayland sockets are observed separately so the
 *     splash stays alive until the first real HMI frame);
 *   * in legacy pre-Wayland mode, explicit --sentinel paths (or default
 *     /tmp/wayland-0, /run/wayland-0, plus winston in /proc) exit immediately. */
static int sentinel_hit(const struct opts *o)
{
    int i;
    for (i = 0; i < o->nsentinels; ++i)
        if (file_exists(o->sentinels[i])) return 1;
    if (o->wait_hmi_frame) return 0;
    if (!o->nsentinels &&
        (file_exists("/tmp/wayland-0") || file_exists("/run/wayland-0")))
        return 1;
    if (o->use_proc && winston_running()) return 1;
    return 0;
}

int main(int argc, char **argv)
{
    struct opts o;
    struct nac_fb_var_screeninfo var;
    struct nac_fb_fix_screeninfo fix;
    struct console con;
    struct canvas canvas;
    struct sigaction sa;
    int rc, fd, have_var = 0, frame = 0, percent = 0, reason_skip = 0;
    int fb_wait_ms = 0, fb_errno = 0;
    int kmsg_fd = -1, total_lines = 0;
    int width, height, stride, bpp = 32;
    int map_rows, active_yoff = 0, wayland_logged = 0, hold = 0, published = 0;
    int hmi_confirm_streak = 0;
    enum { NAC_HMI_CONFIRM_POLLS = 5 };
    size_t page_bytes, map_bytes;
    uint32_t rgb_mask;
    uint32_t *shadow = NULL;
    long long started, last_line_ms = 0;
    const char *reason = "frames";
    const char *banner;
    void *map = NULL;

    signal(SIGPIPE, SIG_IGN);
    setvbuf(stdout, NULL, _IOLBF, 0);
    rc = parse_args(argc, argv, &o);
    if (rc != 0) return rc < 0 ? 2 : 0;

    /* Never draw if a hard sentinel already exists: not even a single
     * background fill, so a witness that samples this framebuffer sees exactly
     * what the compositor put there. */
    if (sentinel_hit(&o)) {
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
            fd = open(o.fb, O_RDWR);
            if (fd >= 0) break;
            fb_errno = errno;
            fb_wait_ms = (int)(now_ms() - wait_started);
            if (nac_stop) break;
            if (fb_wait_ms >= o.fb_wait_s * 1000) break;
            if (sentinel_hit(&o)) { reason_skip = 1; break; }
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
    rgb_mask = (0xffu << canvas.roff) | (0xffu << canvas.goff) |
               (0xffu << canvas.boff);
    page_bytes = (size_t)canvas.stride * (size_t)height * 4u;
    map_bytes = page_bytes;

    {
        struct stat st;
        if (fstat(fd, &st) == 0 && !S_ISCHR(st.st_mode)) {
            if ((size_t)st.st_size < page_bytes) {
                if (ftruncate(fd, (off_t)page_bytes) != 0) {
                    printf("NAC_BOOT_SPLASH state=no-fb path=%s err=%d\n", o.fb, errno);
                    close(fd);
                    return 3;
                }
            } else if (o.wait_hmi_frame && o.pan_file[0] &&
                       (size_t)st.st_size > page_bytes) {
                map_bytes = (size_t)st.st_size;
            }
        } else if (have_var && o.wait_hmi_frame && fix.smem_len > page_bytes) {
            map_bytes = (size_t)fix.smem_len;
        }
    }
    map_rows = (int)(map_bytes / ((size_t)canvas.stride * 4u));
    if (map_rows < height) map_rows = height;
    map = mmap(NULL, map_bytes, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (map == MAP_FAILED || map == NULL) {
        printf("NAC_BOOT_SPLASH state=no-fb path=%s err=%d\n", o.fb, errno);
        close(fd);
        return 3;
    }
    active_yoff = read_yoffset(fd, &o, have_var, height, map_rows, 0);

    if (o.wait_hmi_frame) {
        uint32_t *cur_page = (uint32_t *)map +
                             (size_t)active_yoff * (size_t)canvas.stride;
        int nb = page_nonblack_count(cur_page, width, height, canvas.stride,
                                     rgb_mask, 0, 1, o.hmi_min_pixels);
        hold = nb > 0;
        if (nb >= o.hmi_min_pixels) {
            printf("NAC_BOOT_SPLASH state=skipped reason=hmi-already-up\n");
            fflush(stdout);
            if (munmap(map, map_bytes) != 0) { /* best effort */ }
            close(fd);
            return 0;
        }
        shadow = (uint32_t *)calloc((size_t)canvas.stride * (size_t)height,
                                    sizeof(uint32_t));
        if (!shadow) {
            printf("NAC_BOOT_SPLASH state=no-fb path=%s err=%d\n", o.fb, ENOMEM);
            fflush(stdout);
            if (munmap(map, map_bytes) != 0) { /* best effort */ }
            close(fd);
            return 3;
        }
        canvas.px = shadow;
    } else {
        canvas.px = (uint32_t *)map;
    }
    printf("NAC_BOOT_SPLASH BEGIN fb=%s width=%d height=%d bpp=%d line_length=%d\n",
           o.fb, width, height, bpp, stride);
    fflush(stdout);

    if (o.kmsg[0]) {
        kmsg_fd = open(o.kmsg, O_RDONLY | O_NONBLOCK);
        if (kmsg_fd < 0) printf("NAC_BOOT_SPLASH KMSG open_err=%d\n", errno);
    }

    memset(&con, 0, sizeof(con));
    con.c = canvas;
    if (o.wait_hmi_frame && !hold) {
        published = 1;
        con.mirror_px = (uint32_t *)map +
                        (size_t)active_yoff * (size_t)canvas.stride;
    }
    console_layout(&con);
    console_clear(&con);
    printf("NAC_BOOT_SPLASH CONSOLE rows=%d scale=%d line_height=%d cols=%d\n",
           con.rows, con.scale, con.line_h, con.max_chars);
    /* Banner: a statement about this helper, not a claim about the boot. */
    banner = o.wait_hmi_frame
                 ? "nac-boot-splash: verbose console up (waiting for NAC HMI)"
                 : "nac-boot-splash: verbose console up before Wayland";
    console_put(&con, NAC_KIND_RAW, banner);
    printf("NAC_BOOT_SPLASH LINE row=0 kind=raw text=%s\n", banner);
    ++total_lines;
    fflush(stdout);

    started = now_ms();

    for (;;) {
        int drew = 0, log_row = con.next_row, bar_changed;
        long long elapsed;
        struct qline line;

        if (frame > 0 && o.interval_ms > 0) sleep_ms(o.interval_ms);

        /* Handoff first: never write another pixel once a hard sentinel or a
         * real HMI frame has arrived. */
        if (sentinel_hit(&o)) { reason = o.wait_hmi_frame ? "sentinel" : "wayland"; break; }
        if (nac_stop) { reason = "sigterm"; break; }
        elapsed = now_ms() - started;
        if (elapsed >= (long long)o.timeout_s * 1000) { reason = "timeout"; break; }
        if (o.frames > 0 && frame >= o.frames) { reason = "frames"; break; }

        /* Do filesystem and kernel I/O before checking scanout ownership. */
        if (o.wait_hmi_frame && !wayland_logged && wayland_ready(&o)) {
            wayland_logged = 1;
            ms_note_percent(NAC_WAYLAND_READY_PCT);
            queue_push(NAC_KIND_OK, NAC_WAYLAND_READY_TEXT);
            printf("NAC_BOOT_SPLASH WAYLAND state=ready\n");
            drew = 1;
        }

        poll_milestone_dir(o.milestones);
        if (kmsg_fd >= 0) kmsg_drain(kmsg_fd);

        if (o.wait_hmi_frame && elapsed - last_line_ms >= 3000 && !nac_q_count) {
            char status[NAC_MAX_TEXT];
            snprintf(status, sizeof(status), "Waiting for %s (%lld s elapsed)",
                     wayland_logged ? "first NAC HMI frame" : "Wayland compositor",
                     elapsed / 1000);
            queue_push(NAC_KIND_START, status);
        }

        if (o.wait_hmi_frame) {
            /* A mode set can replace the backing allocation even at yoffset
             * zero. The early mmap then names retired memory. Never clean it
             * or transfer splash ownership to the replacement implicitly. */
            if (have_var) {
                struct nac_fb_fix_screeninfo live = {0};
                struct nac_fb_var_screeninfo mode = {0};
                if (ioctl(fd, NAC_FBIOGET_VSCREENINFO, &mode) ||
                    ioctl(fd, NAC_FBIOGET_FSCREENINFO, &live) ||
                    mode.xres != var.xres || mode.yres != var.yres ||
                    mode.bits_per_pixel != 32 || mode.xoffset ||
                    live.line_length != fix.line_length ||
                    live.smem_len < page_bytes ||
                    mode.yoffset > (live.smem_len - page_bytes) / stride) {
                    printf("NAC_BOOT_SPLASH state=invalid-scanout\n");
                    reason = "fb-error";
                    break;
                }
                if (!frame || live.smem_start != fix.smem_start ||
                    live.smem_len != fix.smem_len)
                    printf("NAC_BOOT_SPLASH SCANOUT base=0x%llx bytes=%u yoffset=%u\n",
                           (unsigned long long)live.smem_start, live.smem_len, mode.yoffset);
                if (live.smem_start != fix.smem_start || live.smem_len != fix.smem_len) {
                    void *fresh = mmap(NULL, live.smem_len, PROT_READ | PROT_WRITE,
                                       MAP_SHARED, fd, 0);
                    if (fresh == MAP_FAILED) {
                        printf("NAC_BOOT_SPLASH state=remap-failed err=%d\n", errno);
                        reason = "fb-error";
                        break;
                    }
                    munmap(map, map_bytes);
                    map = fresh;
                    fix = live;
                    map_bytes = live.smem_len;
                    map_rows = (int)(map_bytes / stride);
                    con.mirror_px = NULL;
                    published = hmi_confirm_streak = 0;
                }
                var = mode;
            }
            int cur_yoff = have_var ? (int)var.yoffset : read_yoffset(fd, &o, have_var, height, map_rows,
                                        active_yoff);
            uint32_t *page = (uint32_t *)map + (size_t)cur_yoff * canvas.stride;
            int panned = cur_yoff != active_yoff;
            int damaged = 0, foreign;
            if (panned) {
                if (published)
                    clean_splash_page((uint32_t *)map + (size_t)active_yoff * canvas.stride,
                                      shadow, width, height, canvas.stride, rgb_mask);
                active_yoff = cur_yoff;
                published = 0;
            }
            foreign = published
                ? page_foreign_pixels(page, shadow, width, height, canvas.stride,
                                      rgb_mask, o.hmi_min_pixels, &damaged)
                : page_nonblack_count(page, width, height, canvas.stride,
                                      rgb_mask, 0, 1, o.hmi_min_pixels);
            if (panned)
                printf("NAC_BOOT_SPLASH PAN yoffset=%d action=%s\n",
                       active_yoff, foreign ? "hold" : "follow");
            if (foreign >= o.hmi_min_pixels) {
                ++hmi_confirm_streak;
                printf("NAC_BOOT_SPLASH HMI candidate streak=%d/%d foreign=%d\n",
                       hmi_confirm_streak, NAC_HMI_CONFIRM_POLLS, foreign);
                if (hmi_confirm_streak >= NAC_HMI_CONFIRM_POLLS) {
                    if (published)
                        clean_splash_page(page, shadow, width, height, canvas.stride, rgb_mask);
                    reason = "hmi-frame";
                    percent = 100;
                    break;
                }
            } else {
                hmi_confirm_streak = 0;
            }
            /* Even one foreign pixel can be the start of a partial repaint. */
            int next_hold = foreign > 0;
            if (hold != next_hold)
                printf("NAC_BOOT_SPLASH hold=%d foreign=%d\n", next_hold, foreign);
            hold = next_hold;
            if (!hold && (!published || damaged)) {
                con.mirror_px = page;
                console_mirror_rows(&con, 0, height);
                published = 1;
            }
        }
        /* Freeze the reference while held. Drawing into it would turn our
         * previous text into apparent foreign pixels on the next poll. */
        if (hold) {
            if (frame % 25 == 0)
                printf("NAC_BOOT_SPLASH HOLD elapsed_ms=%lld pending=%d\n", elapsed, nac_q_count);
            ++frame;
            continue;
        }
        if (nac_q_count) {
            int visible = nac_q_count < con.rows ? nac_q_count : con.rows;
            int scroll = con.next_row + visible - con.rows;
            uint32_t *mirror = con.mirror_px;
            last_line_ms = elapsed;
            if (scroll > 0) {
                con.mirror_px = NULL;
                console_scroll(&con, scroll);
            }
            /* Render the visible tail before serial output can delay the
             * copy. Older records still get their individual log markers. */
            for (int i = nac_q_count - visible; i < nac_q_count; ++i) {
                const struct qline *queued = &nac_q[(nac_q_head + i) % NAC_QUEUE_LEN];
                console_put(&con, queued->kind, queued->text);
            }
            if (scroll > 0) {
                con.mirror_px = mirror;
                console_mirror_rows(&con, con.top, con.top + con.rows * con.line_h);
            }
            drew = 1;
        }

        /* Bar grows only when the reported percentage advances; an unchanged
         * percentage (the common case) writes nothing at all. The value is
         * max(clock estimate, milestone prefix) so the bar keeps moving on a
         * slow phase but can never claim more progress than the boot itself
         * has written down, and it stops at 95% until handoff. */
        {
            long long p = 100 * elapsed / ((long long)o.estimate_s * 1000);
            int target;
            if (p > NAC_BAR_MAX_PCT) p = NAC_BAR_MAX_PCT;
            target = (int)p;
            if (nac_ms_percent > target) target = nac_ms_percent;
            if (target > NAC_BAR_MAX_PCT) target = NAC_BAR_MAX_PCT;
            if (target > percent) percent = target;
        }
        bar_changed = console_bar(&con, percent);
        while (queue_pop(&line)) {
            if (log_row >= con.rows) log_row = con.rows - 1;
            printf("NAC_BOOT_SPLASH LINE row=%d kind=%s text=%s\n", log_row++,
                   kind_name(line.kind), line.text);
            ++total_lines;
        }
        if (bar_changed) {
            printf("NAC_BOOT_SPLASH BAR percent=%d\n", con.percent);
            drew = 1;
        }
        if (drew) fflush(stdout);
        ++frame;
    }

    /* In pre-Wayland sentinel mode, the handoff is the last thing the page ever
     * shows: one clean green OK line and a bar at 100%, drawn before /dev/fb0
     * is released. On `hmi-frame` exit, the real HMI is ALREADY on /dev/fb0, so
     * we never draw over it. */
    if (!strcmp(reason, "wayland")) {
        int row = con.next_row < con.rows ? con.next_row : con.rows - 1;
        console_put(&con, NAC_KIND_OK, NAC_HANDOFF_TEXT);
        printf("NAC_BOOT_SPLASH LINE row=%d kind=%s text=%s\n", row,
               kind_name(NAC_KIND_OK), NAC_HANDOFF_TEXT);
        ++total_lines;
        percent = 100;
        if (console_bar(&con, percent))
            printf("NAC_BOOT_SPLASH BAR percent=%d\n", con.percent);
        fflush(stdout);
    }
    printf("NAC_BOOT_SPLASH EXIT reason=%s frames=%d percent=%d lines=%d\n",
           reason, frame, percent, total_lines);
    fflush(stdout);
    if (kmsg_fd >= 0) close(kmsg_fd);
    free(shadow);
    /* The handoff is explicitly "stop writing, unmap, exit": no cursor
     * restore, no further ioctl on /dev/fb0. */
    if (munmap(map, map_bytes) != 0) { /* best effort */ }
    close(fd);
    return 0;
}
