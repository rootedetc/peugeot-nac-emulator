"""Offline regression checks for touch report writes and compositor fades."""
from pathlib import Path
import subprocess
import tempfile
import unittest


SRC = Path(__file__).resolve().parents[1] / "emulator-rt/guest-src"


class InputGraphicsLatency(unittest.TestCase):
    def run_c(self, source):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "check"
            subprocess.run(["cc", "-O2", "-I", str(SRC), "-x", "c", "-",
                            "-o", str(binary)], input=source, text=True, check=True)
            subprocess.run([binary], check=True, timeout=10)

    def test_uinput_frames_and_short_writes(self):
        self.run_c(r"""
#include <assert.h>
#include <unistd.h>
static ssize_t capture(int, const void *, size_t);
#define write capture
#define main bridge_main
#include "nac_mt_touch_bridge.c"
#undef main
static int calls, count, single;
static struct input_event events[32];
static ssize_t capture(int fd, const void *buf, size_t n) {
    calls++;
    if (single && calls == 1) { errno = EINTR; return -1; }
    if (single) n = sizeof(events[0]);
    assert(fd == 42 && n && n % sizeof(events[0]) == 0);
    assert(count + n / sizeof(events[0]) <= 32);
    memcpy(events + count, buf, n);
    count += n / sizeof(events[0]);
    return n;
}
int main(void) {
    emit_press_logged = emit_release_logged = NAC_MT_EMIT_LOG_MAX;
    for (single = 0; single <= 1; single++) {
        struct emit_sink sink = {.fd = 42};
        struct mt_state st = {0};
        calls = count = 0;
        handle_source_event(&sink, &st, EV_KEY, BTN_LEFT, 1);
        assert(count == 7 && calls == (single ? 8 : 1));
        handle_source_event(&sink, &st, EV_SYN, SYN_REPORT, 0);
        handle_source_event(&sink, &st, EV_ABS, ABS_X, 10);
        assert(count == 7);
        handle_source_event(&sink, &st, EV_SYN, SYN_REPORT, 0);
        assert(count == 11);
        handle_source_event(&sink, &st, EV_KEY, BTN_LEFT, 0);
        assert(count == 16 && calls == (single ? 17 : 3));
        for (int i = 0; i < count; i++)
            assert((events[i].type == EV_SYN) == (i == 6 || i == 10 || i == 15));
        assert(events[12].code == ABS_MT_TRACKING_ID && events[12].value == -1);
        for (int i = 0; i < 8; i++)
            handle_source_event(&sink, &st, EV_ABS, ABS_MT_POSITION_X, i);
        handle_source_event(&sink, &st, EV_SYN, SYN_REPORT, 0);
        assert(count == 25 && events[24].type == EV_SYN);
    }
}
""")

    def test_clipped_fades_match_scalar_sampler(self):
        self.run_c(r"""
#include <assert.h>
#include <string.h>
#include "nac_gal_soft2d.c"
int main(void) {
    unsigned char src[13*11*4], out[sizeof src], ref[sizeof src];
    struct shim_surf s = {.logical=src, .stride=52, .w=13, .h=11, .bpp=32};
    struct shim_surf d = s, r = s;
    d.logical = out;
    r.logical = ref;
    for (int i=0; i<sizeof src; i++) src[i] = (i*37 + i/4) & 255;
    g_2d.alpha_enable = 1;
    struct gcsRECT sr = {1,1,12,10}, dr = {3,2,12,10}, full = {0,0,13,11};
    for (int sf=0; sf<2; sf++)
    for (int df=0; df<2; df++)
    for (int straight=0; straight<2; straight++)
    for (int scaled=0; scaled<2; scaled++)
    for (int a=1; a<=255; a++) {
        s.format = sf ? GAL_FMT_A8R8G8B8 : GAL_FMT_X8R8G8B8;
        r.format = d.format = df ? GAL_FMT_A8R8G8B8 : GAL_FMT_X8R8G8B8;
        memset(out, 93, sizeof out);
        memcpy(ref, out, sizeof out);
        if (scaled)
            blit_band_argb_scaled(&s,&d,&sr,&dr,9,8,11,9,13,11,&full,straight,a);
        else
            blit_band_argb(&s,&d,1,1,3,2,9,8,straight,a);
        for (int y=2; y<10; y++)
        for (int x=3; x<12; x++) {
            struct rgba px;
            assert(fetch_px(&s, scaled ? 1+x*11/13 : x-2,
                            scaled ? 1+y*9/11 : y-1, &px));
            blend_px(&r,x,y,&px,a,straight);
        }
        assert(!memcmp(out,ref,sizeof out));
    }
}
""")
