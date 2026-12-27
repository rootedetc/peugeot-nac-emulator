/* Host-only test of the ARM ABI adapter with mock device calls. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#define open mock_open
#define read mock_read
#define close mock_close
#define mmap mock_mmap
#define ioctl mock_ioctl
#define getenv mock_getenv
static unsigned frame_seq;
static int close(int fd) { return 0; }
static char *getenv(const char *key) { return "/dev/input/event1"; }
#include "../emulator-rt/guest-src/nac_native_fb.h"

static unsigned screen[720][1921];
static unsigned char rgb[720][1920][3];
static unsigned count;
int open(const char *path, int flags, ...) { return 3; }
void *mmap(void *p, unsigned long n, int prot, int flags, int fd, long off)
{
    assert(n == sizeof(screen));
    return screen;
}
int ioctl(int fd, unsigned long request, ...)
{
    va_list args;
    va_start(args, request);
    unsigned *v = va_arg(args, unsigned *);
    va_end(args);
    if (request == 0x4600) {
        v[0] = 1920; v[1] = 720; v[4] = v[5] = 0; v[6] = 32;
        v[8] = 16; v[11] = 8; v[14] = 0;
        v[9] = v[12] = v[15] = 8;
    } else {
        v[5] = sizeof(screen); v[11] = sizeof(screen[0]);
    }
    return 0;
}
long read(int fd, void *p, unsigned long n)
{
    static const struct { int s, us; unsigned short type, code; int value; } reports[] = {
        {0,0,3,0,32767}, {0,0,3,1,32767}, {0,0,1,0x110,1}, {0},
        {0,0,1,0x110,0}, {0}
    };
    static int i;
    assert(n == sizeof(reports[0]));
    if (i == 6) return 0;
    memcpy(p, &reports[i++], n);
    return n;
}
static void enqueue_input(int type, unsigned x, unsigned y)
{
    assert(type == ++count && x == 1919 && y == 719);
}
int main(void)
{
    memcpy(rgb[1][0], "\x12\x34\x56", 3);
    native_present(**rgb, 800, 480);
    assert(!frame_seq);
    native_present(**rgb, 1920, 720);
    assert(frame_seq == 1 && !screen[0][1920] && screen[1][0] == 0x123456);
    native_tablet();
    assert(count == 2);
}
