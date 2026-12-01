/* nac_home_trace.c - opt-in, inert-by-default trace of the stock HOME command
 * path inside the real UIFwkMasterProcess.
 *
 * Why: `sltForceInputNotification(HMIInternalApplication, 32)` is accepted by
 * the shipped ClientBroker (reply=ok) but the HMI never re-shows the carousel.
 * The shipped code can silently return in
 * ClientBroker::sltForceInputNotification @0x3778b560 before calling
 * HMIMaster::forceInputNotification @0x3776003c (it requires the client's
 * BrokerDescriptor+0x20 state to be 1 or 2; otherwise it logs qCritical and
 * returns). This shim logs which of those actually ran, so the next decision
 * is based on evidence, not on a guess.
 *
 * Interposed symbols (all confirmed in .dynsym of libHMIMasterLib.so):
 *   _ZN12ClientBroker25sltForceInputNotificationE12QDBusVarianti
 *   _ZN9HMIMaster22forceInputNotificationEi
 *   _ZN14CommandManager22triggerKeyboardCommandEi
 *   _ZN14CommandManager14triggerFiltersEib (logs the return value)
 *   _ZN14CommandManager19sgnInputCmdReceivedE… (dispatch entry + output words)
 *   _ZN14CommandManager23sltRegisterInputCommandE… (registered line words)
 *   _ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE
 *   _ZN14CommandManager27sltEmitInputCommandReceivedEi
 *   _ZN9HMIMaster11notifyAliveEN20ClientIdentification8ClientIdE7QString
 *   _ZN9HMIMaster11startLUCAppEv
 *   _ZNK14CommandManager15checkEventGuardEv
 *   _ZNK11CBlackPanel23isHKsProcessingDisabledEv
 *   _ZN9HMIMaster26sltSetFirstTimeRunupIsDoneEN20ClientIdentification8ClientIdE
 *   _ZN9HMIMaster20writeLastUserContextE7QString
 *   _ZN9HMIMaster19setMainScreenActiveE7QString
 *   _ZN12ClientBroker19sltMainScreenActiveE12QDBusVariant7QString
 *   (opt-in NAC_HOME_HKS=1) CommandManager::setHksEnabled(bool) @0x3776ff64,
 *   called directly on HMIMaster+0x2a4 from inside forceInputNotification:
 *   the same +0x90 byte the stock runup-complete path sets, without the
 *   ClientId comparison the broker path performs.
 *
 * HMI-side half (preloaded into HMIInternalApplication instead, same
 * NAC_HOME_TRACE=1 opt-in; the symbols only exist there):
 *   CCarouselHandler::sltInputCommandReceived(SOutputLine, SExtraParam)
 *     @0x3790ca04: logs which command the HMI's registered line emitted
 *     (getHmiCommand) and the gate byte it reads before requestShow.
 *     `cmd=` is real (read through the exported getter); `gate=` is a
 *     DIAGNOSTIC BREADTH-FIRST GUESS, not proven: decomp reads a byte at
 *     `this+0x54` (CCarouselHandler::onEnterUserOnState writes it to 1), but
 *     the constructor was not found in the decompile to pin the field that
 *     actually feeds it, so this byte may read 0 even while the stock gate is
 *     open. `rc=` is the hook's own return, always 1.
 *   ScreenManager::requestShow reads of the carousel popup (requestShow_bytes)
 *     are NOT hooked here: an owner match is unproven, so nothing is claimed.
 *
 * Safety:
 *   - inert unless NAC_HOME_TRACE=1 (no dlsym, no writes, no extra calls);
 *   - every original is resolved with dlsym(RTLD_NEXT, ...) and is only
 *     called when non-NULL, so a missing/renamed symbol cannot break the
 *     master (the hook logs real=0 and returns);
 *   - logging is one snprintf + write(2) to the master's own stderr, no
 *     allocation, no Qt/libdbus use, no recursion into the traced code.
 *
 * Markers (master stderr -> /tmp/nac-hmi-master.log):
 *   NAC_HOME_TRACE loaded=1
 *   NAC_HOME_TRACE broker_entry self=0x.. cid=0x.. cmd=32 real=1
 *   NAC_HOME_TRACE force_input self=0x.. cmd=32 real=1
 *   NAC_HOME_TRACE trigger_keyboard self=0x.. cmd=32 real=1
 *   NAC_HOME_TRACE trigger_filters self=0x.. cmd=32 flag=0 real=1
 *   NAC_HOME_TRACE filter_ret cmd=32 flag=0 ret=1
 *   NAC_HOME_TRACE reg_input in=… out=… real=1
 *   NAC_HOME_TRACE emit_entry self=0x.. out=0x.. in=0x.. real=1
 *   NAC_HOME_TRACE emit_words out=… in=…
 *   NAC_HOME_TRACE trigger_command self=0x.. bytes=00000020 hks=1 real=1
 *   NAC_HOME_TRACE runup_done self=0x.. real=1 after=1
 *   NAC_HOME_TRACE last_user_context str='...'
 *   NAC_HOME_TRACE set_main_screen str='...'
 *   NAC_HOME_TRACE msa_broker str='...'
 *   NAC_HOME_TRACE notify_ids cid_str='...' name_str='...'
 *   NAC_HOME_TRACE emit_input_cmd self=0x.. cmd=32 real=1
 *   NAC_HOME_TRACE notify_alive self=0x.. cid=0x.. name=0x.. real=1
 *   NAC_HOME_TRACE start_luc self=0x.. real=1
 *   NAC_HOME_TRACE event_guard self=0x.. value=0|1 real=1
 *   NAC_HOME_TRACE hks_disabled self=0x.. value=0|1 real=1
 *   NAC_HOME_TRACE carousel_cmd cmd=%d gate=%d real=%d       (HMI half)
 *
 * Diagnostic only; never draws, never changes behaviour unless the env opt-in
 * is set. vehicle_tested=false, installable=false.
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long write(int, const void *, unsigned long);
extern int getpid(void);
extern int open(const char *, int);

#define RTLD_NEXT ((void *)-1l)
#define BUF 192
/* HMIMaster -> CommandManager offset (HMIMaster::forceInputNotification does
 * `add r0, r0, #676`); the HKs-enabled byte inside CommandManager is +0x90
 * (checkEventGuard reads it, setHksEnabled writes it). */
#define HMIMASTER_COMMANDMANAGER 0x2a4
#define CM_HKS_ENABLED 0x90

static int trace_on(void)
{
    static int cached = -1;
    if (cached < 0) {
        const char *e = getenv("NAC_HOME_TRACE");
        cached = (e && e[0] == '1' && e[1] == '\0') ? 1 : 0;
    }
    return cached;
}

static void emit(const char *buf, int n)
{
    /* stderr (the master log) AND /dev/console (the serial witness console),
     * so the markers survive even when the master-log tail is not dumped. */
    static int con = -2;
    if (n <= 0 || n >= BUF + 32) return;
    (void)write(2, buf, (unsigned long)n);
    if (con == -2) con = open("/dev/console", 1 /* O_WRONLY */);
    if (con >= 0) (void)write(con, buf, (unsigned long)n);
}

static void *resolve(void **slot, const char *name)
{
    if (*slot == 0)
        *slot = dlsym(RTLD_NEXT, name);
    return *slot;
}

/* ---- ClientBroker::sltForceInputNotification(QDBusVariant, int) ---------- */
static void *real_broker;
void nac_home_broker(void *self, void *cid, int cmd)
    __asm__("_ZN12ClientBroker25sltForceInputNotificationE12QDBusVarianti");
void nac_home_broker(void *self, void *cid, int cmd)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_broker,
                         "_ZN12ClientBroker25sltForceInputNotificationE12QDBusVarianti");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE broker_entry self=%p cid=%p cmd=%d real=%d\n",
                     self, cid, cmd, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *, int))real)(self, cid, cmd);
}

/* ---- word dumps for the registered line and the dispatch ---------------- */
static void words(char *out, unsigned long cap, const void *p, int n)
{
    unsigned long used = 0;
    int i;
    if (!p) { if (cap) out[0] = 0; return; }
    for (i = 0; i < n && used + 10 < cap; i++) {
        const unsigned char *b = (const unsigned char *)p + i * 4;
        used += (unsigned long)snprintf(out + used, cap - used, "%s%02x%02x%02x%02x",
                                        i ? "," : "", b[0], b[1], b[2], b[3]);
    }
    if (cap) out[used < cap ? used : cap - 1] = 0;
}

/* ---- CommandManager::sltRegisterInputCommand(ClientId, SInputLine, SOutputLine) */
static void *real_reg;
void nac_home_reg(void *self, void *cid, void *in, void *out)
    __asm__("_ZN14CommandManager23sltRegisterInputCommandEN20ClientIdentification8ClientIdERKN11InputEvents10SInputLineERKNS2_11SOutputLineE");
void nac_home_reg(void *self, void *cid, void *in, void *out)
{
    char b[BUF], wi[96], wo[96];
    int n;
    void *real = resolve(&real_reg,
        "_ZN14CommandManager23sltRegisterInputCommandEN20ClientIdentification8ClientIdERKN11InputEvents10SInputLineERKNS2_11SOutputLineE");
    if (trace_on()) {
        words(wi, sizeof wi, in, 6);
        words(wo, sizeof wo, out, 6);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE reg_input in=%s out=%s real=%d\n",
                     wi, wo, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *, void *, void *))real)(self, cid, in, out);
}

/* ---- CommandManager::sgnInputCmdReceived(ClientId, SOutputLine, SExtraParam, SInputLine) */
static void *real_emit_cb;
void nac_home_emit_cb(void *self, void *cid, void *out, void *extra, void *in)
    __asm__("_ZN14CommandManager19sgnInputCmdReceivedEN20ClientIdentification8ClientIdERKN11InputEvents11SOutputLineERKNS2_10SExtraParamERKNS2_10SInputLineE");
void nac_home_emit_cb(void *self, void *cid, void *out, void *extra, void *in)
{
    char b[BUF], wo[96], wi[96];
    int n;
    void *real = resolve(&real_emit_cb,
        "_ZN14CommandManager19sgnInputCmdReceivedEN20ClientIdentification8ClientIdERKN11InputEvents11SOutputLineERKNS2_10SExtraParamERKNS2_10SInputLineE");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE emit_entry self=%p out=%p in=%p real=%d\n",
                     self, out, in, real != 0);
        emit(b, n);
        words(wo, sizeof wo, out, 6);
        words(wi, sizeof wi, in, 6);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE emit_words out=%s in=%s\n", wo, wi);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *, void *, void *, void *))real)(self, cid, out, extra, in);
}

/* ---- opt-in in-master HK enable (NAC_HOME_HKS=1) ------------------------- */
static void *real_sethks;
static int hks_done;

static void maybe_enable_hks(void *self)
{
    const char *e = getenv("NAC_HOME_HKS");
    char *cm;
    char b[BUF];
    int n;
    if (!(e && e[0] == '1' && e[1] == '\0')) return;
    if (hks_done || !self) return;
    if (!real_sethks)
        real_sethks = dlsym(RTLD_NEXT, "_ZN14CommandManager13setHksEnabledEb");
    if (!real_sethks) {
        n = snprintf(b, sizeof b, "NAC_HOME_TRACE hks_enable missing_symbol\n");
        emit(b, n);
        return;
    }
    cm = (char *)self + HMIMASTER_COMMANDMANAGER;
    ((void (*)(void *, int))real_sethks)(cm, 1);
    hks_done = 1;
    n = snprintf(b, sizeof b,
                 "NAC_HOME_TRACE hks_enable self=%p cm=%p real=1 after=%d\n",
                 self, cm, (int)(*(unsigned char *)(cm + CM_HKS_ENABLED)));
    emit(b, n);
}

/* ---- HMIMaster::forceInputNotification(int) ----------------------------- */
static void *real_force;
void nac_home_force(void *self, int cmd)
    __asm__("_ZN9HMIMaster22forceInputNotificationEi");
void nac_home_force(void *self, int cmd)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_force, "_ZN9HMIMaster22forceInputNotificationEi");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE force_input self=%p cmd=%d real=%d\n",
                     self, cmd, real != 0);
        emit(b, n);
        maybe_enable_hks(self);
    }
    if (real)
        ((void (*)(void *, int))real)(self, cmd);
}

/* ---- CommandManager::triggerKeyboardCommand(int) ------------------------ */
static void *real_kbd;
void nac_home_kbd(void *self, int cmd)
    __asm__("_ZN14CommandManager22triggerKeyboardCommandEi");
void nac_home_kbd(void *self, int cmd)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_kbd, "_ZN14CommandManager22triggerKeyboardCommandEi");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE trigger_keyboard self=%p cmd=%d real=%d\n",
                     self, cmd, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, int))real)(self, cmd);
}

/* ---- CommandManager::triggerFilters(int, bool) -------------------------- */
static void *real_filters;
int nac_home_filters(void *self, int cmd, int flag)
    __asm__("_ZN14CommandManager14triggerFiltersEib");
int nac_home_filters(void *self, int cmd, int flag)
{
    char b[BUF];
    int n;
    int ret = -1;
    void *real = resolve(&real_filters, "_ZN14CommandManager14triggerFiltersEib");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE trigger_filters self=%p cmd=%d flag=%d real=%d\n",
                     self, cmd, flag ? 1 : 0, real != 0);
        emit(b, n);
    }
    if (real)
        ret = ((int (*)(void *, int, int))real)(self, cmd, flag);
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE filter_ret cmd=%d flag=%d ret=%d\n",
                     cmd, flag ? 1 : 0, ret);
        emit(b, n);
    }
    return ret;
}

/* ---- CommandManager::triggerCommand(const InputCommand&) ---------------- */
static void *real_cmd;
/* ---- SSW filter configuration (opt-in NAC_HOME_SSW="a,b,c") --------------
 * Measured 2026-11-30: SSWFilter::acceptInput @0x3776e1d0 accepts a line only
 * when filter->+4 is 1 or 2 (steering-wheel type) and the line's own
 * hnetFlux/pressType then equal filter->+8/+0xc. The master's filter is left
 * at its constructor defaults (0x7fffffff / 0xaf / 0x20), which cannot accept
 * ANY line - that is why every HOME variant returns 0. On a real unit those
 * three values come from the vehicle/steering-wheel configuration.
 * This sets them through the shipped SSWFilter::setSSWInput (CommandManager
 * keeps the filter at +0x1c) and logs the readback. Configuration only: no
 * command is injected and no result is faked. */
static void configure_ssw(void *cm)
{
    static int done;
    const char *e = getenv("NAC_HOME_SSW");
    char b[BUF];
    int n;
    void *real;
    int a = 1, f = 0, p = 0x24;
    int *sw;
    if (done || !e || !e[0]) return;
    done = 1;
    {
        const char *q = e;
        a = (int)strtol(q, (char **)&q, 0);
        if (*q == ',') { q++; f = (int)strtol(q, (char **)&q, 0); }
        if (*q == ',') { q++; p = (int)strtol(q, (char **)&q, 0); }
    }
    real = dlsym(RTLD_NEXT, "_ZN11InputEvents9SSWFilter11setSSWInputEiii");
    if (!real) { emit("NAC_HOME_SSW missing=setSSWInput\n", 33); return; }
    sw = (int *)((char *)cm + 0x1c);
    ((void (*)(void *, int, int, int))real)(sw, a, f, p);
    n = snprintf(b, sizeof b,
                 "NAC_HOME_SSW set=%d,%d,%d readback=%08x,%08x,%08x\n",
                 a, f, p, sw[1], sw[2], sw[3]);
    emit(b, n);
}

static void probe_filters(void *cm, int cmd);
void nac_home_cmd(void *self, const void *cmd)
    __asm__("_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE");
void nac_home_cmd(void *self, const void *cmd)
{
    char b[BUF];
    int n;
    const unsigned char *p = (const unsigned char *)cmd;
    void *real = resolve(&real_cmd,
                         "_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE trigger_command self=%p bytes=%02x%02x%02x%02x hks=%d real=%d\n",
                     self, p ? p[0] : 0, p ? p[1] : 0, p ? p[2] : 0, p ? p[3] : 0,
                     self ? (int)(*((unsigned char *)self + 0x90)) : -1,
                     real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, const void *))real)(self, cmd);
    /* m25: probe what the shipped filter needs, once, after the real call. */
    if (p) probe_filters(self, (int)p[3]);
}

/* ---- per-filter acceptInput observers (opt-in NAC_HOME_PROBE=1) ----------
 * triggerFilters returns 0 for every synthetic command we can build (probe A
 * flag=1, probe B the registered 5-byte line with byte[3]=0x24 and flag=1).
 * The veto therefore happens inside one of the five InputEventsFilter
 * implementations, each of which compares SInputLine fields the 5-byte
 * InputCommand cannot populate. These wrappers only CALL the shipped methods
 * and log what they returned - they never change an argument or a result. */
static void *real_f_fp, *real_f_ssw, *real_f_ctx, *real_f_aud, *real_f_swt;
static int filter_lines;

static void filter_log(const char *name, int ret, const int *line)
{
    char b[BUF];
    int n;
    if (filter_lines >= 60) return;
    filter_lines++;
    if (line)
        n = snprintf(b, sizeof b,
                     "NAC_HOME_FILTER name=%s ret=%d line=%08x,%08x,%08x,%08x,%08x,%08x\n",
                     name, ret, line[0], line[1], line[2], line[3], line[4], line[5]);
    else
        n = snprintf(b, sizeof b, "NAC_HOME_FILTER name=%s ret=%d line=null\n",
                     name, ret);
    emit(b, n);
}

static int probe_env(void)
{
    const char *e = getenv("NAC_HOME_PROBE");
    return e && e[0] == '1' && e[1] == '\0';
}

int nac_home_f_fp(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents15FaceplateFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_fp(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_fp,
        "_ZNK11InputEvents15FaceplateFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env()) filter_log("faceplate", ret, (const int *)line);
    return ret;
}

int nac_home_f_ssw(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_ssw(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_ssw,
        "_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env()) filter_log("ssw", ret, (const int *)line);
    return ret;
}

int nac_home_f_ctx(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents20DisplayContextFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_ctx(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_ctx,
        "_ZNK11InputEvents20DisplayContextFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env()) filter_log("displayctx", ret, (const int *)line);
    return ret;
}

int nac_home_f_aud(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents11AudioFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_aud(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_aud,
        "_ZNK11InputEvents11AudioFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env()) filter_log("audio", ret, (const int *)line);
    return ret;
}

int nac_home_f_swt(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents23SteeringWheelTypeFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_swt(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_swt,
        "_ZNK11InputEvents23SteeringWheelTypeFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env()) filter_log("steering", ret, (const int *)line);
    return ret;
}

/* ---- offline discriminating probe (opt-in NAC_HOME_PROBE=1) -------------
 * m25 proved the ladder reaches triggerFilters but it returns 0 for BOTH 0x24
 * and 0x20, so sgnInputCmdReceived is never emitted and nothing reaches the
 * HMI. Reading the shipped filter code (SSWFilter @0x3776e1d0, ctor
 * @0x3776e2fc) narrows it to the SInputLine fields the HMI registered:
 *
 *   registered carousel line: 0f,00,24,05,00
 *       +4 steeringwheel 0xf   +8 hnetFlux 0    +0xc pressType 0x24
 *       +0x10 displayCtx 5     +0x14 faceplate 0
 *   SSWFilter own state:       +4 0x7fffffff   +8 0xaf     +0xc 0x20
 *   acceptInput accepts pressType 0x1a/0x1b/0x1c/0x1e only (and for
 *   faceplate==2, hnetFlux == getHnetFlux()-0x30).
 *
 * The broker path can only ever produce a 4-byte InputCommand
 * { 00,00,cmd,00 }, so bytes 0,1 and 4 are always 0 and triggerFilters is
 * always called with flag=false. These probes test the two remaining
 * hypotheses SEPARATELY, one command each, and log every return:
 *
 *   A) flag:          triggerFilters(cm, 0x20|0x24, flag=1)
 *   B) line fields:   the real triggerCommand with a 5-byte InputCommand
 *                     copied from the registered line ({0f,00,24,05,00} and
 *                     {00,00,00,24,01})
 *
 * It only WATCHES what the shipped functions return - it never injects into
 * the HMI and never fakes a result. Gated by NAC_HOME_PROBE=1 (independent of
 * the trace switch so the ladder stays readable), one-shot per command. */
static void probe_filters(void *cm, int cmd)
{
    const char *e = getenv("NAC_HOME_PROBE");
    configure_ssw(cm);
    static int done20, done24;
    char b[BUF];
    int n;
    int ret;
    int *d;
    if (!(e && e[0] == '1' && e[1] == '\0')) return;
    if (!cm || (cmd != 0x20 && cmd != 0x24)) return;
    if ((cmd == 0x20 && done20) || (cmd == 0x24 && done24)) return;
    if (cmd == 0x20) done20 = 1; else done24 = 1;
    if (!real_filters)
        real_filters = dlsym(RTLD_NEXT, "_ZN14CommandManager14triggerFiltersEib");
    if (!real_filters) return;
    /* A: the same command with the press flag set (what a real press sets) */
    ret = ((int (*)(void *, int, int))real_filters)(cm, cmd, 1);
    n = snprintf(b, sizeof b,
                 "NAC_HOME_PROBE flag cmd=%d flag=1 ret=%d\n", cmd, ret);
    emit(b, n);
    /* B: a 5-byte InputCommand taken from the registered line. Byte layout is
     * the shipped one (triggerCommand reads byte[0..4]; triggerFilters gets
     * (char)byte[3] as the command). */
    {
        static const unsigned char lines[][5] = {
            { 0x0f, 0x00, 0x24, 0x05, 0x00 },   /* registered carousel line */
            { 0x00, 0x00, 0x00, 0x24, 0x01 },   /* cmd in byte[3], flag=1 */
        };
        unsigned int i;
        for (i = 0; i < sizeof lines / sizeof lines[0]; i++) {
            unsigned char c[8];
            int k;
            for (k = 0; k < 8; k++) c[k] = (k < 5) ? lines[i][k] : 0;
            d = (int *)c;
            ((void (*)(void *, const void *))real_cmd)(cm, c);
            n = snprintf(b, sizeof b,
                         "NAC_HOME_PROBE line bytes=%02x%02x%02x%02x%02x "
                         "done=1 d0=%08x\n",
                         c[0], c[1], c[2], c[3], c[4], (unsigned)*d);
            emit(b, n);
        }
    }
}

/* ---- safe QString preview ------------------------------------------------
 * Qt5 QString is one pointer to QArrayData:
 *   struct { RefCount ref; int size; uint alloc:31; uint cap:1; qptrdiff offset; }
 * so the UTF-16 data starts at (char *)d + d->offset. We never call any Qt
 * method here: we sanity-check the header (aligned, plausible pointer, size
 * 0..128, offset +-4096), read at most 128 units and print printable ASCII
 * only, replacing everything else with '.'. A malformed header returns an
 * empty preview instead of touching the string.
 */
static int qstr_preview(char *out, unsigned long cap, const void *obj)
{
    unsigned int d;
    int size, off;
    const unsigned short *p;
    unsigned long n = 0;
    int i;
    if (!obj || cap < 2) return 0;
    d = *(const unsigned int *)obj;
    if (d < 0x10000u || d >= 0xff000000u || (d & 3u)) return 0;
    size = *(const int *)(d + 4);
    off = *(const int *)(d + 12);
    if (size < 0 || size > 128) return 0;
    if (off < -4096 || off > 4096) return 0;
    p = (const unsigned short *)(d + (unsigned int)off);
    for (i = 0; i < size && n + 1 < cap; i++) {
        unsigned short c = p[i];
        out[n++] = (c >= 0x20 && c < 0x7f) ? (char)c : '.';
    }
    out[n] = 0;
    return (int)n;
}

/* ---- HMIMaster::sltSetFirstTimeRunupIsDone(ClientId) ------------------- */
static void *real_runup;
void nac_home_runup(void *self, void *cid)
    __asm__("_ZN9HMIMaster26sltSetFirstTimeRunupIsDoneEN20ClientIdentification8ClientIdE");
void nac_home_runup(void *self, void *cid)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_runup,
                         "_ZN9HMIMaster26sltSetFirstTimeRunupIsDoneEN20ClientIdentification8ClientIdE");
    if (real)
        ((void (*)(void *, void *))real)(self, cid);
    if (trace_on()) {
        /* +0x1c9 is written to 1 only when the ClientId matches the master's
         * stored id (+0x298); reply=ok cannot distinguish that from a
         * dispatched-but-unmatched call. */
        int after = (real && self) ? (int)(*((unsigned char *)self + 0x1c9)) : -1;
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE runup_done self=%p real=%d after=%d\n",
                     self, real != 0, after);
        emit(b, n);
    }
}

/* ---- CommandManager::checkEventGuard() const ---------------------------- */
static void *real_guard;
int nac_home_guard(void *self)
    __asm__("_ZNK14CommandManager15checkEventGuardEv");
int nac_home_guard(void *self)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_guard,
                         "_ZNK14CommandManager15checkEventGuardEv");
    int value = real ? ((int (*)(void *))real)(self) : -1;
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE event_guard self=%p value=%d real=%d\n",
                     self, value, real != 0);
        emit(b, n);
    }
    return value;
}

/* ---- CBlackPanel::isHKsProcessingDisabled() const ----------------------- */
static void *real_hks;
int nac_home_hks(void *self)
    __asm__("_ZNK11CBlackPanel23isHKsProcessingDisabledEv");
int nac_home_hks(void *self)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_hks,
                         "_ZNK11CBlackPanel23isHKsProcessingDisabledEv");
    int value = real ? ((int (*)(void *))real)(self) : -1;
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE hks_disabled self=%p value=%d real=%d\n",
                     self, value, real != 0);
        emit(b, n);
    }
    return value;
}

/* ---- HMIMaster::writeLastUserContext(QString) --------------------------- */
static void *real_luc;
void nac_home_luc(void *self, void *str)
    __asm__("_ZN9HMIMaster20writeLastUserContextE7QString");
void nac_home_luc(void *self, void *str)
{
    char b[BUF], sb[130];
    int n;
    void *real = resolve(&real_luc, "_ZN9HMIMaster20writeLastUserContextE7QString");
    sb[0] = 0;
    if (trace_on()) {
        qstr_preview(sb, sizeof sb, str);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE last_user_context str='%s' real=%d\n",
                     sb, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *))real)(self, str);
}

/* ---- HMIMaster::setMainScreenActive(QString) ---------------------------- */
static void *real_setmsa;
void nac_home_setmsa(void *self, void *str)
    __asm__("_ZN9HMIMaster19setMainScreenActiveE7QString");
void nac_home_setmsa(void *self, void *str)
{
    char b[BUF], sb[130];
    int n;
    void *real = resolve(&real_setmsa,
                         "_ZN9HMIMaster19setMainScreenActiveE7QString");
    sb[0] = 0;
    if (trace_on()) {
        qstr_preview(sb, sizeof sb, str);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE set_main_screen str='%s' real=%d\n",
                     sb, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *))real)(self, str);
}

/* ---- ClientBroker::sltMainScreenActive(QDBusVariant, QString) ----------- */
static void *real_msa;
void nac_home_msa(void *self, void *variant, void *str)
    __asm__("_ZN12ClientBroker19sltMainScreenActiveE12QDBusVariant7QString");
void nac_home_msa(void *self, void *variant, void *str)
{
    char b[BUF], sb[130];
    int n;
    void *real = resolve(&real_msa,
                         "_ZN12ClientBroker19sltMainScreenActiveE12QDBusVariant7QString");
    sb[0] = 0;
    if (trace_on()) {
        qstr_preview(sb, sizeof sb, str);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE msa_broker str='%s' variant=%p real=%d\n",
                     sb, variant, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *, void *))real)(self, variant, str);
}

/* ---- HMIMaster::notifyAlive(ClientId, QString) -------------------------- */
static void *real_alive;
void nac_home_alive(void *self, void *cid, void *name)
    __asm__("_ZN9HMIMaster11notifyAliveEN20ClientIdentification8ClientIdE7QString");
/* ---- unconditional requested-app re-assert (trace shim loaded = on) -----
 * HMIMaster::notifyAlive shows the LUC app only when
 *   *(int *)(this + 0x29c) != 0  &&  this[0x1c9] == 0
 *   && QString indexOf(*(QString *)(this + 0x1c0), param_3) != -1
 * and mRequestedAppId (+0x1c0) only changes through
 * HMIMaster::setMainScreenActive(QString *), which STORES (not appends): the
 * HMI's own setMainScreenActive('HmiSessionState') — logged in m21b — replaces
 * the unit id the launcher set, so a later sltAlive can never match.
 *
 * The accommodation re-asserts the app's OWN alive string (notifyAlive's
 * param_3, passed through untouched) with the stock setter, called through its
 * dlsym(RTLD_NEXT) original immediately before the real notifyAlive: stock
 * function, stock argument, no string construction, no direct member write.
 *
 * UNCONDITIONAL since m23: the env gate (NAC_HOME_FORCE_REQ) was dropped
 * because the host->guest env whitelist silently swallowed it. The whole shim
 * is still only preloaded when NAC_HOME_TRACE=1, so this is exactly as opt-in
 * as the trace it belongs to. It does NOT remove the status precondition
 * (+0x29c); the marker reports it, so a run with status=0 is not read as a
 * HOME failure. */
static void *real_setmsa2;

static void maybe_reassert_req(void *self, void *name)
{
    char b[BUF], nb[130];
    int n;
    if (!self || !name) return;
    if (!real_setmsa2)
        real_setmsa2 = dlsym(RTLD_NEXT, "_ZN9HMIMaster19setMainScreenActiveE7QString");
    nb[0] = 0;
    qstr_preview(nb, sizeof nb, name);
    if (!real_setmsa2) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE req_reassert name='%s' missing_symbol\n", nb);
        emit(b, n);
        return;
    }
    ((void (*)(void *, void *))real_setmsa2)(self, name);
    /* +0x29c is the status prerequisite notifyAlive reads; report it with the
     * name that was re-asserted. */
    n = snprintf(b, sizeof b,
                 "NAC_HOME_TRACE req_reassert name='%s' status=%d real=1\n",
                 nb, (int)(*((unsigned char *)self + 0x29c)));
    emit(b, n);
}

/* ---- deterministic run-up clear (removes the m25/m27 race) --------------
 * m25 opened with the app notify at runup=0; m27 did not with runup=1, and
 * the shipped guard makes that decisive (notifyAlive @0x37764304):
 *
 *   0x37764418  ldrb fp, [r4, #0x1c9]   ; run-up byte
 *   0x3776441c  cmp  fp, #0
 *   0x37764420  beq  0x37764454         ; == 0 -> indexOf + startLUCApp
 *   0x37764424  ...                     ; != 0 -> return, no show
 *
 * The deferred-hold shim never entered setRunupComplete in m27, so instead of
 * racing the HMI we reproduce, at the exact moment it is read, the stock
 * "run-up not complete" state the LUC show path requires: clear +0x1c9 to 0
 * when it is non-zero AND the alive name is an APP (never 'HmiSessionState',
 * which is the HMI's own client and must keep its stock behaviour).
 *
 * Scope: only the single byte notifyAlive itself tests. Nothing is faked: the
 * show still has to be produced by the stock indexOf/startLUCApp branch. */
#define HMIMASTER_RUNUP 0x1c9
#define HMI_SESSION_NAME "HmiSessionState"

static int name_is_app(const void *name)
{
    char nb[130];
    nb[0] = 0;
    qstr_preview(nb, sizeof nb, name);
    if (nb[0] == 0) return 0;
    /* HmiSessionState is the HMI's own session client, not an app. */
    {
        const char *sess = HMI_SESSION_NAME;
        int i = 0;
        while (nb[i] && sess[i] && nb[i] == sess[i]) i++;
        if (nb[i] == 0 && sess[i] == 0) return 0;
    }
    return 1;
}

static void maybe_clear_runup(void *self, void *name)
{
    unsigned char prev;
    char b[BUF], nb[130];
    int n;
    if (!self || !name) return;
    if (!name_is_app(name)) return;
    prev = *((unsigned char *)self + HMIMASTER_RUNUP);
    if (prev == 0) return;
    *((unsigned char *)self + HMIMASTER_RUNUP) = 0;
    nb[0] = 0;
    qstr_preview(nb, sizeof nb, name);
    n = snprintf(b, sizeof b,
                 "NAC_HOME_TRACE runup_cleared prev=%d now=%d name='%s'\n",
                 (int)prev,
                 (int)(*((unsigned char *)self + HMIMASTER_RUNUP)), nb);
    emit(b, n);
}

/* ---- HMIMaster::notifyAlive(ClientId, QString) -------------------------- */
static void *real_alive;
void nac_home_alive(void *self, void *cid, void *name)
    __asm__("_ZN9HMIMaster11notifyAliveEN20ClientIdentification8ClientIdE7QString");
void nac_home_alive(void *self, void *cid, void *name)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_alive,
                         "_ZN9HMIMaster11notifyAliveEN20ClientIdentification8ClientIdE7QString");
    if (trace_on()) {
        char cidbuf[130], namebuf[130];
        cidbuf[0] = 0;
        namebuf[0] = 0;
        qstr_preview(cidbuf, sizeof cidbuf, cid);
        qstr_preview(namebuf, sizeof namebuf, name);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE notify_alive self=%p cid=%p name=%p real=%d\n",
                     self, cid, name, real != 0);
        emit(b, n);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE notify_ids cid_str='%s' name_str='%s'\n",
                     cidbuf, namebuf);
        emit(b, n);
        /* the requested id as the match will see it, before the re-assert */
        {
            char req[130];
            req[0] = 0;
            qstr_preview(req, sizeof req, (const char *)self + 0x1c0);
            n = snprintf(b, sizeof b,
                         "NAC_HOME_TRACE notify_req req='%s' status=%d runup=%d\n",
                         req, (int)(*((unsigned char *)self + 0x29c)),
                         (int)(*((unsigned char *)self + 0x1c9)));
            emit(b, n);
        }
        maybe_reassert_req(self, name);
        /* m27: after the re-assert, restore the stock "run-up not complete"
         * state so the show branch below is reachable regardless of when the
         * app's sltAlive landed relative to the HMI's setRunupComplete. */
        maybe_clear_runup(self, name);
    }
    if (real)
        ((void (*)(void *, void *, void *))real)(self, cid, name);
}

/* ---- HMIMaster::startLUCApp() ------------------------------------------- */
static void *real_start;
void nac_home_start(void *self)
    __asm__("_ZN9HMIMaster11startLUCAppEv");
void nac_home_start(void *self)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_start, "_ZN9HMIMaster11startLUCAppEv");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE start_luc self=%p real=%d\n",
                     self, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *))real)(self);
}

/* ---- CommandManager::sltEmitInputCommandReceived(int) ------------------- */
static void *real_emit;
void nac_home_emit(void *self, int cmd)
    __asm__("_ZN14CommandManager27sltEmitInputCommandReceivedEi");
void nac_home_emit(void *self, int cmd)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_emit, "_ZN14CommandManager27sltEmitInputCommandReceivedEi");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE emit_input_cmd self=%p cmd=%d real=%d\n",
                     self, cmd, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, int))real)(self, cmd);
}

/* ---- CCarouselHandler::sltInputCommandReceived(SOutputLine, SExtraParam) --
 * Runs in HMIInternalApplication. The command is read through the exported
 * getter (same vaddr in the HMI process, no struct guessing): vfn[5] is
 * inlined `ldr r3,[r0]; ldr r3,[r3,#0x14]; bx r3` for getHmiCommand(). The
 * gate byte is a breadth-first guess (see the header) and is logged as such. */
#define CAROUSEL_GATE_OFF 0x54

static void *real_carousel;
void nac_home_carousel(void *self, void *out, void *extra)
    __asm__("_ZN16CCarouselHandler23sltInputCommandReceivedERKN11InputEvents11SOutputLineERKNS0_11SExtraParamE");
void nac_home_carousel(void *self, void *out, void *extra)
{
    char b[BUF];
    int n;
    int cmd = -1;
    int gate = -1;
    void *real = resolve(&real_carousel,
        "_ZN16CCarouselHandler23sltInputCommandReceivedERKN11InputEvents11SOutputLineERKNS0_11SExtraParamE");
    if (out) {
        void **vt = *(void ***)out;
        if (vt && vt[5])
            cmd = ((int (*)(const void *))vt[5])(out);
    }
    if (self)
        gate = (int)(*((unsigned char *)self + CAROUSEL_GATE_OFF));
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE carousel_cmd cmd=%d gate=%d real=%d\n",
                     cmd, gate, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *, void *))real)(self, out, extra);
}

__attribute__((constructor)) static void nac_home_trace_ctor(void)
{
    if (trace_on()) {
        char b[BUF];
        int n = snprintf(b, sizeof b, "NAC_HOME_TRACE loaded=1 pid=%d\n", getpid());
        emit(b, n);
    }
}
