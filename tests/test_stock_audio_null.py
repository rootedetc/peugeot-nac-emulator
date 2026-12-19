import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import unittest
import zlib


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'run-native-qemu.sh'
HELPER = ROOT / 'emulator-rt/guest/stock-overlay/audio-null/nac-stock-audio-null.sh'
ESAI = 'load-module module-alsa-sink device=hw:imxesai,0 ignore_dB=1 tsched=0\n'
NULL = 'load-module module-null-sink\n'
DEFAULT = 'set-default-sink null\n'
EXPECTED_CONFIG = '.fail\n' + NULL + 'load-module module-native-protocol-unix\n' + DEFAULT
STOCK_CONFIG = ('.fail\n' + ESAI + NULL + 'load-module module-native-protocol-unix\n'
                + DEFAULT)


class StockAudioNullTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)

    def run_helper(self, *args, env=None):
        return subprocess.run(['sh', HELPER, *args], capture_output=True,
                              text=True, env=env, timeout=10)

    def test_ram_config_removes_only_the_exact_stock_alsa_load(self):
        stock = self.work / 'stock.pa'
        ram = self.work / 'ram.pa'
        stock.write_text(STOCK_CONFIG)
        result = self.run_helper('prepare', stock, ram)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(ram.read_text(), EXPECTED_CONFIG)
        self.assertEqual(stock.read_text(), STOCK_CONFIG)

    def test_unrecognized_stock_config_does_not_generate_override(self):
        stock = self.work / 'stock.pa'
        ram = self.work / 'ram.pa'
        for required in (ESAI, NULL, DEFAULT, 'load-module module-native-protocol-unix\n'):
            with self.subTest(required=required):
                stock.write_text(STOCK_CONFIG.replace(required, ''))
                result = self.run_helper('prepare', stock, ram)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('reason=unexpected-stock-config', result.stderr)
                self.assertFalse(ram.exists())

    def test_readiness_requires_socket_and_matching_sink_driver(self):
        socket_path = self.work / 'native'
        query = self.work / 'pactl'
        query.write_text(
            '#!/bin/sh\n'
            '[ "$*" = "-s unix:$TEST_SOCKET list short sinks" ] || exit 2\n'
            'printf "%s\\n" "$TEST_QUERY_RESULT"\n'
            'exit "$TEST_QUERY_RC"\n'
        )
        query.chmod(0o755)
        timeout = self.work / 'timeout'
        timeout.write_text('#!/bin/sh\n[ "$1 $2 $3 $4" = "-t 10 -s KILL" ] || exit 2\n'
                           'shift 4\nexec "$@"\n')
        timeout.chmod(0o755)
        env = dict(os.environ, PATH=f'{self.work}:{os.environ["PATH"]}',
                   TEST_SOCKET=str(socket_path), TEST_QUERY_RC='0',
                   TEST_QUERY_RESULT='0\tnull\tmodules/module-null-sink.c\ts16le 2ch 48000Hz\tSUSPENDED')

        missing = self.run_helper('ready', socket_path, env=env)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn('reason=socket-missing', missing.stdout)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(socket_path))
            server.listen()
            cases = (
                ('0', env['TEST_QUERY_RESULT'], True),
                ('1', env['TEST_QUERY_RESULT'], False),
                ('0', '0\tnull\tmodule-null-sink.c\ts16le 2ch 48000Hz\tIDLE', True),
                ('0', '0\tnull\tmodule-alsa-sink.c\tRUNNING', False),
                ('0', '0\tother\tmodule-null-sink.c\tRUNNING', False),
                ('0', '', False),
            )
            for rc, response, ready in cases:
                with self.subTest(rc=rc, response=response):
                    result = self.run_helper('ready', socket_path, env=dict(
                        env, TEST_QUERY_RC=rc, TEST_QUERY_RESULT=response))
                    self.assertEqual(result.returncode == 0, ready, result)
                    self.assertEqual('NAC_STOCK_AUDIO_NULL_READY ' in result.stdout,
                                     ready, result)

    def test_rejects_bad_values_and_diagnostic_mode_before_asset_access(self):
        for value, flags, error in (
            ('2', ['--stock-os'], 'must be 0 or 1'),
            ('1', ['--stock-os'], None),
        ):
            with self.subTest(value=value, flags=flags):
                result = subprocess.run(
                    ['sh', LAUNCHER, '--print-config', *flags],
                    env=dict(os.environ, NAC_STOCK_AUDIO_NULL=value),
                    capture_output=True, text=True, timeout=10)
                if error is None:
                    # the bare command is a stock lane: the knob resolves
                    self.assertEqual(result.returncode, 0, result)
                    self.assertIn('audio_null=1',
                                  [l for l in result.stdout.splitlines()
                                   if l.startswith('NAC_NATIVE_CONFIG ')][0])
                    continue
                self.assertEqual(result.returncode, 2, result)
                self.assertIn(error, result.stderr)

    def test_ui_defaults_to_null_audio_without_a_playback_bridge(self):
        env = dict(os.environ)
        for key in ('NAC_STOCK_AUDIO_NULL', 'NAC_AUDIO_SOCK', 'NAC_STOCK_GAL_SHIM'):
            env.pop(key, None)
        cases = (
            ([], {}, 1),
            (['--headless'], {}, 1),
            (['--stock-os'], {}, 0),
            (['--audio-live'], {}, 0),
            (['--usb-mp3', 'song.mp3'], {}, 0),
            ([], {'NAC_AUDIO_SOCK': '/tmp/nac-audio.sock'}, 0),
            ([], {'NAC_STOCK_AUDIO_NULL': '0'}, 0),
        )
        for flags, settings, expected in cases:
            with self.subTest(flags=flags, settings=settings):
                result = subprocess.run(
                    ['sh', LAUNCHER, '--print-config', *flags],
                    env=dict(env, **settings), capture_output=True, text=True,
                    check=True, timeout=10)
                self.assertIn(f'audio_null={expected}', result.stdout)

    @unittest.skipUnless(shutil.which('cpio'), 'requires cpio')
    def test_prepare_only_packs_audio_files_only_when_enabled(self):
        image_dir = self.work / 'firmware/w4-44.07.33.32/emulator/images'
        image_dir.mkdir(parents=True)
        for name in ('board-rt.dtb', 'rootfs-sd.img', 'zImage'):
            (image_dir / name).write_bytes(b'fixture')
        base = self.work / 'emulator-rt/images/rt-stock-full.cpio.gz'
        base.parent.mkdir(parents=True)
        base.write_bytes(b'base-fixture')

        for path, body in (
            ('tools/zig/zig', 'while [ "$1" != -o ]; do shift; done\nprintf data > "$2"'),
            ('nac-qemu-native/qemu-system-arm', 'exit 98'),
            ('bin/dtc', 'while [ "$1" != -o ]; do shift; done\ncp "$3" "$2"'),
            ('bin/ls', 'cp "$2" "$TEST_BOOT_IMG"\nexec /bin/ls "$@"'),
        ):
            tool = self.work / path
            tool.parent.mkdir(parents=True, exist_ok=True)
            tool.write_text(f'#!/bin/sh\n{body}\n')
            tool.chmod(0o755)

        boot = self.work / 'boot.img'
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(('NAC_STOCK_', 'NAC_NATIVE_'))}
        env.update(HOME=str(self.work), NAC_ASSETS=str(self.work),
                   PATH=f'{self.work / "bin"}:{os.environ["PATH"]}',
                   TEST_BOOT_IMG=str(boot))
        for flag in (None, '0', '1'):
            with self.subTest(flag=flag):
                run_env = env if flag is None else dict(env, NAC_STOCK_AUDIO_NULL=flag)
                result = subprocess.run(
                    ['sh', LAUNCHER, '--stock-os', '--prepare-only'],
                    env=run_env, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result)
                boot_bytes = boot.read_bytes()
                self.assertTrue(boot_bytes.startswith(base.read_bytes()))
                native = zlib.decompressobj(wbits=31)
                native.decompress(boot_bytes[len(base.read_bytes()):])
                self.assertTrue(native.eof)
                if flag == '1':
                    audio = zlib.decompress(native.unused_data, wbits=31)
                    listing = subprocess.run(['cpio', '-it'], input=audio, check=True,
                                             capture_output=True, timeout=5).stdout.decode()
                    self.assertEqual([name for name in listing.splitlines()
                                      if name.endswith(('.conf', '.sh'))], [
                        'nac-full/run/systemd/system/nac-full-os.target.d/zz-nac-audio-null.conf',
                        'nac-full/run/systemd/system/pulseaudio.service.d/zz-nac-audio-null.conf',
                        'nac-full/scripts/nac-stock-audio-null.sh',
                    ])
                else:
                    self.assertNotIn('NAC_STOCK_AUDIO_NULL_MEMBER', result.stdout)
                    self.assertEqual(native.unused_data, b'')
