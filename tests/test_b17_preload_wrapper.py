#!/usr/bin/env python3
"""B17: the fake-unit wrapper is /bin/sh; the app's bridge preload must not
enter that shell's environment.

Mechanism (pinned to the tree, not inferred at run time):
- ``nac-tile-apps.sh`` sets ``preload=$NAC_DIR/libNacStreamBridge.so`` for a tile
  launch and, in the climate fake-unit branch, makes
  ``/tmp/nac/nac-fake-unit.sh`` (a ``#!/bin/sh`` script) the command word of the
  same ``env -i`` word list that carries ``LD_PRELOAD="$preload"``.
- ``libNacStreamBridge.so`` calls ``pthread_create`` from its constructor
  (``init_stream_thread``) whenever ``NAC_RT_STREAM`` is set.
- busybox sh does not link libpthread, so ld.so cannot resolve the symbol and
  kills the shell *before the script text runs*: rc=127,
  ``/bin/sh: symbol lookup error: ...: undefined symbol: pthread_create``
  (``evidence/wave5-climate-b4-a-2026-12-09/``).

The real loader failure cannot execute on this macOS host (no ELF loader, no
busybox sh), so ``ModelReproTest`` models exactly ld.so's eager preload load
with a model shell that refuses ``LD_PRELOAD`` at startup, while using the real
wrapper text unchanged apart from the shebang. ``WrapperExecTest`` runs the real
wrapper under the host sh to prove the exec contract.
"""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FAKE_UNIT = ROOT / "emulator-rt/guest/nac-fake-unit.sh"
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
BRIDGE = ROOT / "emulator-rt/guest-src/nac_stream_bridge.c"

BRIDGE_PATH = "/tmp/nac/libNacStreamBridge.so"
MASTER_PATH = "/tmp/nac/libNacMasterStallTiming.so"
INHERITED_PATH = "/tmp/nac/libInheritedObserver.so"


class MechanismPinTest(unittest.TestCase):
    """The three facts the rc=127 mechanism rests on, pinned in the sources."""

    def setUp(self):
        self.launcher = LAUNCHER.read_text()
        self.bridge = BRIDGE.read_text()
        self.wrapper = FAKE_UNIT.read_text()

    def test_wrapper_is_a_posix_sh_script(self):
        self.assertTrue(self.wrapper.startswith("#!/bin/sh\n"))

    def test_bridge_starts_a_thread_from_its_constructor(self):
        self.assertIn("extern int pthread_create(", self.bridge)
        ctor = self.bridge[self.bridge.index("init_stream_thread(void)"):]
        ctor = ctor[:ctor.index("\n}\n")]
        self.assertIn("pthread_create(", ctor)
        self.assertIn('getenv("NAC_RT_STREAM")', ctor)

    def test_climate_launch_used_to_put_the_bridge_into_the_wrapper_env(self):
        # preload starts as the bridge, the wrapper is the command word, and
        # the same env -i word list carries LD_PRELOAD before it (the B17
        # inheritance point, nac-tile-apps.sh:1758-1783 pre-fix).
        self.assertIn("preload=$NAC_DIR/libNacStreamBridge.so", self.launcher)
        self.assertIn('cli="/tmp/nac/nac-fake-unit.sh ovip-sys-veh-climate.service"',
                      self.launcher)
        block = self.launcher[self.launcher.index('cli="/tmp/nac/nac-fake-unit.sh'):]
        block = block[:block.index("rc=$?")]
        self.assertIn('LD_PRELOAD="$preload"', block)
        self.assertIn('$cli "$bin"', block)

    def test_launcher_hands_the_preload_over_instead(self):
        # B17 fix: the wrapper branch moves the preload out of LD_PRELOAD into
        # NAC_FAKE_UNIT_PRELOAD, which the wrapper re-exports on the final exec.
        self.assertIn("cli_preload=$preload", self.launcher)
        block = self.launcher[self.launcher.index('cli="/tmp/nac/nac-fake-unit.sh'):]
        block = block[:block.index("rc=$?")]
        self.assertIn("preload=\n", block)   # emptied for the wrapper's shell
        self.assertIn('unit_preload_env="NAC_FAKE_UNIT_PRELOAD=$cli_preload"',
                      self.launcher)
        # the hand-off word sits between LD_PRELOAD and the wrapper command
        self.assertIn("$unit_preload_env", block)
        self.assertLess(block.index("$unit_preload_env"), block.index('$cli "$bin"'))
        self.assertIn("NAC_TILE_FAKE_UNIT tile=$t unit=ovip-sys-veh-climate.service "
                      "preload_handoff=1", self.launcher)


class WrapperExecTest(unittest.TestCase):
    """The real wrapper under the host sh: who gets which preload at exec."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.wrapper = self.base / "nac-fake-unit.sh"
        shutil.copy(FAKE_UNIT, self.wrapper)
        self.wrapper.chmod(0o755)
        self.out = self.base / "app.env"
        self.app = self.base / "app.sh"
        self.app.write_text(
            "#!/bin/sh\n"
            'printf "APP_LD_PRELOAD=%s\\n" "${LD_PRELOAD:-<unset>}" > "' + str(self.out) + '"\n'
            'printf "APP_HANDOFF=%s\\n" "${NAC_FAKE_UNIT_PRELOAD:-<unset>}" >> "' + str(self.out) + '"\n')
        self.app.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_wrapper(self, extra_env, argv):
        env = {"PATH": "/bin:/usr/bin:/sbin:/usr/sbin", "HOME": str(self.base),
               "NAC_RT_FAKE_UNITS": "0"}
        env.update(extra_env)
        return subprocess.run([str(self.wrapper)] + argv, env=env,
                              capture_output=True, text=True, timeout=30)

    def app_env(self):
        return dict(line.split("=", 1) for line in
                    self.out.read_text().splitlines())

    def test_handoff_reaches_the_app_and_is_not_leaked(self):
        r = self.run_wrapper({"NAC_FAKE_UNIT_PRELOAD": BRIDGE_PATH},
                             ["ovip-sys-veh-climate.service", str(self.app)])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        env = self.app_env()
        self.assertEqual(env["APP_LD_PRELOAD"], BRIDGE_PATH)
        # internal hand-off only: never visible to the app
        self.assertEqual(env["APP_HANDOFF"], "<unset>")
        self.assertIn("NAC_FAKE_UNIT_PRELOAD handoff=1 exec_only=1 "
                      "path=" + BRIDGE_PATH, r.stdout)

    def test_master_preload_keeps_the_historical_order(self):
        r = self.run_wrapper({"NAC_MASTER_PRELOAD": MASTER_PATH,
                              "NAC_FAKE_UNIT_PRELOAD": BRIDGE_PATH,
                              "LD_PRELOAD": INHERITED_PATH},
                             ["unit.service", str(self.app)])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.app_env()["APP_LD_PRELOAD"],
                         ":".join((MASTER_PATH, BRIDGE_PATH, INHERITED_PATH)))

    def test_default_path_is_unchanged(self):
        r = self.run_wrapper({}, ["unit.service", str(self.app)])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.app_env()["APP_LD_PRELOAD"], "<unset>")

    def test_fail_no_unit_path_still_hands_off(self):
        r = self.run_wrapper({"NAC_FAKE_UNIT_PRELOAD": BRIDGE_PATH},
                             ["", str(self.app)])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_FAKE_UNIT fail_no_unit", r.stdout)
        self.assertEqual(self.app_env()["APP_LD_PRELOAD"], BRIDGE_PATH)


class ModelReproTest(unittest.TestCase):
    """ld.so's eager preload load, modelled: the shell dies before the script.

    The model shell is the wrapper's interpreter. It refuses LD_PRELOAD at
    startup exactly like the guest loader did (the bridge constructor calls
    pthread_create; busybox sh has no libpthread), otherwise it execs the real
    /bin/sh on the wrapper text.
    """

    MODEL_SH = (
        "#!/bin/sh\n"
        "# model of ld.so loading LD_PRELOAD into the wrapper's busybox sh:\n"
        "# the bridge ctor calls pthread_create and busybox sh has no\n"
        "# libpthread, so the shell dies before the script text runs.\n"
        'case "${LD_PRELOAD:-}" in\n'
        "    *libNacStreamBridge.so*)\n"
        '        echo "/bin/sh: symbol lookup error: ${LD_PRELOAD##*:}: '
        'undefined symbol: pthread_create" >&2\n'
        "        exit 127 ;;\n"
        "esac\n"
        'exec /bin/sh "$@"\n')

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.model = self.base / "model-sh"
        self.model.write_text(self.MODEL_SH)
        self.model.chmod(0o755)
        # the real wrapper text, entered through the model shell (the host has
        # no ELF loader/busybox sh; direct shebang nesting is not portable)
        self.wrapper = self.base / "nac-fake-unit.sh"
        shutil.copy(FAKE_UNIT, self.wrapper)
        self.out = self.base / "app.env"
        self.app = self.base / "app.sh"
        self.app.write_text('#!/bin/sh\nprintf "APP_LD_PRELOAD=%s\\n" '
                            '"${LD_PRELOAD:-<unset>}" > "' + str(self.out) + '"\n')
        self.app.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_model(self, extra_env):
        env = {"PATH": "/bin:/usr/bin:/sbin:/usr/sbin", "HOME": str(self.base),
               "NAC_RT_FAKE_UNITS": "0"}
        env.update(extra_env)
        return subprocess.run(
            [str(self.model), str(self.wrapper),
             "ovip-sys-veh-climate.service", str(self.app)],
            env=env, capture_output=True, text=True, timeout=30)

    def test_pre_fix_shape_dies_rc127_before_exec(self):
        # what the launcher used to do: bridge in the wrapper shell's env
        r = self.run_model({"LD_PRELOAD": BRIDGE_PATH})
        self.assertEqual(r.returncode, 127)
        self.assertIn("symbol lookup error", r.stderr)
        self.assertIn("undefined symbol: pthread_create", r.stderr)
        self.assertIn("libNacStreamBridge.so", r.stderr)
        self.assertFalse(self.out.exists(), "the app must never have run")

    def test_fixed_shape_survives_and_the_app_gets_the_bridge(self):
        r = self.run_model({"NAC_FAKE_UNIT_PRELOAD": BRIDGE_PATH})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.out.read_text().strip(),
                         "APP_LD_PRELOAD=" + BRIDGE_PATH)

    def test_in_script_unset_could_never_save_the_shell(self):
        # Why the fix is caller-side: the loader kills the shell before any
        # line of the script (even this fixed one) can run.
        r = self.run_model({"LD_PRELOAD": BRIDGE_PATH,
                            "NAC_FAKE_UNIT_PRELOAD": BRIDGE_PATH})
        self.assertEqual(r.returncode, 127)
        self.assertFalse(self.out.exists())

    def test_non_fake_unit_path_unchanged(self):
        # without the wrapper the app is the preload target directly
        env = {"PATH": "/bin:/usr/bin:/sbin:/usr/sbin", "LD_PRELOAD": BRIDGE_PATH}
        r = subprocess.run([str(self.app)], env=env, capture_output=True,
                           text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.out.read_text().strip(),
                         "APP_LD_PRELOAD=" + BRIDGE_PATH)


if __name__ == "__main__":
    unittest.main()
