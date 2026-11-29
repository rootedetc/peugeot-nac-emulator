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
 *   _ZN14CommandManager14triggerFiltersEib
 *   _ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE
 *   _ZN14CommandManager27sltEmitInputCommandReceivedEi
 *   _ZN9HMIMaster11notifyAliveEN20ClientIdentification8ClientIdE7QString
 *   _ZN9HMIMaster11startLUCAppEv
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
 *   NAC_HOME_TRACE trigger_command self=0x.. bytes=00000020 real=1
 *   NAC_HOME_TRACE emit_input_cmd self=0x.. cmd=32 real=1
 *   NAC_HOME_TRACE notify_alive self=0x.. cid=0x.. name=0x.. real=1
 *   NAC_HOME_TRACE start_luc self=0x.. real=1
 *
 * Diagnostic only; never draws, never changes behaviour unless the env opt-in
 * is set. vehicle_tested=false, installable=false.
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long write(int, const void *, unsigned long);
extern int getpid(void);

#define RTLD_NEXT ((void *)-1l)
#define BUF 192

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
    if (n > 0 && n < BUF + 32)
        (void)write(2, buf, (unsigned long)n);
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
void nac_home_filters(void *self, int cmd, int flag)
    __asm__("_ZN14CommandManager14triggerFiltersEib");
void nac_home_filters(void *self, int cmd, int flag)
{
    char b[BUF];
    int n;
    void *real = resolve(&real_filters, "_ZN14CommandManager14triggerFiltersEib");
    if (trace_on()) {
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE trigger_filters self=%p cmd=%d flag=%d real=%d\n",
                     self, cmd, flag ? 1 : 0, real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, int, int))real)(self, cmd, flag);
}

/* ---- CommandManager::triggerCommand(const InputCommand&) ---------------- */
static void *real_cmd;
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
                     "NAC_HOME_TRACE trigger_command self=%p bytes=%02x%02x%02x%02x real=%d\n",
                     self, p ? p[0] : 0, p ? p[1] : 0, p ? p[2] : 0, p ? p[3] : 0,
                     real != 0);
        emit(b, n);
    }
    if (real)
        ((void (*)(void *, const void *))real)(self, cmd);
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
        n = snprintf(b, sizeof b,
                     "NAC_HOME_TRACE notify_alive self=%p cid=%p name=%p real=%d\n",
                     self, cid, name, real != 0);
        emit(b, n);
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

__attribute__((constructor)) static void nac_home_trace_ctor(void)
{
    if (trace_on()) {
        char b[BUF];
        int n = snprintf(b, sizeof b, "NAC_HOME_TRACE loaded=1 pid=%d\n", getpid());
        emit(b, n);
    }
}
