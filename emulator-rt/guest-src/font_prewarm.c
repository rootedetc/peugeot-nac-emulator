#include "runtime.h"
extern int atoi(const char *);

/* Diagnostic fontconfig first-run serialiser (r20).
 *
 * r19 proved that when the stock HMI and a real app process initialise Qt at
 * the same time, the HMI can abort inside its FIRST fontconfig font-set build:
 *   FcConfigSubstituteWithPat -> FcConfigBuildFonts -> FcFreeTypeQueryFace
 *   -> QGuiApplication::font() -> QFont::QFont() -> ... -> Aborted
 * (fontconfig 1.9.2, shared cachedirs /var/lib/fontconfig and ~/.cache/fontconfig).
 *
 * This helper runs ONCE, in a throwaway process, before any UI process starts.
 * It only constructs a QGuiApplication and one QFont, which is exactly the
 * call chain that triggers the fontconfig scan/cache write. It draws nothing,
 * opens no window (offscreen platform) and owns no D-Bus name. After it exits,
 * the shared fontconfig cache is warm, so the HMI and the app children load
 * cached font data instead of rescanning font files concurrently. No UI pixel
 * is produced or mocked here.
 */
int main(int argc, char **argv) {
    setbuf(stdout, NULL);
    void *gui = dlopen("libQt5Gui.so.5", RTLD_NOW | RTLD_GLOBAL);
    if (!gui) { fprintf(stderr, "NAC_FONT_PREWARM_FAIL dlopen=%s\n", dlerror()); return 1; }
    void (*app_ctor)(void *, int *, char **, int) =
        dlsym(gui, "_ZN15QGuiApplicationC1ERiPPci");
    void (*font_ctor)(void *) = dlsym(gui, "_ZN5QFontC1Ev");
    if (!app_ctor || !font_ctor) {
        fprintf(stderr, "NAC_FONT_PREWARM_FAIL symbols app=%p font=%p\n",
                (void *)app_ctor, (void *)font_ctor);
        return 2;
    }
    void *app = calloc(1, 65536);
    void *font = calloc(1, 65536);
    if (!app || !font) { fprintf(stderr, "NAC_FONT_PREWARM_FAIL calloc\n"); return 3; }
    app_ctor(app, &argc, argv, 0x050500);
    font_ctor(font);
    puts("NAC_FONT_PREWARM_OK");
    return 0;
}
