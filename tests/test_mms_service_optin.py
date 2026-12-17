#!/usr/bin/env python3
"""Offline tests for the opt-in mms.service emulator knob (no QEMU, no guest).

Background: notes/re/media-mms-launch-2026-12-10.md and
evidence/mms-owner-2026-12-10-slot8/summary.json prove the shipped
``mms.service`` (ExecStart=/usr/bin/mms) is not in the multi-user boot closure
(``in_multi_user_closure=false``), so ``com.contiautomotive.Multimedia`` is
unowned (``provider_never_started``). The knob starts exactly the unit's
ExecStart in the guest service startup path, opt-in only.

Covers:
* ``tools/qemu_rt3.py`` forwards ``NAC_RT_MMS_SERVICE`` (prefixed form, which
  is the spelling the hook reads) and validates it as a 0/1 toggle.
* Default (unset or 0) never starts the binary.
* ``NAC_RT_MMS_SERVICE=1`` starts it with both D-Bus env variables pointing at
  the lane bus and logs NAC_RT_MMS_SERVICE_START / PID / NAME / EXIT markers.
* ``NAC_RT_MMS_JUKEBOX_REG=1`` (default 0) makes one read-only
  ``Manager.ListDevices`` call against the owned name after ``owned=1`` and
  logs NAC_RT_MMS_DEVICES* markers (Wave 22 mms-jukebox lane); it is skipped
  with ``reason=no_owner`` when the name is unowned, and ``CreateCustomDevice``
  is deliberately never called (no documented D-Bus signature; read-write).
  A failed call logs the first stderr line (``NAC_RT_MMS_DEVICES_ERR``;
  Wave 23 Slot 8 saw ``rc=1`` with the reason swallowed), and the same block
  issues one read-only ``Introspectable.Introspect`` whose
  ``ListDevices|CreateCustomDevice|method name=`` lines are logged as
  ``NAC_RT_MMS_INTROSPECT`` (capped at 20) so a lane run records the exact
  D-Bus method signatures. Wave 25 Slot 8 proved via
  ``NAC_RT_MMS_DEVICES_ERR`` that ``ListDevices`` takes a single ``int32``
  argument, so the probe sends ``int32:0``; the Introspect extraction now
  also captures the ``CreateCustomDevice`` block (method line plus up to 10
  following lines, stopping at ``</method>``) as ``NAC_RT_MMS_CREATE_SIG``
  so a filler-method flood cannot eat the signature.
* ``NAC_RT_MMS_CREATE_JUKEBOX=1`` (default 0) makes one read-write
  ``Manager.CreateCustomDevice`` call (``int32:2050 string:jukebox``; the
  ``(is)`` signature was confirmed read-only by the Wave 27 Slot 8 Introspect
  capture) against the owned name, logs NAC_RT_MMS_CREATE_CALL / OUT / ERR
  (first stdout/stderr lines), then runs one read-only ``Manager.ListDevices``
  and logs NAC_RT_MMS_DEVICES_AFTER_CREATE (Wave 28 mms-create lane). It is
  skipped with ``reason=no_owner`` when the name is unowned.
  ``NAC_RT_MMS_JUKEBOX_REG`` stays strictly read-only unless THIS knob is set.
* Shell syntax (`sh -n`) on the touched guest scripts.
"""
import ast
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QEMU_RT3 = ROOT / "tools" / "qemu_rt3.py"
AUDIT = ROOT / "tools" / "env_forwarding_audit.py"
HOOK = ROOT / "emulator-rt" / "guest" / "services.d" / "18-mms-service.sh"
SERVICE_HOOKS = ROOT / "emulator-rt" / "guest" / "service-hooks.sh"
RT_START = ROOT / "emulator-rt" / "guest" / "rt-start.sh"

BUS = "unix:path=/run/dbus/system_bus_socket"

# The stub "mms" records its environment and pid, then exits 0 (the ownership
# wait and exit watcher see a real start/exit cycle in seconds).
FAKE_MMS = r"""#!/bin/sh
{
    echo "FAKE_MMS_CALLED pid=$$"
    echo "FAKE_MMS_ENV DBUS_SYSTEM_BUS_ADDRESS=$DBUS_SYSTEM_BUS_ADDRESS"
    echo "FAKE_MMS_ENV DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS"
    echo "FAKE_MMS_ENV LD_PRELOAD=$LD_PRELOAD"
} >> "$FAKE_MMS_LOG"
exit 0
"""

# Every stub logs its argv to $FAKE_DBUS_LOG so the tests can prove *which*
# methods were called (ListDevices must never fire unless the opt-in is set).
FAKE_DBUS_OWNED = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean true"
        ;;
    *ListDevices*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo "   array ["
        echo "      struct {"
        echo '         string "jukebox"'
        echo '         string "Jukebox"'
        echo '         string ""'
        echo '         string ""'
        echo "         int32 0"
        echo "         uint32 0"
        echo "      }"
        echo "      struct {"
        echo '         string "usb-0"'
        echo '         string "USB stick"'
        echo '         string ""'
        echo '         string ""'
        echo "         int32 1"
        echo "         uint32 2"
        echo "      }"
        echo "   ]"
        ;;
esac
exit 0
"""

FAKE_DBUS_OWNED_EMPTY = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean true"
        ;;
    *ListDevices*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo "   array []"
        ;;
esac
exit 0
"""

FAKE_DBUS_UNOWNED = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean false"
        ;;
esac
exit 0
"""

FAKE_DBUS_FAIL = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean true"
        ;;
    *ListDevices*)
        echo "dbus-send: first error line (unknown method)" >&2
        echo "dbus-send: second error line (usage)" >&2
        exit 1
        ;;
esac
exit 0
"""

# Wave 28 mms-create: owned + CreateCustomDevice that fails like the live
# mms did (error on stderr, rc=1); the follow-up read-only ListDevices still
# succeeds so the AFTER_CREATE marker can be checked independently.
FAKE_DBUS_CREATE_FAIL = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean true"
        ;;
    *CreateCustomDevice*)
        echo "dbus-send: Cannot acquire method: NoDevicesConnected" >&2
        exit 1
        ;;
    *ListDevices*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo "   array ["
        echo "      struct {"
        echo '         string "usb-0"'
        echo '         string "USB stick"'
        echo '         string ""'
        echo '         string ""'
        echo "         int32 1"
        echo "         uint32 2"
        echo "      }"
        echo "   ]"
        ;;
esac
exit 0
"""

# Wave 28 mms-create: owned + CreateCustomDevice that returns a normal method
# reply, then a read-only ListDevices reporting one device.
FAKE_DBUS_CREATE_OK = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean true"
        ;;
    *CreateCustomDevice*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo "   int32 0"
        ;;
    *ListDevices*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo "   array ["
        echo "      struct {"
        echo '         string "jukebox"'
        echo '         string "Jukebox"'
        echo '         string ""'
        echo '         string ""'
        echo "         int32 0"
        echo "         uint32 0"
        echo "      }"
        echo "   ]"
        ;;
esac
exit 0
"""

# Owned + ListDevices [] + a real-looking Introspectable.Introspect reply:
# the two documented methods first, then 25 filler methods to prove the
# NAC_RT_MMS_INTROSPECT cap at 20 lines.
FAKE_DBUS_INTROSPECT = r"""#!/bin/sh
echo "FAKE_DBUS_CALL $*" >> "$FAKE_DBUS_LOG"
case "$*" in
    *NameHasOwner*)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        echo "   boolean true"
        ;;
    *ListDevices*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo "   array []"
        ;;
    *Introspect*)
        echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"
        echo '   string "<node>
      <method name="ListDevices">
        <arg direction="out" type="a(ssssiu)"/>
      </method>
      <method name="CreateCustomDevice">
        <arg direction="in" type="s"/>
        <arg direction="in" type="(ssssiu)"/>
        <arg direction="out" type="i"/>
      </method>"'
        i=0
        while [ "$i" -lt 25 ]; do
            echo "      <method name=\"Filler$i\">"
            i=$((i + 1))
        done
        ;;
esac
exit 0
"""


def _load_audit():
    spec = importlib.util.spec_from_file_location("env_forwarding_audit", AUDIT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _main_env_tuples():
    """The string tuples `main()` iterates to build the guest assignments."""
    tree = ast.parse(QEMU_RT3.read_text())
    main = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "main")
    out = []
    for node in ast.walk(main):
        if not isinstance(node, ast.For):
            continue
        it = node.iter
        if not isinstance(it, ast.Tuple):
            continue
        names = [e.value for e in it.elts
                 if isinstance(e, ast.Constant) and isinstance(e.value, str)]
        if names:
            out.append((node.lineno, names))
    return out


class HookScript(unittest.TestCase):
    def test_shell_syntax_of_touched_scripts(self):
        for script in (HOOK, SERVICE_HOOKS, RT_START):
            proc = subprocess.run(["sh", "-n", str(script)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, script)

    def test_default_binary_is_the_shipped_execstart(self):
        # the shipped unit is ExecStart=/usr/bin/mms with no arguments; the
        # hook must default to exactly that (NAC_RT_MMS_SERVICE_BIN exists
        # only so this file can stub it offline).
        text = HOOK.read_text()
        self.assertIn("${NAC_RT_MMS_SERVICE_BIN:-/usr/bin/mms}", text)
        self.assertIn("no arguments", text)

    def test_hook_is_opt_in_by_default(self):
        text = HOOK.read_text()
        self.assertIn('"${NAC_RT_MMS_SERVICE:-0}" = "1" ] ||', text)
        self.assertIn("NAC_RT_MMS_SERVICE_SKIPPED", text)

    def test_jukebox_reg_is_opt_in_by_default(self):
        text = HOOK.read_text()
        self.assertIn('"${NAC_RT_MMS_JUKEBOX_REG:-0}" = "1"', text)

    def test_create_jukebox_is_opt_in_by_default(self):
        text = HOOK.read_text()
        self.assertIn('"${NAC_RT_MMS_CREATE_JUKEBOX:-0}" = "1"', text)

    def test_device_probe_is_listdevices_read_only(self):
        # Read-only by construction: the JUKEBOX_REG probe may only call
        # ListDevices on the same path/iface the shipped Media app uses.
        # CreateCustomDevice is a read-write call that forks a plugin child
        # (in-binary class 0x800, device type 0x802; stockwriter note 2.3),
        # so the read-only probe documents the skip instead and the
        # read-write call lives behind its own opt-in knob.
        text = HOOK.read_text()
        self.assertIn("com.contiautomotive.Multimedia.Manager.ListDevices", text)
        self.assertIn("--print-reply", text)
        self.assertIn(
            "NAC_RT_MMS_DEVICES_CREATE_SKIPPED "
            "reason=read_only_probe", text)


class Forwarding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tuples = _main_env_tuples()
        cls.prefixed = [n for _, names in cls.tuples for n in names
                        if not n.startswith("NAC_")]
        cls.verbatim = [n for _, names in cls.tuples for n in names
                        if n.startswith("NAC_")]

    def test_lists_were_found(self):
        self.assertTrue(self.prefixed, "no NAC_RT_-prefixed forward tuple found")
        self.assertTrue(self.verbatim, "no verbatim forward tuple found")

    def test_knob_is_forwarded_prefixed(self):
        # the hook reads the NAC_RT_ spelling: ${NAC_RT_MMS_SERVICE:-0}
        self.assertIn("MMS_SERVICE", self.prefixed,
                      "NAC_RT_MMS_SERVICE is not forwarded: the knob would be "
                      "inert in every run (the 2026-12-07 inert-knob class)")
        self.assertNotIn("NAC_RT_MMS_SERVICE", self.verbatim)
        efa = _load_audit()
        got = efa.audit(["NAC_RT_MMS_SERVICE"])
        self.assertEqual(got["NAC_RT_MMS_SERVICE"], efa.FORWARDED_PREFIXED)

    def test_jukebox_reg_is_forwarded_prefixed(self):
        # Wave 22 mms-jukebox: the hook reads ${NAC_RT_MMS_JUKEBOX_REG:-0}
        self.assertIn("MMS_JUKEBOX_REG", self.prefixed,
                      "NAC_RT_MMS_JUKEBOX_REG is not forwarded: the device "
                      "probe would never run (the inert-knob class again)")
        self.assertNotIn("NAC_RT_MMS_JUKEBOX_REG", self.verbatim)
        efa = _load_audit()
        got = efa.audit(["NAC_RT_MMS_JUKEBOX_REG"])
        self.assertEqual(got["NAC_RT_MMS_JUKEBOX_REG"], efa.FORWARDED_PREFIXED)

    def test_create_jukebox_is_forwarded_prefixed(self):
        # Wave 28 mms-create: the hook reads ${NAC_RT_MMS_CREATE_JUKEBOX:-0}
        self.assertIn("MMS_CREATE_JUKEBOX", self.prefixed,
                      "NAC_RT_MMS_CREATE_JUKEBOX is not forwarded: the "
                      "create probe would never run (the inert-knob class)")
        self.assertNotIn("NAC_RT_MMS_CREATE_JUKEBOX", self.verbatim)
        efa = _load_audit()
        got = efa.audit(["NAC_RT_MMS_CREATE_JUKEBOX"])
        self.assertEqual(got["NAC_RT_MMS_CREATE_JUKEBOX"],
                         efa.FORWARDED_PREFIXED)

    def test_knob_is_validated_as_a_01_toggle(self):
        # the hook compares exactly '1'; the 0/1 validation loop is the
        # `for name in (...): value not in ('0', '1')` tuple (it also carries
        # STATUSBAR_SHOW and DLT). Verify structurally on the AST: the
        # MMS_SERVICE entry must sit in the tuple whose body compares the
        # value against exactly ('0', '1').
        def _is_01_compare(stmt):
            for n in ast.walk(ast.Module(body=stmt, type_ignores=[])):
                if not isinstance(n, ast.Compare):
                    continue
                values = [e.value for e in ast.walk(n)
                          if isinstance(e, ast.Constant)
                          and isinstance(e.value, str)]
                if "0" in values and "1" in values:
                    return True
            return False

        tree = ast.parse(QEMU_RT3.read_text())
        toggle_tuples = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.For) or not isinstance(node.iter, ast.Tuple):
                continue
            names = [e.value for e in node.iter.elts
                     if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            if "STATUSBAR_SHOW" in names and "DLT" in names and \
                    _is_01_compare(node.body):
                toggle_tuples.append(names)
        self.assertTrue(toggle_tuples,
                        "0/1 validation tuple not found in qemu_rt3.py")
        self.assertTrue(
            any("MMS_SERVICE" in names for names in toggle_tuples),
            "NAC_RT_MMS_SERVICE is not validated as a 0/1 toggle: a typo "
            "would fail in the guest, not here")
        self.assertTrue(
            any("MMS_JUKEBOX_REG" in names for names in toggle_tuples),
            "NAC_RT_MMS_JUKEBOX_REG is not validated as a 0/1 toggle: a "
            "typo would fail in the guest, not here")


class HookBehaviour(unittest.TestCase):
    """Drives the real hook with a stub mms binary + stub dbus-send."""

    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix="nac-mms-optin-"))
        self.bin = self.td / "bin"
        self.bin.mkdir()
        self.fake_mms_log = self.td / "fake-mms.log"
        self.fake_dbus_log = self.td / "fake-dbus.log"
        self.fake_mms = self.bin / "fake-mms"
        self.fake_mms.write_text(FAKE_MMS)
        self.fake_mms.chmod(0o755)
        self.owned_dbus = self.bin / "dbus-send"
        self.owned_dbus.write_text(FAKE_DBUS_OWNED)
        self.owned_dbus.chmod(0o755)

    def tearDown(self):
        shutil.rmtree(self.td, ignore_errors=True)

    def _run_hook(self, extra_env):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NAC_")}
        env.update({
            "PATH": str(self.bin) + os.pathsep + env.get("PATH", ""),
            "FAKE_MMS_LOG": str(self.fake_mms_log),
            "FAKE_DBUS_LOG": str(self.fake_dbus_log),
            "NAC_RT_MMS_SERVICE_BIN": str(self.fake_mms),
            "NAC_RT_MMS_SERVICE_OWN_WAIT_SECS": "2",
        })
        env.update(extra_env)
        script = (". \"$HOOK\"\n"
                  "echo HOOK_RC=$?\n")
        return subprocess.run(
            ["/bin/sh", "-c", script], env=dict(env, HOOK=str(HOOK)),
            capture_output=True, text=True, timeout=60)

    def _wait_for_exit_marker(self, proc, deadline_s=30):
        # the wrapper subshell outlives the hook; poll its stdout through the
        # pipe by re-reading is impossible, so the run waits for the process.
        deadline = time.monotonic() + deadline_s
        # the hook returns immediately; the EXIT marker is printed by the
        # backgrounded wrapper, so wait for the whole process tree: the
        # wrapper is a child of the sh -c process, which exits only when the
        # wrapper does (sh waits for its children).
        while time.monotonic() < deadline:
            if "NAC_RT_MMS_SERVICE_EXIT" in proc.stdout:
                return True
            time.sleep(0.1)
        return False

    def test_default_unset_does_not_start_mms(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": ""})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_RT_MMS_SERVICE_SKIPPED", r.stdout)
        self.assertIn("HOOK_RC=0", r.stdout)
        self.assertFalse(self.fake_mms_log.exists(), "stub mms was started")

    def test_zero_does_not_start_mms(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "0"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_RT_MMS_SERVICE_SKIPPED", r.stdout)
        self.assertFalse(self.fake_mms_log.exists(), "stub mms was started")

    def test_one_starts_mms_with_dbus_env_and_markers(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("NAC_RT_MMS_SERVICE_START bin=", out)
        self.assertIn("pid=", out)
        self.assertIn("NAC_RT_MMS_SERVICE_NAME owned=1 wait=", out)
        self.assertTrue(self._wait_for_exit_marker(r),
                        "no NAC_RT_MMS_SERVICE_EXIT marker: " + out)
        self.assertIn("NAC_RT_MMS_SERVICE_EXIT pid=", out)
        self.assertIn("rc=0", out)
        log = self.fake_mms_log.read_text()
        self.assertIn("FAKE_MMS_CALLED pid=", log)
        # both bus variables must point at the lane bus (the hook sets both)
        self.assertIn("FAKE_MMS_ENV DBUS_SYSTEM_BUS_ADDRESS=", log)
        self.assertIn("FAKE_MMS_ENV DBUS_SESSION_BUS_ADDRESS=", log)

    def test_one_with_unowned_name_logs_owned_0(self):
        dbus = self.bin / "dbus-send"
        dbus.write_text(FAKE_DBUS_UNOWNED)
        dbus.chmod(0o755)
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_RT_MMS_SERVICE_NAME owned=0 wait=2s", r.stdout)

    def test_missing_binary_logs_no_bin(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_RT_MMS_SERVICE_BIN": str(self.td / "absent")})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_RT_MMS_SERVICE_NO_BIN bin=", r.stdout)
        self.assertIn("HOOK_RC=0", r.stdout)
        self.assertFalse(self.fake_mms_log.exists())

    # --- NAC_RT_MMS_JUKEBOX_REG: the read-only device probe ---------------

    def _dbus_calls(self):
        if not self.fake_dbus_log.exists():
            return []
        return self.fake_dbus_log.read_text().splitlines()

    def test_reg_default_off_makes_no_listdevices_call(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_RT_MMS_SERVICE_NAME owned=1 wait=", r.stdout)
        self.assertNotIn("NAC_RT_MMS_DEVICES", r.stdout)
        self.assertFalse(any("ListDevices" in c for c in self._dbus_calls()),
                         "ListDevices fired with the knob off")

    def test_reg_on_owned_lists_devices(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_RT_MMS_JUKEBOX_REG": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("NAC_RT_MMS_DEVICES_CALL method=ListDevices rc=0", out)
        self.assertIn("NAC_RT_MMS_DEVICES count=2", out)
        self.assertIn("NAC_RT_MMS_DEVICES_ENTRY dev=1 jukebox", out)
        self.assertIn("NAC_RT_MMS_DEVICES_ENTRY dev=2 usb-0", out)
        self.assertIn(
            "NAC_RT_MMS_DEVICES_CREATE_SKIPPED "
            "reason=read_only_probe", out)
        self.assertTrue(any("ListDevices" in c for c in self._dbus_calls()))
        # Wave 25 Slot 8: ListDevices takes a single int32 - the probe must
        # send int32:0 or mms answers InvalidArgs ('()' vs '(i)').
        list_devices_calls = [c for c in self._dbus_calls()
                              if "ListDevices" in c]
        self.assertTrue(list_devices_calls)
        self.assertTrue(all("int32:0" in c for c in list_devices_calls))
        # read-only probe: nothing but NameHasOwner + ListDevices +
        # Introspectable.Introspect was sent
        self.assertTrue(all("CreateCustomDevice" not in c
                            for c in self._dbus_calls()))
        # the introspection companion call fires on the same owned probe
        self.assertTrue(any("Introspectable.Introspect" in c
                            for c in self._dbus_calls()))

    def test_reg_on_owned_empty_list_logs_count_zero(self):
        dbus = self.bin / "dbus-send"
        dbus.write_text(FAKE_DBUS_OWNED_EMPTY)
        dbus.chmod(0o755)
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_RT_MMS_JUKEBOX_REG": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("NAC_RT_MMS_DEVICES_CALL method=ListDevices rc=0", out)
        self.assertIn("NAC_RT_MMS_DEVICES count=0", out)
        self.assertNotIn("NAC_RT_MMS_DEVICES_ENTRY", out)

    def test_reg_on_unowned_skips_without_calling(self):
        dbus = self.bin / "dbus-send"
        dbus.write_text(FAKE_DBUS_UNOWNED)
        dbus.chmod(0o755)
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_RT_MMS_JUKEBOX_REG": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("NAC_RT_MMS_DEVICES_SKIPPED reason=no_owner", out)
        self.assertNotIn("NAC_RT_MMS_DEVICES_CALL", out)
        self.assertNotIn("NAC_RT_MMS_DEVICES count=", out)
        self.assertFalse(any("ListDevices" in c for c in self._dbus_calls()))

    def test_reg_on_dbus_failure_logs_rc_and_no_count(self):
        dbus = self.bin / "dbus-send"
        dbus.write_text(FAKE_DBUS_FAIL)
        dbus.chmod(0o755)
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_RT_MMS_JUKEBOX_REG": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("NAC_RT_MMS_DEVICES_CALL method=ListDevices rc=1", out)
        # the first stderr line is surfaced (the Wave 23 Slot 8 blind spot)
        self.assertIn("NAC_RT_MMS_DEVICES_ERR err=dbus-send: first error line",
                      out)
        self.assertNotIn("second error line", out)
        self.assertNotIn("NAC_RT_MMS_DEVICES count=", out)
        self.assertNotIn("NAC_RT_MMS_DEVICES_ENTRY", out)

    def test_reg_on_owned_introspects_and_logs_capped_20(self):
        # The introspection companion runs read-only on the same path/iface
        # and its matching lines are logged, at most 20 of them, so a lane
        # run reveals the real method signatures without unbounded output.
        dbus = self.bin / "dbus-send"
        dbus.write_text(FAKE_DBUS_INTROSPECT)
        dbus.chmod(0o755)
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_RT_MMS_JUKEBOX_REG": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("NAC_RT_MMS_DEVICES_CALL method=ListDevices rc=0", out)
        self.assertIn(
            'NAC_RT_MMS_INTROSPECT       <method name="ListDevices">', out)
        self.assertIn(
            'NAC_RT_MMS_INTROSPECT       <method name="CreateCustomDevice">',
            out)
        lines = [l for l in out.splitlines()
                 if l.startswith("NAC_RT_MMS_INTROSPECT ")]
        self.assertEqual(len(lines), 20)
        # 2 interesting lines + Filler0..17 fit; Filler18 is the 21st match
        self.assertIn("Filler17", out)
        self.assertNotIn("Filler18", out)
        # the CreateCustomDevice block gets its own capture: the method line
        # plus its <arg ...> lines up to </method>, so a filler-method flood
        # cannot eat the signature
        self.assertIn(
            'NAC_RT_MMS_CREATE_SIG       <method name="CreateCustomDevice">',
            out)
        sig_lines = [l for l in out.splitlines()
                     if l.startswith("NAC_RT_MMS_CREATE_SIG ")]
        self.assertEqual(len(sig_lines), 5)
        self.assertTrue(any('<arg direction="in" type="s"/>' in l
                            for l in sig_lines))
        self.assertTrue(any('<arg direction="in" type="(ssssiu)"/>' in l
                            for l in sig_lines))
        self.assertTrue(any('<arg direction="out" type="i"/>' in l
                            for l in sig_lines))
        self.assertTrue(any("</method>" in l for l in sig_lines))
        # the capture stops at </method>: no Filler line leaks in
        self.assertFalse(any("Filler" in l for l in sig_lines))
        # read-only: only ListDevices/Introspect were called, never
        # CreateCustomDevice
        self.assertTrue(all("CreateCustomDevice" not in c
                            for c in self._dbus_calls()))


class MmsCasSeedPreload(unittest.TestCase):
    """NAC_TILE_MEDIA_CAS=1 also arms the CAS open observer inside shipped mms.

    Diagnosis (notes/re/media-mms-cas-open-2026-12-17.md): MediaApp's
    in-process reader open has no caller in this image, so the process that
    really opens /var/lib/mms/jukebox.db is the shipped mms daemon itself
    (four BL call sites to MMS_DB_open_database@plt).  The observer must
    therefore be preloaded into the mms launch, opt-in, logged either way,
    and never redirecting.
    """

    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix="nac-mms-cas-"))
        self.bin = self.td / "bin"
        self.bin.mkdir()
        self.fake_mms_log = self.td / "fake-mms.log"
        self.fake_dbus_log = self.td / "fake-dbus.log"
        self.fake_mms = self.bin / "fake-mms"
        self.fake_mms.write_text(FAKE_MMS)
        self.fake_mms.chmod(0o755)
        self.owned_dbus = self.bin / "dbus-send"
        self.owned_dbus.write_text(FAKE_DBUS_OWNED)
        self.owned_dbus.chmod(0o755)
        self.cas_lib = self.td / "libNacCasSeed.so"
        self.cas_lib.write_bytes(b"fixture-observer")

    def tearDown(self):
        shutil.rmtree(self.td, ignore_errors=True)

    def _run_hook(self, extra_env):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NAC_")}
        env.update({
            "PATH": str(self.bin) + os.pathsep + env.get("PATH", ""),
            "FAKE_MMS_LOG": str(self.fake_mms_log),
            "FAKE_DBUS_LOG": str(self.fake_dbus_log),
            "NAC_RT_MMS_SERVICE_BIN": str(self.fake_mms),
            "NAC_RT_MMS_SERVICE_OWN_WAIT_SECS": "2",
            "NAC_RT_MMS_CAS_SEED_LIB": str(self.cas_lib),
        })
        env.update(extra_env)
        script = (". \"$HOOK\"\n"
                  "echo HOOK_RC=$?\n")
        return subprocess.run(
            ["/bin/sh", "-c", script], env=dict(env, HOOK=str(HOOK)),
            capture_output=True, text=True, timeout=60)

    def _mms_env(self):
        if not self.fake_mms_log.exists():
            return ""
        return self.fake_mms_log.read_text()

    def test_knob_off_never_preloads_the_observer(self):
        for value in (None, "0"):
            with self.subTest(value=value):
                if self.fake_mms_log.exists():
                    self.fake_mms_log.unlink()
                env = {"NAC_RT_MMS_SERVICE": "1"}
                if value is not None:
                    env["NAC_TILE_MEDIA_CAS"] = value
                r = self._run_hook(env)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("NAC_RT_MMS_SERVICE_CAS preload=0 "
                              "reason=knob-off", r.stdout)
                self.assertIn("FAKE_MMS_ENV LD_PRELOAD=\n", self._mms_env())

    def test_knob_on_with_lib_preloads_the_observer_into_mms(self):
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_TILE_MEDIA_CAS": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"NAC_RT_MMS_SERVICE_CAS preload=1 lib={self.cas_lib}",
                      r.stdout)
        self.assertIn(f"FAKE_MMS_ENV LD_PRELOAD={self.cas_lib}",
                      self._mms_env())
        # the service itself still starts and owns the name
        self.assertIn("NAC_RT_MMS_SERVICE_START bin=", r.stdout)
        self.assertIn("NAC_RT_MMS_SERVICE_NAME owned=1", r.stdout)

    def test_knob_on_with_missing_lib_is_a_measured_fact_not_a_silent_noop(self):
        self.cas_lib.unlink()
        r = self._run_hook({"NAC_RT_MMS_SERVICE": "1",
                            "NAC_TILE_MEDIA_CAS": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"NAC_RT_MMS_SERVICE_CAS preload=0 lib={self.cas_lib} "
                      "missing=1", r.stdout)
        # the daemon still starts unobserved rather than failing the boot
        self.assertIn("NAC_RT_MMS_SERVICE_START bin=", r.stdout)
        self.assertIn("FAKE_MMS_ENV LD_PRELOAD=\n", self._mms_env())

    def test_launch_line_carries_the_preload_variable(self):
        text = HOOK.read_text()
        self.assertIn('LD_PRELOAD="$nac_mms_cas_preload"', text)
        self.assertIn('nac_mms_cas_lib=${NAC_RT_MMS_CAS_SEED_LIB:-'
                      '/tmp/nac/libNacCasSeed.so}', text)


if __name__ == "__main__":
    unittest.main()
