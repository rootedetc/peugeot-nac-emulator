/* nac_mt_touch_bridge.c --- W64 evdev -> uinput multitouch bridge (QEMU lane).
 *
 * WHY THIS EXISTS (notes/re/w64-winston-input-caps-2026-12-13.md)
 * ---------------------------------------------------------------
 * The shipped compositor (`/usr/bin/winston`, symlink
 * `wayland-viv-compositor`) classifies an evdev device purely from its
 * EVIOCGBIT(0) capability word (function FUN_000123a4 @ winston+0x123a4):
 *
 *   caps bit 1 (WL_SEAT_CAPABILITY_POINTER)  <- EV_REL    (bit 2) only
 *   caps bit 2 (WL_SEAT_CAPABILITY_KEYBOARD) <- EV_KEY    (bit 1) + keys 0..255
 *   caps bit 4 (WL_SEAT_CAPABILITY_TOUCH)    <- EV_ABS    (bit 3) + mtdev_open()
 *
 * There is NO path that turns an absolute-position device into a wl_pointer,
 * and the multitouch event branch of the read/dispatch callback
 * (FUN_00011e38 @ winston+0x11e38) only ever consumes ABS_MT_SLOT (0x2f),
 * ABS_MT_POSITION_X (0x35), ABS_MT_POSITION_Y (0x36) and ABS_MT_TRACKING_ID
 * (0x39) up to a SYN_REPORT; EV_KEY and plain ABS_X/ABS_Y are dropped there.
 *
 * QEMU's `usb-tablet` advertises EV_ABS ABS_X/ABS_Y + EV_KEY BTN_LEFT/RIGHT/
 * MIDDLE and no ABS_MT_* axis, so Winston opens it, classifies it as TOUCH
 * (mtdev accepts it: mtdev_configure returns 0 for a device without
 * ABS_MT_SLOT, mtdev_open @ libmtdev.so.1+0x2210), and then never emits a
 * single wl_touch event because no MT slot ever changes - the observed
 * `delta_px = 0` on /tmp/w63-p0-input-fast-slot3.
 *
 * The shipped kernel cannot get a real multitouch USB HID device either:
 * CONFIG_HID_MULTITOUCH is not set in
 * firmware/.../emulator/images/kernel.config (2349), so a QEMU HID
 * touchscreen patch would land in hid-generic. CONFIG_INPUT_UINPUT=m *is*
 * set (line 1455) and `kernel/drivers/input/misc/uinput.ko` ships in the
 * rootfs, so the hardware/virtualization boundary the stock stack already
 * offers at run time is uinput: create the MT touchscreen the LVDS panel has
 * on real hardware (lvds_ts.ko: input_mt_init_slots -> protocol B), and feed
 * it from the emulated HID pointer through the real kernel input layer.
 *
 * This is a device-model bridge, not a host-side input bypass and not a
 * shipped-byte edit: nothing is injected from the host, Winston still reads a
 * normal /dev/input/eventN and still builds its own wl_touch. QEMU lane only;
 *
 * Modes
 * -----
 *   Guest:  nac_mt_touch_bridge --source /dev/input/nac-tablet0 \
 *              --uinput /dev/uinput --name "NAC MT Touch"
 *   Offline: nac_mt_touch_bridge --replay fixture.txt
 *            prints the identical setup plan and emitted event stream as
 *            `SETUP ...` / `EMIT ...` lines (no /dev/uinput, no device), which
 *            is what tests/test_nac_mt_touch_bridge.py asserts on.
 *
 * Exit codes: 0 ok, 2 usage, 3 cannot open source, 4 cannot create uinput.
 */
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* The guest build uses zig's Linux 3.10 kernel headers. The offline replay
 * build (tests/test_nac_mt_touch_bridge.py) also runs on the macOS host, which
 * has no <linux/input.h>: fall back to the ABI-pinned subset this file uses.
 * Every value below is the frozen kernel ABI (include/uapi/linux/input.h,
 * uinput.h), so the replay build exercises exactly the guest's numbers. */
#if __has_include(<linux/input.h>) && __has_include(<linux/uinput.h>)
#include <linux/input.h>
#include <linux/uinput.h>
#else
#include <stdint.h>
#include <sys/ioctl.h>
#include <sys/time.h>
#define EV_SYN 0x00
#define EV_KEY 0x01
#define EV_REL 0x02
#define EV_ABS 0x03
#define SYN_REPORT 0
#define SYN_MT_REPORT 2
#define ABS_X 0x00
#define ABS_Y 0x01
#define ABS_MT_SLOT 0x2f
#define ABS_MT_TOUCH_MAJOR 0x30
#define ABS_MT_POSITION_X 0x35
#define ABS_MT_POSITION_Y 0x36
#define ABS_MT_TRACKING_ID 0x39
#define BTN_LEFT 0x110
#define BTN_RIGHT 0x111
#define BTN_MIDDLE 0x112
#define BTN_TOOL_FINGER 0x145
#define BTN_TOUCH 0x14a
#define BUS_VIRTUAL 0x06
#define INPUT_PROP_DIRECT 0x01
#define UINPUT_MAX_NAME_SIZE 80
struct input_event {
    struct timeval time;
    unsigned short type;
    unsigned short code;
    int value;
};
struct input_absinfo {
    int value, minimum, maximum, fuzz, flat, resolution;
};
struct uinput_user_dev {
    char name[UINPUT_MAX_NAME_SIZE];
    struct {
        unsigned short bustype, vendor, product, version;
    } id;
    unsigned int ff_effects_max;
    int absmax[64];
    int absmin[64];
    int absfuzz[64];
    int absflat[64];
};
#define UINPUT_IOCTL_BASE 'U'
#define UI_SET_EVBIT _IOW(UINPUT_IOCTL_BASE, 100, int)
#define UI_SET_KEYBIT _IOW(UINPUT_IOCTL_BASE, 101, int)
#define UI_SET_ABSBIT _IOW(UINPUT_IOCTL_BASE, 103, int)
#define UI_SET_PROPBIT _IOW(UINPUT_IOCTL_BASE, 110, int)
#define UI_DEV_CREATE _IO(UINPUT_IOCTL_BASE, 1)
#define UI_DEV_DESTROY _IO(UINPUT_IOCTL_BASE, 2)
#define EVIOCGABS(abs) _IOR('E', 0x40 + (abs), struct input_absinfo)
#endif

#ifndef UI_SET_PROPBIT
#define UI_SET_PROPBIT _IOW(UINPUT_IOCTL_BASE, 110, int)
#endif

#define BRIDGE_NAME_DEFAULT "NAC MT Touch"

/* Destination geometry. The LVDS panel proxy devices on real hardware use the
 * driver defaults; 0..32767 matches QEMU's usb-tablet absolute range
 * (w63-wayland-input-2026-12-13.md section 3), so the default mapping is 1:1. */
static int dst_max_x = 32767;
static int dst_max_y = 32767;
static int src_min_x = 0, src_max_x = 32767;
static int src_min_y = 0, src_max_y = 32767;

static const char *bridge_name = BRIDGE_NAME_DEFAULT;

enum { MODE_GUEST, MODE_REPLAY };

/* ------------------------------------------------------------------ naming */
struct code_name { unsigned int type; unsigned short code; const char *name; };

static const struct code_name code_names[] = {
    { EV_SYN, SYN_REPORT, "SYN_REPORT" },
    { EV_SYN, SYN_MT_REPORT, "SYN_MT_REPORT" },
    { EV_KEY, BTN_LEFT, "BTN_LEFT" },
    { EV_KEY, BTN_RIGHT, "BTN_RIGHT" },
    { EV_KEY, BTN_MIDDLE, "BTN_MIDDLE" },
    { EV_KEY, BTN_TOUCH, "BTN_TOUCH" },
    { EV_KEY, BTN_TOOL_FINGER, "BTN_TOOL_FINGER" },
    { EV_ABS, ABS_X, "ABS_X" },
    { EV_ABS, ABS_Y, "ABS_Y" },
    { EV_ABS, ABS_MT_SLOT, "ABS_MT_SLOT" },
    { EV_ABS, ABS_MT_TOUCH_MAJOR, "ABS_MT_TOUCH_MAJOR" },
    { EV_ABS, ABS_MT_POSITION_X, "ABS_MT_POSITION_X" },
    { EV_ABS, ABS_MT_POSITION_Y, "ABS_MT_POSITION_Y" },
    { EV_ABS, ABS_MT_TRACKING_ID, "ABS_MT_TRACKING_ID" },
};

static const char *type_name(unsigned int type)
{
    switch (type) {
    case EV_SYN: return "EV_SYN";
    case EV_KEY: return "EV_KEY";
    case EV_ABS: return "EV_ABS";
    case EV_REL: return "EV_REL";
    default: return "EV_?";
    }
}

static const char *code_to_name(unsigned int type, unsigned short code)
{
    size_t i;
    for (i = 0; i < sizeof(code_names) / sizeof(code_names[0]); i++)
        if (code_names[i].type == type && code_names[i].code == code)
            return code_names[i].name;
    return NULL;
}

static int parse_type(const char *s, unsigned int *out)
{
    int i;
    if (!strncmp(s, "0x", 2) || (s[0] >= '0' && s[0] <= '9')) {
        *out = (unsigned int)strtoul(s, NULL, 0);
        return 0;
    }
    for (i = 0; i < (int)(sizeof(code_names) / sizeof(code_names[0])); i++)
        if (!strcmp(s, type_name(code_names[i].type))) {
            *out = code_names[i].type;
            return 0;
        }
    if (!strcmp(s, "EV_SYN")) { *out = EV_SYN; return 0; }
    if (!strcmp(s, "EV_KEY")) { *out = EV_KEY; return 0; }
    if (!strcmp(s, "EV_REL")) { *out = EV_REL; return 0; }
    if (!strcmp(s, "EV_ABS")) { *out = EV_ABS; return 0; }
    return -1;
}

static int parse_code(unsigned int type, const char *s, unsigned short *out)
{
    size_t i;
    if (!strncmp(s, "0x", 2) || (s[0] >= '0' && s[0] <= '9')) {
        *out = (unsigned short)strtoul(s, NULL, 0);
        return 0;
    }
    for (i = 0; i < sizeof(code_names) / sizeof(code_names[0]); i++)
        if (code_names[i].type == type && !strcmp(s, code_names[i].name)) {
            *out = code_names[i].code;
            return 0;
        }
    return -1;
}

struct emit_sink {
    int fd;          /* uinput fd, or -1 in replay mode */
    unsigned int pending;
    struct input_event frame[8];  /* seven events for a press including SYN */
};

/* Older uinput drivers may consume only one event per write. */
static void flush_events(struct emit_sink *sink)
{
    if (sink->fd >= 0) {
        unsigned int sent = 0;
        while (sent < sink->pending) {
            size_t size = sizeof(sink->frame[0]);
            ssize_t n = write(sink->fd, sink->frame + sent,
                              (sink->pending - sent) * size);
            if (n < 0 && errno == EINTR) continue;
            if (n <= 0 || (size_t)n % size) {
                fprintf(stderr, "NAC_MT_TOUCH write=FAILED errno=%d\n",
                        n < 0 ? errno : EIO);
                break;
            }
            sent += (size_t)n / size;
        }
    }
    sink->pending = 0;
}

static void out_event(struct emit_sink *sink, unsigned int type,
                      unsigned short code, int value)
{
    /* Split long passthrough frames without adding a SYN. Keep at least
     * one pending event so the source SYN still closes the frame. */
    if (sink->pending == sizeof(sink->frame) / sizeof(sink->frame[0]))
        flush_events(sink);
    if (sink->fd >= 0) {
        struct input_event *ev = &sink->frame[sink->pending];
        memset(ev, 0, sizeof(*ev));
        ev->type = type;
        ev->code = code;
        ev->value = value;
    } else {
        const char *cname = code_to_name(type, code);
        char codebuf[16];
        if (cname == NULL) {
            snprintf(codebuf, sizeof(codebuf), "0x%x", code);
            cname = codebuf;
        }
        printf("EMIT %s %s %d\n", type_name(type), cname, value);
    }
    sink->pending++;
    if (type == EV_SYN && code == SYN_REPORT)
        flush_events(sink);
}

/* --------------------------------------------------------------- MT state */
struct mt_state {
    int last_x, last_y;      /* last single-touch absolute sample */
    int have_pos;
    int down;
    int tracking_id;         /* next tracking id to hand out */
};

static int scale(int value, int smin, int smax, int dmax)
{
    long num;
    if (smax <= smin)
        return value;
    num = (long)(value - smin) * (long)dmax;
    return (int)(num / (long)(smax - smin));
}

static int map_x(int value) { return scale(value, src_min_x, src_max_x, dst_max_x); }
static int map_y(int value) { return scale(value, src_min_y, src_max_y, dst_max_y); }

static void emit_slot_pos(struct emit_sink *sink, struct mt_state *st)
{
    out_event(sink, EV_ABS, ABS_MT_SLOT, 0);
    out_event(sink, EV_ABS, ABS_MT_POSITION_X, map_x(st->last_x));
    out_event(sink, EV_ABS, ABS_MT_POSITION_Y, map_y(st->last_y));
}

/* Guest observability (W68, counter extension 2027-01): the bridge's
 * stdout/stderr land in /run/nac-input/mt-bridge.log (nac-mt-touch.sh
 * redirects both there), which the P0 witness cannot dump --- the guest
 * serial console is the only channel a gated run preserves. So press/
 * release emits are mirrored to /dev/console as well, and every mirrored
 * line also traces to stderr -> mt-bridge.log. The detailed payload
 * (tid/coordinates) stays bounded at NAC_MT_EMIT_LOG_MAX lines per kind;
 * every event beyond that still logs a counter-only line carrying the
 * unbounded cumulative totals, so clicks past the fifth remain observable
 * without payload spam (the plain 5+5 cap froze the log at 12 lines and
 * confounded the 2027-01 click-delivery regression evidence). Replay mode
 * (sink->fd < 0) stays silent here: its EMIT lines already are the
 * observable stream the offline tests assert on. */
static int bridge_console_fd = -1;
static int emit_press_logged, emit_release_logged; /* detailed lines, bounded */
static unsigned long emit_press_total, emit_release_total; /* every event */
#define NAC_MT_EMIT_LOG_MAX 5

static void bridge_console_write(const char *line)
{
    ssize_t ignored;
    if (bridge_console_fd >= 0) {
        ignored = write(bridge_console_fd, line, strlen(line));
        ignored = write(bridge_console_fd, "\n", 1);
        (void)ignored;
    }
}

static void bridge_log_emit(const char *line)
{
    fprintf(stderr, "%s\n", line);
    bridge_console_write(line);
}

static void emit_down(struct emit_sink *sink, struct mt_state *st)
{
    if (st->down)
        return;
    st->down = 1;
    out_event(sink, EV_ABS, ABS_MT_SLOT, 0);
    out_event(sink, EV_ABS, ABS_MT_TRACKING_ID, st->tracking_id);
    out_event(sink, EV_ABS, ABS_MT_POSITION_X, map_x(st->last_x));
    out_event(sink, EV_ABS, ABS_MT_POSITION_Y, map_y(st->last_y));
    out_event(sink, EV_KEY, BTN_TOUCH, 1);
    out_event(sink, EV_KEY, BTN_TOOL_FINGER, 1);
    out_event(sink, EV_SYN, SYN_REPORT, 0);
    st->have_pos = 0;
    if (sink->fd >= 0) {
        char line[128];
        emit_press_total++;
        if (emit_press_logged < NAC_MT_EMIT_LOG_MAX) {
            emit_press_logged++;
            snprintf(line, sizeof(line),
                     "NAC_MT_TOUCH_EMIT press n=%d tid=%d src_x=%d src_y=%d "
                     "mt_x=%d mt_y=%d",
                     emit_press_logged, st->tracking_id, st->last_x, st->last_y,
                     map_x(st->last_x), map_y(st->last_y));
            bridge_log_emit(line);
        } else if (emit_press_total > NAC_MT_EMIT_LOG_MAX) {
            /* Counter-only line past the detailed window: n stays the
             * cumulative press count and the totals never stop, so every
             * click remains observable. The total guard also keeps host
             * harnesses that preset the detailed counters to
             * NAC_MT_EMIT_LOG_MAX (tests/test_input_graphics_latency.py)
             * silent. */
            snprintf(line, sizeof(line),
                     "NAC_MT_TOUCH_EMIT press n=%lu press_total=%lu "
                     "release_total=%lu",
                     emit_press_total, emit_press_total, emit_release_total);
            bridge_log_emit(line);
        }
    }
    st->tracking_id = (st->tracking_id + 1) & 0x7fff;
}

static void emit_up(struct emit_sink *sink, struct mt_state *st)
{
    if (!st->down)
        return;
    st->down = 0;
    out_event(sink, EV_ABS, ABS_MT_SLOT, 0);
    out_event(sink, EV_ABS, ABS_MT_TRACKING_ID, -1);
    out_event(sink, EV_KEY, BTN_TOUCH, 0);
    out_event(sink, EV_KEY, BTN_TOOL_FINGER, 0);
    out_event(sink, EV_SYN, SYN_REPORT, 0);
    st->have_pos = 0;
    if (sink->fd >= 0) {
        char line[128];
        emit_release_total++;
        if (emit_release_logged < NAC_MT_EMIT_LOG_MAX) {
            emit_release_logged++;
            snprintf(line, sizeof(line),
                     "NAC_MT_TOUCH_EMIT release n=%d src_x=%d src_y=%d "
                     "mt_x=%d mt_y=%d",
                     emit_release_logged, st->last_x, st->last_y,
                     map_x(st->last_x), map_y(st->last_y));
            bridge_log_emit(line);
        } else if (emit_release_total > NAC_MT_EMIT_LOG_MAX) {
            /* Counter-only line, same contract as the press side. */
            snprintf(line, sizeof(line),
                     "NAC_MT_TOUCH_EMIT release n=%lu press_total=%lu "
                     "release_total=%lu",
                     emit_release_total, emit_press_total, emit_release_total);
            bridge_log_emit(line);
        }
    }
}

/* One source event in, zero or more MT-protocol-B events out. */
static void handle_source_event(struct emit_sink *sink, struct mt_state *st,
                                unsigned int type, unsigned short code, int value)
{
    switch (type) {
    case EV_ABS:
        if (code == ABS_X) { st->last_x = value; st->have_pos = 1; }
        else if (code == ABS_Y) { st->last_y = value; st->have_pos = 1; }
        /* Any MT axis the source itself reports (a future MT device model)
         * would already be protocol B: pass it through untouched. */
        else if (code == ABS_MT_SLOT || code == ABS_MT_POSITION_X ||
                 code == ABS_MT_POSITION_Y || code == ABS_MT_TRACKING_ID) {
            out_event(sink, EV_ABS, code, value);
        }
        break;
    case EV_KEY:
        if (code == BTN_LEFT) {
            if (value)
                emit_down(sink, st);
            else
                emit_up(sink, st);
        } else if (code == BTN_TOUCH) {
            if (value)
                emit_down(sink, st);
            else
                emit_up(sink, st);
        }
        break;
    case EV_SYN:
        if (code == SYN_REPORT) {
            /* Hover motion while pressed: repeat the slot position. Only the
             * pressed state is a touch point, so a plain hover emits nothing
             * (Winston ignores it: its MT branch has no non-touch case). */
            if (st->down && st->have_pos) {
                emit_slot_pos(sink, st);
            }
            if (sink->pending) {
                out_event(sink, EV_SYN, SYN_REPORT, 0);
            }
            st->have_pos = 0;
        }
        break;
    default:
        break;
    }
}

/* ------------------------------------------------------------ device plan */
/* One table drives both the real uinput ioctls and the offline `SETUP` lines,
 * so the test asserts the exact device the guest creates. */
enum setup_kind { SETUP_EVBIT, SETUP_KEYBIT, SETUP_ABSBIT, SETUP_PROP, SETUP_ABSINFO };

struct setup_step {
    enum setup_kind kind;
    unsigned short code;
    int value;
    int minimum;
    const char *name;
};

static const struct setup_step setup_plan[] = {
    { SETUP_EVBIT,   EV_SYN,               0, 0, "EV_SYN" },
    { SETUP_EVBIT,   EV_KEY,               0, 0, "EV_KEY" },
    { SETUP_EVBIT,   EV_ABS,               0, 0, "EV_ABS" },
    { SETUP_KEYBIT,  BTN_TOUCH,            0, 0, "BTN_TOUCH" },
    { SETUP_KEYBIT,  BTN_TOOL_FINGER,      0, 0, "BTN_TOOL_FINGER" },
    { SETUP_ABSBIT,  ABS_MT_SLOT,          0, 0, "ABS_MT_SLOT" },
    { SETUP_ABSBIT,  ABS_MT_TRACKING_ID,   0, 0, "ABS_MT_TRACKING_ID" },
    { SETUP_ABSBIT,  ABS_MT_POSITION_X,    0, 0, "ABS_MT_POSITION_X" },
    { SETUP_ABSBIT,  ABS_MT_POSITION_Y,    0, 0, "ABS_MT_POSITION_Y" },
    { SETUP_PROP,    INPUT_PROP_DIRECT,    0, 0, "INPUT_PROP_DIRECT" },
    { SETUP_ABSINFO, ABS_MT_SLOT,          9, 0, "ABS_MT_SLOT" },
    { SETUP_ABSINFO, ABS_MT_TRACKING_ID,   65535, -1, "ABS_MT_TRACKING_ID" },
};

static void print_setup_plan(void)
{
    size_t i;
    printf("SETUP name=%s\n", bridge_name);
    for (i = 0; i < sizeof(setup_plan) / sizeof(setup_plan[0]); i++) {
        const struct setup_step *st = &setup_plan[i];
        switch (st->kind) {
        case SETUP_EVBIT:   printf("SETUP EVBIT %s\n", st->name); break;
        case SETUP_KEYBIT:  printf("SETUP KEYBIT %s\n", st->name); break;
        case SETUP_ABSBIT:  printf("SETUP ABSBIT %s\n", st->name); break;
        case SETUP_PROP:    printf("SETUP PROP %s\n", st->name); break;
        case SETUP_ABSINFO:
            printf("SETUP ABSINFO %s min=%d max=%d\n", st->name, st->minimum,
                   st->value);
            break;
        }
    }
    /* Position maxima are geometry-dependent, so they are printed separately. */
    printf("SETUP ABSINFO ABS_MT_POSITION_X min=0 max=%d\n", dst_max_x);
    printf("SETUP ABSINFO ABS_MT_POSITION_Y min=0 max=%d\n", dst_max_y);
    printf("SETUP MAP src_x=%d,%d src_y=%d,%d dst_x=%d dst_y=%d\n",
           src_min_x, src_max_x, src_min_y, src_max_y, dst_max_x, dst_max_y);
}

static int apply_setup(int fd)
{
    size_t i;
    struct uinput_user_dev dev;
    int absinfo[][3] = {
        /* code, min, max - the position axes use the configured geometry */
        { ABS_MT_SLOT, 0, 9 },
        { ABS_MT_TRACKING_ID, -1, 65535 },
        { ABS_MT_POSITION_X, 0, 0 },
        { ABS_MT_POSITION_Y, 0, 0 },
    };
    absinfo[2][2] = dst_max_x;
    absinfo[3][2] = dst_max_y;

    for (i = 0; i < sizeof(setup_plan) / sizeof(setup_plan[0]); i++) {
        const struct setup_step *st = &setup_plan[i];
        int rc = 0;
        switch (st->kind) {
        case SETUP_EVBIT:  rc = ioctl(fd, UI_SET_EVBIT, (int)st->code); break;
        case SETUP_KEYBIT: rc = ioctl(fd, UI_SET_KEYBIT, (int)st->code); break;
        case SETUP_ABSBIT: rc = ioctl(fd, UI_SET_ABSBIT, (int)st->code); break;
        case SETUP_PROP:   rc = ioctl(fd, UI_SET_PROPBIT, INPUT_PROP_DIRECT); break;
        default:           break;
        }
        if (rc < 0) {
            fprintf(stderr, "NAC_MT_TOUCH setup=%s/%s FAILED errno=%d\n",
                    st->kind == SETUP_EVBIT ? "EVBIT" :
                    st->kind == SETUP_KEYBIT ? "KEYBIT" :
                    st->kind == SETUP_ABSBIT ? "ABSBIT" : "PROP",
                    st->name, errno);
            return -1;
        }
    }

    memset(&dev, 0, sizeof(dev));
    snprintf(dev.name, UINPUT_MAX_NAME_SIZE, "%s", bridge_name);
    dev.id.bustype = BUS_VIRTUAL;
    dev.id.vendor = 0x4e41;   /* 'NA' */
    dev.id.product = 0x4d54;  /* 'MT' */
    dev.id.version = 1;
    for (i = 0; i < 4; i++) {
        dev.absmin[absinfo[i][0]] = absinfo[i][1];
        dev.absmax[absinfo[i][0]] = absinfo[i][2];
    }
    if (write(fd, &dev, sizeof(dev)) != (ssize_t)sizeof(dev)) {
        fprintf(stderr, "NAC_MT_TOUCH setup=write FAILED errno=%d\n", errno);
        return -1;
    }
    if (ioctl(fd, UI_DEV_CREATE) < 0) {
        fprintf(stderr, "NAC_MT_TOUCH setup=UI_DEV_CREATE FAILED errno=%d\n", errno);
        return -1;
    }
    return 0;
}

/* ------------------------------------------------------------ platform bits */
static void read_src_ranges(int fd)
{
    struct input_absinfo info;
    if (ioctl(fd, EVIOCGABS(ABS_X), &info) == 0 && info.maximum > info.minimum) {
        src_min_x = info.minimum;
        src_max_x = info.maximum;
    }
    if (ioctl(fd, EVIOCGABS(ABS_Y), &info) == 0 && info.maximum > info.minimum) {
        src_min_y = info.minimum;
        src_max_y = info.maximum;
    }
}

static volatile sig_atomic_t stop_requested;
static void on_signal(int sig) { (void)sig; stop_requested = 1; }

/* ---------------------------------------------------------------- replay */
static int run_replay(const char *path)
{
    FILE *f;
    char line[256];
    struct emit_sink sink;
    struct mt_state st;

    f = fopen(path, "r");
    if (!f) {
        fprintf(stderr, "NAC_MT_TOUCH replay=open-failed path=%s errno=%d\n",
                path, errno);
        return 3;
    }
    memset(&st, 0, sizeof(st));
    /* W71 (2027-01, boot-2 evidence): Winston's slot machine (FUN_00011e38 @
     * winston+0x11e38) skips a TRACKING_ID event entirely when the slot's id
     * is unchanged, and winston callocs the mtdev struct so every slot id
     * starts at 0. Starting our ids at 0 made the FIRST press after compositor
     * start a no-op (motion-only publish, then an up with no down). Start at 1
     * so the first click registers. Verified with mtprobe2 against the shipped
     * libmtdev in the guest. */
    st.tracking_id = 1;
    sink.fd = -1;
    sink.pending = 0;
    print_setup_plan();
    while (fgets(line, sizeof(line), f)) {
        char t[32], c[48];
        long v;
        unsigned int type;
        unsigned short code;
        char *p = line;
        while (*p == ' ' || *p == '\t')
            p++;
        if (!*p || *p == '\n' || *p == '#')
            continue;
        if (sscanf(p, "%31s %47s %ld", t, c, &v) != 3)
            continue;
        if (parse_type(t, &type) < 0 || parse_code(type, c, &code) < 0) {
            fprintf(stderr, "NAC_MT_TOUCH replay=bad-line %s", line);
            continue;
        }
        handle_source_event(&sink, &st, type, code, (int)v);
    }
    fclose(f);
    return 0;
}

/* ----------------------------------------------------------------- guest */
static int run_guest(const char *source, const char *uinput_path)
{
    int src, ufd;
    struct input_event ev[64];
    struct emit_sink sink;
    struct mt_state st;
    char line[256];

    /* Stdout is redirected to mt-bridge.log in the guest (a file), where
     * the C library default is full buffering: without this the setup
     * lines below would sit in the buffer until exit. Line-buffered
     * stdout (W68) makes mt-bridge.log a faithful live trace. */
    setvbuf(stdout, NULL, _IOLBF, 0);

    src = open(source, O_RDONLY | O_NONBLOCK);
    if (src < 0) {
        fprintf(stderr, "NAC_MT_TOUCH source=open-failed path=%s errno=%d\n",
                source, errno);
        return 3;
    }
    read_src_ranges(src);

    ufd = open(uinput_path, O_WRONLY | O_NONBLOCK);
    if (ufd < 0) {
        fprintf(stderr, "NAC_MT_TOUCH uinput=open-failed path=%s errno=%d\n",
                uinput_path, errno);
        close(src);
        return 4;
    }
    if (apply_setup(ufd) < 0) {
        close(ufd);
        close(src);
        return 4;
    }
    /* Mirror the setup proof to the serial console too (W68): the same
     * two lines in mt-bridge.log plus /dev/console, so a gated run's
     * preserved console.log shows the bridge created its uinput device
     * and the exact source/destination ranges it maps between. */
    bridge_console_fd = open("/dev/console", O_WRONLY);
    snprintf(line, sizeof(line),
             "NAC_MT_TOUCH device=created name=%s uinput=%s source=%s",
             bridge_name, uinput_path, source);
    printf("%s\n", line);
    bridge_console_write(line);
    snprintf(line, sizeof(line),
             "NAC_MT_TOUCH map src_x=%d,%d src_y=%d,%d dst_x=%d dst_y=%d",
             src_min_x, src_max_x, src_min_y, src_max_y, dst_max_x, dst_max_y);
    printf("%s\n", line);
    bridge_console_write(line);
    fflush(stdout);

    memset(&st, 0, sizeof(st));
    st.tracking_id = 1; /* W71: see run_replay — first press must not reuse id 0 */
    sink.fd = ufd;
    sink.pending = 0;
    signal(SIGTERM, on_signal);
    signal(SIGINT, on_signal);

    while (!stop_requested) {
        struct pollfd input = { src, POLLIN, 0 };
        /* Readiness wakes immediately. Bound the signal-before-poll race. */
        int ready = poll(&input, 1, 250);
        ssize_t n, i, count;
        if (ready < 0 && errno == EINTR) continue;
        if (ready == 0) continue;
        if (ready < 0 || !(input.revents & POLLIN)) {
            fprintf(stderr, "NAC_MT_TOUCH poll=FAILED revents=%d errno=%d\n",
                    input.revents, ready < 0 ? errno : 0);
            break;
        }
        n = read(src, ev, sizeof(ev));
        if (n == 0) break;
        if (n < 0) {
            if (errno == EINTR || errno == EAGAIN) continue;
            fprintf(stderr, "NAC_MT_TOUCH read=FAILED errno=%d\n", errno);
            break;
        }
        count = n / (ssize_t)sizeof(struct input_event);
        for (i = 0; i < count; i++)
            handle_source_event(&sink, &st, ev[i].type, ev[i].code, ev[i].value);
    }
    emit_up(&sink, &st);
    ioctl(ufd, UI_DEV_DESTROY);
    close(ufd);
    close(src);
    if (bridge_console_fd >= 0)
        close(bridge_console_fd);
    printf("NAC_MT_TOUCH device=destroyed\n");
    return 0;
}

static void usage(void)
{
    fprintf(stderr,
            "usage: nac_mt_touch_bridge --source <evdev> --uinput /dev/uinput"
            " [--name NAME] [--dst-max-x N] [--dst-max-y N]\n"
            "       nac_mt_touch_bridge --replay <fixture>\n");
}

int main(int argc, char **argv)
{
    const char *source = NULL, *uinput_path = "/dev/uinput", *replay = NULL;
    int i;

    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--source") && i + 1 < argc)
            source = argv[++i];
        else if (!strcmp(argv[i], "--uinput") && i + 1 < argc)
            uinput_path = argv[++i];
        else if (!strcmp(argv[i], "--name") && i + 1 < argc)
            bridge_name = argv[++i];
        else if (!strcmp(argv[i], "--replay") && i + 1 < argc)
            replay = argv[++i];
        else if (!strcmp(argv[i], "--dst-max-x") && i + 1 < argc)
            dst_max_x = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--dst-max-y") && i + 1 < argc)
            dst_max_y = atoi(argv[++i]);
        else {
            usage();
            return 2;
        }
    }
    if (replay)
        return run_replay(replay);
    if (!source) {
        usage();
        return 2;
    }
    return run_guest(source, uinput_path);
}
