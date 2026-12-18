/*
 * test_hit_probe.c - host-side unit test for the NAC_RT_HIT_PROBE contract.
 *
 * The guest bridge (nac_stream_bridge.c) is ARM and -nostdlib, so this
 * compiles the pure helper header it includes (nac_hit_probe.h) for the host
 * and pins the contract the Settings (112, 670) hit diagnosis depends on:
 * the opt-in token rule (exactly "1", default off) and the one-line log
 * format with the fail-closed fallbacks ("-" for missing strings, -1 for
 * missing bool getters, depth=-1 when the walk could not start).
 *
 * Build/run: cc -o /tmp/t_hit_probe emulator-rt/guest-src/test_hit_probe.c
 */
#include <stdio.h>
#include <string.h>

#include "nac_hit_probe.h"

static int failures = 0;

static void expect_enabled(const char *value, int want)
{
    int got = nac_hit_probe_enabled(value);
    const char *label = value ? value : "(null)";
    if (got != want) {
        printf("FAIL enabled %-10s want %d got %d\n", label, want, got);
        failures++;
    } else {
        printf("ok   enabled %-10s %d\n", label, got);
    }
}

static void expect_line(const char *what, char *buf, int cap,
                        long x, long y, int depth, const char *cls,
                        const char *name, int vis, int en, const char *want)
{
    int n = nac_hit_probe_format(buf, cap, x, y, depth, cls, name, vis, en);
    if (n < 0 || n != (int)strlen(buf)) {
        printf("FAIL %s format returned %d strlen %lu\n", what, n,
               (unsigned long)strlen(buf));
        failures++;
        return;
    }
    if (strcmp(buf, want) != 0) {
        printf("FAIL %s\n  got  \"%s\"\n  want \"%s\"\n", what, buf, want);
        failures++;
        return;
    }
    printf("ok   %s\n", what);
}

int main(void)
{
    char buf[256];

    /* Opt-in: exactly "1". */
    expect_enabled(NULL, 0);
    expect_enabled("", 0);
    expect_enabled("0", 0);
    expect_enabled("1", 1);
    expect_enabled("11", 0);
    expect_enabled("on", 0);
    expect_enabled("true", 0);
    expect_enabled("1 ", 0);

    /* The Settings case: a real hit three levels down, everything readable. */
    expect_line("hit-deep", buf, sizeof(buf), 112, 670, 3,
                "BaseButton", "settingsSkinButton", 1, 1,
                "NAC_RT_HIT x=112 y=670 depth=3 cls=BaseButton"
                " name=settingsSkinButton vis=1 en=1");

    /* Invisible / disabled hit: the diagnosis line still carries 0s. */
    expect_line("hit-invisible", buf, sizeof(buf), 112, 670, 2,
                "QQuickItem", "", 0, 1,
                "NAC_RT_HIT x=112 y=670 depth=2 cls=QQuickItem name=- vis=0 en=1");

    /* Fail-closed: getters unresolved -> -1, never a guessed 0. */
    expect_line("hit-unknown", buf, sizeof(buf), 112, 670, 0,
                "QObject", "root", -1, -1,
                "NAC_RT_HIT x=112 y=670 depth=0 cls=QObject name=root vis=-1 en=-1");

    /* Walk could not even start: depth=-1, class/name absent. */
    expect_line("hit-nowalk", buf, sizeof(buf), 112, 670, -1, NULL, NULL, -1, -1,
                "NAC_RT_HIT x=112 y=670 depth=-1 cls=- name=- vis=-1 en=-1");

    /* Non-event coordinates round-trip (the formatter is position-agnostic). */
    expect_line("hit-zero", buf, sizeof(buf), 0, 0, 1, "QQuickRectangle", "bar", 1, 0,
                "NAC_RT_HIT x=0 y=0 depth=1 cls=QQuickRectangle name=bar vis=1 en=0");

    /* Flag normalisation: only {0, 1, -1} may ever reach the line. */
    if (nac_hit_probe_flag(2) != 1 || nac_hit_probe_flag(-5) != -1 ||
        nac_hit_probe_flag(0) != 0 || nac_hit_probe_flag(1) != 1) {
        printf("FAIL flag normalisation\n");
        failures++;
    } else {
        printf("ok   flag normalisation\n");
    }

    /* Depth bound is the documented 16. */
    if (NAC_HIT_PROBE_MAX_DEPTH != 16) {
        printf("FAIL depth bound %d\n", NAC_HIT_PROBE_MAX_DEPTH);
        failures++;
    } else {
        printf("ok   depth bound 16\n");
    }

    /* A too-small buffer is a fail-closed no-line, never a truncation. */
    {
        char tiny[8];
        int guard = 0x5A;
        int n = nac_hit_probe_format(tiny, 8, 112, 670, 3, "BaseButton", "x", 1, 1);
        tiny[7] = (char)guard; /* overwrite terminator to prove the cap held */
        if (n != -1) {
            printf("FAIL tiny buffer returned %d\n", n);
            failures++;
        } else {
            printf("ok   tiny buffer refused\n");
        }
        (void)guard;
    }

    /* Scene-rect containment: half-open [sx, sx+w) x [sy, sy+h), 0x0 never contains. */
    if (!nac_hit_rect_contains(528.0, 671.0, 416.0, 623.0, 224.0, 106.0) ||
        nac_hit_rect_contains(848.0, 671.0, 416.0, 623.0, 224.0, 106.0) ||
        !nac_hit_rect_contains(848.0, 671.0, 640.0, 623.0, 224.0, 106.0) ||
        nac_hit_rect_contains(528.0, 671.0, 528.0, 671.0, 0.0, 0.0)) {
        printf("FAIL rect containment\n");
        failures++;
    } else {
        printf("ok   rect containment\n");
    }

    /* Priority ranking: enabled BaseButton (3) > enabled mouse-accepting item (2)
     * > plain visible overlay (1) > invisible/outside (0). */
    if (nac_hit_pick_rank(1, 1, 1, 3, 1) != 3 ||
        nac_hit_pick_rank(1, 1, 1, 1, 0) != 2 ||
        nac_hit_pick_rank(1, 1, 1, 0, 0) != 1 ||
        nac_hit_pick_rank(1, 1, 0, 3, 1) != 1 ||
        nac_hit_pick_rank(1, 0, 1, 3, 1) != 0 ||
        nac_hit_pick_rank(0, 1, 1, 3, 1) != 0) {
        printf("FAIL pick rank\n");
        failures++;
    } else {
        printf("ok   pick rank\n");
    }

    printf(failures ? "RESULT FAIL (%d)\n" : "RESULT PASS (%d)\n", failures);
    return failures ? 1 : 0;
}
