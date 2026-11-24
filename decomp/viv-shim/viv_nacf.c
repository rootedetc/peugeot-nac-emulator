/*
 * viv_nacf.c — NACF frame streaming bridge (DESCRIBED, not reimplemented).
 *
 * The existing diagnostic lane already streams frames to the macOS viewer:
 *   emulator-rt/guest-src/nac_stream_bridge.c  (LD_PRELOAD into the HMI app)
 *   tools/rt_viewer.py                          (host viewer)
 *   notes/REALTIME-EMU.md §6.3 / §9             (protocol)
 *
 * Two observed NACF packet layouts exist in this tree; the shim should reuse
 * whichever the deployed bridge uses (they differ only in the header fields):
 *
 *   (A) notes/REALTIME-EMU.md §6.3 (rich header):
 *       "NACF"  u32 seq  u32 w  u32 h  u32 fmt  u32 raw_len  u32 len  + payload
 *       fmt: 0=RGBA, 1=RGB565, 2=RLE-RGBA.  Payload top-down.
 *
 *   (B) notes/REALTIME-EMU.md §9 (minimal header, proven working):
 *       "NACF"  u32 seq  u32 w  u32 h  u32 len  + RGB24 top-down
 *       guest->host over a TCP socket (10.0.2.2:5555 in the RT lane via the
 *       FEC/slirp NIC), host->guest "NACI" input packets on the same socket.
 *
 * Because the compositor runs in the winston PROCESS (not the HMI process),
 * the bridge's eglSwapBuffers hook is not in our address space.  Three ways to
 * reuse it, in order of preference:
 *
 *   1. DLSYM BRIDGE HELPER (recommended): build libNacStreamBridge.so with an
 *      exported `nac_bridge_send_frame(const void*, uint32_t w, uint32_t h,
 *      uint32_t stride, uint32_t fmt)` and LD_PRELOAD it too (or link it into
 *      this shim).  nacf_send_frame() below dlsym()s that symbol and forwards.
 *      This reuses the existing socket connection, framing, throttling and
 *      viewer protocol verbatim — no second listener, no reimplementation.
 *
 *   2. SHARED FD: read the stream fd from the same env var the bridge uses
 *      (NAC_STREAM_DEV, default /dev/ttyACM0; in the RT lane it is the TCP
 *      socket to 10.0.2.2:5555).  Write the NACF packet directly.  Requires
 *      care to avoid interleaving two writers on the same socket; option 1 is
 *      safer.
 *
 *   3. FILE SINK (diagnostic only): write the composed frame to a PPM/PAM file
 *      under /tmp for offline inspection — enough for the "non-black NACF
 *      frame with real pixels" milestone, no viewer changes.
 *
 * This file provides a compilable STUB that:
 *   - prefers the dlsym bridge helper when present,
 *   - otherwise writes a raw PPM to /tmp (diagnostic),
 *   - NEVER opens a network connection on its own (the bridge owns that).
 *
 * -nostdlib: all libc symbols resolve from the guest's eglibc 2.18 at runtime.
 */
#include "viv_shim.h"
#include <stdint.h>
#include <string.h>

#define RTLD_DEFAULT ((void *)0)
extern void *dlsym(void *handle, const char *symbol);
extern int   snprintf(char *s, size_t n, const char *fmt, ...);
extern void *fopen(const char *path, const char *mode);
extern size_t fwrite(const void *p, size_t sz, size_t n, void *f);
extern int   fclose(void *f);
extern char *getenv(const char *name);

typedef int (*nac_bridge_send_fn)(const void *, uint32_t, uint32_t, uint32_t,
                                  uint32_t, uint32_t);

int nacf_send_frame(const void *rgb, uint32_t w, uint32_t h,
                    uint32_t stride, uint32_t fmt, unsigned seq) {
    /* (1) Prefer the deployed bridge's exported helper. */
    nac_bridge_send_fn send =
        (nac_bridge_send_fn)dlsym(RTLD_DEFAULT, "nac_bridge_send_frame");
    if (send) {
        /* Bridge owns NACF framing + seq; pass ours for traceability. */
        return send(rgb, w, h, stride, fmt, seq);
    }

    /* (3) Diagnostic PPM sink.  Converts XRGB8888 (stride may be > w*4) to
     * top-down RGB24 P6, which tools/rt_viewer.py / ImageMagick can read. */
    static unsigned local_seq;
    char path[64];
    snprintf(path, sizeof(path), "/tmp/viv_shim_frame_%03u.ppm",
             local_seq++ & 0x1ff);
    void *f = fopen(path, "wb");
    if (!f) return -1;
    char hdr[64];
    int n = snprintf(hdr, sizeof(hdr), "P6\n%u %u\n255\n", w, h);
    fwrite(hdr, 1, (size_t)n, f);
    for (uint32_t y = 0; y < h; y++) {
        const uint8_t *row = (const uint8_t *)rgb + (size_t)y * stride;
        for (uint32_t x = 0; x < w; x++) {
            /* XRGB8888 little-endian in memory = B,G,R,X */
            uint8_t px[3];
            px[0] = row[x*4 + 2];   /* R */
            px[1] = row[x*4 + 1];   /* G */
            px[2] = row[x*4 + 0];   /* B */
            fwrite(px, 1, 3, f);
        }
    }
    fclose(f);
    (void)fmt; (void)seq;
    return 0;
}
