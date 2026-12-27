/* nac_rt_resolution.h — single source of truth for the emulated display size.
 *
 * The bridge creates pbuffer(s) at NAC_RT_W x NAC_RT_H and paints the
 * Settings/payload page itself, while the *factory* QML reads its geometry from
 * the telecoding environment (`UIFwkTelecoding_<SD|HD|WHD>`), not from the
 * surface size. Two separate screens of this HMI each have a window surface that
 * minimalegl backs with our pbuffer: QGuiApplication::screens()[0] (the primary
 * zones screen) and, when the stock display configuration switches to two
 * monitors, a second QScreen that hosts the instrument-cluster zone. Whichever
 * screen the factory HMI initialises last decides the telecoding category
 * (ScreenInfo::setResolution compares the environment variable first), so the
 * two surfaces must agree on one geometry or the next HMI instance boots into
 * a category that does not match the painted content.
 *
 * `NAC_RT_SCREEN` therefore selects which logical screen this surface belongs to:
 *   all       (default) -> every surface uses NAC_RT_W x NAC_RT_H, i.e. exactly
 *                          the pre-WHD behaviour. This default is deliberate:
 *                          UiKit's display category is decided by the LAST
 *                          ScreenInfo the HMI constructs from a QScreen, so
 *                          giving secondary surfaces a different size can flip
 *                          the category and change the factory layout. It is
 *                          only safe once measured in-guest.
 *   primary            -> first surface W x H, later ones NAC_RT_CLUSTER_W/H
 *   cluster            -> first surface NAC_RT_CLUSTER_W/H, later ones W x H
 * Treat primary/cluster as the experiment for WHD sidebar work; `all` is the
 * regression-safe default that the existing witnesses run on.
 * Getters read the environment on every call; it is fixed for the process life.
 */
#ifndef NAC_RT_RESOLUTION_H
#define NAC_RT_RESOLUTION_H

extern char *getenv(const char *);
extern int atoi(const char *);
extern int strncmp(const char *, const char *, __SIZE_TYPE__);
extern __SIZE_TYPE__ strlen(const char *);

#define NAC_RT_SD_W 800
#define NAC_RT_SD_H 480
#define NAC_RT_WHD_W 1920
#define NAC_RT_WHD_H 720
/* ScreenAreas.ini [WHD] keeps the two sidebars inside the 1280px content area:
 * MINISTATUSBAR/STATUSBAR/FULLSCREEN are all @Rect(320 0 1280 720). */
#define NAC_RT_WHD_SIDEBAR 320

static int rt_env_int(const char *name, int fallback) {
    const char *v = getenv(name);
    int parsed = v ? atoi(v) : 0;
    return parsed > 0 ? parsed : fallback;
}

/* Which logical screen are we creating a surface for, given how many surfaces
 * were already created (0 = first, 1 = second, ...)? */
enum { NAC_RT_SCREEN_PRIMARY = 0, NAC_RT_SCREEN_CLUSTER = 1, NAC_RT_SCREEN_ALL = 2 };

static int rt_screen_mode(void) {
    static int cached = -1;
    if (cached < 0) {
        const char *v = getenv("NAC_RT_SCREEN");
        if (v && !strncmp(v, "primary", 7)) cached = NAC_RT_SCREEN_PRIMARY;
        else if (v && !strncmp(v, "cluster", 7)) cached = NAC_RT_SCREEN_CLUSTER;
        else cached = NAC_RT_SCREEN_ALL;   /* default: one geometry, as before */
    }
    return cached;
}

static int rt_primary_width(void) { return rt_env_int("NAC_RT_W", NAC_RT_WHD_W); }
static int rt_primary_height(void) { return rt_env_int("NAC_RT_H", NAC_RT_WHD_H); }

/* Size for the surface at `ordinal` (0-based creation order). */
static void rt_surface_size(int ordinal, int *w, int *h) {
    int mode = rt_screen_mode();
    /* `all` is the default and must keep the pre-WHD behaviour: one geometry for
     * every surface. Only the two explicit experiment modes split the sizes. */
    int cluster_here = (mode == NAC_RT_SCREEN_CLUSTER && ordinal == 0) ||
                       (mode == NAC_RT_SCREEN_PRIMARY && ordinal > 0);
    if (mode != NAC_RT_SCREEN_ALL && cluster_here) {
        *w = rt_env_int("NAC_RT_CLUSTER_W", 1280);
        *h = rt_env_int("NAC_RT_CLUSTER_H", NAC_RT_WHD_H);
        return;
    }
    *w = rt_primary_width();
    *h = rt_primary_height();
}

#endif
