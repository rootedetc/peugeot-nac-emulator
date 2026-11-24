/* Standalone QtWebKit raster demo for the Wave 4 firmware's ARM Qt 5.5 ABI.
 * No WebPortal, services, JS bridge, external URLs, or EGL capture hook. */
#include "runtime.h"

extern char *getenv(const char *);
extern int setenv(const char *, const char *, int);
extern int usleep(unsigned);
extern __SIZE_TYPE__ fread(void *, __SIZE_TYPE__, __SIZE_TYPE__, FILE *);
extern int ferror(FILE *);
extern int memcmp(const void *, const void *, __SIZE_TYPE__);
extern int socket(int, int, int);
extern int connect(int, const void *, unsigned);
extern int getsockopt(int, int, int, void *, unsigned *);
extern int send(int, const void *, __SIZE_TYPE__, int);
extern int recv(int, void *, __SIZE_TYPE__, int);
extern int close(int);
extern int *__errno_location(void);
struct pollfd { int fd; short events, revents; };
extern int poll(struct pollfd *, unsigned, int);

/* Linux ARM socket ABI. The outbound stream is only to the QEMU host alias. */
enum { AF_INET = 2, SOCK_STREAM = 1, SOCK_NONBLOCK = 04000,
       POLLOUT = 4, SOL_SOCKET = 1, SO_ERROR = 4, MSG_NOSIGNAL = 0x4000,
       EINTR = 4, EAGAIN = 11, EINPROGRESS = 115 };
struct portal_addr { unsigned char family[2], port[2], address[4], padding[8]; };

/* C++ objects are constructed/destroyed by firmware Qt; opaque storage stays
 * aligned and oversized, as in qt-render-probe. QSize and QPointF have public
 * inline layouts (2 ints, 2 qreal doubles). Nontrivial QString returns in sret.
 * QImage's primary QPaintDevice base is at offset zero in this build. */
#define QT_API(X) \
 X(void, app_ctor, "_ZN12QApplicationC1ERiPPci", (void *, int *, char **, int)) \
 X(void, app_dtor, "_ZN12QApplicationD1Ev", (void *)) \
 X(void, events, "_ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEE", (int)) \
 X(void, view_ctor, "_ZN8QWebViewC1EP7QWidget", (void *, void *)) \
 X(void, view_dtor, "_ZN8QWebViewD1Ev", (void *)) \
 X(void *, view_page, "_ZNK8QWebView4pageEv", (const void *)) \
 X(void, resize, "_ZN7QWidget6resizeERK5QSize", (void *, const int *)) \
 X(void, show, "_ZN7QWidget4showEv", (void *)) \
 X(void *, settings, "_ZNK8QWebPage8settingsEv", (const void *)) \
 X(void, attribute, "_ZN12QWebSettings12setAttributeENS_12WebAttributeEb", (void *, int, _Bool)) \
 X(void *, frame, "_ZNK8QWebPage9mainFrameEv", (const void *)) \
 X(void, html, "_ZN9QWebFrame7setHtmlERK7QStringRK4QUrl", (void *, const void *, const void *)) \
 X(void, utf8, "_ZN7QString15fromUtf8_helperEPKci", (void *, const char *, int)) \
 X(void, string_dtor, "_ZN7QStringD1Ev", (void *)) \
 X(void, url_ctor, "_ZN4QUrlC1Ev", (void *)) \
 X(void, url_dtor, "_ZN4QUrlD1Ev", (void *)) \
 X(void, region_ctor, "_ZN7QRegionC1Ev", (void *)) \
 X(void, region_dtor, "_ZN7QRegionD1Ev", (void *)) \
 X(void, frame_render, "_ZN9QWebFrame6renderEP8QPainterRK7QRegion", (void *, void *, const void *)) \
 X(void, image_ctor, "_ZN6QImageC1EiiNS_6FormatE", (void *, int, int, int)) \
 X(void, image_dtor, "_ZN6QImageD1Ev", (void *)) \
 X(void, image_fill, "_ZN6QImage4fillEj", (void *, unsigned)) \
 X(const unsigned char *, image_bits, "_ZNK6QImage9constBitsEv", (const void *)) \
 X(int, image_stride, "_ZNK6QImage12bytesPerLineEv", (const void *)) \
 X(void, painter_ctor, "_ZN8QPainterC1EP12QPaintDevice", (void *, void *)) \
 X(void, painter_dtor, "_ZN8QPainterD1Ev", (void *)) \
 X(void, mouse_ctor, "_ZN11QMouseEventC1EN6QEvent4TypeERK7QPointFS4_S4_N2Qt11MouseButtonE6QFlagsIS6_ES7_INS5_16KeyboardModifierEE", (void *, int, const double *, const double *, const double *, int, int, int)) \
 X(void, mouse_dtor, "_ZN11QMouseEventD1Ev", (void *)) \
 X(_Bool, notify, "_ZN12QApplication6notifyEP7QObjectP6QEvent", (void *, void *, void *))

struct portal_qt {
#define DECLARE(ret, name, sym, sig) ret (*name) sig;
    QT_API(DECLARE)
#undef DECLARE
};

struct portal {
    struct portal_qt qt;
    void *app, *view, *frame, *image, *region, *painter, *mouse;
    unsigned char *rgb;
    int w, h, left_down;
};

static unsigned read_le(const unsigned char *p) {
    return (unsigned)p[0] | (unsigned)p[1] << 8 | (unsigned)p[2] << 16 | (unsigned)p[3] << 24;
}

static void write_le(unsigned char *p, unsigned value) {
    for (unsigned i = 0; i < 4; ++i) p[i] = (unsigned char)(value >> (i * 8));
}

static int decimal(const char *s, int min, int max, int fallback) {
    if (!s || !*s) return fallback;
    unsigned n = 0;
    for (; *s; ++s) {
        if (*s < '0' || *s > '9') return 0;
        n = n * 10 + (unsigned)(*s - '0');
        if (n > (unsigned)max) return 0;
    }
    return n >= (unsigned)min ? (int)n : 0;
}

static int stream_port(void) {
    const char prefix[] = "10.0.2.2:";
    const char *spec = getenv("NAC_RT_STREAM");
    if (!spec || !*spec) return 5555;
    for (unsigned i = 0; i < sizeof(prefix) - 1; ++i)
        if (spec[i] != prefix[i]) return 0;
    return decimal(spec + sizeof(prefix) - 1, 1, 65535, 0);
}

static int stream_connect(int port) {
    struct portal_addr addr = {{AF_INET, 0}, {(unsigned char)(port >> 8), (unsigned char)port}, {10, 0, 2, 2}, {0}};
    int fd = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);
    if (fd < 0) return -1;
    if (connect(fd, &addr, sizeof(addr)) < 0) {
        struct pollfd wait = {fd, POLLOUT, 0};
        int err = 0;
        unsigned len = sizeof(err);
        if (*__errno_location() != EINPROGRESS || poll(&wait, 1, 300) <= 0 ||
            getsockopt(fd, SOL_SOCKET, SO_ERROR, &err, &len) < 0 || err) {
            close(fd);
            return -1;
        }
    }
    printf("PORTAL_STREAM_CONNECTED=10.0.2.2:%d\n", port);
    return fd;
}

static int send_all(int fd, const unsigned char *p, unsigned len) {
    unsigned waits = 0;
    while (len) {
        int n = send(fd, p, len, MSG_NOSIGNAL);
        if (n > 0) { p += n; len -= (unsigned)n; continue; }
        if (n < 0 && *__errno_location() == EINTR) continue;
        if (n < 0 && *__errno_location() == EAGAIN && ++waits <= 4) {
            struct pollfd wait = {fd, POLLOUT, 0};
            if (poll(&wait, 1, 300) > 0 && (wait.revents & POLLOUT)) continue;
        }
        return 0;
    }
    return 1;
}

static int paint(struct portal *p) {
    struct portal_qt *q = &p->qt;
    q->image_fill(p->image, 0xff101624);
    q->painter_ctor(p->painter, p->image);
    q->frame_render(p->frame, p->painter, p->region);
    q->painter_dtor(p->painter);
    const unsigned char *bits = q->image_bits(p->image);
    int stride = q->image_stride(p->image);
    if (!bits || stride < p->w * 4) return 0;
    for (int y = 0; y < p->h; ++y) {
        const unsigned char *src = bits + y * stride;
        unsigned char *dst = p->rgb + y * p->w * 3;
        for (int x = 0; x < p->w; ++x) { /* QImage::Format_RGB32, LE BGRx */
            dst[3*x] = src[4*x + 2];
            dst[3*x + 1] = src[4*x + 1];
            dst[3*x + 2] = src[4*x];
        }
    }
    return 1;
}

static unsigned panel_color(const struct portal *p) {
    const unsigned char *px = p->rgb + ((p->h * 54 / 100) * p->w + p->w / 20) * 3;
    return (unsigned)px[0] << 16 | (unsigned)px[1] << 8 | px[2];
}

static void mouse_event(struct portal *p, int type, unsigned x, unsigned y) {
    struct portal_qt *q = &p->qt;
    double point[2] = {(double)x, (double)y};
    const int event_type = type == 1 ? 2 : (type == 2 ? 3 : 5); /* press, release, move */
    if (type == 1) p->left_down = 1;
    if (type == 2) p->left_down = 0;
    q->mouse_ctor(p->mouse, event_type, point, point, point, type == 0 ? 0 : 1, p->left_down, 0);
    q->notify(p->app, p->view, p->mouse);
    q->mouse_dtor(p->mouse);
    if (type != 0) printf("PORTAL_MOUSE=%d,%u,%u\n", type, x, y);
}

/* Process at most 32 packets per poll tick; each receive asks only for the
 * remainder of one packet, so TCP fragmentation/coalescing preserve order. */
static int read_input(struct portal *p, int fd, unsigned char input[13], unsigned *have, int *dirty) {
    for (unsigned i = 0; i < 32; ++i) {
        int n = recv(fd, input + *have, 13u - *have, 0);
        if (n < 0 && *__errno_location() == EINTR) continue;
        if (n < 0 && *__errno_location() == EAGAIN) return 1;
        if (n <= 0) return 0;
        *have += (unsigned)n;
        if (*have != 13) continue;
        if (memcmp(input, "NACI", 4) || input[4] > 2) return 0;
        unsigned x = read_le(input + 5), y = read_le(input + 9);
        /* Deliver out-of-bounds releases outside the menu, not at an edge tab. */
        if (x >= (unsigned)p->w || y >= (unsigned)p->h) {
            x = (unsigned)p->w;
            y = (unsigned)p->h;
        }
        if ((input[4] == 1 && !p->left_down) || (input[4] == 2 && p->left_down) || input[4] == 0) {
            mouse_event(p, input[4], x, y);
            *dirty = 1;
        }
        *have = 0;
    }
    return 1;
}

static int self_test(struct portal *p) {
    unsigned before = panel_color(p);
    unsigned x = (unsigned)p->w / 2, y = (unsigned)p->h * 38 / 100;
    mouse_event(p, 1, x, y);
    mouse_event(p, 2, x, y);
    p->qt.events(0);
    if (!paint(p)) return 7;
    unsigned after = panel_color(p);
    printf("PORTAL_SELF_TEST before=%06x after=%06x\n", before, after);
    return before == 0x24554e && after == 0x304876 ? 0 : 7;
}

static void stream(struct portal *p, int port) {
    int fd = -1, dirty = 1;
    unsigned seq = 0, have = 0, retry_ticks = 0;
    unsigned len = (unsigned)p->w * (unsigned)p->h * 3u;
    unsigned char input[13], hdr[20] = {'N', 'A', 'C', 'F'};
    write_le(hdr+8, (unsigned)p->w);
    write_le(hdr+12, (unsigned)p->h);
    write_le(hdr+16, len);
    for (;;) {
        p->qt.events(0);
        if (fd < 0) {
            if (!retry_ticks) {
                fd = stream_connect(port);
                retry_ticks = 20;
                dirty = 1;
            }
            --retry_ticks;
        }
        if (fd >= 0) {
            if (!read_input(p, fd, input, &have, &dirty)) goto disconnect;
            if (dirty) {
                p->qt.events(0);
                if (!paint(p)) { fprintf(stderr, "PORTAL_PAINT_FAILED\n"); break; }
                write_le(hdr+4, seq);
                if (!send_all(fd, hdr, sizeof(hdr)) || !send_all(fd, p->rgb, len)) goto disconnect;
                printf("PORTAL_FRAME=%u panel=%06x\n", seq++, panel_color(p));
                dirty = 0;
            }
        }
        usleep(50000);
        continue;
    disconnect:
        close(fd);
        puts("PORTAL_STREAM_LOST");
        fd = -1;
        have = 0;
        if (p->left_down) mouse_event(p, 2, (unsigned)p->w, (unsigned)p->h);
        usleep(50000);
    }
    if (fd >= 0) close(fd);
}

int main(int argc, char **argv) {
    setbuf(stdout, NULL);
    struct portal p = {0};
    p.w = decimal(getenv("NAC_RT_W"), 480, 1920, 800);
    p.h = decimal(getenv("NAC_RT_H"), 360, 1080, 480);
    int port = stream_port();
    const char *test = getenv("PORTAL_SELF_TEST");
    int testing = test && test[0] == '1' && !test[1];
    if (!p.w || !p.h || (!testing && !port)) {
        fprintf(stderr, "PORTAL_CONFIG_ERROR: size must be 480x360–1920x1080, stream must be 10.0.2.2:PORT\n");
        return 1;
    }
    setenv("QT_QPA_PLATFORM", "offscreen", 0);
    setenv("QT_QPA_FONTDIR", "/usr/lib/fonts", 0);

    /* Load only the bundled menu, without a base URL or page-supplied path. */
    static char menu[8192];
    FILE *page_file = fopen("/tmp/nac/portal-menu.html", "rb");
    if (!page_file) { fprintf(stderr, "PORTAL_MENU_MISSING\n"); return 2; }
    int menu_size = (int)fread(menu, 1, sizeof(menu), page_file);
    int bad_menu = ferror(page_file) || menu_size == 0 || menu_size == (int)sizeof(menu);
    fclose(page_file);
    if (bad_menu) { fprintf(stderr, "PORTAL_MENU_READ_FAILED\n"); return 2; }

    void *lib = dlopen("libQt5WebKitWidgets.so.5", RTLD_NOW | RTLD_GLOBAL);
    if (!lib) { fprintf(stderr, "PORTAL_QT_LOAD_FAILED: %s\n", dlerror()); return 3; }
    struct portal_qt *q = &p.qt;
#define RESOLVE(ret, name, sym, sig) \
    q->name = dlsym(lib, sym); \
    if (!q->name) { fprintf(stderr, "PORTAL_QT_ABI_MISSING: %s\n", sym); return 4; }
    QT_API(RESOLVE)
#undef RESOLVE

    void *app = p.app = calloc(1, 65536);
    p.view = calloc(1, 65536);
    p.image = calloc(1, 65536);
    p.region = calloc(1, 65536);
    p.painter = calloc(1, 65536);
    p.mouse = calloc(1, 65536);
    p.rgb = calloc((__SIZE_TYPE__)p.w * p.h, 3);
    if (!app || !p.view || !p.image || !p.region || !p.painter || !p.mouse || !p.rgb) return 5;
    q->app_ctor(app, &argc, argv, 0x050500);
    q->view_ctor(p.view, NULL);
    int size[2] = {p.w, p.h};
    q->resize(p.view, size);
    void *page = q->view_page(p.view);
    void *settings = q->settings(page);
    /* AutoLoadImages, JavascriptEnabled, JavaEnabled, PluginsEnabled. */
    for (int attr = 0; attr <= 3; ++attr) q->attribute(settings, attr, 0);
    q->attribute(settings, 17, 0); /* AcceleratedCompositingEnabled */
    p.frame = q->frame(page);
    unsigned long long url[16], text[16];
    q->url_ctor(url);
    q->utf8(text, menu, menu_size);
    q->html(p.frame, text, url);
    q->string_dtor(text);
    q->url_dtor(url);
    q->region_ctor(p.region);
    q->image_ctor(p.image, p.w, p.h, 4); /* Format_RGB32 */
    q->show(p.view);
    int ready = 0;
    for (unsigned attempt = 0; attempt < 30; ++attempt) {
        q->events(0);
        if (!paint(&p)) break;
        if (panel_color(&p) == 0x24554e) { ready = 1; break; }
        usleep(50000);
    }
    int rc = 6;
    if (!ready) {
        fprintf(stderr, "PORTAL_INITIAL_PAINT_FAILED panel=%06x\n", panel_color(&p));
    } else {
        printf("PORTAL_RENDER_READY=%dx%d\n", p.w, p.h);
        if (testing) rc = self_test(&p);
        else { stream(&p, port); rc = 8; }
    }
    q->image_dtor(p.image);
    q->region_dtor(p.region);
    q->view_dtor(p.view);
    q->app_dtor(app);
    free(p.rgb); free(p.mouse); free(p.painter); free(p.region); free(p.image); free(p.view); free(app);
    return rc;
}
