/*
 * test_statusbar_crop.c - host-side unit test for the status-bar crop/placement
 * contract (nac_statusbar_crop.h).
 *
 * The guest bridge (nac_stream_bridge.c) is ARM and -nostdlib, so this
 * compiles the pure helper header it includes for the host and pins the
 * geometry that fixes the "double gear" (notes/re/
 * sidebar-double-gear-2026-12-10.md): a full-width role-4 (RW status bar)
 * shared-pbuffer snapshot must be cropped to its real 320 px strip and placed
 * at fw - 320 (the right sidebar) instead of blitted whole at fw - w == 0
 * (over the left bar). Narrow (<= 320 px) role-4 and role-3 surfaces keep the
 * legacy placement exactly.
 *
 * Build/run: cc -o /tmp/t_statusbar_crop emulator-rt/guest-src/test_statusbar_crop.c
 */
#include <stdio.h>
#include <string.h>

#include "nac_statusbar_crop.h"

static int failures = 0;

static void expect_crop_side(const char *what, int role, int srf_w, int fw,
                             int side_is_right, int want_src_x, int want_src_w,
                             int want_place_x)
{
    struct nac_statusbar_crop c;
    memset(&c, 0xAA, sizeof(c));
    if (nac_statusbar_crop_role(role, srf_w, fw, side_is_right, &c) != 1 ||
        c.src_x != want_src_x || c.src_w != want_src_w || c.place_x != want_place_x) {
        printf("FAIL %s got src=%d+%d place=%d (want %d+%d place %d)\n",
               what, c.src_x, c.src_w, c.place_x, want_src_x, want_src_w,
               want_place_x);
        failures++;
        return;
    }
    printf("ok   %s (src=%d+%d place=%d)\n", what, c.src_x, c.src_w, c.place_x);
}

static void expect_refused(const char *what, int role, int srf_w, int fw)
{
    struct nac_statusbar_crop c;
    memset(&c, 0xAA, sizeof(c));
    if (nac_statusbar_crop_role(role, srf_w, fw, 0, &c) != 0) {
        printf("FAIL %s: expected legacy fallback (0)\n", what);
        failures++;
    } else {
        printf("ok   %s (legacy fallback)\n", what);
    }
}

/* Paint one non-black blob into an RGBA buffer at frame coordinates. */
static void paint_blob(unsigned char *rgba, int w, int x0, int y0, int bw, int bh)
{
    int x, y;
    for (y = y0; y < y0 + bh; ++y)
        for (x = x0; x < x0 + bw; ++x) {
            unsigned char *p = rgba + (__SIZE_TYPE__)y * w * 4 + (__SIZE_TYPE__)x * 4;
            p[0] = 0x10; p[1] = 0x20; p[2] = 0x30; p[3] = 0xff;
        }
}

int main(void)
{
    struct nac_statusbar_crop c;

    /* --- role 4, FULL-width snapshot (the double-gear case) --------------- */
    /* RW bar rendered at viewport origin: content strip = LEFT 320 px, and the
     * placement must move it onto the right sidebar (fw - 320 .. fw). */
    expect_crop_side("rw full-width, content at origin", 4, 1920, 1920, 0, 0, 320, 1600);
    /* RW bar already rendered at its car position: same strip decision. */
    expect_crop_side("rw full-width, second strip", 4, 1920, 1920, 1, 1600, 320, 1600);

    /* --- role 4, NARROW native bar: legacy behaviour, unchanged ----------- */
    expect_crop_side("rw narrow 320, right-anchored", 4, 320, 1920, 0, 0, 320, 1600);
    expect_crop_side("rw narrow 160 (inset glyph window)", 4, 160, 1920, 1, 0, 160, 1760);

    /* --- role 3, LW bar --------------------------------------------------- */
    expect_crop_side("lw full-width, content at origin", 3, 1920, 1920, 0, 0, 320, 0);
    expect_crop_side("lw narrow 320, legacy place 0", 3, 320, 1920, 1, 0, 320, 0);

    /* --- fail-safe fallbacks ---------------------------------------------- */
    expect_refused("non-status-bar role", 2, 1920, 1920);
    expect_refused("non-status-bar role 0", 0, 1920, 1920);
    expect_refused("zero-width surface", 4, 0, 1920);
    expect_refused("zero-width frame", 4, 1920, 0);
    expect_refused("surface wider than frame", 4, 2560, 1920);
    {
        struct nac_statusbar_crop *null_c = 0;
        if (nac_statusbar_crop_role(4, 1920, 1920, 0, null_c) != 0) {
            printf("FAIL null out pointer must be refused\n");
            failures++;
        } else {
            printf("ok   null out pointer refused\n");
        }
    }

    /* Small frame: the strip can never exceed the frame width. */
    expect_crop_side("rw full-width on a 640-wide frame", 4, 640, 640, 0, 0, 320, 320);

    /* --- side rule: right only when strictly richer ----------------------- */
    if (nac_statusbar_side_is_right(0, 0) ||
        nac_statusbar_side_is_right(5, 5) ||
        nac_statusbar_side_is_right(9, 8) ||
        !nac_statusbar_side_is_right(0, 1)) {
        printf("FAIL side rule (right wins only strictly)\n");
        failures++;
    } else {
        printf("ok   side rule (right wins only strictly)\n");
    }

    /* --- counting ---------------------------------------------------------- */
    {
        static unsigned char frame[1920 * 720 * 4];
        long left, right;
        memset(frame, 0, sizeof(frame));
        /* The measured double-gear geometry: RW settings glyph at
         * x=184..235, y=116..167 of the viewport-origin render. */
        paint_blob(frame, 1920, 184, 116, 52, 52);
        left = nac_statusbar_count_visible(frame, 1920, 720, 0,
                                           NAC_RT_WHD_SIDEBAR, 8, 2);
        right = nac_statusbar_count_visible(frame, 1920, 720,
                                            1920 - NAC_RT_WHD_SIDEBAR,
                                            NAC_RT_WHD_SIDEBAR, 8, 2);
        if (left <= 0 || right != 0) {
            printf("FAIL counting origin render (left=%ld right=%ld)\n", left, right);
            failures++;
        } else {
            printf("ok   counting origin render (left=%ld right=%ld)\n", left, right);
        }
        if (nac_statusbar_crop_role(4, 1920, 1920,
                                    nac_statusbar_side_is_right(left, right), &c) != 1 ||
            c.src_x != 0 || c.src_w != 320 || c.place_x != 1600) {
            printf("FAIL pipeline crop for the measured snapshot\n");
            failures++;
        } else {
            printf("ok   pipeline crop for the measured snapshot (place=%d)\n",
                   c.place_x);
        }

        /* The section-6 discriminator: an RW bar already rendered at its car
         * position must SURVIVE the crop (right strip wins, kept in place). */
        memset(frame, 0, sizeof(frame));
        paint_blob(frame, 1920, 1784, 116, 52, 52);
        left = nac_statusbar_count_visible(frame, 1920, 720, 0,
                                           NAC_RT_WHD_SIDEBAR, 8, 2);
        right = nac_statusbar_count_visible(frame, 1920, 720,
                                            1920 - NAC_RT_WHD_SIDEBAR,
                                            NAC_RT_WHD_SIDEBAR, 8, 2);
        if (right <= 0 || left != 0) {
            printf("FAIL counting car-position render (left=%ld right=%ld)\n",
                   left, right);
            failures++;
        }
        if (nac_statusbar_crop_role(4, 1920, 1920,
                                    nac_statusbar_side_is_right(left, right), &c) != 1 ||
            c.src_x != 1600 || c.src_w != 320 || c.place_x != 1600) {
            printf("FAIL pipeline crop for the car-position render "
                   "(src=%d+%d place=%d)\n", c.src_x, c.src_w, c.place_x);
            failures++;
        } else {
            printf("ok   pipeline crop for the car-position render (place=%d)\n",
                   c.place_x);
        }

        /* Invalid counting arguments are -1, never a guessed count. */
        if (nac_statusbar_count_visible(0, 1920, 720, 0, 320, 8, 2) != -1 ||
            nac_statusbar_count_visible(frame, 0, 720, 0, 320, 8, 2) != -1 ||
            nac_statusbar_count_visible(frame, 1920, 720, 1900, 320, 8, 2) != -1 ||
            nac_statusbar_count_visible(frame, 1920, 720, 0, 320, 0, 2) != -1 ||
            nac_statusbar_count_visible(frame, 1920, 720, 0, 320, 8, -1) != -1) {
            printf("FAIL counting argument guards\n");
            failures++;
        } else {
            printf("ok   counting argument guards\n");
        }
    }

    /* The sidebar width is the shipped 320 px, wherever it comes from. */
    if (NAC_RT_WHD_SIDEBAR != 320) {
        printf("FAIL sidebar width %d != 320\n", NAC_RT_WHD_SIDEBAR);
        failures++;
    } else {
        printf("ok   sidebar width 320\n");
    }

    printf(failures ? "RESULT FAIL (%d)\n" : "RESULT PASS (%d)\n", failures);
    return failures ? 1 : 0;
}
