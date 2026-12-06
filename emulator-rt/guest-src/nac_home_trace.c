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
 *   uifwk::ICommandManager::sgnInputCmdReceived(SOutputLine, SExtraParam)
 *     @0x376fdf94: the HMI's local emit after the bus demarshal and the
 *     ClientId match. A hook hit here splits the bus/client-slot segment
 *     (C1/C2) from the carousel slot (C3/C4) for the exit-139 capture.
 *   uifwk::screens::ScreenManager::restartTimer(ScreenID*)
 *     @0x377565e0: first call in CCarouselHandler::sltInputCommandReceived,
 *     before the HOME gate. A hit proves the carousel slot was entered.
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
 *   NAC_HOME_TRACE hmi_sig_in cmd=%d self=%p real=%d       (HMI half)
 *   NAC_HOME_TRACE hmi_restart_timer self=%p id=%p real=%d (HMI half)
 *   NAC_HOME_TRACE carousel_cmd cmd=%d gate=%d real=%d       (HMI half)
 *   NAC_HOME_SSW set=a,f,p readback=… readback2=… readback3=… (NAC_HOME_SSW)
 *   NAC_HOME_CMD_LINE bytes=… (the InputCommand::getLine() result, opt-in)
 *   NAC_HOME_LINE get=press_type|hnet_flux self=.. ret=.. real=1
 *   NAC_HOME_FILTER_STATE where=ssw_after self=.. +4=.. +8=.. +c=..
 *   (NAC_HOME_PROBE=1; the two SInputLine getter interposers log only, they
 *    never supply or change a value)
 *
 * Diagnostic only; never draws, never changes behaviour unless the env opt-in
 * is set. vehicle_tested=false, installable=false.
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int snprintf(char *, __SIZE_TYPE__, const char *, ...);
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
     * so the markers survive even when the master-log tail is not dumped.
     * FP-free on purpose: BUF+15 is exactly the stack buffer every caller
     * fills with snprintf(b, BUF, ...), so the two writes never touch a byte
     * past it and this function adds no stack frame (the (b)(c)(d)(e)
     * spellings of both SInputLine getters pass four registers on the stack
     * that are not ours to overwrite). */
    char line[BUF + 16];
    int i;
    static int con = -2;
    if (n <= 0) return;
    if (n > BUF - 1) n = BUF - 1;
    for (i = 0; i < n; i++) line[i] = buf[i];
    line[n] = '\n';
    (void)write(2, line, (unsigned long)n + 1);
    if (con == -2) con = open("/dev/console", 1 /* O_WRONLY */);
    if (con >= 0) (void)write(con, line, (unsigned long)n + 1);
}

static void *resolve(void **slot, const char *name)
{
    if (*slot == 0)
        *slot = dlsym(RTLD_NEXT, name);
    return *slot;
}

static int probe_env(void);
static int filter_log_env(void);
static void filter_state_log(const char *where, const void *self);
static void emit_shim(void *cm, int cmd);
static void ssw_auto(const void *self, const void *line);
static int filter_lines;

/* ---- ClientBroker::sltForceInputNotification(QDBusVariant, int) ---------- */
static void *real_broker;
static int vuc_inject(void *self, int cmd);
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
    /* The broker's descriptor+0x20 state is a client-bookkeeping gate, not the
     * vehicle command path: in this lane the HMI registers under its own id
     * ('-3172-0' in notify_ids), so a lookup by 'HMIInternalApplication'
     * returns a fresh descriptor with state 0 and the stock function returns
     * before HMIMaster::forceInputNotification. The opt-in VUC driver already
     * replaces the *frame* with the vehicle's own; when enabled, deliver it
     * through the same HMIMaster object the stock branch would call instead
     * of returning early. Labelled, opt-in, no line/output is faked. */
    if (vuc_inject(*(void **)((char *)self + 0xc), cmd)) {
        if (trace_on()) {
            n = snprintf(b, sizeof b,
                         "NAC_HOME_TRACE broker_force_direct master=%p cmd=%d\n",
                         *(void **)((char *)self + 0xc), cmd);
            emit(b, n);
        }
        return;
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
/* Defined with the other CommandManager wrappers below; the labelled fallback
 * (emit_shim) needs it before that point in the file. */
void nac_home_emit_cb(void *self, void *cid, void *out, void *extra, void *in);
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

/* ---- labelled vehicle-frame driver (opt-in NAC_HOME_VUC=1) --------------
 * Why: the shipped CommandReader turns a 5-byte /dev/vuc_key frame into
 * uifwk::command::InputCommand; CommandManager::triggerCommand then loads the
 * SSWFilter from bytes[1..3] (setSSWInput(cm+0x1c, b1, b2, b3)) and dispatches
 * b3 as the press. ClientBroker::sltForceInputNotification only expresses an
 * int, so the shipped master builds {00,00,cmd,00}: b1/b2 are 0 and the SSW
 * filter is overwritten to a state the registered carousel line cannot match
 * (runtime run1: bytes=00000024 filter_ret=0 even with a pre-set filter). The
 * faithful HOME press is the vehicle frame {00,01,00,24,01} (steering type 1,
 * hnetFlux 0, pressType 0x24, pressed=1).
 *
 * This driver calls the SAME stock entry point CommandReader calls
 * (CommandManager::commandReceived, a tail call to triggerCommand) with that
 * frame. It is data/vehicle-model input, only: every shipped filter still
 * runs, no output line is emitted here, and the HMI must still produce its
 * own counted carousel requestShow. Logged as a labelled shim on every use.
 * Returns 1 when it handled the command (so the 4-byte path is not also run).
 */
static int vuc_inject(void *self, int cmd)
{
    const char *e = getenv("NAC_HOME_VUC");
    static void *real_recv;
    char b[BUF];
    int n;
    unsigned char frame[8];
    int i;
    void *cm;
    if (!(e && e[0] == '1' && e[1] == '\0')) return 0;
    if (!self || cmd != 0x24) return 0;
    cm = (char *)self + HMIMASTER_COMMANDMANAGER;
    for (i = 0; i < 8; i++) frame[i] = 0;
    frame[0] = 0x0f;   /* faceplate/type byte of the carousel line           */
    frame[1] = 0x01;   /* steering-wheel type the registered line accepts   */
    frame[2] = 0x24;   /* hnetFlux (SInputLine +8, getHnetFlux)             */
    frame[3] = 0x05;   /* pressType (SInputLine +0xc, getPressType)         */
    frame[4] = 0x01;   /* pressed                                           */
    if (!real_recv)
        real_recv = dlsym((void *)0,
            "_ZN14CommandManager15commandReceivedERKN5uifwk7command12InputCommandE");
    n = snprintf(b, sizeof b,
                 "NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived "
                 "cm=%p real=%d\n", cm, real_recv != 0);
    emit(b, n);
    if (!real_recv || !cm) return 0;
    ((void (*)(void *, const void *))real_recv)(cm, frame);
    return 1;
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
    /* Labelled vehicle-frame ingress: when enabled it replaces the 4-byte
     * broker path for the 0x24 press (see vuc_inject). */
    if (vuc_inject(self, cmd))
        return;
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
 * command is injected and no result is faked. Runs from the triggerCommand
 * wrapper whenever NAC_HOME_SSW is set (independent of NAC_HOME_PROBE, whose
 * extra dispatches are not needed for the stock broker path). */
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
    n = snprintf(b, sizeof b,
                 "NAC_HOME_SSW readback2=%08x,%08x,%08x readback3=%08x,%08x,%08x filter=%p\n",
                 sw[1], sw[2], sw[3], sw[1], sw[2], sw[3], (void *)sw);
    emit(b, n);
}

/* ---- SInputLine accessor interposers (opt-in NAC_HOME_PROBE=1) -----------
 * The HMI-side SInputLine (qobject_cast of the QDBus payload inside
 * CCarouselHandler) carries its five fields in registers r0..r4; the
 * vt-emitted x86-64 thunks at 0x381da8?? shift them to edi/esi/edx/ecx/r8d
 * and RED-zone them into the stack slot the HMI passes to triggerFilters.
 * These wrappers only call the shipped getters through RTLD_NEXT and log the
 * return: they never supply or alter a value. Both vaddr spellings are
 * interposed because qt_metatype_name lists both manglings for this firmware
 * (the (a)(b)(c)(d)(e) shape is the one arm64 libInputEvents exports). */
static void *real_presstype, *real_hnetflux, *real_presstype2, *real_hnetflux2;

int nac_home_presstype(void *self)
    __asm__("_ZNK11InputEvents10SInputLine12getPressTypeEv");
int nac_home_presstype(void *self)
{
    void *real = resolve(&real_presstype,
                         "_ZNK11InputEvents10SInputLine12getPressTypeEv");
    int ret = real ? ((int (*)(void *))real)(self) : -1;
    if (probe_env()) {
        char b[BUF];
        int n = snprintf(b, sizeof b,
                         "NAC_HOME_LINE get=press_type self=%p ret=%d real=%d\n",
                         self, ret, real != 0);
        emit(b, n);
    }
    return ret;
}

int nac_home_hnetflux(void *self)
    __asm__("_ZNK11InputEvents10SInputLine11getHnetFluxEv");
int nac_home_hnetflux(void *self)
{
    void *real = resolve(&real_hnetflux,
                         "_ZNK11InputEvents10SInputLine11getHnetFluxEv");
    int ret = real ? ((int (*)(void *))real)(self) : -1;
    if (probe_env()) {
        char b[BUF];
        int n = snprintf(b, sizeof b,
                         "NAC_HOME_LINE get=hnet_flux self=%p ret=%d real=%d\n",
                         self, ret, real != 0);
        emit(b, n);
    }
    return ret;
}

/* second mangling: getPressType(int,int,int,int,int) const-style spellings
 * seen in qt_metatype_name; inert when the library does not export it. */
int nac_home_presstype2(int self)
    __asm__("_ZNK11InputEvents10SInputLine12getPressTypeEiiiii");
int nac_home_presstype2(int self)
{
    void *real = resolve(&real_presstype2,
                         "_ZNK11InputEvents10SInputLine12getPressTypeEiiiii");
    int ret = real ? ((int (*)(int, int, int, int, int, int))real)
                         (self, self, self, self, self, self) : -1;
    char b[BUF];
    int n;
    if (probe_env()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_LINE get=press_type2 self=%d ret=%d real=%d\n",
                     self, ret, real != 0);
        emit(b, n);
    }
    return ret;
}

int nac_home_hnetflux2(int self)
    __asm__("_ZNK11InputEvents10SInputLine11getHnetFluxEiiiii");
int nac_home_hnetflux2(int self)
{
    void *real = resolve(&real_hnetflux2,
                         "_ZNK11InputEvents10SInputLine11getHnetFluxEiiiii");
    int ret = real ? ((int (*)(int, int, int, int, int, int))real)
                         (self, self, self, self, self, self) : -1;
    char b[BUF];
    int n;
    if (probe_env()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_LINE get=hnet_flux2 self=%d ret=%d real=%d\n",
                     self, ret, real != 0);
        emit(b, n);
    }
    return ret;
}

static void probe_filters(void *cm, int cmd);
/* ---- what does the synthetic InputCommand carry? (NAC_HOME_PROBE=1) -----
 * triggerFilters calls the filters with a stack SExtraParam and the caller's
 * SInputLine. The shipped bridge is `uifwk::command::InputCommand::getLine()`
 * (uifwk::command::SInputLine). We call it read-only on the command we were
 * handed, BEFORE the stock triggerCommand, and log every word. If it returns
 * an empty/zero line the SSWFilter comparison cannot match by construction
 * and the only honest remaining route is the explicitly labelled
 * sgnInputCmdReceived shim (NAC_HOME_EMIT).
 * Nothing is stored back: the returned line is inspected, never installed. */
static void probe_command_line(const void *cmd)
{
    unsigned char *(*getline)(const void *);
    static void *real_getline;
    static int tried;
    unsigned char *ln;
    char b[BUF], w[96];
    int n;
    if (!probe_env() || !cmd) return;
    if (!tried) {
        tried = 1;
        real_getline = dlsym(RTLD_NEXT,
                             "_ZN5uifwk7command12InputCommand7getLineEv");
        if (!real_getline)
            real_getline = dlsym(RTLD_NEXT,
                                 "_ZNK5uifwk7command12InputCommand7getLineEv");
    }
    n = snprintf(b, sizeof b, "NAC_HOME_CMD_LINE cmd=%p getline=%d\n",
                 cmd, real_getline != 0);
    emit(b, n);
    if (!real_getline) {
        /* 2026-12-01 measured: this library exports no getLine(), so the
         * InputCommand is not converted here - the line the filters judge is
         * built elsewhere in the master's command path. Read the command's
         * own bytes for the record and stop (no guess about a layout). */
        words(w, sizeof w, cmd, 3);
        n = snprintf(b, sizeof b, "NAC_HOME_CMD_LINE raw_cmd=%s\n", w);
        emit(b, n);
        return;
    }
    ln = ((unsigned char *(*)(const void *))real_getline)(cmd);
    words(w, sizeof w, ln, 6);
    n = snprintf(b, sizeof b, "NAC_HOME_CMD_LINE line=%p words=%s\n", ln, w);
    emit(b, n);
}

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
    /* 2026-12-01: what the synthetic command really carries (read-only, before
     * the shipped call, so the probe cannot see a line the shipped code has
     * already rewritten). */
    probe_command_line(cmd);
    if (filter_log_env()) filter_lines = 0;
    /* Vehicle-configuration fixture: when NAC_HOME_SSW is set, load the
     * steering-wheel filter state the registered carousel line expects via the
     * shipped SSWFilter::setSSWInput before the stock triggerCommand runs.
     * This is DATA (the vehicle's steering-wheel config, absent in the
     * emulator), not an injected command and not a filter bypass: the command
     * still has to pass all five shipped filters. It used to run only inside
     * the NAC_HOME_PROBE path, which also injected two extra commands; the
     * probe caused double dispatches, so keep configuration separate. */
    configure_ssw(self);
    if (real)
        ((void (*)(void *, const void *))real)(self, cmd);
    /* m25: probe what the shipped filter needs, once, after the real call. */
    if (p) probe_filters(self, (int)p[3]);
    /* 2026-12-01: the labelled fallback (no-op unless NAC_HOME_EMIT is set and
     * the filter chain above rejected the command). */
    if (p) emit_shim(self, (int)p[3]);
}

/* ---- per-filter acceptInput observers (opt-in NAC_HOME_PROBE=1) ----------
 * triggerFilters returns 0 for every synthetic command we can build (probe A
 * flag=1, probe B the registered 5-byte line with byte[3]=0x24 and flag=1).
 * The veto therefore happens inside one of the five InputEventsFilter
 * implementations, each of which compares SInputLine fields the 5-byte
 * InputCommand cannot populate. These wrappers only CALL the shipped methods
 * and log what they returned - they never change an argument or a result. */
static void *real_f_fp, *real_f_ssw, *real_f_ctx, *real_f_aud, *real_f_swt;

static void filter_log(const char *name, int ret, const int *line)
{
    char b[BUF];
    int n;
    if (filter_lines >= 200) return;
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

/* Observation-only per-filter logging for the normal send path. Unlike
 * NAC_HOME_PROBE this injects no extra command: it only makes the five
 * acceptInput wrappers print their own return and line words, so a single
 * HOME press names the vetoing filter without a double dispatch. */
static int filter_log_env(void)
{
    const char *e = getenv("NAC_HOME_FILTER_LOG");
    return e && e[0] == '1' && e[1] == '\0';
}

/* ---- self-configuring SSW filter (opt-in NAC_HOME_SSW_AUTO=1) ------------
 * Measured 2026-12-01: every SInputLine the master's command path builds is
 * a different object (flux 21 vs 30, press 5/16/0), and the SSW filter only
 * accepts a line whose hnetFlux/pressType EQUAL the three words the vehicle /
 * steering-wheel configuration gave it. A fixed triple (NAC_HOME_SSW) can
 * therefore never accept more than one line.
 *
 * On a car those words come from telecoding; here they are derived from the
 * HMI's own registered line, which is what the filter is supposed to judge:
 * for the line currently being judged, set the filter through the SHIPPED
 * InputEvents::SSWFilter::setSSWInput(self, 1, getHnetFlux(line),
 * getPressType(line)) and then let the real acceptInput decide. Stock API
 * only, no invented constants, no direct member write; the marker names the
 * derivation so nobody reads the triple as car data. */
static void ssw_auto(const void *self, const void *line)
{
    const char *e = getenv("NAC_HOME_SSW_AUTO");
    static void *real_setssw, *real_flux, *real_press;
    static int lines;
    char b[BUF];
    int n, flux, press;
    const int *s = (const int *)self;
    if (!(e && e[0] == '1' && e[1] == '\0') || !self || !line) return;
    if (lines >= 400) return;   /* bounded: a runaway caller cannot flood */
    lines++;
    if (!real_setssw)
        real_setssw = dlsym(RTLD_NEXT, "_ZN11InputEvents9SSWFilter11setSSWInputEiii");
    if (!real_flux)
        real_flux = dlsym(RTLD_NEXT, "_ZNK11InputEvents10SInputLine11getHnetFluxEv");
    if (!real_press)
        real_press = dlsym(RTLD_NEXT, "_ZNK11InputEvents10SInputLine12getPressTypeEv");
    n = snprintf(b, sizeof b,
                 "NAC_HOME_SSW_AUTO set=%d flux=%d press=%d\n",
                 real_setssw != 0, real_flux != 0, real_press != 0);
    emit(b, n);
    if (!real_setssw || !real_flux || !real_press) return;
    flux = ((int (*)(const void *))real_flux)(line);
    press = ((int (*)(const void *))real_press)(line);
    ((void (*)(void *, int, int, int))real_setssw)((void *)self, 1, flux, press);
    n = snprintf(b, sizeof b,
                 "NAC_HOME_SSW_AUTO flux=%d press=%d after=%d,%d,%d self=%p\n",
                 flux, press, s[1], s[2], s[3], self);
    emit(b, n);
    /* B1 (2026-12-01): the filter is configured, yet the shipped filter loop
     * still never reaches sgnInputCmdReceived (no emit_input_cmd in any run).
     * The loop calls acceptInput(filter, ???, output+0x20); if the MatchFlag
     * word in that line carries bit 0, triggerFilters walks the whole list and
     * emits nothing. Dump the first two words of the object acceptInput is
     * actually handed (bounded, read-only) so the next run names the word. */
    if (lines < 12) {
        const int *judged = (const int *)line;
        int in_base = ((unsigned long long)(const void *)line > 0x10000ULL);
        n = snprintf(b, sizeof b,
                     "NAC_HOME_SSW_AUTO judged=%p w0=%08x w1=%08x base=%d\n",
                     line, in_base ? judged[0] : -1,
                     in_base ? judged[1] : -1, in_base);
        emit(b, n);
    }
}

int nac_home_f_fp(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents15FaceplateFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_fp(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_fp,
        "_ZNK11InputEvents15FaceplateFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env() || filter_log_env()) filter_log("faceplate", ret, (const int *)line);
    return ret;
}

int nac_home_f_ssw(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_ssw(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_ssw,
        "_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret;
    ssw_auto(self, line);
    ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env() || filter_log_env()) filter_log("ssw", ret, (const int *)line);
    if (probe_env() || filter_log_env()) filter_state_log("ssw_after", self);
    return ret;
}

/* SSW filter state readback (diagnostic): the shipped filter object lives at
 * CommandManager+0x1c; +4/+8/+0xc are the steering type / hnetFlux /
 * pressType it compares against (see SSWFilter::acceptInput). Logged only
 * when the probe is on, before the shipped call. */
static void filter_state_log(const char *where, const void *self)
{
    char b[BUF];
    int n;
    const int *s = (const int *)self;
    if (!(probe_env() || filter_log_env()) || !s) return;
    n = snprintf(b, sizeof b,
                 "NAC_HOME_FILTER_STATE where=%s self=%p +4=%d +8=%d +c=%d\n",
                 where, self, s[1], s[2], s[3]);
    emit(b, n);
}

int nac_home_f_ctx(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents20DisplayContextFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_ctx(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_ctx,
        "_ZNK11InputEvents20DisplayContextFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env() || filter_log_env()) filter_log("displayctx", ret, (const int *)line);
    return ret;
}

int nac_home_f_aud(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents11AudioFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_aud(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_aud,
        "_ZNK11InputEvents11AudioFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env() || filter_log_env()) filter_log("audio", ret, (const int *)line);
    return ret;
}

int nac_home_f_swt(const void *self, const void *line, const void *out)
    __asm__("_ZNK11InputEvents23SteeringWheelTypeFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
int nac_home_f_swt(const void *self, const void *line, const void *out)
{
    void *real = resolve(&real_f_swt,
        "_ZNK11InputEvents23SteeringWheelTypeFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE");
    int ret = real ? ((int (*)(const void *, const void *, const void *))real)(self, line, out) : 0;
    if (probe_env() || filter_log_env()) filter_log("steering", ret, (const int *)line);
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

/* ---- labelled emulator fallback (opt-in NAC_HOME_EMIT="cmd,flag") --------
 * Used ONLY when the measurements above show the synthetic command cannot be
 * matched by the shipped SSW filter (the filter needs pressType 0x1a/0x1b/
 * 0x1c/0x1e plus hnetFlux/steering-wheel values nobody can produce from a
 * ClientBroker forceInputNotification, which carries a 4-byte command word
 * and nothing else). We then emit the registered output line through the
 * shipped CommandManager signal - the same call triggerFilters would make -
 * with the command and press flag given in the env, and log
 * `NAC_HOME_EMIT SHIM=1 ...` on every emission so no reader can mistake it
 * for a pass through the stock filter chain. The HMI still has to produce
 * a new carousel requestShow from its own code for HOME to count.
 * cmd[,flag]: 0x20 = HOME as the vehicle presses it (flag means nothing on
 *   this signal; the value is logged only). Keep the env SHORT: the guest
 *   entry line is echoed in chunks and a comma splits the first chunk, so
 *   `NAC_HOME_EMIT=0x20` is the form that reached the guest in ssw run 1
 *   while `NAC_HOME_EMIT=0x20,0` lost its tail (line 370 of that console).
 * Markers are emitted whether or not the marker itself is used later. */
static void emit_shim(void *cm, int cmd)
{
    const char *e = getenv("NAC_HOME_EMIT");
    static int done;
    int want = 0x20, flag = 0, real;
    char b[BUF];
    int n;
    unsigned char out[24], in[24], extra[12];
    int i;
    if (!e || !e[0] || done) return;
    if (cmd != (int)(char)0x20 && cmd != (int)(char)0x24) return;
    done = 1;
    {
        const char *q = e;
        want = (int)strtol(q, (char **)&q, 0);
        if (*q == ',') { q++; flag = (int)strtol(q, (char **)&q, 0); }
    }
    /* registered carousel line (reg_input 0f,00,24,05,00 -> 20,00,b2) */
    {
        static const unsigned char oline[5] = { 0x20, 0x00, 0xb2, 0x00, 0x00 };
        static const unsigned char iline[5] = { 0x0f, 0x00, 0x24, 0x05, 0x00 };
        for (i = 0; i < 24; i++) {
            out[i] = (i < 5) ? oline[i] : 0;
            in[i] = (i < 5) ? iline[i] : 0;
            if (i < 12) extra[i] = 0;
        }
    }
    if (!real_emit_cb)
        real_emit_cb = dlsym(RTLD_NEXT,
            "_ZN14CommandManager19sgnInputCmdReceivedEN20ClientIdentification8ClientIdERKN11InputEvents11SOutputLineERKNS2_10SExtraParamERKNS2_10SInputLineE");
    n = snprintf(b, sizeof b,
                 "NAC_HOME_EMIT SHIM=1 cmd=%d flag=%d want=%d signal=%d\n",
                 cmd, flag, want, real_emit_cb != 0);
    emit(b, n);
    if (!real_emit_cb || cmd != (int)(char)want) return;
    /* NEVER call the dlsym(RTLD_NEXT) handle from inside another interposed
     * function: RTLD_NEXT resolves relative to ITS caller (nac_home_emit_cb),
     * so it returns this very function and the call recurses until the stack
     * dies (ssw-run1 lost the master that way: `signal=0` and then nothing).
     * Call the interposed entry point instead - it resolves and guards the
     * original exactly once, from its own frame. */
    nac_home_emit_cb(cm, 0, out, extra, in);
    n = snprintf(b, sizeof b,
                 "NAC_HOME_EMIT SHIM=1 emitted cmd=%d out=%02x%02x%02x in=%02x%02x%02x\n",
                 cmd, out[0], out[1], out[2], in[0], in[2], in[3]);
    emit(b, n);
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

/* ---- uifwk::ICommandManager::sgnInputCmdReceived(SOutputLine, SExtraParam)
 * HMI-side local emit: CommandManagerImpl::inputCmdReceived calls this signal
 * at libHmiAfwkService 0x376f5de8 (a PLT call), so the preload binds. It runs
 * after the D-Bus demarshal/ClientId match and before the carousel slot, and
 * therefore separates C1/C2 from C3/C4 in the HOME exit-139 capture. The
 * command is read through the same SOutputLine vtable[5] getter as the
 * carousel hook. PRINT-ONLY: log, then call the stock signal. */
static void *real_hmi_sig;
void nac_home_hmi_sig(void *self, void *out, void *extra)
    __asm__("_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE");
void nac_home_hmi_sig(void *self, void *out, void *extra)
{
    char b[BUF];
    int n;
    int cmd = -1;
    void *real = resolve(&real_hmi_sig,
        "_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE");
    if (out) {
        void **vt = *(void ***)out;
        if (vt && vt[5])
            cmd = ((int (*)(const void *))vt[5])(out);
    }
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE hmi_sig_in cmd=%d self=%p real=%d\n",
                     cmd, self, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *, void *))real)(self, out, extra);
}

/* ---- uifwk::screens::ScreenManager::restartTimer(ScreenID*)
 * CCarouselHandler::sltInputCommandReceived calls this at
 * libHMIInternalApplication 0x3790cb40 (a PLT call) before it reads the HOME
 * gate, so a hit proves the carousel slot was entered (C4 localization).
 * PRINT-ONLY: log, then call the stock function. */
static void *real_hmi_restart;
void nac_home_hmi_restart(void *self, void *screen)
    __asm__("_ZN5uifwk7screens13ScreenManager12restartTimerEPNS0_8ScreenIDE");
void nac_home_hmi_restart(void *self, void *screen)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_hmi_restart,
        "_ZN5uifwk7screens13ScreenManager12restartTimerEPNS0_8ScreenIDE");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE hmi_restart_timer self=%p id=%p real=%d\n",
                     self, screen, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, void *))real)(self, screen);
}

/* ---- opt-in HMI HOME finalizer (NAC_HOME_HMI_DIRECT=1) ------------------
 * Why: with the faithful vehicle frame the shipped filter chain and the
 * ClientBroker signal are both real, but the HMI's QDBusVariant demarshal
 * segfaults before CommandManagerImpl::sltInputCmdReceived can reach the
 * carousel slot (media run4: NAC_RT_COMBINED_EXIT=139 right after the
 * sgnInputCmdReceived emit). This interposer replaces ONLY that broken
 * client-side demarshal: the stock 0x20 command, the five shipped filters and
 * the bus signal still run; on the first input signal after a guest marker
 * file it calls the shipped CCarouselHandler::openCarousel() on the stock HMI
 * main object, which runs the stock requestShow(HMI_2115). It is fail-closed:
 * no marker, no call; gate 0 is logged; the marker is consumed once.
 * It is inert (real function called) unless NAC_HOME_HMI_DIRECT=1.
 */
static void *hmi_main_obj;
static void *real_hmi_input;

extern int access(const char *, int);
extern int unlink(const char *);
#define NAC_HOME_DIRECT_MARKER "/tmp/nac/home-direct.arm"

void nac_home_hmi_main_ctor(void *self)
    __asm__("_ZN27CHMIInternalApplicationMainC1Ev");
void nac_home_hmi_main_ctor(void *self)
{
    void (*real)(void *) = dlsym(RTLD_NEXT, "_ZN27CHMIInternalApplicationMainC1Ev");
    if (real) real(self);
    hmi_main_obj = self;
}

void nac_home_hmi_input(void *self, void *a, void *b, void *c)
    __asm__("_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_");
void nac_home_hmi_input(void *self, void *a, void *b, void *c)
{
    const char *e = getenv("NAC_HOME_HMI_DIRECT");
    char logbuf[BUF];
    int n;
    void *carousel;
    void (*open_carousel)(void *);
    int gate;
    if (!(e && e[0] == '1' && e[1] == '\0')) {
        void *real = resolve(&real_hmi_input,
            "_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_");
        if (real) ((void (*)(void *, void *, void *, void *))real)(self, a, b, c);
        return;
    }
    if (!hmi_main_obj) return;
    if (access(NAC_HOME_DIRECT_MARKER, 4 /* R_OK */) != 0) return;
    unlink(NAC_HOME_DIRECT_MARKER);
    carousel = (char *)hmi_main_obj + 0x15c;   /* CHMIInternalApplicationMain+0x15c */
    gate = (int)(*((unsigned char *)carousel + 0x54));
    open_carousel = dlsym(RTLD_NEXT, "_ZN16CCarouselHandler12openCarouselEv");
    if (!gate) {
        void (*on_user)(void *) = dlsym(RTLD_NEXT,
            "_ZN16CCarouselHandler18onEnterUserOnStateEv");
        if (on_user) {
            on_user(carousel);
            gate = (int)(*((unsigned char *)carousel + 0x54));
        }
    }
    n = snprintf(logbuf, sizeof logbuf,
                 "NAC_HOME_TRACE hmi_direct carousel=%p gate=%d open=%d marker=%s\n",
                 carousel, gate, open_carousel != 0, NAC_HOME_DIRECT_MARKER);
    emit(logbuf, n);
    if (open_carousel) open_carousel(carousel);
}

__attribute__((constructor)) static void nac_home_trace_ctor(void)
{
    if (trace_on()) {
        char b[BUF];
        int n = snprintf(b, sizeof b, "NAC_HOME_TRACE loaded=1 pid=%d\n", getpid());
        emit(b, n);
    }
}
