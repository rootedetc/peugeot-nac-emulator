"""A setSignals observation never grants a Climate control verdict."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import climate_state_delta as delta


class ValueChanges(unittest.TestCase):
    base = ('NAC_TILE_CLIMATE_OWNER_PID name=com.ovip.hmi.ClimateService uint32 42\n'
            'NAC_MOCK_VEHICLE_SET call=5 n=1 total=6\n')
    change = 'NAC_MOCK_VALUE_CHANGE pid=42 call=7 id=604 old=1 new=0\n'

    def test_existing_id_without_table_growth(self):
        after = self.base + self.change
        self.assertEqual(delta.climate_value_changes(self.base, after), [(42, 7, 604, 1, 0)])
        self.assertIn('claim=none', delta.value_lines(self.base, after, 'x')[0])
        self.assertEqual(delta.observe_delta(self.base, after)['status'], 'no_post_click_marker')

    def test_reject_ambiguous_or_empty_observation(self):
        for suffix in ('', self.change.replace('42', '43'), self.change.replace('new=0', 'new=1'),
                       self.change.replace('call=7', 'call=5'), self.change + self.base,
                       self.change + self.base.replace('42', '43'), 'noise' + self.change):
            with self.subTest(suffix=suffix):
                self.assertEqual(delta.climate_value_changes(self.base, self.base + suffix), [])
        self.assertEqual(delta.climate_value_changes(self.base, self.change), [])
        self.assertEqual(delta.climate_value_changes(self.base[:-1], self.base + self.change), [])

    def test_table_reset_invalidates_scalar_observation(self):
        after = self.base + self.change + 'NAC_MOCK_VEHICLE_SET call=8 n=1 total=2\n'
        self.assertEqual(delta.climate_value_changes(self.base, after), [])


class ClimateInstrumentation(unittest.TestCase):
    src = Path(__file__).resolve().parents[1] / 'emulator-rt' / 'guest-src'

    def test_event_loop_thread_checked_before_consuming_input(self):
        code = (self.src / 'nac_stream_bridge.c').read_text()
        body = code.split('static void deliver_input_events(int gui_thread) {', 1)[1]
        branch = body.split('if (climate) {', 1)[1].split('if (settings &&', 1)[0]
        self.assertIn('input_head == input_tail || !gui_thread || !qt_gui_thread()', branch)
        self.assertLess(body.index('!qt_gui_thread()'), body.index('input_head++'))
        self.assertIn('current() == owner(*app)', code)

    def test_raw_registers_precede_symbol_lookup(self):
        code = (self.src / 'nac_crash.c').read_text()
        handler = code.split('static void crash_handler(', 1)[1]
        self.assertIn('ulong fp = u[19]', handler)
        self.assertLess(handler.index('write(2, raw,'), handler.index('real_dladdr('))
        self.assertIn('if (current.handler != crash_handler) install_handlers();', code)

    def test_dead_window_never_dereferenced(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'window'
            subprocess.run(['cc', '-std=c99', '-Wall', '-Werror', '-I', str(self.src),
                            '-x', 'c', '-', '-o', str(binary)], check=True, text=True, input=r'''
#include "nac_climate_window.h"
#include <assert.h>
static int calls;
static int absent(void *w) { return 0; }
static int present(void *w) { return 1; }
static _Bool yes(void *w) { ++calls; return 1; }
static _Bool no(void *w) { ++calls; return 0; }
int main(void) {
    int w;
    assert(!climate_window_live(0, present, yes, yes));
    assert(!climate_window_live(&w, absent, yes, yes));
    assert(!climate_window_live(&w, present, yes, 0));
    assert(calls == 0);
    assert(!climate_window_live(&w, present, no, yes));
    assert(calls == 1);
    assert(!climate_window_live(&w, present, yes, no));
    assert(climate_window_live(&w, present, yes, yes));
    return 0;
}
''')
            subprocess.run([binary], check=True)

    def test_minimal_pack_uses_fresh_full_bridge_without_overwriting_tracked(self):
        import ast
        import gzip
        import os
        import stat
        import tempfile
        from unittest.mock import Mock, patch
        # prepare_rt reads firmware at import. Exercise only its build/pack
        # functions against a temporary tree with a recording compiler.
        tree = ast.parse((self.src.parents[1] / 'tools/prepare_rt.py').read_text())
        tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
                     and f.name in ('build_bridge', 'pack_initrd', 'record')]
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'NAC_RT_MINIMAL': '1',
                                                                          'NAC_BRIDGE_DIAG_MENU': ''}):
            root = Path(tmp)
            (root / 'build').mkdir()
            guest = root / 'guest'
            guest.mkdir()
            tracked = guest / 'libNacStreamBridge.so'
            tracked.write_bytes(b'old-abi')
            images = root / 'emulator/images'
            images.mkdir(parents=True)
            (images / 'earlyaudio-dynamic-emmc.cpio').write_bytes(b'')
            builds = {}

            def run(args, **kw):
                out = Path(args[args.index('-o') + 1])
                if args[1] == 'cc':
                    builds[args[args.index('-o') + 1]] = b'minimal' if '-DNAC_RT_MINIMAL' in args else b'full-abi'
                else:
                    out.write_bytes(builds[args[-1]])
                return Mock(returncode=0)

            scope = dict(EMU=root, GUEST=guest, FW=root, IMG=images, ZIG='zig', BUSYBOX=b'',
                         APPLETS=[], os=os, stat=stat, subprocess=Mock(run=run))
            exec(compile(tree, 'prepare_rt.py', 'exec'), scope)
            bridge = scope['build_bridge']()
            scope['pack_initrd'](bridge)
            data = gzip.decompress((images / 'rt.cpio.gz').read_bytes())
            self.assertIn(b'full-abi', data)
            self.assertNotIn(b'old-abi', data)
            self.assertNotIn(b'minimal', data)
            self.assertEqual(tracked.read_bytes(), b'old-abi')

    def test_climate_targets_presented_window_and_rechecks_after_release(self):
        code = (self.src / 'nac_stream_bridge.c').read_text()
        body = code.split('static void deliver_input_events(int gui_thread) {', 1)[1]
        selection = body.split('const char *via = "focus";', 1)[1].split('if (!win)', 1)[0]
        self.assertIn('win = hmi_inject_window;', selection)
        self.assertIn('climate_window_live(win, window_in_top_level_list', selection)
        release = body.split('handle_mouse(win, local, local,', 1)[1].split('hit_probe_log(win,', 1)[0]
        self.assertIn('!climate_window_live(win, window_in_top_level_list', release)
