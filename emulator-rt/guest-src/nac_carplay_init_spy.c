/* nac_carplay_init_spy.c - opt-in observe-only preload for CarPlayApplication.
 *
 * Logs entry/exit of the key post-registration CarPlay init functions and
 * CarPlay-related dlopen() calls to /tmp/carplay-init-spy.log (and stderr).
 * Strictly observe-only: always forwards to RTLD_NEXT and returns the exact
 * real result, never alters or fakes behavior.
 */
extern int fprintf(void *, const char *, ...);
extern void *fopen(const char *, const char *);
extern int fclose(void *);
extern int fflush(void *);
extern void *stderr;
extern void *dlsym(void *, const char *);
extern char *strstr(const char *, const char *);

static void log_line(const char *tag, const char *detail, void *ptr)
{
    void *f = fopen("/tmp/carplay-init-spy.log", "a");
    if (f) {
        fprintf(f, "CPS3_SPY %s %s ptr=%p\n", tag, detail ? detail : "", ptr);
        fclose(f);
    }
    fprintf(stderr, "CPS3_SPY %s %s ptr=%p\n", tag, detail ? detail : "", ptr);
    fflush(stderr);
}

static int is_interesting_lib(const char *name)
{
    if (!name)
        return 0;
    return strstr(name, "CarPlay") || strstr(name, "ATP") ||
           strstr(name, "AppFwk") || strstr(name, "DBusSvc") ||
           strstr(name, "QtService");
}

typedef void *(*DlopenFn)(const char *, int);
void *dlopen(const char *filename, int flag)
{
    static DlopenFn real;
    void *rc;
    if (!real)
        real = (DlopenFn)dlsym((void *)-1, "dlopen");
    rc = real ? real(filename, flag) : 0;
    if (is_interesting_lib(filename))
        log_line("dlopen", filename, rc);
    return rc;
}

typedef void *(*VoidSelfFn)(void *);
void *_ZN7connsvc7carplay2al20CCarPlayAppLogicMainC1Ev(void *self)
{
    static VoidSelfFn real;
    void *rc;
    if (!real)
        real = (VoidSelfFn)dlsym((void *)-1, "_ZN7connsvc7carplay2al20CCarPlayAppLogicMainC1Ev");
    log_line("CCarPlayAppLogicMain::ctor", "enter", self);
    rc = real ? real(self) : 0;
    log_line("CCarPlayAppLogicMain::ctor", "exit", rc);
    return rc;
}

typedef int (*StartFn)(void *);
int _ZN7connsvc7carplay2al20CCarPlayAppLogicMain5startEv(void *self)
{
    static StartFn real;
    int rc;
    if (!real)
        real = (StartFn)dlsym((void *)-1, "_ZN7connsvc7carplay2al20CCarPlayAppLogicMain5startEv");
    log_line("CCarPlayAppLogicMain::start", "enter", self);
    rc = real ? real(self) : 0;
    log_line("CCarPlayAppLogicMain::start", "exit", (void *)(long)rc);
    return rc;
}

void *_ZN7connsvc7carplay2al20CCarPlayAppLogicMain21getHMIAppFwkInterfaceEv(void *self)
{
    static VoidSelfFn real;
    void *rc;
    if (!real)
        real = (VoidSelfFn)dlsym((void *)-1, "_ZN7connsvc7carplay2al20CCarPlayAppLogicMain21getHMIAppFwkInterfaceEv");
    log_line("CCarPlayAppLogicMain::getHMIAppFwkInterface", "enter", self);
    rc = real ? real(self) : 0;
    log_line("CCarPlayAppLogicMain::getHMIAppFwkInterface", "exit", rc);
    return rc;
}

typedef void *(*CreateHmiFn)(void *, void *);
void *_ZN14CarPlayHMICore21CreateHMICoreInstanceEPN7connsvc7carplay2al16ICarPlayAppLogicEP11HmiAfwkBase(
    void *al, void *afwk)
{
    static CreateHmiFn real;
    void *rc;
    if (!real)
        real = (CreateHmiFn)dlsym(
            (void *)-1,
            "_ZN14CarPlayHMICore21CreateHMICoreInstanceEPN7connsvc7carplay2al16ICarPlayAppLogicEP11HmiAfwkBase");
    log_line("CarPlayHMICore::CreateHMICoreInstance", "enter", al);
    rc = real ? real(al, afwk) : 0;
    log_line("CarPlayHMICore::CreateHMICoreInstance", "exit", rc);
    return rc;
}
