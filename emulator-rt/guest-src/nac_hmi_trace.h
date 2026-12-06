/* Local diagnostic hooks for the shipped wave-4 ARM/Qt5 HMI ABI. Include
 * after the stream bridge's libc declarations and RTLD_NEXT constant. */
static int hmi_trace_enabled(void) {
    const char *v = getenv("NAC_RT_TRACE_HMI");
    return v && v[0] == '1' && !v[1];
}

static int hmi_welcome_capture_enabled(void) {
    const char *v = getenv("NAC_RT_PEUGEOT_WELCOME");
    return v && v[0] == '1' && !v[1];
}

static int hmi_carousel_test_enabled(void) {
    const char *v = getenv("NAC_RT_CAROUSEL_TEST");
    return v && v[0] == '1' && !v[1];
}

static void *hmi_welcome_id, *hmi_carousel_id, *hmi_requested_id, *hmi_welcome_window, *hmi_carousel_window;
static void *hmi_popup_id, *hmi_popup_window;
static void *hmi_carousel_item;
static double hmi_content_x;
/* Real uifwk ScreenManager instance (first argument of registerScreen) and the
 * ScreenIDs the HMI registered for the two WHD status bars. The bridge uses
 * them to ask the STOCK screen manager to show the REAL status-bar QML screens
 * (that is the same call CStatusLineManager::showWHDStatusBar() makes) -
 * nothing is drawn by the bridge. */
static void *hmi_screen_manager;
static void *hmi_statusbar_left_id, *hmi_statusbar_right_id;
/* The QQuickWindows the real WHD sidebars attached to (compositor input). */
static void *hmi_sidebar_lw_window, *hmi_sidebar_rw_window;
/* The real status-bar QML items, kept for post-attach GroupLoader diagnosis. */
static void *hmi_sidebar_lw_item, *hmi_sidebar_rw_item;
static void *hmi_whd_shared_window;
/* Implemented in nac_stream_bridge.c after this header: the Qt-window grab
 * path feeds real QImage pixels from secondary QQuickWindows into the
 * software compositor (the eglSwapBuffers readback is black for those
 * surfaces under minimalegl). */
static int comp_store_qimage(void *window, const unsigned char *topdown,
                             int w, int h, int bpl);
static void comp_flush_after_grab(void);
/* Factory content size learned from the carousel item (1280x720 at WHD, the
 * WHD content area) - the bridge uses it to compose the car's WHD geometry
 * instead of scaling pages by the full 1920x720 surface. 0 = unknown. */
static int hmi_carousel_item_w, hmi_carousel_item_h;
static void hmi_refresh_item_size(void) {
    if (!hmi_carousel_item) return;
    double (*width)(void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
    double (*height)(void *) = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
    if (!width || !height) return;
    double w = width(hmi_carousel_item);
    double h = height(hmi_carousel_item);
    if (w >= 64.0 && h >= 64.0 && w <= 4096.0 && h <= 2160.0) {
        hmi_carousel_item_w = (int)w;
        hmi_carousel_item_h = (int)h;
    }
}
static void *hmi_main;
static void *hmi_witness_button;
static int hmi_timer_probe_pending;
static int hmi_carousel_scheduled;
static int hmi_carousel_opened;
/* Is the captured carousel (HMI_2115) screen on screen right now? Cleared when
 * the stock zone machinery hides it, set again on requestShow/attach. The nav
 * driver (NAC_RT_NAVIGATE) refuses to focus/activate a tile while this is 0:
 * a hidden Screen would take the focus and the button behind it would be
 * invisible, which is exactly the state the native app switch should not be
 * driven from. */
static int hmi_carousel_hidden;
/* Mouse visibility of the captured carousel item. Window-level events always
 * reach the QWindow, so a tile that is (partly) outside the window or invisible
 * must not be activated: the click could never have landed on it.
 *   -1 = unknown (window/position getters unavailable -> do not filter)
 *    0 = not hit-testable
 *    1 = hit-testable */
static int hmi_carousel_mouse_seen = -1;
/* How many times the stock CCarouselHandler::applicationChanged body ran (the
 * native debug literal at 0x37937230 was observed through fromUtf8). The nav
 * driver uses the delta to prove that focus+activation really reached the QML
 * onClicked handler and the master-client app switch. */
static unsigned int hmi_application_changed_count;

/* ---- WHD status-bar screens (sidebar milestone) ----------------------------
 * libHMIInternalApplication registers its status bar under one of three names
 * depending on the universe and the WHD flag (strings near 0x55f04:
 * STATUSBAR_LEFT -> qml/StatusBar/LWHDScreenUILogicZ5.qml, STATUSBAR_RIGHT ->
 * RWHDScreenUILogicZ5.qml, STATUSBAR -> ScreenUILogicZ5.qml in WHD or
 * non-WHD variants). Only the two WHD sidebars belong to milestone 2. */
typedef struct { const char *name; int is_world_wide; int seen_main, seen_side, seen_attach; } hmi_screen_kind;
static hmi_screen_kind hmi_screen_kinds[] = {
    {"LWHDScreenUILogicZ5", 0, 0, 0, 0},
    {"RWHDScreenUILogicZ5", 0, 0, 0, 0},
    {"ScreenUILogicZ5", 0, 0, 0, 0},
    {"MiniStatusBarHelper", 0, 0, 0, 0},
};
/* Which WHD sidebar registration (if any) is currently being attached.
 * 1 = left sidebar, 2 = right sidebar. Registration and attachment are separate
 * stock steps, so the next WindowManager::attach() after a STATUSBAR_* register
 * is *candidate* evidence only: the attach hook below checks the item's real
 * QMetaObject class name before it claims a sidebar. */
static int hmi_attach_sidebar;

/* Real QMetaObject class name of a QObject/QQuickItem (never dereferences the
 * object beyond the vtable/metaObject call the stock code itself makes). Returns
 * 0 when Qt cannot provide it. */
static const char *hmi_item_class_name(void *item) {
    if (!item) return 0;
    void *(*meta_object)(void *) = dlsym((void *)0, "_ZNK7QObject10metaObjectEv");
    const char *(*class_name)(const void *) = dlsym((void *)0, "_ZNK11QMetaObject9classNameEv");
    if (!meta_object || !class_name) return 0;
    const void *meta = meta_object(item);
    return meta ? class_name(meta) : 0;
}

/* Ask the STOCK uifwk ScreenManager to show a registered screen by its
 * ScreenID. This is the exact public API the HMI's own status-line manager uses
 * (CStatusLineManager::showWHDStatusBar -> ScreenManager::requestShow); the
 * bridge only chooses *when* to call it. Returns 1 when the call was made,
 * 0 when the manager/API/id is unavailable. */
static int hmi_request_show_screen(void *screen_id) {
    if (!hmi_screen_manager || !screen_id) return 0;
    void (*request_show)(void *, void *) = dlsym((void *)0,
        "_ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDE");
    if (!request_show) return 0;
    request_show(hmi_screen_manager, screen_id);
    return 1;
}

/* One-shot: ask the real screen manager for the real WHD status bars. */
static void hmi_show_real_statusbars(void) {
    static int done;
    if (done) return;
    done = 1;
    int l = hmi_request_show_screen(hmi_statusbar_left_id);
    int r = hmi_request_show_screen(hmi_statusbar_right_id);
    fprintf(stderr, "NAC_RT_STATUSBAR_SHOW_REQUEST side=LW id=%p call=%d side=RW id=%p call=%d manager=%p\n",
            hmi_statusbar_left_id, l, hmi_statusbar_right_id, r, hmi_screen_manager);
}

/* QWindow::geometry(): QRect by sret (x, y, width, height as four ints) - the
 * same ABI the bridge already uses for QScreen::geometry(). */
static int hmi_window_rect(const void *window, int out[4]) {
    if (!window) return 0;
    void (*geometry)(void *, void *) = dlsym((void *)0, "_ZNK7QWindow8geometryEv");
    if (!geometry) return 0;
    int r[4] = {0, 0, 0, 0};
    geometry(r, (void *)window);
    /* QRect stores x1,y1,x2,y2: convert to x,y,w,h. */
    int w = r[2] - r[0] + 1;
    int h = r[3] - r[1] + 1;
    if (w <= 0 || h <= 0 || w > 4096 || h > 2160) return 0;
    out[0] = r[0]; out[1] = r[1]; out[2] = w; out[3] = h;
    return 1;
}

/* Does a class name belong to the WHD sidebar UI logic family? */
static int hmi_class_is_whd_sidebar(const char *cls) {
    if (!cls) return 0;
    if (strstr(cls, "WHD")) return 1;
    return 0;
}

#define HMI_SCREEN_KINDS ((int)(sizeof(hmi_screen_kinds) / sizeof(hmi_screen_kinds[0])))

/* UiKit ScreenInfo::DisplayCategory, decoded from
 * libdeclarative_uikitplugin.so.1.0.0 (this firmware):
 *
 *   ScreenInfo::setResolution() compares the matched UiKitSettings resolution
 *   *name* with the .rodata literals SD / HD / WHD / HD9 (file vaddrs
 *   0x58b9c / 0x58ba0 / 0x58ba4 / 0x58ba8) and stores 0 / 1 / 2 / 3 in that
 *   order; any other matched name (and the no-match "default" path) stores 4.
 *   The built-in table (UiKitSettings::loadDefault) is:
 *       "SD"  800x480, "HD" 1280x768, "WHD" 1920x720, "HD9" 1280x720.
 *
 * So at 1920x720 this build resolves name "WHD" and category 2 -- an earlier
 * version of this table mislabelled 2 as HD9 (the ScreenAreas.ini order is
 * SD/HD/HD9/WHD, which is NOT the enum order). Evidence:
 * decomp/uikit_declarative.c ScreenInfo::setResolution (loadDefault entries and
 * the comparison chain) plus the runtime markers
 * NAC_RT_STATUSBAR_ATTACH side=LW name=LWHDScreenUILogicZ5 (a WHD-only UI
 * logic) and the 1280x720 content window inside the 1920x720 pbuffer. */
static const char *hmi_display_category_name(int category) {
    switch (category) {
        case 0: return "SD";
        case 1: return "HD";
        case 2: return "WHD";
        case 3: return "HD9";
        case 4: return "OTHER";
        default: return "?";
    }
}

/* Which of the three known screens does this QML file name belong to?
 * Returns 0 if it is none of them. */
static int hmi_screen_kind_of(const char *qml_name) {
    if (!qml_name) return 0;
    for (int i = 0; i < HMI_SCREEN_KINDS; ++i) {
        __SIZE_TYPE__ n = strlen(hmi_screen_kinds[i].name);
        __SIZE_TYPE__ j = 0;
        while (j < n && qml_name[j]) ++j;
        if (j == n) return i + 1;
    }
    return 0;
}


/* QMetaObject::activate is reached cross-library from the uikit plugin, so a
 * preload hook sees every signal the activated tile button emits. All three
 * overloads are covered: property/signal bodies use the 4-arg form, QML
 * VMEMetaObject emissions use the 3-arg form. */
static int hmi_witness_sender(void *sender) {
    return hmi_witness_button &&
           (sender == hmi_witness_button || sender == (char *)hmi_witness_button + 0x70);
}

void _ZN11QMetaObject8activateEP7QObjectPKS_iPPv(void *sender, const void *meta, int index, void **argv) {
    void (*real)(void *, const void *, int, void **) = dlsym(NEXT, "_ZN11QMetaObject8activateEP7QObjectPKS_iPPv");
    if (real) {
        if (hmi_witness_sender(sender))
            fprintf(stderr, "NAC_QT_SIGNAL4 sender=%p%s index=%d\n", sender,
                    sender == (char *)hmi_witness_button + 0x70 ? "(timer)" : "", index);
        real(sender, meta, index, argv);
    }
}

void _ZN11QMetaObject8activateEP7QObjectiPPv(void *sender, int index, void **argv) {
    void (*real)(void *, int, void **) = dlsym(NEXT, "_ZN11QMetaObject8activateEP7QObjectiPPv");
    if (real) {
        if (hmi_witness_sender(sender))
            fprintf(stderr, "NAC_QT_SIGNAL3 sender=%p%s index=%d\n", sender,
                    sender == (char *)hmi_witness_button + 0x70 ? "(timer)" : "", index);
        real(sender, index, argv);
    }
}

/* The remaining activate overload: (sender, from_signal_index, to_signal_index, argv). */
void _ZN11QMetaObject8activateEP7QObjectiiPPv(void *sender, int from_index, int to_index, void **argv) {
    void (*real)(void *, int, int, void **) = dlsym(NEXT, "_ZN11QMetaObject8activateEP7QObjectiiPPv");
    if (real) {
        if (hmi_witness_sender(sender))
            fprintf(stderr, "NAC_QT_SIGNAL5 sender=%p%s from=%d to=%d\n", sender,
                    sender == (char *)hmi_witness_button + 0x70 ? "(timer)" : "", from_index, to_index);
        real(sender, from_index, to_index, argv);
    }
}

/* The stock activation timer: QTimer::start() from BaseButton::activate()
 * reaches libQt5Core through the PLT, so this proves the timer was started. */
void _ZN6QTimer5startEv(void *self) {
    void (*real)(void *) = dlsym(NEXT, "_ZN6QTimer5startEv");
    if (real) {
        if (hmi_witness_button && self == (char *)hmi_witness_button + 0x70)
            fprintf(stderr, "NAC_QT_TIMER_START timer=%p (tile activation timer)\n", self);
        real(self);
    }
}

void _ZN27CHMIInternalApplicationMainC1Ev(void *self) {
    void (*real)(void *) = dlsym(NEXT, "_ZN27CHMIInternalApplicationMainC1Ev");
    if (!real) return;
    real(self);
    if (hmi_carousel_test_enabled()) {
        hmi_main = self;
        fprintf(stderr, "NAC_HMI_TRACE main_ctor self=%p\n", self);
    }
}

static void hmi_trace_label(const void *qstring, char label[65]) {
    const unsigned char *data = qstring ? *(const unsigned char *const *)qstring : 0;
    int length = data ? *(const int *)(data + 4) : 0;
    int offset = data ? *(const int *)(data + 12) : 0;
    if (length < 0 || length > 64 || offset < 0 || offset > 4096) length = 0;
    for (int i = 0; i < length; ++i) {
        unsigned int c = ((const unsigned short *)(data + offset))[i];
        label[i] = c >= 32 && c <= 126 ? (char)c : '?';
    }
    label[length] = 0;
}

void *_ZN5uifwk7screens13ScreenManager14registerScreenERK7QStringNS0_17ScreenInformationE(
    void *manager, const void *name, void *info) {
    void *(*real)(void *, const void *, void *) = dlsym(NEXT,
        "_ZN5uifwk7screens13ScreenManager14registerScreenERK7QStringNS0_17ScreenInformationE");
    if (!real) return 0;
    void *id = real(manager, name, info);
    if (manager && !hmi_screen_manager) hmi_screen_manager = manager;
    if (hmi_trace_enabled() || hmi_welcome_capture_enabled() || hmi_carousel_test_enabled()) {
        char label[65];
        hmi_trace_label(name, label);
        if (!strncmp(label, "STATUSBAR_LEFT", sizeof("STATUSBAR_LEFT"))) hmi_statusbar_left_id = id;
        if (!strncmp(label, "STATUSBAR_RIGHT", sizeof("STATUSBAR_RIGHT"))) hmi_statusbar_right_id = id;
        if (hmi_welcome_capture_enabled() && !strncmp(label, "WELCOME", sizeof("WELCOME"))) hmi_welcome_id = id;
        if (hmi_carousel_test_enabled() && !strncmp(label, "HMI_2115", sizeof("HMI_2115"))) hmi_carousel_id = id;
        if (hmi_trace_enabled()) fprintf(stderr, "NAC_HMI_TRACE register name=%s id=%p\n", label, id);
    }
    /* WHD status-bar registration marker (sidebar milestone). Logged whenever
     * the trace is on; the name/zone is the stock registration string, which
     * for WHD is STATUSBAR_LEFT / STATUSBAR_RIGHT. The registration alone does
     * NOT prove a sidebar is on screen: WINDOW_ATTACH carries the zone and
     * window pointer. */
    if (hmi_trace_enabled()) {
        char label[65];
        hmi_trace_label(name, label);
        if (!strncmp(label, "STATUSBAR_LEFT", sizeof("STATUSBAR_LEFT")) ||
            !strncmp(label, "STATUSBAR_RIGHT", sizeof("STATUSBAR_RIGHT"))) {
            const char *side = !strncmp(label, "STATUSBAR_LEFT", sizeof("STATUSBAR_LEFT")) ? "LW" : "RW";
            fprintf(stderr, "NAC_RT_STATUSBAR_REGISTER side=%s name=%s id=%p\n", side, label, id);
            if (!strncmp(label, "STATUSBAR_LEFT", sizeof("STATUSBAR_LEFT")) && hmi_attach_sidebar == 0)
                hmi_attach_sidebar = 1;
            else if (!strncmp(label, "STATUSBAR_RIGHT", sizeof("STATUSBAR_RIGHT")) && hmi_attach_sidebar == 0)
                hmi_attach_sidebar = 2;
        }
    }
    return id;
}

/* The nav driver must only focus/activate tiles of an on-screen carousel, so
 * clear the hidden flag as soon as the stock state machine asks for the
 * captured screen again. Cheap: only active once the carousel was captured. */
static void hmi_trace_request_show(void *id) {
    if (hmi_carousel_hidden && id && id == hmi_carousel_id) {
        hmi_carousel_hidden = 0;
        fprintf(stderr, "NAC_HMI_TRACE carousel hidden=0 (requestShow)\n");
    }
}

static void hmi_trace_show(void *id) {
    if (!hmi_trace_enabled()) return;
    void (*get_name)(void *, const void *) = dlsym((void *)0, "_ZNK5uifwk7screens8ScreenID7getNameEv");
    void (*dispose_name)(void *) = dlsym((void *)0, "_ZN7QStringD1Ev");
    char label[65] = {0};
    if (id && get_name && dispose_name) {
        void *name = 0;
        get_name(&name, id);
        hmi_trace_label(&name, label);
        dispose_name(&name);
    }
    fprintf(stderr, "NAC_HMI_TRACE requestShow name=%s id=%p\n", label, id);
}

static int hmi_suppress_onoff_popup(void) {
    /* The power/charging services are absent in QEMU, so the stock state
     * machine raises ONOFF_0017_ModuleIsCharging as a full-screen zone-0
     * popup over the menu and takes the zone input priority. In the car this
     * popup is not up during normal menu use. Under the carousel keep-open
     * diagnostic, skip its requestShow so menu clicks route like the car. */
    static signed char cached = -1;
    if (cached < 0) {
        const char *v = getenv("NAC_RT_SUPPRESS_ONOFF");
        cached = (v && v[0] == '1' && !v[1]) ? 1 : 0;
    }
    return cached;
}

static int hmi_screen_name_contains(const void *id, const char *needle) {
    void (*get_name)(void *, const void *) = dlsym((void *)0, "_ZNK5uifwk7screens8ScreenID7getNameEv");
    void (*dispose_name)(void *) = dlsym((void *)0, "_ZN7QStringD1Ev");
    char label[65] = {0};
    if (!id || !get_name || !dispose_name) return 0;
    void *name = 0;
    get_name(&name, id);
    hmi_trace_label(&name, label);
    dispose_name(&name);
    return strstr(label, needle) != 0;
}

static int hmi_is_onoff_popup(const void *id) {
    void (*get_name)(void *, const void *) = dlsym((void *)0, "_ZNK5uifwk7screens8ScreenID7getNameEv");
    void (*dispose_name)(void *) = dlsym((void *)0, "_ZN7QStringD1Ev");
    char label[65] = {0};
    if (!id || !get_name || !dispose_name) return 0;
    void *name = 0;
    get_name(&name, id);
    hmi_trace_label(&name, label);
    dispose_name(&name);
    return strncmp(label, "ONOFF_0017_ModuleIsCharging", sizeof("ONOFF_0017_ModuleIsCharging") - 1) == 0;
}

void _ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDE(void *manager, void *id) {
    void (*real)(void *, void *) = dlsym(NEXT, "_ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDE");
    if (!real) return;
    hmi_trace_request_show(id);
    hmi_trace_show(id);
    if (hmi_screen_name_contains(id, "FORGE_")) hmi_popup_id = id;
    if (hmi_suppress_onoff_popup() && hmi_is_onoff_popup(id)) {
        fprintf(stderr, "NAC_HMI_TRACE requestShow suppressed (ONOFF_0017_ModuleIsCharging, diagnostic)\n");
        return;
    }
    void *previous = hmi_requested_id;
    hmi_requested_id = id;
    real(manager, id);
    hmi_requested_id = previous;
}

void _ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDEj(void *manager, void *id, unsigned token) {
    void (*real)(void *, void *, unsigned) = dlsym(NEXT, "_ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDEj");
    if (!real) return;
    hmi_trace_request_show(id);
    hmi_trace_show(id);
    if (hmi_screen_name_contains(id, "FORGE_")) hmi_popup_id = id;
    if (hmi_suppress_onoff_popup() && hmi_is_onoff_popup(id)) {
        fprintf(stderr, "NAC_HMI_TRACE requestShow suppressed (ONOFF_0017_ModuleIsCharging, diagnostic)\n");
        return;
    }
    void *previous = hmi_requested_id;
    hmi_requested_id = id;
    real(manager, id, token);
    hmi_requested_id = previous;
}

/* Both exports use the ARM scalar return convention. Keep the original r0
 * while recording whether stock zone admission reaches WindowManager. */
/* First entry of a QList<QPair<int, QRect>> as (zone, x, y, w, h).
 * QPair<int, QRect>: int at +0, QRect (x, y, width, height as ints) at +4;
 * the element array starts 8 bytes into the QList Data. Read-only. */
static int hmi_first_zone_area(const void *list, int *zone, int rect[4]) {
    const char *data = list ? *(const char *const *)list : 0;
    if (!data) return 0;
    int begin = *(const int *)(data + 8);
    int end = *(const int *)(data + 12);
    if (begin < 0 || end <= begin || end - begin > 64) return 0;
    const int *entry = (const int *)(data + 16);
    *zone = entry[0];
    rect[0] = entry[1]; rect[1] = entry[2]; rect[2] = entry[3]; rect[3] = entry[4];
    return rect[2] > 0 && rect[3] > 0 ? 1 : 0;
}

#define ZONE_SHOW _ZN5uifwk5zones11ZoneManager4showER10QQuickItemNS0_4ZoneEiRK7QStringbRK5QListI5QPairIS5_5QRectEERKS8_ISA_E
/* Force the stock StatusLineApi group visibility. The stock status-bar QML
 * binds GroupLoader.visibility to StatusLineApi.isTimeGroupVisible /
 * isTemperatureGroupVisible; in the QEMU lane the status-line manager is not
 * driven by the real winston screen manager, so those stay false and the stock
 * clock/temperature group QML never loads. This runs on the GUI thread at the
 * moment the real WHD sidebar attaches, resolves the real stock singleton and
 * calls its two visibility slots. No UI is drawn here. */
static void hmi_force_statusline_visibility(void)
{
    /* Once is not enough: the stock QML creates the clock/temperature Labels
     * asynchronously and their visibility is bound to data availability, so a
     * single call at attach time can land before the labels exist (the item
     * tree shows Label_QMLTYPE_9 children with vis=0). The caller retries a
     * bounded number of times across the first post-attach swaps. */
    static int calls;
    void *lib;
    void *(*instance)(void);
    void *(*get_api)(void);
    void (*time_vis)(void *, int);
    void (*temp_vis)(void *, int);
    void *api;
    if (calls >= 6) return;   /* bounded retries, see the call sites */
    ++calls;
    lib = dlopen("/usr/lib/ovip/HMIInternal/InternalAppApi/libInternalAppApi.so.1.0.0",
                 2 /*RTLD_NOW*/ | 0x100 /*RTLD_GLOBAL*/);
    if (!lib) lib = dlopen("libInternalAppApi.so.1", 2 | 0x100);
    if (!lib) {
        fprintf(stderr, "NAC_RT_STATUSLINE_FORCE state=no_lib\n");
        return;
    }
    instance = dlsym(lib, "_ZN14InternalAppApi8instanceEv");
    get_api = dlsym(lib, "_ZN14InternalAppApi16getStatusLineApiEv");
    time_vis = dlsym(lib, "_ZN13StatusLineApi19sltTimeGroupVisibleEb");
    temp_vis = dlsym(lib, "_ZN13StatusLineApi26sltTemperatureGroupVisibleEb");
    if (instance) instance();
    api = get_api ? get_api() : 0;
    if (!api || !time_vis || !temp_vis) {
        fprintf(stderr, "NAC_RT_STATUSLINE_FORCE state=no_api api=%p time=%p temp=%p\n",
                api, time_vis, temp_vis);
        return;
    }
    time_vis(api, 1);
    temp_vis(api, 1);
    fprintf(stderr, "NAC_RT_STATUSLINE_FORCE api=%p time=1 temp=1\n", api);
}

typedef struct { int ref, alloc, begin, end; void *array[1]; } hmi_qlistdata;
typedef struct { hmi_qlistdata *d; } hmi_qlist;
/* Child tree of one status-line item: the panels paint in the last frame but
 * carry no text, so the question is whether the labels exist as children (and
 * are clipped or unpopulated) or were never created. Best effort with the Qt
 * ABI already used above: class name, geometry, visibility, opacity, and the
 * text of QQuickText children when that accessor is available. */
typedef struct { void *d; } hmi_qstring;
typedef struct { int ref, size, alloc; long offset; } hmi_qstringdata;

static void hmi_qstring_copy(hmi_qstring *str, char *out, unsigned int cap)
{
    const hmi_qstringdata *d = str ? (const hmi_qstringdata *)str->d : 0;
    unsigned int n = d && d->size > 0 ? (unsigned int)d->size : 0, i;
    const unsigned short *chars;
    if (n >= cap) n = cap - 1;
    if (n) {
        chars = (const unsigned short *)((const char *)d + d->offset);
        for (i = 0; i < n; ++i) out[i] = chars[i] < 128 && chars[i] >= 32 ? (char)chars[i] : '?';
    }
    out[n] = 0;
}

static int hmi_dump_item_tree(void *item, const char *tag, int depth, int budget)
{
    void *(*meta_object)(void *) = dlsym((void *)0, "_ZNK7QObject10metaObjectEv");
    const char *(*class_name)(const void *) = dlsym((void *)0, "_ZNK11QMetaObject9classNameEv");
    void (*child_items)(hmi_qlist *, const void *) = dlsym((void *)0, "_ZNK10QQuickItem10childItemsEv");
    void (*destroy_list)(hmi_qlist *) = dlsym((void *)0, "_ZN5QListIP10QQuickItemED1Ev");
    double (*pos_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
    double (*pos_y)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1yEv");
    double (*wid)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
    double (*hei)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
    int (*is_visible)(void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
    double (*opacity)(void *) = dlsym((void *)0, "_ZNK10QQuickItem7opacityEv");
    /* No QQuickText::text() here: it returns QString by value and guessing that
     * ABI from a -nostdlib caller SEGV'd the HMI in layout11. Class, geometry,
     * visibility and opacity are enough to tell "child missing" from "child
     * clipped", and are all plain scalar accessors. */
    const char *cls = "-";
    hmi_qstring (*text_of)(const void *) = 0;
    void (*destroy_text)(hmi_qstring *) = 0;
    char text[80] = "<unread>";
    const char *text_env = getenv("NAC_RT_ITEM_TEXT");
    int want_text = text_env && text_env[0] == '1';
    hmi_qlist list = {0};
    if (!item || depth > 3 || budget <= 0) return budget;
    if (meta_object && class_name) {
        void *meta = meta_object(item);
        if (meta) cls = class_name(meta);
    }
    /* No text read: NAC_RT_ITEM_TEXT=1 SEGV'd the HMI in layout15/15b (crash
     * before the RW sidebar attached, only two QObject nodes dumped), so the
     * QString accessor is not safe from this -nostdlib preload however it is
     * guarded. Visibility is the usable signal: a Label that is laid out with
     * vis=0 means its data binding is false, which is a provider problem. */
    (void)want_text;
    fprintf(stderr, "NAC_RT_ITEM tag=%s depth=%d item=%p class=%s pos=%.0f,%.0f size=%.0fx%.0f "
            "vis=%d opacity=%.2f text=\"%s\"\n",
            tag, depth, item, cls,
            pos_x ? pos_x(item) : -1.0, pos_y ? pos_y(item) : -1.0,
            wid ? wid(item) : -1.0, hei ? hei(item) : -1.0,
            is_visible ? is_visible(item) : -1, opacity ? opacity(item) : -1.0, text);
    budget--;
    if (!child_items || !destroy_list) return budget;
    child_items(&list, item);
    if (list.d) {
        for (int i = list.d->begin; i < list.d->end && budget > 0; ++i)
            budget = hmi_dump_item_tree(list.d->array[i], tag, depth + 1, budget);
    }
    destroy_list(&list);
    return budget;
}

static void hmi_probe_loader(void *obj, const char *side, int depth, int index)
{
    int (*get_visibility)(void *) = dlsym((void *)0, "_ZN11GroupLoader13getVisibilityEv");
    void *(*get_item)(void *) = dlsym((void *)0, "_ZN11GroupLoader7getItemEv");
    void *(*get_group)(void *) = dlsym((void *)0, "_ZNK11GroupLoader8getGroupEv");
    int vis = get_visibility ? get_visibility(obj) : -1;
    void *grp = get_group ? get_group(obj) : 0;
    void *it = get_item ? get_item(obj) : 0;
    void *(*window)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem6windowEv");
    void *(*parent_item)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem10parentItemEv");
    int item_vis = -1;
    double item_op = -1.0;
    double item_w = -1.0, item_h = -1.0;
    double item_x = -1.0, item_y = -1.0, item_z = -1.0;
    double loader_x = -1.0, loader_y = -1.0;
    if (it) {
        int (*is_visible)(void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
        double (*opacity)(void *) = dlsym((void *)0, "_ZNK10QQuickItem7opacityEv");
        double (*width)(void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
        double (*height)(void *) = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
        /* Position is the one thing the 8f run could not answer: a visible,
         * fully opaque, correctly parented row can still sit outside the
         * captured surface. x/y are plain accessors on QQuickItem in this Qt. */
        double (*pos_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
        double (*pos_y)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1yEv");
        double (*pos_z)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1zEv");
        if (is_visible) item_vis = is_visible(it);
        if (opacity) item_op = opacity(it);
        if (width) item_w = width(it);
        if (height) item_h = height(it);
        if (pos_x) item_x = pos_x(it);
        if (pos_y) item_y = pos_y(it);
        if (pos_z) item_z = pos_z(it);
    }
    if (obj) {
        double (*pos_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
        double (*pos_y)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1yEv");
        if (pos_x) loader_x = pos_x(obj);
        if (pos_y) loader_y = pos_y(obj);
    }
    fprintf(stderr, "NAC_RT_GROUP side=%s depth=%d index=%d loader=%p visibility=%d group=%p "
            "item=%p item_vis=%d opacity=%.2f size=%.0fx%.0f parent=%p item_window=%p loader_window=%p "
            "item_pos=%.0f,%.0f item_z=%.0f loader_pos=%.0f,%.0f in_frame=%d\n",
            side, depth, index, obj, vis, grp, it, item_vis, item_op, item_w, item_h,
            it && parent_item ? parent_item(it) : 0, it && window ? window(it) : 0,
            window ? window(obj) : 0,
            item_x, item_y, item_z, loader_x, loader_y,
            (item_x >= 0.0 && item_y >= 0.0 && item_x < 1920.0 && item_y < 720.0) ? 1 : 0);
    /* Only the two required rows, and only when the group dump is on: a full
     * tree for every loader would flood the console. */
    {
        const char *dump = getenv("NAC_RT_ITEM_TREE");
        if (it && dump && !strcmp(dump, "1") && index == 0 && depth <= 2)
            hmi_dump_item_tree(it, side, 0, 40);
    }
}

static void hmi_walk_group_loaders(void *root, const char *side, int depth)
{
    void (*child_items)(hmi_qlist *, const void *) = dlsym((void *)0, "_ZNK10QQuickItem10childItemsEv");
    void (*destroy_list)(hmi_qlist *) = dlsym((void *)0, "_ZN5QListIP10QQuickItemED1Ev");
    void *(*cast)(const void *, void *) = dlsym((void *)0, "_ZNK11QMetaObject4castEP7QObject");
    void *loader_meta = dlsym((void *)0, "_ZN11GroupLoader16staticMetaObjectE");
    hmi_qlist list = {0};
    if (!root || depth > 6 || !child_items || !destroy_list || !cast || !loader_meta) return;
    child_items(&list, root);
    if (!list.d) return;
    for (int i = list.d->begin; i < list.d->end; ++i) {
        void *child = list.d->array[i];
        void *loader = child ? cast(loader_meta, child) : 0;
        if (loader) hmi_probe_loader(loader, side, depth, i - list.d->begin);
        hmi_walk_group_loaders(child, side, depth + 1);
    }
    destroy_list(&list);
}

static void hmi_dump_group_loaders(void *root)
{
    if (root == hmi_sidebar_lw_item) hmi_walk_group_loaders(root, "LW", 0);
    if (root == hmi_sidebar_rw_item) hmi_walk_group_loaders(root, "RW", 0);
}

#define WINDOW_ATTACH _ZN5uifwk5zones13WindowManager6attachEP10QQuickItemP12QQuickWindowRK5QListI5QRectE
#define HMI_STR_(x) #x
#define HMI_STR(x) HMI_STR_(x)
unsigned ZONE_SHOW(void *self, void *item, int zone, int screen, const void *name,
                   _Bool flag, const void *areas, const void *subareas) {
    unsigned (*real)(void *, void *, int, int, const void *, _Bool, const void *, const void *) =
        dlsym(NEXT, HMI_STR(ZONE_SHOW));
    if (!real) return ~0U;
    unsigned result = real(self, item, zone, screen, name, flag, areas, subareas);
    if (hmi_trace_enabled()) fprintf(stderr, "NAC_HMI_TRACE zoneShow item=%p zone=%d result=%u\n", item, zone, result);
    /* The zone's screen areas come from ScreenAreas.ini through the display
     * configuration; ZoneManager::show receives them as QList<QPair<int,QRect>>
     * and hands them to WindowManager::attach. Log them here (read-only) so the
     * full/status/mini-status rectangles of the booted configuration are
     * visible without touching the ScreenManagerConfigurator ABI (whose
     * DisplayStatus layout is not public). */
    if (hmi_trace_enabled()) {
        int first_zone = -1, rect[4];
        if (hmi_first_zone_area(areas, &first_zone, rect))
            fprintf(stderr, "NAC_RT_SCREENAREA zone=%d FULLSCREEN=(%d,%d,%d,%d) screen=%d flag=%d\n",
                    first_zone, rect[0], rect[1], rect[2], rect[3], screen, (int)flag);
        else
            fprintf(stderr, "NAC_RT_SCREENAREA_UNAVAILABLE zone=%d\n", zone);
    }
    return result;
}

/* HMI uses the basic, single GUI-thread Qt Quick render loop. */
/* ---- UiKit ScreenInfo: what display category did the HMI really pick? -------
 * ScreenInfo lives in the UiKit QML plugin, which the engine dlopens into its
 * LOCAL scope, so it is invisible to dlsym(RTLD_DEFAULT). Resolve it through an
 * explicit RTLD_NOLOAD handle and only call read-only getters:
 *   ScreenInfo::instance()              -> static singleton (QScreenInfo*)
 *   ScreenInfo::width()/height()        -> UiKitSettings::screenResolution()
 *   ScreenInfo::displayCategory()       -> DisplayCategory enum int
 * All three are noexcept scalar getters; nothing is written and no local-scope
 * symbol is interposed. If any symbol is missing the hook is skipped. */
static void *hmi_uikit_handle(void) {
    static void *handle;
    static int attempted;
    if (!attempted) {
        attempted = 1;
        handle = dlopen("/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0",
                        1 /*RTLD_LAZY*/ | 4 /*RTLD_NOLOAD*/);
    }
    return handle;
}

static int hmi_log_screen_info(const char *stage) {
    void *handle = hmi_uikit_handle();
    if (!handle) {
        fprintf(stderr, "NAC_RT_SCREENINFO unavailable stage=%s (uikit plugin not loaded)\n", stage);
        return 0;
    }
    void *(*instance)(void) = dlsym(handle, "_ZN10ScreenInfo8instanceEv");
    int (*width)(void *) = dlsym(handle, "_ZNK10ScreenInfo5widthEv");
    int (*height)(void *) = dlsym(handle, "_ZNK10ScreenInfo6heightEv");
    int (*category)(void *) = dlsym(handle, "_ZNK10ScreenInfo15displayCategoryEv");
    if (!instance || !width || !height || !category) {
        fprintf(stderr, "NAC_RT_SCREENINFO unavailable stage=%s (symbols missing)\n", stage);
        return 0;
    }
    void *info = instance();
    if (!info) {
        fprintf(stderr, "NAC_RT_SCREENINFO unavailable stage=%s (no instance)\n", stage);
        return 0;
    }
    int w = width(info), h = height(info), c = category(info);
    fprintf(stderr, "NAC_RT_SCREENINFO stage=%s category=%s(%d) resolution=%dx%d\n",
            stage, hmi_display_category_name(c), c, w, h);
    return 1;
}

static void *hmi_last_rendered;

/* Shared-window status-line mode: the real stock status-bar QML items are
 * reparented into the carousel window (NAC_RT_STATUSBAR_REPARENT=1 plus
 * NAC_RT_STATUSBAR_SHARED_LAYOUT=1). In that mode the carousel window's own
 * scene graph draws the bars and grabWindow() must never run: the sidebar
 * QQuickWindow is left behind (it renders black) and grabbing it from the
 * minimalegl render loop aborts in QOpenGLContext::makeCurrent. The grab lane
 * remains for the old separate-window experiment only. */
static int hmi_shared_statusbar_mode(void)
{
    const char *reparent = getenv("NAC_RT_STATUSBAR_REPARENT");
    const char *shared = getenv("NAC_RT_STATUSBAR_SHARED_LAYOUT");
    return reparent && reparent[0] == '1' && !reparent[1] &&
           shared && shared[0] == '1' && !shared[1];
}

static int hmi_statusbar_grab_allowed(void)
{
    static int announced;
    if (!hmi_shared_statusbar_mode()) return 1;
    if (!announced) {
        announced = 1;
        fprintf(stderr, "NAC_RT_STATUSBAR_GRAB_SKIP reason=shared-window "
                        "note=reparented-qml-rendered-by-carousel\n");
    }
    return 0;
}

/* Secondary QQuickWindow eglSwapBuffers readback is black under minimalegl
 * (the status-bar windows share the main surface pointer in the trace). Qt's
 * own grabWindow() reads the real window scene; store those pixels in the
 * compositor so the stock status-bar QML (groups included) reaches the frame.
 * Called from afterRendering on the GUI thread, bounded to the two sidebar
 * windows. */
static void hmi_grab_one_window(void *window) {
    static int busy;
    typedef struct { void *d; } qimage_t;
    qimage_t img;
    unsigned char *(*bits)(const void *);
    int (*bpl)(const void *), (*qw)(const void *), (*qh)(const void *);
    void (*dtor)(void *);
    void (*grab)(void *, void *);
    if (!window || busy) return;
    fprintf(stderr, "NAC_RT_GRAB_AFTERREND window=%p lw=%p rw=%p\n",
            window, hmi_sidebar_lw_window, hmi_sidebar_rw_window);
    grab = dlsym((void *)0, "_ZN12QQuickWindow10grabWindowEv");
    if (!grab) grab = dlsym((void *)0, "_ZNK12QQuickWindow10grabWindowEv");
    bits = dlsym((void *)0, "_ZNK6QImage4bitsEv");
    bpl = dlsym((void *)0, "_ZNK6QImage12bytesPerLineEv");
    qw = dlsym((void *)0, "_ZNK6QImage5widthEv");
    qh = dlsym((void *)0, "_ZNK6QImage6heightEv");
    dtor = dlsym((void *)0, "_ZN6QImageD1Ev");
    if (!grab || !bits || !bpl || !qw || !qh || !dtor) {
        fprintf(stderr, "NAC_RT_GRAB_MISSING grab=%p bits=%p bpl=%p w=%p h=%p dtor=%p\n",
                grab, bits, bpl, qw, qh, dtor);
        return;
    }
    busy = 1;
    img.d = 0;
    grab(&img, window);
    if (img.d) {
        const unsigned char *px = bits(&img);
        int w = qw(&img), h = qh(&img), stride = bpl(&img);
        if (px && w > 0 && h > 0 && stride >= w * 4) {
            int ok = comp_store_qimage(window, px, w, h, stride);
            if (ok) {
                fprintf(stderr, "NAC_RT_STATUSBAR_GRAB window=%p size=%dx%d stride=%d\n",
                        window, w, h, stride);
                comp_flush_after_grab();
            }
        }
        dtor(&img);
    }
    busy = 0;
}

/* Emulator composition fallback (opt-in NAC_RT_STATUSBAR_REPARENT): the stock
 * status-bar QML items live in their own QQuickWindows, which the minimalegl
 * platform never presents separately from the main surface. Move the real item
 * under the already-rendered carousel window's content item and place it at
 * the factory WHD position. Only the missing winston window placement is
 * supplied; the pixels are the stock QML and the QML/scene graph does the
 * drawing. No stock file or binary is modified. */
static void *hmi_statusbar_content;
static int hmi_statusbar_shared_ready;
static void hmi_reparent_statusbar(void *item, int right) {
    static int done_lw, done_rw;
    void *content;
    void *(*content_item)(void *);
    void (*set_parent)(void *, void *);
    void (*set_x)(void *, double);
    void (*set_y)(void *, double);
    void (*set_z)(void *, double);
    void (*update)(void *);
    void (*window_update)(void *);
    if (!item || !hmi_carousel_window) return;
    if ((right && done_rw) || (!right && done_lw)) return;
    if (!getenv("NAC_RT_STATUSBAR_REPARENT")) return;
    content_item = dlsym((void *)0, "_ZNK12QQuickWindow11contentItemEv");
    set_parent = dlsym((void *)0, "_ZN10QQuickItem13setParentItemEPS_");
    set_x = dlsym((void *)0, "_ZN10QQuickItem4setXEd");
    set_y = dlsym((void *)0, "_ZN10QQuickItem4setYEd");
    set_z = dlsym((void *)0, "_ZN10QQuickItem4setZEd");
    update = dlsym((void *)0, "_ZN10QQuickItem6updateEv");
    window_update = dlsym((void *)0, "_ZN12QQuickWindow6updateEv");
    if (!content_item || !set_parent || !set_x || !set_y || !set_z) {
        fprintf(stderr, "NAC_RT_STATUSBAR_REPARENT_MISSING content=%p parent=%p x=%p y=%p z=%p\n",
                content_item, set_parent, set_x, set_y, set_z);
        return;
    }
    content = content_item(hmi_carousel_window);
    if (!content) {
        fprintf(stderr, "NAC_RT_STATUSBAR_REPARENT_NO_CONTENT window=%p\n",
                hmi_carousel_window);
        return;
    }
    hmi_statusbar_content = content;
    const char *shared = getenv("NAC_RT_STATUSBAR_SHARED_LAYOUT");
    if (shared && !strcmp(shared, "1") && hmi_whd_shared_window != hmi_carousel_window) {
        void *(*parent_item)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem10parentItemEv");
        double (*width)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
        if (hmi_carousel_item_w == 1280 && parent_item && width &&
            parent_item(hmi_carousel_item) == content && width(content) == 1920.0) {
            /* The stock scene keeps its content item at x=-320 (its own
             * centring for a 1280-wide carousel window), and setX() on that
             * anchored item is ignored. So every child we place is offset by
             * -content_x to land on the intended surface coordinate: the
             * carousel at surface 320 and the factory sidebar children at
             * surface 0/1600. */
            {
                double (*pos_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
                hmi_content_x = pos_x ? pos_x(content) : 0.0;
            }
            /* No offset here: the stock scene keeps the carousel at surface 0 by
             * shifting its content by -carousel_x (measured: carousel 320 ->
             * content -320; carousel 640 -> content -640), so compensating in
             * content coordinates just moves the target with us. */
            set_x(hmi_carousel_item, 320.0);
            hmi_whd_shared_window = hmi_carousel_window;
            {
                /* Log what the carousel actually is after the move: a capture
                 * showing tiles at x=0..320 means the item is still at 0 in the
                 * surface, however the marker reads. */
                double (*pos_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
                double (*pos_y)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1yEv");
                double (*wid)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
                double (*hei)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
                fprintf(stderr, "NAC_RT_STATUSBAR_SHARED_LAYOUT window=%p carousel_x=320 "
                        "carousel_pos=%.0f,%.0f carousel_size=%.0fx%.0f "
                        "content_pos=%.0f,%.0f content_size=%.0fx%.0f\n",
                        hmi_whd_shared_window,
                        pos_x ? pos_x(hmi_carousel_item) : -1.0,
                        pos_y ? pos_y(hmi_carousel_item) : -1.0,
                        wid ? wid(hmi_carousel_item) : -1.0,
                        hei ? hei(hmi_carousel_item) : -1.0,
                        pos_x ? pos_x(content) : -1.0,
                        pos_y ? pos_y(content) : -1.0,
                        wid ? wid(content) : -1.0,
                        hei ? hei(content) : -1.0);
            }
        } else {
            fprintf(stderr, "NAC_RT_STATUSBAR_SHARED_LAYOUT state=unsupported carousel_width=%d\n",
                    hmi_carousel_item_w);
        }
    }
    set_parent(item, content);
    set_x(item, right ? 1600.0 : 0.0);
    set_y(item, 0.0);
    set_z(item, 1000.0);
    if (update) update(item);
    /* The carousel window is idle by the time the status bars attach; without
     * an explicit window update the main loop never renders the reparented QML
     * and the stream has no post-attach frame (w6-statusline-reparent-stock1
     * stopped at seq6 with surfaces=1). */
    if (window_update) window_update(hmi_carousel_window);
    if (right) done_rw = 1; else done_lw = 1;
    if (done_lw && done_rw) hmi_statusbar_shared_ready = 1;
    fprintf(stderr, "NAC_RT_STATUSBAR_REPARENT side=%s item=%p parent=%p\n",
            right ? "RW" : "LW", item, content);
}

/* Keep the reparented status QML in the shared carousel window and keep that
 * window rendering, without ever calling grabWindow(). The stock screen
 * manager may detach or hide the sidebar roots after they attach (measured:
 * both group items report window=(nil) once the broker's status-line calls
 * run). Re-setting the same visual parent and asking the window for a repaint
 * is the same placement-only shim as the initial reparent; no pixel is drawn
 * here. Called from the GUI-thread event-loop heartbeat and from the carousel
 * afterRendering, bounded. */
static void hmi_statusbar_shared_tick(void)
{
    static unsigned int ticks, repairs;
    void *items[2];
    const char *sides[2];
    int i;
    void *(*item_window)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem6windowEv");
    void *(*parent_item)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem10parentItemEv");
    int (*is_visible)(void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
    void (*set_parent)(void *, void *) = dlsym((void *)0, "_ZN10QQuickItem13setParentItemEPS_");
    void (*set_x)(void *, double) = dlsym((void *)0, "_ZN10QQuickItem4setXEd");
    void (*set_y)(void *, double) = dlsym((void *)0, "_ZN10QQuickItem4setYEd");
    void (*set_z)(void *, double) = dlsym((void *)0, "_ZN10QQuickItem4setZEd");
    void (*update)(void *) = dlsym((void *)0, "_ZN10QQuickItem6updateEv");
    void (*window_update)(void *) = dlsym((void *)0, "_ZN12QQuickWindow6updateEv");
    if (!hmi_shared_statusbar_mode() || !hmi_statusbar_shared_ready) return;
    if (!hmi_statusbar_content || !hmi_carousel_window) return;
    if (hmi_whd_shared_window != hmi_carousel_window) return;
    if (ticks >= 300) return;
    ++ticks;
    if (ticks == 1) {
        fprintf(stderr, "NAC_RT_STATUSBAR_SHARED_KICK begin window=%p content=%p\n",
                hmi_carousel_window, hmi_statusbar_content);
    }
    items[0] = hmi_sidebar_lw_item;
    items[1] = hmi_sidebar_rw_item;
    sides[0] = "LW";
    sides[1] = "RW";
    for (i = 0; i < 2; ++i) {
        void *item = items[i];
        void *win, *parent;
        int vis;
        if (!item || !set_parent || !set_x || !set_y) continue;
        win = item_window ? item_window(item) : 0;
        parent = parent_item ? parent_item(item) : 0;
        vis = is_visible ? is_visible(item) : 1;
        if (parent == hmi_statusbar_content && win == hmi_whd_shared_window)
            continue;
        if (!vis || repairs >= 24) continue;
        set_parent(item, hmi_statusbar_content);
        set_x(item, i ? 1600.0 : 0.0);
        set_y(item, 0.0);
        if (set_z) set_z(item, 1000.0);
        if (update) update(item);
        ++repairs;
        fprintf(stderr, "NAC_RT_STATUSBAR_REPARENT side=%s item=%p parent=%p "
                        "again=1 old_window=%p old_parent=%p repairs=%u\n",
                sides[i], item, hmi_statusbar_content, win, parent, repairs);
    }
    if (ticks <= 3 || (ticks % 60) == 0) {
        fprintf(stderr, "NAC_RT_STATUSBAR_SHARED_KICK tick=%u lw_win=%p rw_win=%p "
                        "content=%p window=%p repairs=%u\n",
                ticks,
                (item_window && hmi_sidebar_lw_item) ? item_window(hmi_sidebar_lw_item) : 0,
                (item_window && hmi_sidebar_rw_item) ? item_window(hmi_sidebar_rw_item) : 0,
                hmi_statusbar_content, hmi_carousel_window, repairs);
    }
    if (window_update) window_update(hmi_carousel_window);
}

/* afterRendering only reaches us for windows the stock render loop drives; in
 * the stock lane that is the main HMI window, not the two sidebar windows.
 * After they attach, grab both of them from the main window's render pass so
 * the compositor receives their real QML pixels. */
static void hmi_grab_sidebar_window(void *window) {
    static int passes;
    if (!hmi_statusbar_grab_allowed()) return;
    if (!window) return;
    if (window == hmi_sidebar_lw_window || window == hmi_sidebar_rw_window) {
        hmi_grab_one_window(window);
        return;
    }
    if (!hmi_sidebar_lw_window && !hmi_sidebar_rw_window) return;
    if (passes >= 80) return;
    ++passes;
    if (hmi_sidebar_lw_window) hmi_grab_one_window(hmi_sidebar_lw_window);
    if (hmi_sidebar_rw_window) hmi_grab_one_window(hmi_sidebar_rw_window);
}

/* The minimalegl platform reuses one EGL surface for every QQuickWindow, so
 * the sidebar windows never get an afterRendering pass of their own. Grab them
 * from the swap hook (GUI thread, right after a real swap) so their QML scene
 * reaches the compositor. Bounded; grabWindow renders the window offscreen. */
static void hmi_grab_statusbars(void) {
    static int attempts;
    if (!hmi_statusbar_grab_allowed()) return;
    if (!hmi_sidebar_lw_window && !hmi_sidebar_rw_window) return;
    if (attempts >= 20) return;
    ++attempts;
    if (hmi_sidebar_lw_window) hmi_grab_one_window(hmi_sidebar_lw_window);
    if (hmi_sidebar_rw_window) hmi_grab_one_window(hmi_sidebar_rw_window);
}

/* --- TimeGroup availability probe (NAC_RT_TIMEGROUP_PROBE=1) --------------
 * layout19 proved the name is owned and the DateTime status valid before the HMI
 * starts, yet the labels stay vis=0. The open question is inside TimeGroup: does
 * the status slot run, is the client-valid byte stuck at 0, and does the
 * availability byte flip while QML stays invisible.
 *
 * Only the three void-returning members are interposed. TimeGroup::getTime is
 * deliberately not interposed: its return value is built on the stack (the
 * prologue at 0x79fc keeps r0 as `this` and never uses r1 as an sret pointer), so
 * a guessed return type would corrupt the caller - the same class of mistake that
 * SEGV'd the HMI in layout15. The instance captured from the status slot is
 * sampled instead, which answers the byte questions without touching any ABI.
 * Scalar access only; inert unless the env is exactly "1". */
static void *hmi_timegroup_self;
static int hmi_timegroup_probe_on(void)
{
    const char *v = getenv("NAC_RT_TIMEGROUP_PROBE");
    return v && v[0] == '1' && !v[1];
}

static void hmi_timegroup_bytes(const char *step, void *self)
{
    const unsigned char *p = (const unsigned char *)self;
    if (!hmi_timegroup_probe_on()) return;
    fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=%s self=%p avail=%u valid=%u\n",
            step, self, p ? (unsigned)p[0x44] : 0u, p ? (unsigned)p[0x45] : 0u);
}

/* getInterface + connect probe. sltReconnectToDateTimeService (0x7638) calls
 * GenericServiceClient::getInterface at 0x7660 and then wires four connects at
 * 0x7744/0x7774/0x77a4/0x77d4. Logging the returned interface pointer and each
 * connect result says whether the DateTime client exists at all and whether the
 * status signal was actually wired - the open question from layout20, where the
 * status slot was never entered. Opt-in, scalar only, no QString. */
static int hmi_tg_in_reconnect;
static const char *hmi_tg_resolve_src;

/* The internal group plugin is dlopen'd RTLD_LOCAL, so RTLD_NEXT from this
 * preload does not see its symbols: the first version resolved NULL and its
 * wrapper then swallowed the call (reconnect_entry/exit with no work between,
 * and neither getInterface nor connect observed inside). Resolve through the
 * already-loaded handle instead, and record which source worked so a run can
 * tell "symbol not callable" from "call never made". */
static void *hmi_tg_real(const char *sym, void *self_fn)
{
    void *fn = dlsym((void *)-1, sym);
    if (fn && fn != self_fn) { hmi_tg_resolve_src = "next"; return fn; }
    fn = dlsym((void *)0, sym);
    /* RTLD_DEFAULT reaches this preload first, so the wrapper itself comes back
     * here; calling that is infinite recursion (layout22 hung the HMI in
     * reconnect_entry until it died). Never hand back our own address. */
    if (fn && fn != self_fn) { hmi_tg_resolve_src = "default"; return fn; }
    {
        void *h = dlopen("/usr/lib/ovip/GroupsPlugins/libInternalApplicationGroupPlugin.so",
                         1 /*RTLD_LAZY*/ | 4 /*RTLD_NOLOAD*/);
        if (h) {
            fn = dlsym(h, sym);
            if (fn && fn != self_fn) { hmi_tg_resolve_src = "plugin"; return fn; }
        }
    }
    hmi_tg_resolve_src = "none";
    return 0;
}


void *tg_get_interface(void *self) __asm__("_ZN20GenericServiceClient12getInterfaceEv");

void *tg_get_interface(void *self)
{
    static void *(*real)(void *);
    void *ret;
    if (!real) real = (void *(*)(void *))hmi_tg_real(
        "_ZN20GenericServiceClient12getInterfaceEv", (void *)tg_get_interface);
    ret = real ? real(self) : 0;
    /* getInterface is generic: log it only inside the reconnect call, or one run
     * buries its evidence in ~1000 identical lines. */
    if (hmi_timegroup_probe_on() && hmi_tg_in_reconnect)
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=getinterface self=%p ret=%p\n",
                self, ret);
    return ret;
}

/* QObject::connect is deliberately NOT interposed. QMetaObject::Connection is a
 * non-trivial return type, so the real function returns through a hidden sret
 * pointer; a void* wrapper shifted every argument (layout22b logged binary
 * "signal" strings and ret == sender) and could corrupt the connections it was
 * supposed to observe. The four connect attempts inside the reconnect call are
 * established statically at 0x77a4/0x77d4 anyway. */

void tg_status_updated(void *self, int status)
    __asm__("_ZN9TimeGroup24sltDateTimeStatusUpdatedEN3afw8datetime7EStatusE");
void tg_reconnect(void *self)
    __asm__("_ZN9TimeGroup29sltReconnectToDateTimeServiceEv");
void tg_availability(void *self)
    __asm__("_ZN9TimeGroup26sgnTimeAvailabilityChangedEv");

void tg_status_updated(void *self, int status)
{
    void (*real)(void *, int) = (void (*)(void *, int))hmi_tg_real(
        "_ZN9TimeGroup24sltDateTimeStatusUpdatedEN3afw8datetime7EStatusE",
        (void *)tg_status_updated);
    if (hmi_timegroup_probe_on()) {
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=status_updated_entry status=%d self=%p\n",
                status, self);
        hmi_timegroup_self = self;
    }
    if (real) real(self, status);
    hmi_timegroup_bytes("status_updated_exit", self);
}

void tg_reconnect(void *self)
{
    void (*real)(void *) = (void (*)(void *))hmi_tg_real(
        "_ZN9TimeGroup29sltReconnectToDateTimeServiceEv", (void *)tg_reconnect);
    if (hmi_timegroup_probe_on()) {
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=reconnect_entry self=%p\n", self);
        hmi_timegroup_self = self;
    }
    if (hmi_tg_in_reconnect) return;   /* re-entered through our own wrapper */
    hmi_tg_in_reconnect = 1;
    if (real) real(self);
    else if (hmi_timegroup_probe_on())
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=reconnect_real_missing source=%s\n",
                hmi_tg_resolve_src ? hmi_tg_resolve_src : "-");
    hmi_tg_in_reconnect = 0;
    hmi_timegroup_bytes("reconnect_exit", self);
}

void tg_availability(void *self)
{
    void (*real)(void *) = (void (*)(void *))hmi_tg_real(
        "_ZN9TimeGroup26sgnTimeAvailabilityChangedEv", (void *)tg_availability);
    if (hmi_timegroup_probe_on())
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=availability_signal self=%p\n", self);
    if (real) real(self);
}

/* All four DateTimeService business signals refresh TimeGroup through
 * TimeGroup::getTime(), which is a PULL (IDateTimeService getters + ASN system
 * time). Logging the avail/valid bytes after each slot therefore separates
 * "signal never reached the client" from "reached, but the pull is gated".
 * Every wrapper is (this[, int]) -> void; no return value is touched. */
void tg_system_time(void *self)
    __asm__("_ZN9TimeGroup20sltSystemTimeChangedEv");
void tg_time_format(void *self, int fmt)
    __asm__("_ZN9TimeGroup21sltTimeFormatReceivedEN3afw8datetime11ETimeFormatE");
void tg_display_type(void *self, int dt)
    __asm__("_ZN9TimeGroup21sltDisplayTypeUpdatedEN3afw8datetime12EDisplayTypeE");

void tg_system_time(void *self)
{
    void (*real)(void *) = (void (*)(void *))hmi_tg_real(
        "_ZN9TimeGroup20sltSystemTimeChangedEv", (void *)tg_system_time);
    if (hmi_timegroup_probe_on()) {
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=system_time_entry self=%p\n", self);
        hmi_timegroup_self = self;
    }
    if (real) real(self);
    hmi_timegroup_bytes("system_time_exit", self);
}

void tg_time_format(void *self, int fmt)
{
    void (*real)(void *, int) = (void (*)(void *, int))hmi_tg_real(
        "_ZN9TimeGroup21sltTimeFormatReceivedEN3afw8datetime11ETimeFormatE",
        (void *)tg_time_format);
    if (hmi_timegroup_probe_on()) {
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=time_format_entry fmt=%d self=%p\n",
                fmt, self);
        hmi_timegroup_self = self;
    }
    if (real) real(self, fmt);
    hmi_timegroup_bytes("time_format_exit", self);
}

void tg_display_type(void *self, int dt)
{
    void (*real)(void *, int) = (void (*)(void *, int))hmi_tg_real(
        "_ZN9TimeGroup21sltDisplayTypeUpdatedEN3afw8datetime12EDisplayTypeE",
        (void *)tg_display_type);
    if (hmi_timegroup_probe_on()) {
        fprintf(stderr, "NAC_RT_TIMEGROUP_PROBE step=display_type_entry value=%d self=%p\n",
                dt, self);
        hmi_timegroup_self = self;
    }
    if (real) real(self, dt);
    hmi_timegroup_bytes("display_type_exit", self);
}

/* --- status-line data-gate markers (read-only) ----------------------------
 * uifwk::InternalAppImpl::isDateTimeDisp() reads SettingsSharedMemory; the
 * temperature side reads getExtTemperatureConfig(). Both symbols are exported
 * by libHmiCommon and reached through the HMI's PLT, so wrapping them logs the
 * exact value the shipped HMI obtained. The wrappers are pure pass-through and
 * scalar; they never draw or alter a pixel. */
char hmi_settings_get_datetime_disp(const void *self)
    __asm__("_ZNK20SettingsSharedMemory15getDateTimeDispEv");
int hmi_settings_get_ext_temperature_config(void *self)
    __asm__("_ZN20SettingsSharedMemory23getExtTemperatureConfigEv");

char hmi_settings_get_datetime_disp(const void *self)
{
    char (*real)(const void *) = dlsym(NEXT,
        "_ZNK20SettingsSharedMemory15getDateTimeDispEv");
    char value = real ? real(self) : 0;
    static int last = -1;
    int now = value ? 1 : 0;
    if (now != last) {
        last = now;
        fprintf(stderr, "SettingsSharedMemory::getDateTimeDisp : %s\n",
                now ? "TRUE" : "FALSE");
    }
    return value;
}

int hmi_settings_get_ext_temperature_config(void *self)
{
    /* Non-const member: `this` is the first argument. Passing no argument here
     * crashed the HMI inside the real getter (r0 was garbage) in the first
     * shared-window run; keep the wrapper ABI exact and test it offline. */
    int (*real)(void *) = dlsym(NEXT,
        "_ZN20SettingsSharedMemory23getExtTemperatureConfigEv");
    int value = real ? real(self) : 0;
    static int last = -2;
    if (value != last) {
        last = value;
        fprintf(stderr, "SettingsSharedMemory::getExtTemperatureConfig : %d\n",
                value);
    }
    return value;
}

/* --- TemperatureGroup availability probe (NAC_RT_TEMPGROUP_PROBE=1) -------
 * The counterpart of the clock probe. TemperatureGroup has no byte sampler in
 * the current guest; these wrappers log the real availability event and the
 * real temperature value the shipped group receives. `avail` is the group's
 * own ExtTempAvailability==AVAILABLE(2) input; `valid` additionally requires a
 * plausible temperature value to have arrived. Scalar ABI only; inert unless
 * the env is exactly "1". */
static int hmi_temp_probe_on(void)
{
    const char *v = getenv("NAC_RT_TEMPGROUP_PROBE");
    return v && v[0] == '1' && !v[1];
}

static int hmi_temp_value_seen;
static int hmi_temp_last_value = -1000;

void hmi_temp_availability(void *self, int availability)
    __asm__("_ZN16TemperatureGroup36sltExtTemperatureAvailabilityChangedEN6MyEnum19ExtTempAvailabilityE");
void hmi_temp_changed(void *self, int value)
    __asm__("_ZN16TemperatureGroup24sltExtTemperatureChangedEi");
char hmi_temp_get_availability(void *self)
    __asm__("_ZN16TemperatureGroup26getTemperatureAvailabilityEv");

void hmi_temp_availability(void *self, int availability)
{
    void (*real)(void *, int) = (void (*)(void *, int))hmi_tg_real(
        "_ZN16TemperatureGroup36sltExtTemperatureAvailabilityChangedEN6MyEnum19ExtTempAvailabilityE",
        (void *)hmi_temp_availability);
    if (real) real(self, availability);
    if (hmi_temp_probe_on()) {
        int avail = availability == 2;
        int valid = avail && hmi_temp_value_seen;
        fprintf(stderr, "NAC_RT_TEMPGROUP_PROBE step=availability_exit self=%p "
                        "avail=%d valid=%d enum=%d temp=%d\n",
                self, avail, valid, availability, hmi_temp_last_value);
    }
}

void hmi_temp_changed(void *self, int value)
{
    void (*real)(void *, int) = (void (*)(void *, int))hmi_tg_real(
        "_ZN16TemperatureGroup24sltExtTemperatureChangedEi",
        (void *)hmi_temp_changed);
    if (real) real(self, value);
    hmi_temp_value_seen = value > -100 && value < 1000;
    hmi_temp_last_value = value;
    if (hmi_temp_probe_on()) {
        fprintf(stderr, "NAC_RT_TEMPGROUP_PROBE step=temperature_exit self=%p "
                        "avail=1 valid=%d value=%d\n",
                self, hmi_temp_value_seen, value);
    }
}

char hmi_temp_get_availability(void *self)
{
    char (*real)(void *) = (char (*)(void *))hmi_tg_real(
        "_ZN16TemperatureGroup26getTemperatureAvailabilityEv",
        (void *)hmi_temp_get_availability);
    char value = real ? real(self) : 0;
    if (hmi_temp_probe_on()) {
        int avail = value ? 1 : 0;
        int valid = avail && hmi_temp_value_seen;
        fprintf(stderr, "NAC_RT_TEMPGROUP_PROBE step=availability_getter self=%p "
                        "avail=%d valid=%d temp=%d\n",
                self, avail, valid, hmi_temp_last_value);
    }
    return value;
}

void _ZN12QQuickWindow14afterRenderingEv(void *window) {
    void (*real)(void *) = dlsym(NEXT, "_ZN12QQuickWindow14afterRenderingEv");
    if (!real) return;
    if (hmi_trace_enabled() || hmi_welcome_capture_enabled() || hmi_carousel_test_enabled()) hmi_last_rendered = window;
    real(window);
    if (getenv("NAC_RT_GRAB_STATUSLINE") && hmi_statusbar_grab_allowed())
        hmi_grab_sidebar_window(window);
    /* First real render: the screen manager has resolved ScreenInfo by now, so
     * record the display category it actually chose for this boot. */
    if (hmi_trace_enabled()) {
        static int noticed;
        if (!noticed) { noticed = 1; hmi_log_screen_info("firstRender"); }
    }
    /* The GroupLoaders are created asynchronously after the sidebar item
     * attaches; keep a bounded post-attach dump so a witness can see the real
     * group pointer / visibility / item instead of guessing from pixels. */
    /* TimeGroup byte sampler: answers whether avail/valid ever leave 0 while
     * the QML stays invisible. Cheap, throttled, opt-in. */
    if (hmi_timegroup_self) {
        static int tg_tick;
        if (++tg_tick % 15 == 0 && tg_tick <= 300)
            hmi_timegroup_bytes("render_tick", hmi_timegroup_self);
    }
    /* Late labels: re-send the status-line visibility signal for a few frames
     * after attach so asynchronously created clock/temperature Labels can pick
     * it up (their visibility is bound to provider availability). */
    if (hmi_sidebar_lw_item && hmi_sidebar_rw_item && hmi_trace_enabled()) {
        static int force_tick;
        if (++force_tick % 12 == 0 && force_tick <= 96)
            hmi_force_statusline_visibility();
    }
    if (getenv("NAC_RT_GROUP_DUMP") && (hmi_sidebar_lw_item || hmi_sidebar_rw_item) && hmi_trace_enabled()) {
        static int dump_tick;
        if (++dump_tick % 20 == 0 && dump_tick <= 400) {
            fprintf(stderr, "NAC_RT_GROUP_DUMP tick=%d lw=%p rw=%p\n",
                    dump_tick, hmi_sidebar_lw_item, hmi_sidebar_rw_item);
            if (hmi_sidebar_lw_item) hmi_dump_group_loaders(hmi_sidebar_lw_item);
            if (hmi_sidebar_rw_item) hmi_dump_group_loaders(hmi_sidebar_rw_item);
        }
    }
    if (hmi_carousel_test_enabled() && hmi_main && !hmi_carousel_scheduled) {
        void (*single_shot)(int, const void *, const char *) = dlsym((void *)0,
            "_ZN6QTimer10singleShotEiPK7QObjectPKc");
        if (single_shot) {
            hmi_carousel_scheduled = 1;
            fprintf(stderr, "NAC_HMI_TRACE schedule stock carousel\n");
            single_shot(5000, (char *)hmi_main + 0x15c, "1openCarousel()");
        }
    }
}

static void trace_swap(void *surface, const unsigned char *rgba, int w, int h) {
    if (!hmi_trace_enabled()) return;
    static unsigned swaps;
    if (swaps++ < 24) {
        unsigned max = 0, nonblack = 0;
        for (unsigned i = 0; i < (unsigned)w * (unsigned)h * 4u; i += 4) {
            unsigned p = rgba[i] | rgba[i+1] | rgba[i+2];
            if (p) ++nonblack;
            if (p > max) max = p;
        }
        fprintf(stderr, "NAC_HMI_TRACE render window=%p surface=%p %dx%d nonblack=%u rgb_or_max=%u\n",
                hmi_last_rendered, surface, w, h, nonblack, max);
    }
    /* Post-attach GroupLoader diagnosis: sidebar windows can swap again when
     * their groups become visible, so dump the real QML item tree here too
     * (GUI thread, bounded). */
    if (getenv("NAC_RT_GROUP_DUMP") && (hmi_sidebar_lw_item || hmi_sidebar_rw_item) && swaps <= 60 && (swaps % 2) == 0) {
        fprintf(stderr, "NAC_RT_GROUP_DUMP swap=%u lw=%p rw=%p\n",
                swaps, hmi_sidebar_lw_item, hmi_sidebar_rw_item);
        if (hmi_sidebar_lw_item) hmi_dump_group_loaders(hmi_sidebar_lw_item);
        if (hmi_sidebar_rw_item) hmi_dump_group_loaders(hmi_sidebar_rw_item);
    }
    hmi_last_rendered = 0;
}

static void trace_item(void *item, void *window, const char *stage) {
    _Bool (*visible)(void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
    double (*opacity)(void *) = dlsym((void *)0, "_ZNK10QQuickItem7opacityEv");
    double (*width)(void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
    double (*height)(void *) = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
    void *(*parent)(void *) = dlsym((void *)0, "_ZNK10QQuickItem10parentItemEv");
    _Bool (*exposed)(void *) = dlsym((void *)0, "_ZNK7QWindow9isExposedEv");
    if (item && window && visible && opacity && width && height && parent && exposed) {
        fprintf(stderr, "NAC_HMI_TRACE %s item=%p parent=%p window=%p visible=%d opacity=%.3f size=%.1fx%.1f exposed=%d\n",
                stage, item, parent(item), window, visible(item), opacity(item), width(item), height(item), exposed(window));
    }
}

unsigned WINDOW_ATTACH(void *self, void *item, void *window, const void *rectangles) {
    unsigned (*real)(void *, void *, void *, const void *) = dlsym(NEXT, HMI_STR(WINDOW_ATTACH));
    if (!real) return ~0U;
    if (hmi_trace_enabled()) fprintf(stderr, "NAC_HMI_TRACE attach item=%p window=%p\n", item, window);
    if (hmi_trace_enabled() && rectangles) {
        /* QList<QRect> (the stock placement rectangles for this attach): the
         * QList element range is at Data+8/+12 (element units), array at +16,
         * QRect is four ints (x1,y1,x2,y2). Read-only diagnostic: this is the
         * geometry the missing window manager was supposed to apply. */
        char *data = *(char **)rectangles;
        int begin = 0, end = 0;
        if (data) { begin = *(int *)(data + 8); end = *(int *)(data + 12); }
        if (data && begin >= 0 && end >= begin && end - begin <= 8) {
            char buf[256];
            int used = snprintf(buf, sizeof(buf), "NAC_RT_WM_ATTACH_RECTS count=%d", end - begin);
            for (int i = begin; i < end && used > 0 && used < (int)sizeof(buf) - 40; ++i) {
                /* QList<T> stores T* for sizeof(T) > sizeof(void*) (ARM32), so
                 * the array entry at Data+16+i*4 is a QRect*; QRect is
                 * x1,y1,x2,y2. */
                const int *r = *(const int *const *)(data + 16 + i * (int)sizeof(void *));
                if (!r) continue;
                used += snprintf(buf + used, sizeof(buf) - used, " r%d=%d,%d..%d,%d",
                                 i - begin, r[0], r[1], r[2], r[3]);
            }
            fprintf(stderr, "%s\n", buf);
        }
    }
    unsigned result = real(self, item, window, rectangles);
    if (hmi_welcome_capture_enabled() && hmi_welcome_id && hmi_requested_id == hmi_welcome_id) {
        hmi_welcome_window = window;
        fprintf(stderr, "NAC_HMI_TRACE welcome_capture_window=%p\n", window);
    }
    if (hmi_popup_id && hmi_requested_id == hmi_popup_id) {
        hmi_popup_window = window;
        fprintf(stderr, "NAC_HMI_TRACE popup_capture_window=%p id=%p\n", window, hmi_popup_id);
    }
    if (hmi_carousel_test_enabled() && hmi_carousel_id && hmi_requested_id == hmi_carousel_id) {
        hmi_carousel_window = window;
        hmi_carousel_item = item;
        /* Attaching is the stock "this screen is being shown" moment. */
        hmi_carousel_hidden = 0;
        hmi_carousel_mouse_seen = -1;
        hmi_refresh_item_size();
        fprintf(stderr, "NAC_HMI_TRACE carousel_capture_window=%p item=%p size=%dx%d\n",
                window, item, hmi_carousel_item_w, hmi_carousel_item_h);
    }
    if (hmi_trace_enabled()) trace_item(item, window, "attached");
    if (hmi_trace_enabled()) {
        int rect[4];
        if (hmi_window_rect(window, rect))
            fprintf(stderr, "NAC_RT_WM_WINDOW window=%p rect=%d,%d %dx%d\n",
                    window, rect[0], rect[1], rect[2], rect[3]);
    }
    /* Real status-bar screens attach their 320x720 LWHDScreenUILogicZ5 /
     * RWHDScreenUILogicZ5 items to their own windows. Detect them by their
     * real QMetaObject class (never by registration order, which the welcome
     * image used to steal) so the marker is exact. */
    if (hmi_trace_enabled()) {
        const char *cls = hmi_item_class_name(item);
        if (hmi_class_is_whd_sidebar(cls)) {
            const char *side = strstr(cls, "RW") ? "RW" : "LW";
            fprintf(stderr, "NAC_RT_STATUSBAR_ATTACH side=%s class=%s item=%p window=%p\n",
                    side, cls, item, window);
            if (!strcmp(side, "LW")) {
                hmi_screen_kinds[0].seen_attach = 1;
                hmi_sidebar_lw_window = window;
                hmi_sidebar_lw_item = item;
                hmi_reparent_statusbar(item, 0);
                if (getenv("NAC_RT_GROUP_DUMP")) hmi_dump_group_loaders(item);
            } else {
                hmi_screen_kinds[1].seen_attach = 1;
                hmi_sidebar_rw_window = window;
                hmi_sidebar_rw_item = item;
                hmi_force_statusline_visibility();
                hmi_reparent_statusbar(item, 1);
                if (getenv("NAC_RT_GROUP_DUMP")) hmi_dump_group_loaders(item);
            }
            hmi_attach_sidebar = 0;
        }
    }
    if (hmi_trace_enabled() && hmi_attach_sidebar) {
        /* The registration marker fires early (ScreenManager::registerScreen),
         * the attach much later; the stock code may attach any item in between.
         * Only an item whose real class belongs to the WHD sidebar family is
         * reported as a status-bar attachment - a plain attach is explicitly
         * reported as a mismatch so the marker can never overclaim. */
        const char *cls = hmi_item_class_name(item);
        if (hmi_class_is_whd_sidebar(cls)) {
            fprintf(stderr, "NAC_RT_STATUSBAR_ATTACH side=%s class=%s item=%p window=%p\n",
                    hmi_attach_sidebar == 1 ? "LW" : "RW", cls, item, window);
            if (hmi_attach_sidebar == 1) hmi_screen_kinds[0].seen_attach = 1;
            else hmi_screen_kinds[1].seen_attach = 1;
        } else {
            fprintf(stderr, "NAC_RT_STATUSBAR_ATTACH_MISMATCH side=%s class=%s item=%p window=%p\n",
                    hmi_attach_sidebar == 1 ? "LW" : "RW", cls ? cls : "?", item, window);
        }
        hmi_attach_sidebar = 0;
    }
    return result;
}
#undef HMI_STR
#undef HMI_STR_
#undef ZONE_SHOW
#undef WINDOW_ATTACH

/* Native applicationChanged witness. The QML onClicked path dispatches through
 * the metacall switch inside libHMIInternalApplication, so the exported body
 * symbol is not interposable. But the body first logs the literal
 * "void CCarouselHandler::applicationChanged(int)" (link-time vaddr
 * 0x37937230, wave-4 44.07.33.32) through QString::fromUtf8_helper, which the
 * library imports through the PLT. Filtering on that exact runtime address
 * proves the stock applicationChanged body ran, without touching its ABI. */
static void *hmi_literal_bias;
static int hmi_literal_bias_done;
static signed char hmi_carousel_test_cached = -1;

static int hmi_applicationChanged_literal(const char *utf8) {
    if (hmi_carousel_test_cached < 0)
        hmi_carousel_test_cached = hmi_carousel_test_enabled() ? 1 : 0;
    if (!hmi_carousel_test_cached || !utf8) return 0;
    if (!hmi_literal_bias_done) {
        hmi_literal_bias_done = 1;
        /* Anchor on a symbol we do NOT interpose; openCarousel is hooked here,
         * so dlsym would return this preload's pass-through instead. */
        void *symbol = dlsym((void *)0, "_ZN16CCarouselHandler18applicationChangedEi");
        if (!symbol) { hmi_carousel_test_cached = 0; return 0; }
        hmi_literal_bias = (char *)symbol - 0x3790d860; /* applicationChanged vaddr */
        fprintf(stderr, "NAC_RT_UTF8BIAS symbol=%p bias=%p literal=%p\n",
                symbol, hmi_literal_bias, (char *)hmi_literal_bias + 0x37937230);
    }
    if (utf8 == (char *)hmi_literal_bias + 0x37937230) {
        /* Counted, so the nav driver can prove that focus+activation really
         * reached the stock onClicked handler. The legacy marker text is kept
         * verbatim (witnesses match on the prefix) and the running count is
         * appended. */
        unsigned int count = __sync_add_and_fetch(&hmi_application_changed_count, 1);
        fprintf(stderr, "NAC_HMI_TRACE applicationChanged native body reached count=%u\n", count);
        return 1;
    }
    return 0;
}

/* QString QString::fromUtf8_helper(const char*, int) — sret r0, str r1, size r2.
 * A hot path: the real function pointer and the env test are both cached. */
void *_ZN7QString15fromUtf8_helperEPKci(void *result, const char *utf8, int size) {
    static void *(*real)(void *, const char *, int);
    if (!real) {
        real = dlsym(NEXT, "_ZN7QString15fromUtf8_helperEPKci");
        if (!real) return (void *)0;
    }
    (void)hmi_applicationChanged_literal(utf8);
    return real(result, utf8, size);
}

/* ---- QML-level input witnesses (carousel diagnostic only) ----
 * Qt Quick's internal item dispatch goes through
 * QQuickWindowPrivate::deliverMouseEvent (a preemptible symbol reached via the
 * PLT), and MouseArea emits through its moc-generated signal bodies, so
 * preload hooks observe the real delivery chain. QObjectPrivate on ARM32:
 * vptr@0, q_ptr@4. QEvent: vptr@0, type int@4. */
static int hmi_carousel_active_diags(void) {
    return hmi_carousel_item != 0;
}

static const char *hmi_item_class(void *item) {
    void *(*meta_object)(void *) = dlsym((void *)0, "_ZNK7QObject10metaObjectEv");
    const char *(*class_name)(const void *) = dlsym((void *)0, "_ZNK11QMetaObject9classNameEv");
    if (!item || !meta_object || !class_name) return "?";
    const void *meta = meta_object(item);
    const char *name = meta ? class_name(meta) : 0;
    return name ? name : "?";
}

/* Qt Quick walks hit-test candidates top-down through
 * QQuickWindow::sendEvent(item, event) until one accepts. QEvent accept flag:
 * bit 2 of the byte at event+0xa. This names the exact item that eats input. */
void _ZN12QQuickWindow9sendEventEP10QQuickItemP6QEvent(void *self, void *item, void *event) {
    void (*real)(void *, void *, void *) = dlsym(NEXT, "_ZN12QQuickWindow9sendEventEP10QQuickItemP6QEvent");
    if (!real) return;
    if (hmi_carousel_active_diags() && event) {
        int type = *(int *)((char *)event + 8);
        if (type == 2 || type == 3) {
            real(self, item, event);
            unsigned char after = *(unsigned char *)((char *)event + 0xa);
            fprintf(stderr, "NAC_QML_SEND item=%p class=%s type=%d accept=%u\n",
                    item, hmi_item_class(item), type, (after >> 2) & 1);
            return;
        }
    }
    real(self, item, event);
}
void _ZN19QQuickWindowPrivate29deliverInitialMousePressEventEP10QQuickItemP11QMouseEvent(void *self, void *item, void *event) {
    unsigned (*real)(void *, void *, void *) = dlsym(NEXT,
        "_ZN19QQuickWindowPrivate29deliverInitialMousePressEventEP10QQuickItemP11QMouseEvent");
    if (!real) return;
    unsigned accepted = real(self, item, event);
    if (hmi_carousel_active_diags() && event) {
        fprintf(stderr, "NAC_QML_INITIAL_PRESS item=%p class=%s accepted=%u\n",
                item, hmi_item_class(item), accepted);
    }
}

void _ZN19QQuickWindowPrivate17deliverMouseEventEP11QMouseEvent(void *self, void *event) {
    void (*real)(void *, void *) = dlsym(NEXT, "_ZN19QQuickWindowPrivate17deliverMouseEventEP11QMouseEvent");
    if (real) {
        if (hmi_carousel_active_diags() && event) {
            void *window = *(void **)((char *)self + 4);
            void *grabber = *(void **)((char *)self + 0xec);
            fprintf(stderr, "NAC_QML_DELIVER window=%p%s grabber=%p%s\n",
                    window, window == hmi_carousel_window ? "*" : "",
                    grabber, grabber ? hmi_item_class(grabber) : "");
        }
        real(self, event);
    }
}

/* Where do injected events die? QGuiApplicationPrivate::processMouseEvent is a
 * STATIC member (mangled identically to an instance method) taking just the
 * queued MouseEvent; the 7-arg QMouseEvent ctor builds the real event. */
void _ZN22QGuiApplicationPrivate17processMouseEventEPN29QWindowSystemInterfacePrivate10MouseEventE(void *record) {
    void (*real)(void *) = dlsym(NEXT,
        "_ZN22QGuiApplicationPrivate17processMouseEventEPN29QWindowSystemInterfacePrivate10MouseEventE");
    if (real) {
        if (hmi_carousel_active_diags())
            fprintf(stderr, "NAC_QT_PROCESS_MOUSE record=%p\n", record);
        real(record);
    }
}

void _ZN11QMouseEventC1EN6QEvent4TypeERK7QPointFS4_S4_N2Qt11MouseButtonE6QFlagsIS6_ES7_INS5_16KeyboardModifierEE(
        void *result, int type, const void *local, const void *global, const void *window_pos,
        int button, int buttons, int modifiers) {
    void (*real)(void *, int, const void *, const void *, const void *, int, int, int) = dlsym(NEXT,
        "_ZN11QMouseEventC1EN6QEvent4TypeERK7QPointFS4_S4_N2Qt11MouseButtonE6QFlagsIS6_ES7_INS5_16KeyboardModifierEE");
    if (!real) return;
    if (hmi_carousel_active_diags() && (type == 2 || type == 3)) {
        double x = local ? *(const double *)local : -1;
        double y = local ? ((const double *)local)[1] : -1;
        fprintf(stderr, "NAC_QT_MOUSE_EVENT type=%d local=(%.0f,%.0f) buttons=%d\n", type, x, y, buttons);
    }
    real(result, type, local, global, window_pos, button, buttons, modifiers);
    if (hmi_carousel_active_diags() && type == 2) {
        /* calibrate the QEvent type field: vptr@0, t@4, d@8 on ARM32 */
        fprintf(stderr, "NAC_QT_MOUSE_EVENT words this=%p w0=%p w1=%x w2=%p\n",
                result, *(void **)result, *(unsigned int *)((char *)result + 4),
                *(void **)((char *)result + 8));
    }
}

void _ZN15QQuickMouseArea7pressedEP16QQuickMouseEvent(void *self, void *arg) {
    void (*real)(void *, void *) = dlsym(NEXT, "_ZN15QQuickMouseArea7pressedEP16QQuickMouseEvent");
    if (real) {
        if (hmi_carousel_active_diags())
            fprintf(stderr, "NAC_QML_PRESSED mousearea=%p\n", self);
        real(self, arg);
    }
}

void _ZN15QQuickMouseArea7clickedEP16QQuickMouseEvent(void *self, void *arg) {
    void (*real)(void *, void *) = dlsym(NEXT, "_ZN15QQuickMouseArea7clickedEP16QQuickMouseEvent");
    if (real) {
        if (hmi_carousel_active_diags())
            fprintf(stderr, "NAC_QML_CLICKED mousearea=%p\n", self);
        real(self, arg);
    }
}

/* NOTE: do NOT interpose the UiKit BaseButton member functions (setPressed,
 * released, clicked). The QML engine dlopens the UiKit plugin into the LOCAL
 * scope, so dlsym(RTLD_NEXT, ...) cannot resolve the real bodies from this
 * preload — a pass-through hook silently swallows the call and breaks the
 * stock press/click chain (verified: BaseButton::activate() left pressed=0
 * with such a hook installed). Their behavior is observed instead through
 * isPressed probes and the QMetaObject::activate overload hooks above. */

/* Who takes the carousel screen down? ZoneManager::hide / hideInternalPriv are
 * the stock paths; log them for the captured carousel item. NAC_RT_CAROUSEL_KEEP_OPEN=1
 * additionally denies the hide for the carousel item only, a diagnostic hold so
 * mouse input can be observed on the open menu instead of racing its ~5s close. */
static int hmi_carousel_keep_open(void) {
    static signed char cached = -1;
    if (cached < 0) {
        const char *v = getenv("NAC_RT_CAROUSEL_KEEP_OPEN");
        cached = (v && v[0] == '1' && !v[1]) ? 1 : 0;
    }
    return cached;
}

void _ZN5uifwk5zones11ZoneManager4hideEP10QQuickItem(void *self, void *item) {
    void (*real)(void *, void *) = dlsym(NEXT, "_ZN5uifwk5zones11ZoneManager4hideEP10QQuickItem");
    if (item && item == hmi_carousel_item && hmi_carousel_test_cached != 0) {
        fprintf(stderr, "NAC_HMI_TRACE carousel hide item=%p%s\n", item,
                hmi_carousel_keep_open() ? " (diagnostic keep-open)" : "");
        /* The nav driver refuses to focus/activate a hidden screen. Keep-open
         * denies the hide itself, so the flag stays 0 there. */
        if (hmi_carousel_keep_open()) {
            hmi_carousel_hidden = 0;
            return;
        }
    }
    if (real) real(self, item);
    if (item && item == hmi_carousel_item) {
        hmi_carousel_hidden = 1;
        fprintf(stderr, "NAC_HMI_TRACE carousel hidden=1\n");
    }
}

void _ZN5uifwk5zones11ZoneManager16hideInternalPrivEP10QQuickItemRK7QString(void *self, void *item, const void *name) {
    void (*real)(void *, void *, const void *) = dlsym(NEXT,
        "_ZN5uifwk5zones11ZoneManager16hideInternalPrivEP10QQuickItemRK7QString");
    if (item && item == hmi_carousel_item && hmi_carousel_test_cached != 0) {
        fprintf(stderr, "NAC_HMI_TRACE carousel hideInternal item=%p%s\n", item,
                hmi_carousel_keep_open() ? " (diagnostic keep-open)" : "");
        if (hmi_carousel_keep_open()) {
            hmi_carousel_hidden = 0;
            return;
        }
    }
    if (real) real(self, item, name);
    if (item && item == hmi_carousel_item) {
        hmi_carousel_hidden = 1;
        fprintf(stderr, "NAC_HMI_TRACE carousel hidden=1\n");
    }
}

void _ZN16CCarouselHandler12openCarouselEv(void *self) {
    void (*real)(void *) = dlsym(NEXT, "_ZN16CCarouselHandler12openCarouselEv");
    if (!real) return;
    if (hmi_carousel_test_enabled() && hmi_main && self == (char *)hmi_main + 0x15c && !hmi_carousel_opened) {
        void (*activate)(void *) = dlsym(NEXT, "_ZN16CCarouselHandler18onEnterUserOnStateEv");
        void (*runup)(void *) = dlsym(NEXT, "_ZN27CHMIInternalApplicationMain16setRunupCompleteEv");
        void (*close_welcome)(void *) = dlsym(NEXT, "_ZN27CHMIInternalApplicationMain17closeWelcomePanelEv");
        if (activate && runup && close_welcome) {
            hmi_carousel_opened = 1;
            fprintf(stderr, "NAC_HMI_TRACE activate stock carousel self=%p\n", self);
            activate(self);
            runup(hmi_main);
            close_welcome(hmi_main);
        }
    }
    real(self);
}

void _ZN27CHMIInternalApplicationMain18applicationStartedEv(void *self) {
    void (*real)(void *) = dlsym(NEXT, "_ZN27CHMIInternalApplicationMain18applicationStartedEv");
    if (!real) return;
    real(self);
    if (hmi_trace_enabled()) fprintf(stderr, "NAC_HMI_TRACE applicationStarted self=%p\n", self);
    if (hmi_trace_enabled()) hmi_log_screen_info("applicationStarted");
    const char *test = getenv("NAC_RT_WELCOME_TEST");
    if (test && test[0] == '1' && !test[1]) {
        static int tried;
        if (!tried++) {
            void (*welcome)(void *) = dlsym((void *)0, "_ZN27CHMIInternalApplicationMain16openWelcomePanelEv");
            fprintf(stderr, "NAC_HMI_TRACE factoryWelcome method=%p\n", welcome);
            if (welcome) welcome(self);
        }
    }
}

/* ---- QQuickWindow mouse position (read-only, GUEST-side availability) -------
 * Window-level mouse events are delivered to the QWindow regardless of where
 * the item is, but the vehicle's touch only exists where the screen is. Both
 * fallback invocations below (activateCurrentFocusItem, BaseButton::activate)
 * call ObjectPrivate::connect() on the focused item, and in Qt 5.5
 * `connect(..., 0, 0, 0, 0)` returns 0 for a null receiver. A carousel screen
 * that is not on screen / not exposed / not at the expected window size can
 * therefore take the process down inside stock UiKit code, so the nav driver
 * runs exactly the checks the stock ZoneManager does before accepting input.
 *
 * The event position is translated with the item's offset to the QQuickWindow,
 * which is most likely the QQuickItem top-left in window coordinates
 * (QSGNode::matrix), just after the 4-vptr/4-member QObject header:
 *   QObject            0x00 vptr, 0x04 d_ptr, 0x08 meta?, 0x0c connections?
 *   QQuickItem         0x10 vptr, 0x14 d_ptr, window-ish 0x1c..0x24
 *                        topleft likely 0x16c..0x174, size 0x17c..0x184
 * Nothing is written and nothing is assumed: the result is logged with the raw
 * values, and the two consequences are bounded:
 *   - an unknown window pointer only skips the "is the attached window still
 *     this window?" check (that check can never reject a correct answer);
 *   - a wrong topleft can only produce a false negative for a tile whose event
 *     x/y is exactly zero (tile-aligned item), which makes NR hit-testing
 *     strictly conservative instead of page-wide. */
static int hmi_item_inside_window(const void *item, double ex, double ey) {
    int state = -1;
    if (!item) { hmi_carousel_mouse_seen = 0; return 0; }
    void *(*item_window)(void *) = dlsym((void *)0, "_ZNK10QQuickItem6windowEv");
    _Bool (*item_visible)(void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
    _Bool (*item_enabled)(void *) = dlsym((void *)0, "_ZNK10QQuickItem9isEnabledEv");
    int (*win_visible)(void *) = dlsym((void *)0, "_ZNK7QWindow9isVisibleEv");
    int (*win_exposed)(void *) = dlsym((void *)0, "_ZNK7QWindow9isExposedEv");
    /* QWindow::x()/width()/... are protected virtuals in Qt 5.5 and not
     * exported; QWindow::geometry() is (QRect returned by sret, the same ABI
     * QScreen::geometry() already uses in this bridge). */
    void (*win_geometry)(void *, void *) = dlsym((void *)0, "_ZNK7QWindow8geometryEv");
    int (*win_type)(void *) = dlsym((void *)0, "_ZNK7QWindow4typeEv");
    void *win = item_window ? item_window((void *)item) : 0;
    if (!win) {
        /* Not attached to any window: a click could not reach it. */
        state = 0;
    } else if (hmi_carousel_window && win != hmi_carousel_window) {
        state = 0;                     /* attached to a different window */
    } else if (!item_visible || !item_enabled || !win_visible || !win_exposed) {
        state = -1;                    /* getters unavailable: do not filter */
    } else if (!item_visible((void *)item) || !item_enabled((void *)item)) {
        state = 0;
    } else if (!win_visible(win) || !win_exposed(win)) {
        state = 0;
    } else if (win_type && win_type(win) != 0 /* Qt::Window */) {
        state = 0;
    } else {
        state = 1;
    }
    double x0 = -1, y0 = -1, w = -1, h = -1;
    int have_rect = 0;
    int rect[4] = {0, 0, 0, 0};
    int have_window_rect = 0;
    if (win_geometry) {
        win_geometry(rect, hmi_carousel_window);
        if (rect[2] > 0 && rect[3] > 0 && rect[2] <= 16384 && rect[3] <= 16384) have_window_rect = 1;
    }
    if (!hmi_carousel_window || !have_window_rect) {
        fprintf(stderr, "NAC_MENU_NAV_POS check=window-unavailable item=%p win=%p use=unknown\n", (void *)item, win);
    } else {
        x0 = rect[0]; y0 = rect[1]; w = rect[2]; h = rect[3]; have_rect = 1;
        double lx = *(const double *)((const char *)item + 0x16c);
        double ly = *(const double *)((const char *)item + 0x170);
        double rw = *(const double *)((const char *)item + 0x17c);
        double rh = *(const double *)((const char *)item + 0x180);
        int sane = !(lx != lx) && !(ly != ly) && !(rw != rw) && !(rh != rh)   /* no NaN */
                   && lx > -4.0 && lx < 4096.0 && ly > -4.0 && ly < 4096.0
                   && rw > 0.0 && rw < 4096.0 && rh > 0.0 && rh < 4096.0;
        double ix = ex - lx, iy = ey - ly;
        /* Position filtering is disabled: the inferred item-rect offsets read as
         * ~(0,0 0x0) on a live tile in QEMU and wrongly rejected navigation
         * (NAV not_shown). The tile index already comes from the click geometry;
         * only window-level bounds below may filter. */
        int inside = 1; (void)ix; (void)iy;
        if (have_rect) inside = inside && ex >= x0 && ey >= y0 && ex < x0 + w && ey < y0 + h;
        fprintf(stderr, "NAC_MENU_NAV_POS check=window item=%p win=%p window=(%.0f,%.0f %.0fx%.0f) "
                "item=(%.0f,%.0f %.0fx%.0f) event=(%.0f,%.0f) inside=%d sane=%d\n",
                (void *)item, win, x0, y0, w, h, lx, ly, rw, rh, ex, ey, inside, sane);
        if (!inside) state = 0;
    }
    hmi_carousel_mouse_seen = state;
    return state;
}
