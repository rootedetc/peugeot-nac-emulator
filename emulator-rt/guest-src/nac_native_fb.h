/* ARM Linux 3.10 ABI. Consume the HMI compositor's top-down RGB24 canvas. */
extern int open(const char *, int, ...);
extern int ioctl(int, unsigned long, ...);
extern void *mmap(void *, unsigned long, int, int, int, long);
extern long read(int, void *, unsigned long);

static void native_present(const unsigned char *rgb, int w, int h)
{
    static unsigned *pixels, pitch, r, g, b;
    if (!rgb || w != 1920 || h != 720) return;
    if (!pixels) {
        unsigned var[64], fix[32];
        int fd = open("/dev/fb0", 2);
        /* fb_fix_screeninfo on ARM32 has smem_len at 20, line_length at 44. */
        if (fd < 0 || ioctl(fd, 0x4600, var) || ioctl(fd, 0x4602, fix) ||
            var[0] != 1920 || var[1] != 720 || var[4] || var[5] || var[6] != 32 ||
            var[9] != 8 || var[12] != 8 || var[15] != 8 ||
            var[8] > 24 || var[11] > 24 || var[14] > 24 ||
            fix[11] < 7680 || fix[11] % 4 || fix[11] > fix[5] / 720) {
            if (fd >= 0) close(fd);
            fprintf(stderr, "NAC_NATIVE_FB_UNAVAILABLE\n");
            return;
        }
        pitch = fix[11] / 4;
        r = var[8]; g = var[11]; b = var[14];
        pixels = mmap(0, fix[11] * 720, 3, 1, fd, 0);
        close(fd);
        if (pixels == (void *)-1) {
            pixels = 0;
            fprintf(stderr, "NAC_NATIVE_FB_MMAP_FAILED\n");
            return;
        }
    }
    for (int y = 0; y < h; ++y) {
        unsigned *row = pixels + y * pitch;
        for (int x = 0; x < w; ++x, rgb += 3)
            row[x] = ((unsigned)rgb[0] << r) | ((unsigned)rgb[1] << g) |
                     ((unsigned)rgb[2] << b);
    }
    if (!frame_seq++) fprintf(stderr, "NAC_NATIVE_FB_FRAME 1920x720\n");
}

static void enqueue_input(int type, unsigned int x, unsigned int y);
static void *native_tablet(void)
{
    const char *path = getenv("NAC_NATIVE_TABLET");
    if (!path) return 0;
    int fd = open(path, 0);
    if (fd < 0) return 0;
    struct { int sec, usec; unsigned short type, code; int value; } ev;
    unsigned px = 0, py = 0, button = 0;
    /* QEMU USB tablet absolute range is 0..32767. Dispatch on SYN_REPORT. */
    while (read(fd, &ev, sizeof(ev)) == sizeof(ev)) {
        if (ev.type == 3 && (unsigned)ev.value < 32768) {
            if (ev.code == 0) px = ev.value * 1920 / 32768;
            if (ev.code == 1) py = ev.value * 720 / 32768;
        } else if (ev.type == 1 && ev.code == 0x110) {
            button = ev.value ? 1 : 2;
        } else if (!ev.type && !ev.code) {
            enqueue_input(button, px, py);
            button = 0;
        }
    }
    close(fd);
    return 0;
}
