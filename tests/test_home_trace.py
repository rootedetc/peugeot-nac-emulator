#!/usr/bin/env python3
"""Contract tests for the opt-in HOME-path trace shim (no QEMU, no guest).

`emulator-rt/guest-src/nac_home_trace.c` is preloaded into the REAL
UIFwkMasterProcess only when `NAC_HOME_TRACE=1`. It logs which shipped function
ran on the HOME command path, because `sltForceInputNotification(0x20)` can
answer `reply=ok` from the ClientBroker and still never reach
`HMIMaster::forceInputNotification` (the BrokerDescriptor+0x20 precondition in
ClientBroker::sltForceInputNotification @0x3778b560).

These tests pin the log format, the exact interposed symbols, the inert-by-
default gate, the dlsym(RTLD_NEXT) null guard, the guest build/link and the
opt-in wiring (master only; the normal and DBUS_TRACE preloads unchanged).
"""
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_home_trace.c"
PREPARE = ROOT / "tools/prepare_rt.py"
HMI_START = ROOT / "emulator-rt/guest/hmi-start.sh"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"

def _flat(text):
    """Collapse whitespace so formatting changes do not break assertions."""
    return " ".join(text.split())


MARKERS = (
    "NAC_HOME_TRACE loaded=1 pid=%d",
    "NAC_HOME_TRACE broker_entry self=%p cid=%p cmd=%d real=%d",
    "NAC_HOME_TRACE force_input self=%p cmd=%d real=%d",
    "NAC_HOME_TRACE trigger_keyboard self=%p cmd=%d real=%d",
    "NAC_HOME_TRACE trigger_filters self=%p cmd=%d flag=%d real=%d",
    "NAC_HOME_TRACE trigger_command self=%p bytes=%02x%02x%02x%02x "
    "hks=%d real=%d",
    "NAC_HOME_TRACE emit_input_cmd self=%p cmd=%d real=%d",
    "NAC_HOME_TRACE notify_alive self=%p cid=%p name=%p real=%d",
    "NAC_HOME_TRACE start_luc self=%p real=%d",
    "NAC_HOME_TRACE event_guard self=%p value=%d real=%d",
    "NAC_HOME_TRACE hks_disabled self=%p value=%d real=%d",
    "NAC_HOME_TRACE runup_done self=%p real=%d after=%d",
    "NAC_HOME_TRACE last_user_context str='%s' real=%d",
    "NAC_HOME_TRACE set_main_screen str='%s' real=%d",
    "NAC_HOME_TRACE msa_broker str='%s' variant=%p real=%d",
    "NAC_HOME_TRACE notify_ids cid_str='%s' name_str='%s'",
    "NAC_HOME_TRACE hks_enable self=%p cm=%p real=1 after=%d",
    "NAC_HOME_TRACE filter_ret cmd=%d flag=%d ret=%d",
    "NAC_HOME_TRACE reg_input in=%s out=%s real=%d",
    "NAC_HOME_TRACE emit_entry self=%p out=%p in=%p real=%d",
    "NAC_HOME_TRACE emit_words out=%s in=%s",
    "NAC_HOME_TRACE hmi_sig_in cmd=%d self=%p real=%d",
    "NAC_HOME_TRACE hmi_restart_timer self=%p id=%p real=%d",
    "NAC_HOME_TRACE carousel_cmd cmd=%d gate=%d real=%d",
)

SYMBOLS = (
    "_ZN12ClientBroker25sltForceInputNotificationE12QDBusVarianti",
    "_ZN9HMIMaster22forceInputNotificationEi",
    "_ZN14CommandManager22triggerKeyboardCommandEi",
    "_ZN14CommandManager14triggerFiltersEib",
    "_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE",
    "_ZN14CommandManager27sltEmitInputCommandReceivedEi",
    "_ZN9HMIMaster11notifyAliveEN20ClientIdentification8ClientIdE7QString",
    "_ZN9HMIMaster11startLUCAppEv",
    "_ZNK14CommandManager15checkEventGuardEv",
    "_ZNK11CBlackPanel23isHKsProcessingDisabledEv",
    "_ZN9HMIMaster26sltSetFirstTimeRunupIsDoneEN20ClientIdentification8ClientIdE",
    "_ZN9HMIMaster20writeLastUserContextE7QString",
    "_ZN9HMIMaster19setMainScreenActiveE7QString",
    "_ZN16CCarouselHandler23sltInputCommandReceivedERKN11InputEvents11SOutputLineERKNS0_11SExtraParamE",
    "_ZN12ClientBroker19sltMainScreenActiveE12QDBusVariant7QString",
    "_ZN14CommandManager23sltRegisterInputCommandEN20ClientIdentification8ClientIdERKN11InputEvents10SInputLineERKNS2_11SOutputLineE",
    "_ZN14CommandManager19sgnInputCmdReceivedEN20ClientIdentification8ClientIdERKN11InputEvents11SOutputLineERKNS2_10SExtraParamERKNS2_10SInputLineE",
    "_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE",
    "_ZN5uifwk7screens13ScreenManager12restartTimerEPNS0_8ScreenIDE",
)


class TraceSourceTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_log_format_is_pinned(self):
        for marker in MARKERS:
            self.assertIn(marker, self.src, marker)
        # field order must match the documented ladder
        self.assertIn("broker_entry self=%p cid=%p cmd=%d real=%d", self.src)
        self.assertIn("trigger_command self=%p bytes=%02x%02x%02x%02x hks=%d real=%d",
                      self.src)

    def test_interposes_the_exact_shipped_symbols(self):
        for name in SYMBOLS:
            self.assertIn('__asm__("%s")' % name, self.src, name)

    def test_inert_by_default(self):
        self.assertIn('getenv("NAC_HOME_TRACE")', self.src)
        self.assertIn("cached = (e && e[0] == '1' && e[1] == '\\0') ? 1 : 0",
                      self.src)
        # the constructor logs only under the opt-in
        self.assertIn("if (trace_on()) {", self.src)

    def test_missing_symbol_cannot_break_the_master(self):
        # every original comes from RTLD_NEXT and is only called when non-NULL
        self.assertIn("dlsym(RTLD_NEXT, name)", self.src)
        # one central resolver, used by every hook
        # 17 original hooks + the five InputEventsFilter::acceptInput observers
        # added 2026-11-30 (B1: they name the vetoing filter) + the four
        # SInputLine getter interposers added 2026-12-01 (B1: what does the
        # synthetic command line carry) + the two HMI-side PC/LR markers added
        # 2026-12-06 (ICommandManager signal, ScreenManager::restartTimer).
        self.assertEqual(self.src.count("resolve(&real_"), 28)
        self.assertGreaterEqual(self.src.count("if (real)"), 8)
        self.assertIn("real ? ((int (*)(void *))real)(self) : -1", self.src)
        self.assertNotIn("real(self", self.src)
        self.assertIn("((void (*)(void *, void *, int))real)(self, cid, cmd)",
                      self.src)

    def test_qstring_preview_is_bounded_and_sanity_checked(self):
        text = self.src
        self.assertIn("static int qstr_preview(", text)
        self.assertIn("d >= 0xff000000u", text)
        self.assertIn("(d & 3u)", text)
        self.assertIn("size > 128", text)
        self.assertIn("off < -4096 || off > 4096", text)
        self.assertIn("c >= 0x20 && c < 0x7f", text)
        # no Qt API is called on the decoded object
        for banned in ("QString::", "QString(", "toUtf8", "toStdString"):
            self.assertNotIn(banned, text)

    def test_no_fake_behaviour_only_logging(self):
        # no drawing, no Qt/dbus, no writes into the frame
        for banned in ("glDraw", "QPainter", "dbus_", "eglSwapBuffers"):
            self.assertNotIn(banned, self.src)

    def test_filter_log_is_observation_only(self):
        """NAC_HOME_FILTER_LOG names the vetoing filter on the normal press.

        The probe path injects two extra commands (a double-dispatch candidate
        for the HOME exit), so the per-filter wrappers must also log behind a
        switch that does not dispatch anything.
        """
        self.assertIn('getenv("NAC_HOME_FILTER_LOG")', self.src)
        self.assertIn("probe_env() || filter_log_env()", self.src)
        self.assertIn("if (filter_log_env()) filter_lines = 0;", self.src)
        start = self.src.index("static int filter_log_env")
        fn = self.src[start:self.src.index("\n}", start) + 2]
        self.assertNotIn("triggerCommand", fn)
        q = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'NAC_HOME_FILTER_LOG'", q)
        self.assertIn("'NAC_HOME_VUC'", q)

    def test_vuc_frame_driver_is_labelled_and_stock_filtered(self):
        """HOME via the vehicle-shaped frame, not a filter bypass.

        Run1 measured the broker's 4-byte command driving triggerCommand to
        setSSWInput(cm+0x1c, 0, 0, 0x24), so triggerFilters returned 0. The
        faithful CommandReader frame is {00,01,00,24,01}; the driver must call
        the stock commandReceived with exactly that frame, log the labelled
        shim, and NOT also run the 4-byte path.
        """
        # rindex: a forward declaration of vuc_inject precedes the definition
        # (the broker hook calls the ingress from above it); the driver body
        # under contract is the definition itself.
        start = self.src.rindex("static int vuc_inject(")
        body = self.src[start:self.src.index("void nac_home_force", start)]
        self.assertIn('getenv("NAC_HOME_VUC")', body)
        self.assertIn("frame[0] = 0x0f", body)
        self.assertIn("frame[1] = 0x01", body)
        # getHnetFlux reads +8, getPressType +0xc (libHmiCommon 0x3758a8d8 /
        # 0x3758a920): the registered line 0f,00,24,05,00 therefore carries
        # flux 0x24 and pressType 5, which is what the frame must set.
        self.assertIn("frame[2] = 0x24", body)
        self.assertIn("frame[3] = 0x05", body)
        self.assertIn("frame[4] = 0x01", body)
        self.assertIn('dlsym((void *)0', body)
        self.assertIn("_ZN14CommandManager15commandReceived", body)
        self.assertIn("NAC_HOME_VUC SHIM=1 frame=0f01240501", body)
        force = self.src[self.src.index("void nac_home_force"):
                         self.src.index("/* ---- CommandManager::triggerKeyboardCommand")]
        self.assertIn("if (vuc_inject(self, cmd))\n        return;", force)
        self.assertNotIn("sgnInputCmdReceived", body)

    def test_broker_drop_dispatches_the_armed_ingress(self):
        """Wave-37: broker_entry cmd=36 fired with ZERO NAC_HOME_VUC lines and
        show_delta=0. The vehicle-frame ingress was reachable only from
        HMIMaster::forceInputNotification, but the shipped broker slot can
        return before calling it (the BrokerDescriptor+0x20 precondition), so
        the armed driver never ran. The broker hook must dispatch the armed
        ingress itself when the stock slot dropped the command, from a
        captured HMIMaster pointer."""
        broker = self.src[self.src.index(
            "void nac_home_broker(void *self, void *cid, int cmd)\n{"):
            self.src.index("/* ---- word dumps")]
        self.assertIn("force_ran = 0;", broker)
        self.assertIn("if (!force_ran) {", broker)
        self.assertIn("NAC_HOME_TRACE broker_drop cmd=%d master=%p", broker)
        self.assertIn("(void)vuc_inject(master_self, cmd);", broker)
        # force_input never runs on the vetoed path, so the master pointer
        # must be captured upstream, by every hook that receives HMIMaster:
        # force_input, notify_alive, runup_done, set_main_screen, start_luc.
        self.assertEqual(self.src.count("note_master(self);"), 5)
        self.assertIn("static void *master_self;", self.src)
        self.assertIn("static int force_ran;", self.src)

    def test_ssw_configuration_is_independent_of_the_probe(self):
        """The steering-wheel values are vehicle data, not a probe side effect.

        The stock ClientBroker 4-byte command can only pass the shipped
        SSWFilter when the filter carries the registered line's steering-wheel
        state. That configuration used to run only inside the NAC_HOME_PROBE
        path, which also injected two extra commands (double dispatch, the
        run2 exit-139 candidate). It must run from the triggerCommand wrapper
        whenever NAC_HOME_SSW is set, with no probe required.
        """
        start = self.src.index("void nac_home_cmd(")
        body = self.src[start:self.src.index("probe_filters(self", start)]
        self.assertIn("configure_ssw(self);", body)
        probe = self.src[self.src.index("static void probe_filters"):]
        self.assertIn("configure_ssw(cm);", probe)
        # configuration only: no injection, and it is gated by its own env
        ssw = self.src[self.src.index("static void configure_ssw("):
                       self.src.index("static void *real_presstype",)]
        self.assertIn('getenv("NAC_HOME_SSW")', ssw)
        self.assertIn("setSSWInput", ssw)
        self.assertNotIn("triggerCommand", ssw)


class WiringTest(unittest.TestCase):
    def test_guest_build_links_libc_and_libdl(self):
        text = PREPARE.read_text()
        start = text.index("def build_home_trace():")
        end = text.index("\ndef ", start + 10)
        body = text[start:end]
        self.assertIn("nac_home_trace.c", body)
        self.assertIn("libNacHomeTrace.so", body)
        self.assertIn("libdl.so.2", body)
        self.assertIn("libc.so.6", body)
        self.assertIn("    build_home_trace()", text)

    def test_master_only_opt_in_preload(self):
        text = HMI_START.read_text()
        self.assertIn('[ "$name" = master ]', text)
        self.assertIn('"${NAC_HOME_TRACE:-0}" = "1"', text)
        self.assertIn("libNacHomeTrace.so", text)
        # the existing paths must be unchanged when the trace is off
        self.assertIn('env LD_PRELOAD="${home_trace:+$home_trace:}'
                      '/tmp/nac/libNacStreamBridge.so"', text)
        self.assertIn('"$@" >"/tmp/nac-hmi-$name.log" 2>&1 &', text)

    def test_env_reaches_the_guest(self):
        text = QEMU_RT3.read_text()
        self.assertIn("'NAC_HOME_TRACE'", text)

    def test_hmi_side_preload_is_opt_in_and_print_only(self):
        """The carousel hook lives in HMIInternalApplication, not the master.

        apps-m21b: the master-side ladder reached trigger_filters but no
        sgnInputCmdReceived line exists (that hook belongs to the HMI), so the
        same shim must also be preloaded into the combined-lane HMI.
        """
        text = (ROOT / "emulator-rt/guest/rt-start.sh").read_text()
        self.assertIn("hmi_trace_preload() {", text)
        self.assertIn('"${NAC_HOME_TRACE:-0}" = "1"', text)
        self.assertIn("NAC_HOME_TRACE_PRELOAD_HMI=", text)
        # appended to the combined-lane HMI preload, nowhere else
        self.assertEqual(
            text.count('nac_hmi_preload="$nac_hmi_preload$(hmi_trace_preload)"'),
            1)
        src = SRC.read_text()
        # the probe only reads (a getter and one byte) and always calls through
        self.assertIn("CAROUSEL_GATE_OFF 0x54", src)
        # apps-run2/media-run2: the shim's copy of the carousel vtable getter
        # faulted before the stock handler ran, so the hooks must not read it.
        self.assertNotIn("void **vt = *(void ***)out;", src)
        self.assertIn("int cmd = -1;", src)
        self.assertIn("if (real)\n"
                      "        ((void (*)(void *, void *, void *))real)"
                      "(self, out, extra);", src)

    def test_witness_can_enable_it_and_dumps_the_markers(self):
        text = (ROOT / "tools/six_tile_witness.py").read_text()
        self.assertIn("SIX_HOME_TRACE", text)
        self.assertIn("os.environ['NAC_HOME_TRACE'] = '1'", text)
        # the master-log greps (now in the guest evidence script) must include
        # the shim markers
        script = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertGreaterEqual(script.count("NAC_HOME_TRACE"), 2)

    def test_hmi_crash_reporter_is_opt_in_and_chained_first(self):
        """HOME post-emit failures need an HMI fault PC, not a stock backtrace.

        The HMI's own installBacktracer() replaces handlers installed earlier,
        so the crash lib must be first in LD_PRELOAD and re-arm itself after
        the surface exists. Off by default; no frame or command is produced.
        """
        text = (ROOT / "emulator-rt/guest/rt-start.sh").read_text()
        start = text.index("hmi_preload() {")
        body = text[start:text.index("hmi_trace_preload() {", start)]
        self.assertIn('"${NAC_RT_CRASH_PRELOAD:-0}" = "1"', body)
        self.assertIn("/tmp/nac/libNacCrash.so", body)
        self.assertIn('printf \'%s\' "${crash}${runup}$BRIDGE_SO"', body)
        # the switch must reach the guest, not only exist in rt-start.sh
        q = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'CRASH_PRELOAD'", q)


class RequestedAppReassertTest(unittest.TestCase):
    """The HMI's own setMainScreenActive('HmiSessionState') replaces
    mRequestedAppId, so notifyAlive can never match the app (m21b/m23).

    UNCONDITIONAL since m23: the env gate was dropped because the host->guest
    env whitelist silently swallowed the knob. The shim itself is still only
    preloaded under NAC_HOME_TRACE=1, so the behaviour is as opt-in as the trace.
    """

    def setUp(self):
        self.src = SRC.read_text()

    def test_marker(self):
        self.assertIn("NAC_HOME_TRACE req_reassert name='%s' status=%d real=1",
                      self.src)
        self.assertIn("NAC_HOME_TRACE req_reassert name='%s' missing_symbol",
                      self.src)

    def test_reassert_is_unconditional(self):
        # the guard must not consult any env: the whole shim is the opt-in
        start = self.src.index("static void maybe_reassert_req")
        body = self.src[start:self.src.index("void nac_home_alive", start)]
        self.assertNotIn("getenv", body)
        self.assertNotIn("NAC_HOME_FORCE_REQ", body)
        # and it always calls through when handed a self and a name
        self.assertIn("if (!self || !name) return;", body)

    def test_uses_the_stock_setter_with_the_alive_string(self):
        # stock setter, resolved through dlsym, called with notifyAlive's own
        # param_3 (the app's alive QString) - no construction, no member write
        self.assertIn('dlsym(RTLD_NEXT, "_ZN9HMIMaster19setMainScreenActiveE7QString")',
                      self.src)
        self.assertIn("((void (*)(void *, void *))real_setmsa2)(self, name);",
                      self.src)
        self.assertIn("maybe_reassert_req(self, name);", self.src)
        # it must run BEFORE the real notifyAlive (the match happens inside it)
        body = self.src[self.src.index("void nac_home_alive(void *self, void *cid, void *name)\n    __asm__"):]
        self.assertLess(body.index("maybe_reassert_req(self, name);"),
                        body.index("((void (*)(void *, void *, void *))real)"
                                   "(self, cid, name);"))
        # and it must not fabricate the other show preconditions
        self.assertNotIn("*((unsigned char *)self + 0x1c9) =",
                         self.src)
        self.assertNotIn("*((unsigned char *)self + 0x29c) =",
                         self.src)

    def test_notify_req_reports_the_preconditions_without_fixing_them(self):
        self.assertIn("NAC_HOME_TRACE notify_req req='%s' status=%d runup=%d",
                      self.src)


class HomeEnvPassthroughTest(unittest.TestCase):
    """A HOME knob that the host never forwards is silently absent in the guest.

    m23: NAC_HOME_FORCE_REQ and NAC_HOME_CMD_CANDIDATES were set on the host
    but the guest env had only NAC_HOME_TRACE/NAC_HOME_HKS, so the re-assert
    never ran and the 0x24 candidate was never injected - the run looked like
    a firmware result while the input was simply missing.
    """

    def test_every_home_knob_documented_by_the_shim_is_forwarded(self):
        src = SRC.read_text()
        knobs = set(re.findall(r'getenv\("(NAC_HOME_[A-Z_]+)"\)', src))
        self.assertIn('NAC_HOME_HKS', knobs)
        host = QEMU_RT3.read_text()
        for knob in sorted(knobs):
            # NAC_HOME_TRACE rides the diag preamble, not the rt whitelist
            self.assertIn(f"'{knob}'", host, knob)

    def test_witness_candidates_need_no_env(self):
        """m23: the candidate list is fixed in code, 0x24 first, 0x20 fallback."""
        witness = (ROOT / "tools/six_tile_witness.py").read_text()
        self.assertIn("HOME_CMD_CANDIDATES = ('36', '32')", witness)
        self.assertNotIn("os.environ.get(\n                        "
                         "'NAC_HOME_CMD_CANDIDATES'", witness)


class UnconditionalKnobsTest(unittest.TestCase):
    def test_no_force_req_knob_remains_in_code(self):
        """The knob is gone from the shim and the host whitelist (comments may
        still explain why it was removed)."""
        src = SRC.read_text()
        self.assertNotIn('getenv("NAC_HOME_FORCE_REQ")', src)
        self.assertNotIn("'NAC_HOME_FORCE_REQ'", QEMU_RT3.read_text())


class LauncherStdinTest(unittest.TestCase):
    def test_launched_app_does_not_inherit_the_console_stdin(self):
        """apps-m6: post-launch console commands were echoed but never run."""
        text = (ROOT / "emulator-rt/guest/nac-tile-apps.sh").read_text()
        self.assertIn(") >/dev/null 2>&1 </dev/null &", text)


class EvidenceScriptTest(unittest.TestCase):
    """The dump must fit one short console line (apps-m7 truncation)."""

    def setUp(self):
        self.path = ROOT / "emulator-rt/guest/nac-evidence.sh"
        self.text = self.path.read_text()

    def test_modes_and_markers(self):
        for mode in ("finish", "timeout", "home"):
            self.assertIn(mode + ")", self.text, mode)
        for marker in ("SIX_MASTER_TAIL", "SIX_DLT", "SIX_SHOWS",
                       "SIX_WATCH_CB", "SIX_HMI_HOME_COUNT", "SIX_DONE"):
            self.assertIn(marker, self.text, marker)

    def test_every_read_is_bounded(self):
        # no bare grep over a whole large log: tail -n N first
        self.assertIn("bounded()", self.text)
        self.assertIn("tail -n", self.text)
        self.assertNotIn('grep -a NAC_DBUS_ "$WATCH"', self.text)

    def test_witness_sends_only_short_commands(self):
        text = (ROOT / "tools/six_tile_witness.py").read_text()
        for mode in ("finish", "timeout", "home"):
            self.assertIn("nac-evidence.sh " + mode, text)
        self.assertNotIn("echo SIX_SCRIPT", text)
        self.assertNotIn("echo SIX_WATCH_HOME", text)


class HomeInjectorHkEnableTest(unittest.TestCase):
    """HMIMaster only enables HKs after sltSetFirstTimeRunupIsDone (apps-m8)."""

    def setUp(self):
        self.text = (ROOT / "emulator-rt/guest/nac-home-cmd.sh").read_text()

    def test_enables_hks_with_the_stock_method_before_the_command(self):
        hk = self.text.index("hk_spec=")
        cmd = self.text.index('spec="org.ovip.uifwk|/Public/Broker|'
                              'org.ovip.uifwk.clientbroker.sltForceInputNotification')
        self.assertLess(hk, cmd)
        self.assertIn("V:s:$client", self.text)
        self.assertIn("NAC_TILE_HK_ENABLE client=$client reply=ok", self.text)

    def test_hk_enable_is_default_on_and_overridable(self):
        self.assertIn("NAC_HOME_HK_ENABLE:-1", self.text)
        self.assertIn('if [ "${NAC_HOME_HK_ENABLE:-1}" = 1 ]', self.text)

    def test_comment_records_the_reason(self):
        for marker in ("checkEventGuard", "+0x90", "setHksEnabled", "event guard"):
            self.assertIn(marker, self.text)


class InMasterHksTest(unittest.TestCase):
    """NAC_HOME_HKS=1: set CommandManager[+0x90] from inside the master."""

    def setUp(self):
        self.src = (ROOT / "emulator-rt/guest-src/nac_home_trace.c").read_text()

    def test_calls_the_exported_setter_on_the_command_manager(self):
        self.assertIn("_ZN14CommandManager13setHksEnabledEb", self.src)
        self.assertIn("#define HMIMASTER_COMMANDMANAGER 0x2a4", self.src)
        self.assertIn("#define CM_HKS_ENABLED 0x90", self.src)
        self.assertIn("(char *)self + HMIMASTER_COMMANDMANAGER", self.src)
        self.assertIn("((void (*)(void *, int))real_sethks)(cm, 1);", self.src)

    def test_opt_in_and_readback(self):
        self.assertIn('getenv("NAC_HOME_HKS")', self.src)
        self.assertIn("hks_enable self=%p cm=%p real=1 after=%d", self.src)
        self.assertIn("cm + CM_HKS_ENABLED", self.src)
        # enabled inside force_input, so triggerCommand inside the real call
        # (or the labelled vehicle-frame driver, which calls the same stock
        # commandReceived) sees the byte already set
        body = self.src.split("maybe_enable_hks(self);", 1)[1]
        self.assertIn("if (vuc_inject(self, cmd))", body[:400])
        self.assertIn("if (real)", body[:700])

    def test_env_reaches_the_guest(self):
        q = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'NAC_HOME_HKS'", q)


class BootRetryTest(unittest.TestCase):
    """A ~50 % master-init stall must not burn the lane: one labelled retry."""

    def setUp(self):
        self.text = (ROOT / "tools/six_tile_witness.py").read_text()

    def test_single_labelled_retry_on_no_master(self):
        self.assertIn("SIX_BOOT_RETRY reason=%s attempt=%d first=%s", self.text)
        self.assertIn("SIX_BOOT_RETRIES", self.text)
        self.assertIn("'no_master'", self.text)
        # the first attempt keeps its own evidence dir and its no-claim tag
        self.assertIn("s.get('tag') == 'no-master'", self.text)
        self.assertIn("'-attempt%d' % attempt", self.text)

    def test_retry_is_bounded_and_does_not_repeat_a_real_verdict(self):
        self.assertIn("if retries > 0:", self.text)
        # only a no-claim whose tag is no-master is retried (never a pass,
        # never a stalled/partial run that already got its verdict)
        self.assertIn("s.get('no_claim') and s.get('tag') == 'no-master'",
                      self.text)

    def test_summary_records_the_tag(self):
        self.assertIn("'tag': tag,", self.text)


class FilterProbeTest(unittest.TestCase):
    """m25: filter_ret=0 for 0x24 AND 0x20, so the HMI's registered line accepts
    nothing. The probe must test 'needs the press flag' and 'needs the line
    fields' SEPARATELY, through the shipped functions only."""

    def setUp(self):
        self.src = SRC.read_text()

    def test_opt_in_and_one_shot(self):
        self.assertIn('getenv("NAC_HOME_PROBE")', self.src)
        self.assertIn("static int done20, done24;", self.src)
        self.assertIn("if (cmd == 0x20) done20 = 1; else done24 = 1;", self.src)

    def test_probe_a_sets_the_press_flag(self):
        self.assertIn('"NAC_HOME_PROBE flag cmd=%d flag=1 ret=%d\\n"',
                      self.src)
        # the flag variant goes through the SAME resolved original
        self.assertIn("real_filters)(cm, cmd, 1)", self.src)

    def test_probe_b_replays_the_registered_line_bytes(self):
        # the exact words the HMI registered (m25 reg_input)
        self.assertIn("{ 0x0f, 0x00, 0x24, 0x05, 0x00 }", self.src)
        self.assertIn("{ 0x00, 0x00, 0x00, 0x24, 0x01 }", self.src)
        self.assertIn('"NAC_HOME_PROBE line bytes=%02x%02x%02x%02x%02x "',
                      self.src)

    def test_probe_never_forges_a_dispatch(self):
        # it only calls the real triggerFilters/triggerCommand and logs their
        # return; it never touches the HMI, the screen manager or a UI call
        body = self.src[self.src.index("static void probe_filters"):
                        self.src.index("/* ---- labelled emulator fallback")]
        for banned in ("requestShow", "ScreenManager", "setHksEnabled",
                       "sgnInputCmdReceived("):
            self.assertNotIn(banned, body, banned)

    def test_host_forwards_the_knob(self):
        self.assertIn("'NAC_HOME_PROBE'", QEMU_RT3.read_text())

    def test_command_line_probe_is_read_only_and_before_the_call(self):
        # the synthetic InputCommand is inspected through the shipped
        # uifwk::command::InputCommand::getLine getter, never replaced
        self.assertIn('"_ZN5uifwk7command12InputCommand7getLineEv"', self.src)
        body = self.src[self.src.index("static void probe_command_line"):
                        self.src.index("void nac_home_cmd(")]
        self.assertIn("probe_env()", body)
        for banned in ("memcpy", "strcpy", "sgnInputCmdReceived"):
            self.assertNotIn(banned, body, banned)
        call = self.src.index("void nac_home_cmd(void *self, const void *cmd)\n{")
        order = self.src[call:]
        self.assertLess(order.index("probe_command_line(cmd);"),
                        order.index("))real)(self, cmd);"))

    def test_emit_fallback_is_labelled_and_opt_in(self):
        # the only path that emits without the stock filter chain must say so
        # on every line and needs an explicit NAC_HOME_EMIT opt-in
        self.assertIn('getenv("NAC_HOME_EMIT")', self.src)
        body = self.src[self.src.index("static void emit_shim"):
                        self.src.index("/* ---- safe QString preview")]
        self.assertIn('"NAC_HOME_EMIT SHIM=1 cmd=%d flag=%d want=%d signal=%d\\n"',
                      body)
        self.assertIn('"NAC_HOME_EMIT SHIM=1 emitted cmd=%d', body)
        # only the two HOME press codes can reach it
        self.assertIn("if (cmd != (int)(char)0x20 && cmd != (int)(char)0x24) return;",
                      body)
        self.assertIn("'NAC_HOME_EMIT'", QEMU_RT3.read_text())

    def test_emit_paths_never_write_past_their_stack_buffers(self):
        # both SInputLine spellings pass four registers ON the stack; a hook
        # frame that lands exactly on them plus a 33-byte overrun would shred
        # the caller's return address. emit() is FP-free and capped at BUF-1.
        self.assertIn("line[n] = '\\n';", self.src)
        self.assertIn("if (n > BUF - 1) n = BUF - 1;", self.src)
        self.assertNotIn("extern int snprintf(char *, unsigned long,",
                         self.src)
        self.assertIn("extern int snprintf(char *, __SIZE_TYPE__,", self.src)



class RunupClearTest(unittest.TestCase):
    """m27: with runup=1 the shipped notifyAlive returns before its show branch
    (0x37764418 ldrb [r4,#0x1c9]; 0x37764420 beq 0x37764454). The shim restores
    the stock 'run-up not complete' state for APPs only."""

    def setUp(self):
        self.src = SRC.read_text()

    def test_clears_the_exact_byte_notifyalive_tests(self):
        self.assertIn("#define HMIMASTER_RUNUP 0x1c9", self.src)
        body = _flat(self.src[self.src.index("static void maybe_clear_runup"):
                              self.src.index("void nac_home_alive", self.src.index("static void maybe_clear_runup"))])
        self.assertIn("*((unsigned char *)self + HMIMASTER_RUNUP) = 0;", body)
        # only when it is actually set, and it reports prev and the new value
        self.assertIn("if (prev == 0) return;", body)
        self.assertIn("NAC_HOME_TRACE runup_cleared prev=%d now=%d name='%s'",
                      body)

    def test_never_touches_the_hmi_session_client(self):
        body = _flat(self.src[self.src.index("static int name_is_app"):
                              self.src.index("static void maybe_clear_runup")])
        self.assertIn('#define HMI_SESSION_NAME "HmiSessionState"', self.src)
        self.assertIn("if (nb[i] == 0 && sess[i] == 0) return 0;", body)
        # the call is guarded by that predicate
        clear = _flat(self.src[self.src.index("static void maybe_clear_runup"):
                               self.src.index("void nac_home_alive", self.src.index("static void maybe_clear_runup"))])
        self.assertIn("if (!name_is_app(name)) return;", clear)

    def test_runs_before_the_real_notifyalive(self):
        body = self.src[self.src.index("void nac_home_alive(void *self, void *cid, void *name)\n{"):]
        self.assertLess(body.index("maybe_clear_runup(self, name);"),
                        body.index("((void (*)(void *, void *, void *))real)"
                                   "(self, cid, name);"))

    def test_writes_only_the_one_byte_and_fakes_nothing(self):
        clear = _flat(self.src[self.src.index("static void maybe_clear_runup"):
                               self.src.index("void nac_home_alive", self.src.index("static void maybe_clear_runup"))])
        # exactly one store into the master; the other `= 0;` clears the
        # local preview buffer, not a member
        self.assertEqual(clear.count("HMIMASTER_RUNUP) = 0;"), 1)
        self.assertEqual(clear.count("(unsigned char *)self +"), 3)  # read,
        # re-read for the marker, and the single store

        for banned in ("requestShow", "ScreenManager", "showMainScreen"):
            self.assertNotIn(banned, clear, banned)


if __name__ == "__main__":
    unittest.main()

    def test_fallback_never_calls_an_rtld_next_handle_from_a_hook(self):
        # RTLD_NEXT resolves relative to its CALLER, so calling the handle
        # from inside emit_shim would re-enter nac_home_emit_cb forever
        # (ssw-run1: `signal=0`, then the console, master log and the HMI's
        # stdout went silent). The fallback must go through the hook.
        body = self.src[self.src.index("static void emit_shim"):
                        self.src.index("/* ---- safe QString preview")]
        self.assertIn("nac_home_emit_cb(cm, 0, out, extra, in);", body)
        self.assertNotIn("((void (*)(void *, void *, void *, void *, void *))real_emit_cb)",
                         body)

    def test_ssw_auto_uses_only_the_stock_setter(self):
        # the self-configuring filter derives its triple from the line being
        # judged, through the shipped SSWFilter::setSSWInput, and never writes
        # the filter's members directly
        body = self.src[self.src.index("static void ssw_auto"):
                        self.src.index("int nac_home_f_fp(")]
        self.assertIn('getenv("NAC_HOME_SSW_AUTO")', body)
        self.assertIn('"_ZN11InputEvents9SSWFilter11setSSWInputEiii"', body)
        self.assertIn('"_ZNK11InputEvents10SInputLine11getHnetFluxEv"', body)
        self.assertIn('"_ZNK11InputEvents10SInputLine12getPressTypeEv"', body)
        self.assertIn('"NAC_HOME_SSW_AUTO flux=%d press=%d after=%d,%d,%d self=%p\\n"',
                      body)
        for banned in ("= 1;", "s[1] =", "s[2] =", "s[3] ="):
            self.assertNotIn(banned, body, banned)
        self.assertIn("'NAC_HOME_SSW_AUTO'", QEMU_RT3.read_text())
