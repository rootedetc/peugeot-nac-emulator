/* Opt-in W4 client probe. QtWayland 0x8afc discards the EGLBoolean,
 * so frameSwapped alone cannot distinguish a failed swap from success.
 * Never call eglGetError here: that consumes the application's error. */
#ifdef __arm__
/* Freestanding guest build, eglibc 2.18. */
#include <stddef.h>
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern int dlclose(void *);
extern int *__errno_location(void);
extern int getpid(void);
extern int snprintf(char *, size_t, const char *, ...);
extern long write(int, const void *, size_t);
#define errno (*__errno_location())
#define RTLD_LAZY 1
#define RTLD_NOLOAD 4
#define RTLD_NEXT ((void *)-1L)
#else
#include <dlfcn.h>
#include <errno.h>
#include <stdio.h>
#include <unistd.h>
#endif

typedef unsigned (*swap_fn)(void *, void *);

static void report(void *surface, const char *event, unsigned result)
{
    char line[144];
    int n = snprintf(line, sizeof line,
                     "NAC_EGL_SWAP pid=%d surface=%p event=%s result=%u\n",
                     (int)getpid(), surface, event, result);
    if (n > 0 && (size_t)n < sizeof line)
        (void)write(2, line, (size_t)n);
}

/* Distinguish an absent preload from a client with no observed swaps. */
__attribute__((constructor)) static void loaded(void)
{
    int saved = errno;
    report(NULL, "loaded", 0);
    errno = saved;
}

unsigned eglSwapBuffers(void *display, void *surface)
{
    int saved = errno;
    /* The Qt plugin can be RTLD_LOCAL. Look up its already loaded
     * DT_NEEDED library directly, without loading a second backend. */
    void *egl = dlopen("libEGL.so.1", RTLD_LAZY | RTLD_NOLOAD);
    swap_fn swap = dlsym(egl ? egl : RTLD_NEXT, "eglSwapBuffers");
    if (egl)
        dlclose(egl);
    if (!swap || swap == eglSwapBuffers) {
        report(surface, "unresolved", 0);
        errno = saved;
        return 0;
    }
    report(surface, "enter", 0);
    errno = saved;
    unsigned result = swap(display, surface);
    saved = errno;
    report(surface, "return", result);
    errno = saved;
    return result;
}

/* W4 Settings creates several wl_egl_windows in one PID. Join NAC_WLEGL
 * window= to the actual EGLSurface, including a failed creation. */
void *eglCreateWindowSurface(void *display, void *config, void *window, const int *attrs)
{
    typedef void *(*create_fn)(void *, void *, void *, const int *);
    int saved = errno;
    void *egl = dlopen("libEGL.so.1", RTLD_LAZY | RTLD_NOLOAD);
    create_fn create = dlsym(egl ? egl : RTLD_NEXT, "eglCreateWindowSurface");
    if (egl)
        dlclose(egl);
    if (!create || create == eglCreateWindowSurface) {
        report(window, "create-unresolved", 0);
        errno = saved;
        return NULL;
    }
    errno = saved;
    void *surface = create(display, config, window, attrs);
    saved = errno;
    char line[144];
    int n = snprintf(line, sizeof line,
                     "NAC_EGL_SWAP pid=%d surface=%p event=create window=%p\n",
                     (int)getpid(), surface, window);
    if (n > 0 && (size_t)n < sizeof line)
        (void)write(2, line, (size_t)n);
    errno = saved;
    return surface;
}

/* W4 ARM Qt 5.5 calls both through the PLT. In basic, QSurface is
 * QQuickWindow+8 (36e91394). Log the return PC relative to frameSwapped
 * so relocation cannot confuse render-loop signals with qt_static_metacall.
 * Never dereference Qt private data or invoke the stage a second time. */
#define QT_SWAP _ZN14QOpenGLContext11swapBuffersEP8QSurface
#define QT_FRAME _ZN12QQuickWindow12frameSwappedEv
#define STRINGIFY_(s) #s
#define STRINGIFY(s) STRINGIFY_(s)

void QT_SWAP(void *context, void *surface)
{
    typedef void (*fn)(void *, void *);
    int saved = errno;
    fn swap = dlsym(RTLD_NEXT, STRINGIFY(QT_SWAP));
    if (!swap || swap == QT_SWAP) {
        report(surface, "qt-unresolved", 0);
        errno = saved;
        return;
    }
    report(surface, "qt-enter", 0);
    errno = saved;
    swap(context, surface);
    saved = errno;
    report(surface, "qt-return", 0);
    errno = saved;
}

void QT_FRAME(void *window)
{
    typedef void (*fn)(void *);
    int saved = errno;
    fn frame = dlsym(RTLD_NEXT, STRINGIFY(QT_FRAME));
    if (!frame || frame == QT_FRAME) {
        report(window, "frame-unresolved", 0);
        errno = saved;
        return;
    }
    unsigned pc = (unsigned)((unsigned long)__builtin_return_address(0)
                             - (unsigned long)frame + 0x36ebb17cUL);
    const char *event = pc == 0x36e913a4 ? "frame-basic" :
                        pc == 0x36e94554 ? "frame-threaded" :
                        pc == 0x36e9e2f4 ? "frame-windows" :
                        pc == 0x36ebe7b0 ? "frame-metacall" : "frame-other";
    report((void *)((unsigned long)window + 8), event, pc);
    errno = saved;
    frame(window);
}

/* W4 only. renderWindow loads QQuickWindowPrivate from window+4,
 * recovers window at private+4 and checks the stage at private+0x144.
 * Presence at render entry alone does not establish a handled swap. */
#define QT_RENDER _ZN19QQuickWindowPrivate16renderSceneGraphERK5QSize
void QT_RENDER(void *priv, const void *size)
{
    typedef void (*fn)(void *, const void *);
    int saved = errno;
    fn render = dlsym(RTLD_NEXT, STRINGIFY(QT_RENDER));
    if (!render || render == QT_RENDER) {
        report(priv, "render-unresolved", 0);
        errno = saved;
        return;
    }
    void *window, *stage;
    __builtin_memcpy(&window, (char *)priv + sizeof(void *), sizeof window);
    __builtin_memcpy(&stage, (char *)priv + 0x144, sizeof stage);
    void *surface = (void *)((unsigned long)window + 8);
    report(surface, "render-enter", stage != NULL);
    errno = saved;
    render(priv, size);
    saved = errno;
    report(surface, "render-return", 0);
    errno = saved;
}
