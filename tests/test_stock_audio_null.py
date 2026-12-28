import os
from pathlib import Path
import shutil
import socket
import sqlite3
import struct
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
EXPECTED_CONFIG = ('.fail\nload-module module-null-sink sink_name=alsa_output.hw_imxesai_0\n'
                   + NULL + 'load-module module-native-protocol-unix\n' + DEFAULT)
STOCK_CONFIG = ('.fail\n' + ESAI + NULL + 'load-module module-native-protocol-unix\n'
                + DEFAULT)


class StockVucAudioTests(unittest.TestCase):
    def test_staging_requires_mount_and_preserves_existing_entries(self):
        script = (ROOT / 'emulator-rt/guest/stock-overlay/vuc-audio/stage-audio-rct.sh').read_text()
        with tempfile.TemporaryDirectory() as work:
            work = Path(work)
            mount = work / 'mount'
            mount.mkdir()
            mounts = work / 'mounts'
            fixture = work / 'fixture.itz'
            fixture.write_bytes(b'fixture')
            target = work / 'outside'
            target.write_bytes(b'user data')
            app = mount / 'ovip-core-audio-system-adapter'
            app.mkdir()
            (app / 'resource-table-cfg.itz').symlink_to(target)
            node = app / 'node'
            node.mkdir()
            (node / 'resource-table-cfg.itz').symlink_to(work / 'missing')
            bindir = work / 'bin'
            bindir.mkdir()
            chown = bindir / 'chown'
            chown.write_text('#!/bin/sh\nexit 0\n')
            chown.chmod(0o755)
            script = script.replace('/Data/mnt-wt', str(mount))
            script = script.replace('/proc/mounts', str(mounts))
            script = script.replace('/tmp/nac/audio-adapter.itz', str(fixture))
            env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'])
            mounts.write_text('')
            result = subprocess.run(['sh', '-c', script], env=env, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'persistence_mount_absent', result.stderr)
            mounts.write_text(f'device {mount} ext4 rw 0 0\n')
            subprocess.run(['sh', '-c', script], env=env, check=True, capture_output=True)
            self.assertEqual(target.read_bytes(), b'user data')
            self.assertTrue((node / 'resource-table-cfg.itz').is_symlink())
            self.assertFalse((work / 'missing').exists())
            self.assertEqual((app / 'defaultData/resource-table-cfg.itz').read_bytes(), b'fixture')
            self.assertFalse(list(app.rglob('.nac-audio-rct.*')))

    def test_adapter_rct_declares_the_luc_file_and_last_source_key(self):
        with tempfile.TemporaryDirectory() as work:
            table = Path(work) / 'audio-adapter.itz'
            subprocess.run(
                ['python3', ROOT / 'tools/make_rct_fixture.py', '--preset',
                 'audio-adapter', '--out', table], check=True,
                capture_output=True, timeout=5)
            with sqlite3.connect(table) as db:
                types = {name: struct.unpack_from('<i', data, 8)[0]
                         for name, data in db.execute('SELECT ResourceID, Data FROM LocalDB')}
            self.assertEqual(types, {
                'FILE_OVIP_LUC_AUDIO_SRC': 1,
                'ERG_OVIP_ENT_AM_AUDIO_SOURCE': 0,
            })

    def test_adapter_shim_rejects_only_the_vuc_audio_fd(self):
        cc = shutil.which('cc')
        if not cc:
            self.skipTest('requires a C compiler')
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / 'fixture.c'
            exe = Path(work) / 'fixture'
            source.write_text(r'''
#include <assert.h>
#include <errno.h>
#include <string.h>
#include <unistd.h>

ssize_t nac_write(int, const void *, size_t);
static int logged;
static int loaded;

ssize_t fixture_readlink(const char *link, char *out, size_t cap)
{
    const char *path = NULL;
    if (!strcmp(link, "/proc/self/fd/8"))
        path = "/dev/vuc_aud";
    if (!strcmp(link, "/proc/self/fd/9"))
        path = "/dev/vuc_audio";
    if (!path) {
        errno = ENOENT;
        return -1;
    }
    size_t n = strlen(path);
    if (n > cap)
        n = cap;
    memcpy(out, path, n);
    return n;
}

static ssize_t fixture_write(int fd, const void *buf, size_t count)
{
    if (fd == STDERR_FILENO) {
        static const char tx_msg[] = "NAC_STOCK_VUC_AUDIO_OFFLINE tx=ENODEV\n";
        assert(count == sizeof tx_msg - 1);
        assert(!memcmp(buf, tx_msg, count));
        logged++;
    } else {
        assert((fd == 9 || fd == 10) && count == 3 && errno == EAGAIN);
    }
    return count;
}

void fixture_raw_write(const char *buf, size_t count)
{
    static const char loaded_msg[] = "NAC_STOCK_VUC_AUDIO_OFFLINE loaded=1\n";
    assert(count == sizeof loaded_msg - 1);
    assert(!memcmp(buf, loaded_msg, count));
    loaded++;
}

void *fixture_dlsym(void *handle, const char *name)
{
    assert(!strcmp(name, "write"));
    return fixture_write;
}

int main(void)
{
    assert(loaded == 1);
    assert(nac_write(8, "msg", 3) == -1 && errno == ENODEV);
    assert(nac_write(8, "msg", 3) == -1 && errno == ENODEV);
    assert(logged == 1);
    errno = EAGAIN;
    assert(nac_write(9, "msg", 3) == 3);
    assert(nac_write(10, "msg", 3) == 3);
}
''')
            shim = ROOT / 'emulator-rt/guest-src/nac_vuc_audio_offline.c'
            obj = Path(work) / 'shim.o'
            subprocess.run([cc, '-Dwrite=nac_write', '-Ddlsym=fixture_dlsym',
                            '-Dreadlink=fixture_readlink',
                            '-DNAC_VUC_AUDIO_RAW_WRITE=fixture_raw_write',
                            '-c', shim, '-o', obj],
                           check=True)
            subprocess.run([cc, source, obj, '-o', exe], check=True)
            subprocess.run([exe], check=True, timeout=5)

    def test_offline_vuc_is_independent_of_host_playback(self):
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(('NAC_STOCK_', 'NAC_AUDIO_'))}
        cases = (
            ([], {}, 1),
            (['--stock-os'], {}, 0),
            # The unified --stock-os overlay enables the GAL shim, so the
            # missing VUC audio TX peer is reported to AudioSystemAdapter
            # without requiring --stock-ui.
            (['--stock-os'], {'NAC_STOCK_GAL_SHIM': '1'}, 1),
            (['--stock-ui'], {'NAC_STOCK_GAL_SHIM': '0'}, 0),
            (['--stock-os'], {'NAC_STOCK_VUC_AUDIO_OFFLINE': '1'}, 1),
            ([], {'NAC_AUDIO_SOCK': '/tmp/nac-test-audio.sock'}, 1),
            ([], {'NAC_STOCK_VUC_AUDIO_OFFLINE': '0'}, 0),
        )
        for flags, settings, expected in cases:
            with self.subTest(flags=flags, settings=settings):
                result = subprocess.run(
                    ['sh', LAUNCHER, '--print-config', *flags],
                    env=dict(env, **settings), capture_output=True, text=True,
                    check=True, timeout=10)
                self.assertIn(f'vuc_audio_offline={expected}', result.stdout)

    def test_offline_vuc_dropin_orders_rct_without_requiring_it(self):
        """A failed fixture staging must not fail AudioSystemAdapter itself.

        The offline VUC audio shim keeps the stock adapter serving AudioConfig.
        When the disposable /Data/mnt-wt table cannot be staged (no persist
        mount / no guest ntw.ko), Requires=nac-audio-rct.service failed the
        whole adapter with "Dependency failed for AudioSystemAdapter" and the
        HMI's synchronous AudioConfig call blocked until DistriDog aborted it.
        Ordering is enough; never make the adapter's start conditional on it.
        """
        text = LAUNCHER.read_text()
        marker = 'zz-nac-vuc-audio-offline.conf" <<\'EOF\'\n'
        start = text.index(marker) + len(marker)
        block = text[start:text.index('\nEOF', start)]
        self.assertIn('Wants=nac-audio-rct.service', block)
        self.assertIn('After=nac-audio-rct.service', block)
        self.assertIn('LD_PRELOAD=/tmp/nac/libNacVucAudioOffline.so', block)
        self.assertNotIn('Requires=nac-audio-rct.service', block)

    def test_staging_allows_the_ram_tmpfs_data_root_without_persist(self):
        script = (ROOT / 'emulator-rt/guest/stock-overlay/vuc-audio/stage-audio-rct.sh').read_text()
        with tempfile.TemporaryDirectory() as work:
            work = Path(work)
            data = work / 'Data'
            (data / 'mnt-wt').mkdir(parents=True)
            mounts = work / 'mounts'
            fixture = work / 'fixture.itz'
            fixture.write_bytes(b'fixture')
            bindir = work / 'bin'
            bindir.mkdir()
            chown = bindir / 'chown'
            chown.write_text('#!/bin/sh\nexit 0\n')
            chown.chmod(0o755)
            script = script.replace('/Data/mnt-wt', str(data / 'mnt-wt'))
            script = script.replace('"/Data"', '"%s"' % data)
            script = script.replace('/proc/mounts', str(mounts))
            script = script.replace('/tmp/nac/audio-adapter.itz', str(fixture))
            env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'])
            mounts.write_text('tmpfs %s tmpfs rw 0 0\n' % data)
            result = subprocess.run(['sh', '-c', script], env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('staging_on_tmpfs=1', result.stderr)
            table = data / 'mnt-wt/ovip-core-audio-system-adapter/resource-table-cfg.itz'
            self.assertEqual(table.read_bytes(), b'fixture')

    def test_staging_script_fills_every_scope_and_keeps_existing_tables(self):
        script = ROOT / 'emulator-rt/guest/stock-overlay/vuc-audio/stage-audio-rct.sh'
        with tempfile.TemporaryDirectory() as work:
            app = Path(work) / 'app'
            source = Path(work) / 'audio-adapter.itz'
            source.write_bytes(b'fixture')
            kept = app / 'node' / 'resource-table-cfg.itz'
            kept.parent.mkdir(parents=True)
            kept.write_bytes(b'existing')
            env = dict(os.environ, NAC_AUDIO_RCT_APP_ROOT=str(app),
                       NAC_AUDIO_RCT_SOURCE=str(source),
                       NAC_AUDIO_RCT_OWNER=f'{os.getuid()}:{os.getgid()}')
            result = subprocess.run(['sh', script], env=env, capture_output=True,
                                    text=True, check=True, timeout=5)
            for scope in ('', '/node', '/defaultData', '/user', '/user/1',
                          '/shared_public'):
                table = app / scope.lstrip('/') / 'resource-table-cfg.itz'
                self.assertTrue(table.is_file(), table)
                if table != kept:
                    self.assertEqual(table.read_bytes(), b'fixture')
            self.assertEqual(kept.read_bytes(), b'existing')
            self.assertIn('NAC_STOCK_AUDIO_RCT_STAGE scope=/user state=created',
                          result.stdout)
            self.assertIn('NAC_STOCK_AUDIO_RCT_STAGE scope=/node state=kept',
                          result.stdout)
            again = subprocess.run(['sh', script], env=env, capture_output=True,
                                   text=True, check=True, timeout=5)
            self.assertNotIn('state=created', again.stdout)
            self.assertEqual(kept.read_bytes(), b'existing')


class StockAudioNullTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)

    def run_helper(self, *args, env=None):
        return subprocess.run(['sh', HELPER, *args], capture_output=True,
                              text=True, env=env, timeout=10)

    def test_ram_config_replaces_esai_with_named_null_and_preserves_default(self):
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
            (['--usb-mp3', 'song.mp3'], {}, 1),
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
                   TEST_BOOT_IMG=str(boot),
                   # This test is about the audio archive only: the automatic
                   # persist lane legitimately appends its own archive even on
                   # a fixture tree without the stock ntw.ko (the guest module
                   # fallback), so opt it out here instead of measuring it.
                   NAC_STOCK_VUC_PERSIST='0')
        for flag in (None, '0', '1'):
            with self.subTest(flag=flag):
                run_env = env if flag is None else dict(env, NAC_STOCK_AUDIO_NULL=flag)
                result = subprocess.run(
                    ['sh', LAUNCHER, '--stock-os', '--headless', '--prepare-only'],
                    env=run_env, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result)
                boot_bytes = boot.read_bytes()
                self.assertTrue(boot_bytes.startswith(base.read_bytes()))
                native = zlib.decompressobj(wbits=31)
                native.decompress(boot_bytes[len(base.read_bytes()):])
                self.assertTrue(native.eof)
                if flag == '1':
                    stream = zlib.decompressobj(wbits=31)
                    audio = stream.decompress(native.unused_data)
                    self.assertTrue(stream.eof)
                    remaining = stream.unused_data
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
                    remaining = native.unused_data
                # Every stock boot appends the compatibility scripts after audio.
                compat = zlib.decompressobj(wbits=31)
                archive = compat.decompress(remaining)
                self.assertTrue(compat.eof)
                self.assertIn(b'nac-full/scripts/compat-stage.sh', archive)
                self.assertNotIn(b'nac-stock-audio-null.sh', archive)
                self.assertEqual(compat.unused_data, b'')
