/* nac_hit_probe.h — pure helpers for the opt-in GUI-thread hit probe.
 *
 * The probe (NAC_RT_HIT_PROBE=1) resolves, on the Qt GUI thread only, what
 * QQuickItem sits under a delivered release event, and logs one line:
 *   NAC_RT_HIT x=<x> y=<y> depth=<d> cls=<class> name=<objectName> vis=<0|1|-1> en=<0|1|-1>
 * The dlsym walk lives in nac_stream_bridge.c (hit_probe_log): it needs the
 * guest's -nostdlib symbol declarations and must never run off the GUI thread.
 * Only the testable pure parts are here, so the host harness
 * (test_hit_probe.c, run by tests/test_hit_probe.py) compiles the SAME token
 * rule and log format the guest bridge uses.
 *
 * Fail-closed rules pinned here: a missing/unusable string prints "-", and a
 * missing bool getter prints -1 (never a guessed 0). depth=-1 means the walk
 * could not even start (no contentItem/childAt symbol or no window).
 */
#define NAC_HIT_PROBE_MAX_DEPTH 16

/* Opt-in: exactly "1". Everything else (unset, empty, "0", "on", "1 ") is off,
 * mirroring the dbus_trace_enabled() token rule. */
static int nac_hit_probe_enabled(const char *v)
{
    return v && v[0] == '1' && !v[1];
}

/* A bool getter result is 0|1; "getter symbol missing" is -1. Anything else a
 * caller passes is clamped into {0, 1, -1} so the log line stays clean. */
static int nac_hit_probe_flag(int v)
{
    if (v < 0) return -1;
    return v ? 1 : 0;
}

static char *hit_put(char *p, char *end, const char *s)
{
    while (p < end && *s) *p++ = *s++;
    return p;
}

static char *hit_put_long(char *p, char *end, long v)
{
    char tmp[24];
    int i = 0;
    unsigned long u = v < 0 ? (unsigned long)(-(v + 1)) + 1UL : (unsigned long)v;
    if (p < end && v < 0) *p++ = '-';
    do { tmp[i++] = (char)('0' + (int)(u % 10UL)); u /= 10UL; } while (u && i < (int)sizeof(tmp));
    while (i-- && p < end) *p++ = tmp[i];
    return p;
}

/* One exact log line (no trailing newline; the caller's stderr writer adds
 * it). cap <= 0, or a truncated line, is a fail-closed no-line (-1). */
static int nac_hit_probe_format(char *out, int cap, long x, long y, int depth,
                                const char *cls, const char *name, int vis, int en)
{
    char *p = out, *end;
    if (!out || cap <= 0) return -1;
    end = out + cap - 1;                 /* reserve room for the terminator */
    p = hit_put(p, end, "NAC_RT_HIT x=");
    p = hit_put_long(p, end, x);
    p = hit_put(p, end, " y=");
    p = hit_put_long(p, end, y);
    p = hit_put(p, end, " depth=");
    p = hit_put_long(p, end, depth);
    p = hit_put(p, end, " cls=");
    p = hit_put(p, end, cls && cls[0] ? cls : "-");
    p = hit_put(p, end, " name=");
    p = hit_put(p, end, name && name[0] ? name : "-");
    p = hit_put(p, end, " vis=");
    p = hit_put_long(p, end, nac_hit_probe_flag(vis));
    p = hit_put(p, end, " en=");
    p = hit_put_long(p, end, nac_hit_probe_flag(en));
    if (p >= end) return -1;             /* truncated: fail-closed, no line */
    *p = 0;
    return (int)(p - out);
}

/* Scene-space bounding box containment for recursive childItems() hit walk. */
static int nac_hit_rect_contains(double wx, double wy,
                                 double sx, double sy, double iw, double ih)
{
    return iw > 0.0 && ih > 0.0 &&
           wx >= sx && wx < sx + iw &&
           wy >= sy && wy < sy + ih;
}

/* Priority rank for selecting the real Qt event recipient among overlapping
 * visible items under (wx, wy):
 *   3 = enabled UiKit BaseButton (handles press/release directly)
 *   2 = enabled item accepting mouse buttons (MouseArea / interactive control)
 *   1 = any other visible item (e.g. plain QQuickItem overlay)
 *   0 = not eligible (invisible or outside) */
static int nac_hit_pick_rank(int inside, int vis, int en, int amb, int is_button)
{
    if (!inside || vis == 0) return 0;
    if (is_button && en == 1) return 3;
    if (amb > 0 && en == 1) return 2;
    return 1;
}
