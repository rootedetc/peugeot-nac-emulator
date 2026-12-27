#ifndef NAC_CLIMATE_WINDOW_H
#define NAC_CLIMATE_WINDOW_H

/* Called only on the Qt GUI thread. Cached addresses can outlive QWindows.
 * Membership is an address-only check and must precede all Qt dereferences. */
static int climate_window_live(void *window, int (*member)(void *),
                               _Bool (*visible)(void *), _Bool (*exposed)(void *)) {
    return window && member && visible && exposed && member(window) &&
           visible(window) && exposed(window);
}
#endif
