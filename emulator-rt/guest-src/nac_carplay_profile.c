/* nac_carplay_profile.c - opt-in LD_PRELOAD CarPlay display-profile shim.
 *
 * Lane: T-CARPLAY-7 (branch zeron/falcon-carplay-profiles). No shipped
 * firmware/QML/binary byte is modified: this library is preloaded at runtime
 * into the SHIPPED CarPlayApplication and only rewrites the arguments of one
 * exported function call.
 *
 * Interposed symbol (STB_GLOBAL STT_FUNC in the shipped libCarPlayAL.so.1.0.0,
 * vaddr 0x37d5e4fc, sha256 d413022b...8377):
 *   _ZN7connsvc7carplay2al28CCarPlayConfigurationManager19setClientPropertiesEjjjj
 *   = connsvc::carplay::al::CCarPlayConfigurationManager::setClientProperties(
 *         quint32 w, quint32 h, quint32 physW, quint32 physH)
 *
 * Why interposition fires: libCarPlayAL.so.1.0.0 has NO DT_SYMBOLIC/DT_FLAGS
 * and lazy PLT binding; CCarPlayManagerModel::configureDipo() (0x37d5111c)
 * calls it through PLT stub 0x37d3c888 (bl at 0x37d511dc, JMPREL entry 739),
 * so an LD_PRELOAD definition wins the global lookup and dlsym(RTLD_NEXT)
 * still reaches the real implementation.
 *
 * Widescreen (owner goal 4): on eEcranType 4/5 (THD=1920) configureDipo
 * forces the declared width to 0x4b0 (1200) at 0x37d514a0 / store 0x37d514a4
 * before this call. Telecoding ERG_OVIP_THD/TVFP/TVD cannot lift that cap.
 * NAC_CARPLAY_PROFILE=full rewrites the four arguments to 1920x720 @ 292x109
 * mm after the stock cap, which is the emulator-side widescreen lever.
 * Wireless (owner goal 5) is not a display-profile key: it is gated by
 * ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 plus the DIPO/NME conn_WLAN path.
 *
 * Call path being shaped (static RE, decomp/libCarPlayAL.c):
 *   CCarPlayManagerModel::setScreenSize(w,h)   0x37d51668  stores w@+0xab4, h@+0xab8
 *   -> configureDipo()                         0x37d5111c  getScreenType -> phys mm
 *        (@+0xabc/+0xac0); eEcranType 4/5 -> width forced to 0x4b0 (1200)
 *        (mov r0,#0x4b0 @0x37d514a0; str [r4,#0xab4] @0x37d514a4)
 *   -> setClientProperties(w,h,physW,physH)    PLT 0x37d3c888 -> 0x37d5e4fc
 *        fills CE_CONF_DisplayProps {type=4, fps=30, h@+8, w@+0xc,
 *        physH@+0x10, physW@+0x14, uuid@+0x18} and forwards it to
 *        m_pIServiceConfiguration->setClientProperties(CE_CONF_Properties)
 *        (vtable +0x3c) -> CEDC/DIPO -> /info displays[0] to the phone.
 *
 * Env (read once, in the constructor):
 *   NAC_CARPLAY_PROFILE  full|compact|hd|dense|stock   (table below)
 *   NAC_CARPLAY_W / NAC_CARPLAY_H            explicit pixel canvas override
 *   NAC_CARPLAY_PHYS_W / NAC_CARPLAY_PHYS_H  explicit physical mm override
 * A field set by neither is passed through unchanged. Invalid input is
 * logged (NAC_CARPLAY_PROFILE_INVALID) and ignored: fail-safe to stock.
 *
 * Log markers (stderr of CarPlayApplication):
 *   NAC_CARPLAY_PROFILE_LOADED   ...   shim loaded + resolved profile
 *   NAC_CARPLAY_PROFILE_APPLIED  ...   per setClientProperties call, with
 *                                      the original (stock) values too
 *   NAC_CARPLAY_PROFILE_INVALID  ...   rejected env input (passthrough)
 *
 * The profile table MUST stay identical to tools/carplay_profiles.py
 * (tests/test_carplay_profile.py enforces it).
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern int fprintf(void *, const char *, ...);
extern void *stderr;

#define SETCLIENTPROPS_SYM \
    "_ZN7connsvc7carplay2al28CCarPlayConfigurationManager19setClientPropertiesEjjjj"

typedef void (*set_client_props_fn)(unsigned int, unsigned int,
                                    unsigned int, unsigned int);

struct nac_profile {
    const char *name;
    unsigned int w, h, phys_w, phys_h;
};

/* Keep in sync with PROFILES in tools/carplay_profiles.py. */
static const struct nac_profile kProfiles[] = {
    { "full",    1920, 720, 292, 109 },
    { "compact", 1200, 720, 292, 109 },
    { "hd",      1280, 720, 292, 109 },
    { "dense",   1920, 720, 153,  87 },
};
#define N_PROFILES ((int)(sizeof(kProfiles) / sizeof(kProfiles[0])))

static int g_done;              /* env parsed */
static int g_active;            /* at least one field is rewritten */
static const char *g_name = "stock";
static unsigned int g_w, g_h, g_pw, g_ph;
static int g_has_w, g_has_h, g_has_pw, g_has_ph;

static int streq(const char *a, const char *b)
{
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

/* Parse a 1..5 digit decimal, bounded per field. Mirrors parse_u32() in
 * tools/carplay_profiles.py. Returns 1 on success. */
static int parse_u32(const char *s, unsigned int lo, unsigned int hi,
                     unsigned int *out)
{
    unsigned int v = 0;
    int n = 0;
    if (!s)
        return 0;
    while (*s >= '0' && *s <= '9') {
        v = v * 10 + (unsigned int)(*s - '0');
        s++;
        if (++n > 5)
            return 0;
    }
    if (n == 0 || *s != '\0')
        return 0;
    if (v < lo || v > hi)
        return 0;
    *out = v;
    return 1;
}

static void load_env(void)
{
    const char *p = getenv("NAC_CARPLAY_PROFILE");
    const char *ew = getenv("NAC_CARPLAY_W");
    const char *eh = getenv("NAC_CARPLAY_H");
    const char *epw = getenv("NAC_CARPLAY_PHYS_W");
    const char *eph = getenv("NAC_CARPLAY_PHYS_H");
    const struct nac_profile *base = 0;
    int i;

    g_done = 1;
    if (p && *p) {
        if (streq(p, "stock")) {
            g_name = "stock";
        } else {
            for (i = 0; i < N_PROFILES; i++) {
                if (streq(p, kProfiles[i].name)) {
                    base = &kProfiles[i];
                    g_name = kProfiles[i].name;
                    break;
                }
            }
            if (!base)
                fprintf(stderr, "NAC_CARPLAY_PROFILE_INVALID profile=%s "
                                "(expected full|compact|hd|dense|stock); "
                                "passthrough\n", p);
        }
    }
    if (base) {
        g_w = base->w; g_h = base->h; g_pw = base->phys_w; g_ph = base->phys_h;
        g_has_w = g_has_h = g_has_pw = g_has_ph = 1;
    }
    /* Explicit per-field overrides win over the named profile. Limits:
     * pixels 1..8192, mm 1..2000 (same as tools/carplay_profiles.py). */
    if (ew && *ew) {
        if (parse_u32(ew, 1, 8192, &g_w)) g_has_w = 1;
        else fprintf(stderr, "NAC_CARPLAY_PROFILE_INVALID NAC_CARPLAY_W=%s "
                            "(1..8192); passthrough\n", ew);
    }
    if (eh && *eh) {
        if (parse_u32(eh, 1, 8192, &g_h)) g_has_h = 1;
        else fprintf(stderr, "NAC_CARPLAY_PROFILE_INVALID NAC_CARPLAY_H=%s "
                            "(1..8192); passthrough\n", eh);
    }
    if (epw && *epw) {
        if (parse_u32(epw, 1, 2000, &g_pw)) g_has_pw = 1;
        else fprintf(stderr, "NAC_CARPLAY_PROFILE_INVALID "
                            "NAC_CARPLAY_PHYS_W=%s (1..2000); passthrough\n", epw);
    }
    if (eph && *eph) {
        if (parse_u32(eph, 1, 2000, &g_ph)) g_has_ph = 1;
        else fprintf(stderr, "NAC_CARPLAY_PROFILE_INVALID "
                            "NAC_CARPLAY_PHYS_H=%s (1..2000); passthrough\n", eph);
    }
    g_active = g_has_w || g_has_h || g_has_pw || g_has_ph;
    fprintf(stderr, "NAC_CARPLAY_PROFILE_LOADED shim=libNacCarPlayProfile.so "
                    "profile=%s active=%d w=%u h=%u physW=%u physH=%u "
                    "(0 = passthrough of the stock value)\n",
            g_name, g_active,
            g_has_w ? g_w : 0, g_has_h ? g_h : 0,
            g_has_pw ? g_pw : 0, g_has_ph ? g_ph : 0);
}

__attribute__((constructor)) static void nac_carplay_profile_ctor(void)
{
    load_env();
}

/* The interposed call. ARM EABI: four unsigned args in r0..r3, no this. */
void nac_carplay_profile_shim(unsigned int w, unsigned int h,
                              unsigned int pw, unsigned int ph)
    __asm__(SETCLIENTPROPS_SYM);

void nac_carplay_profile_shim(unsigned int w, unsigned int h,
                              unsigned int pw, unsigned int ph)
{
    static set_client_props_fn real;
    unsigned int nw, nh, npw, nph;

    if (!g_done)
        load_env();
    if (!real)
        real = (set_client_props_fn)dlsym((void *)-1, SETCLIENTPROPS_SYM);
    if (!g_active || !real) {
        if (!real)
            fprintf(stderr, "NAC_CARPLAY_PROFILE_ERROR real "
                            "setClientProperties not found; call dropped\n");
        else
            real(w, h, pw, ph);
        return;
    }
    nw = g_has_w ? g_w : w;
    nh = g_has_h ? g_h : h;
    npw = g_has_pw ? g_pw : pw;
    nph = g_has_ph ? g_ph : ph;
    fprintf(stderr, "NAC_CARPLAY_PROFILE_APPLIED profile=%s width=%u "
                    "height=%u physW=%u physH=%u orig_width=%u orig_height=%u "
                    "orig_physW=%u orig_physH=%u\n",
            g_name, nw, nh, npw, nph, w, h, pw, ph);
    if (w == 1200 && nw == 1920)
        fprintf(stderr, "NAC_CARPLAY_PROFILE_WIDESCREEN stock_width=1200 "
                        "declared_width=1920 (configureDipo 0x4b0 cap lifted "
                        "at setClientProperties)\n");
    real(nw, nh, npw, nph);
}
