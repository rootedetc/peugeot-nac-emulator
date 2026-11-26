/* nac_x11_grab.c - read the Xvfb root window into a raw RGB file.
 *
 * The stock HMI renders through minimalegl on Xvfb (EGL_PLATFORM=x11). The
 * QQuickWindow status-bar windows do not expose independent EGL surfaces to
 * the bridge, so ask the X server for the composed root image instead. This
 * helper is diagnostic/opt-in: it waits for the HMI to render, grabs one
 * 1920x720 ZPixmap, writes /tmp/nac-x11.rgb (top-down RGB24) and exits.
 *
 * Env: NAC_RT_X11_GRAB_DELAY (default 40s), NAC_RT_W/H (default 1920x720),
 *      NAC_X11_GRAB_FILE (default /tmp/nac-x11.rgb).
 */
typedef unsigned long Word;
typedef struct _XDisplay Display;
typedef struct _XImage XImage;
extern Display *XOpenDisplay(const char *);
extern Word XDefaultRootWindow(Display *);
extern XImage *XGetImage(Display *, Word, int, int, unsigned int, unsigned int,
                         unsigned long, int);
extern unsigned long XGetPixel(XImage *, int, int);
extern int XDestroyImage(XImage *);
extern int XCloseDisplay(Display *);
extern char *getenv(const char *);
extern int atoi(const char *);
extern int printf(const char *, ...);
extern int fprintf(void *, const char *, ...);
extern void *stderr;
extern void _exit(int);
extern int usleep(unsigned int);
extern void *malloc(__SIZE_TYPE__);
extern void free(void *);
extern int open(const char *, int, ...);
extern long write(int, const void *, unsigned long);
extern int close(int);
extern char *strcpy(char *, const char *);

#define ZPIXMAP 2
#define ALL_PLANES (~0UL)

__attribute__((constructor)) static void run(void)
{
    const char *e;
    int delay = 40, w = 1920, h = 720, tries = 0;
    const char *file = "/tmp/nac-x11.rgb";
    Display *dpy;
    XImage *img;
    unsigned char *buf;
    int x, y, nb = 0;
    e = getenv("NAC_RT_X11_GRAB_DELAY");
    if (e && *e) delay = atoi(e);
    e = getenv("NAC_RT_W");
    if (e && *e) w = atoi(e);
    e = getenv("NAC_RT_H");
    if (e && *e) h = atoi(e);
    e = getenv("NAC_X11_GRAB_FILE");
    if (e && *e) file = e;
    dpy = XOpenDisplay(0);
    while (!dpy && tries++ < 40) {
        usleep(500000);
        dpy = XOpenDisplay(0);
    }
    if (!dpy) {
        printf("NAC_X11_GRAB state=no_display tries=%d\n", tries);
        _exit(0);
    }
    printf("NAC_X11_GRAB display=open delay=%ds size=%dx%d\n", delay, w, h);
    usleep((unsigned int)delay * 1000000u);
    img = XGetImage(dpy, XDefaultRootWindow(dpy), 0, 0, (unsigned)w, (unsigned)h,
                    ALL_PLANES, ZPIXMAP);
    if (!img) {
        printf("NAC_X11_GRAB state=xgetimage_failed\n");
        XCloseDisplay(dpy);
        _exit(0);
    }
    printf("NAC_X11_GRAB image=ok\n");
    buf = (unsigned char *)malloc((__SIZE_TYPE__)w * h * 3);
    if (!buf) {
        printf("NAC_X11_GRAB state=oom\n");
        XDestroyImage(img);
        XCloseDisplay(dpy);
        _exit(0);
    }
    for (y = 0; y < h; ++y) {
        for (x = 0; x < w; ++x) {
            unsigned long p = XGetPixel(img, x, y);
            unsigned char r = (unsigned char)((p >> 16) & 0xff);
            unsigned char g = (unsigned char)((p >> 8) & 0xff);
            unsigned char b = (unsigned char)(p & 0xff);
            unsigned char *o = buf + ((__SIZE_TYPE__)y * w + x) * 3;
            o[0] = r; o[1] = g; o[2] = b;
            if (r || g || b) ++nb;
        }
    }
    printf("NAC_X11_GRAB pixels=done\n");
    XDestroyImage(img);
    XCloseDisplay(dpy);
    {
        int fd = open(file, 01101 /* O_WRONLY|O_CREAT|O_TRUNC */, 0644);
        if (fd >= 0) {
            long left = (long)w * h * 3;
            const char *p = (const char *)buf;
            while (left > 0) {
                long n = write(fd, p, (unsigned long)left);
                if (n <= 0) break;
                p += n;
                left -= n;
            }
            close(fd);
            printf("NAC_X11_GRAB file=%s bytes=%d\n", file, (int)((__SIZE_TYPE__)w * h * 3));
        } else {
            printf("NAC_X11_GRAB state=file_open_failed\n");
        }
    }
    printf("NAC_X11_GRAB nonblack=%d of=%d\n", nb, w * h);
    free(buf);
    _exit(0);
}
