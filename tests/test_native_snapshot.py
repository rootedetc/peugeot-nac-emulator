import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import native_snapshot as snapshot


SEED_PATCH = ROOT / 'tools/patches/qemu-snapshot-seed.patch'


def _seed_functions():
    """Extract every added nac_snapshot_* function from the QEMU patch."""
    lines = [line[1:] for line in SEED_PATCH.read_text().splitlines()
             if line.startswith('+') and not line.startswith('+++')]
    functions = []
    index = 0
    while index < len(lines):
        if not lines[index].startswith(
                ('static int nac_snapshot_', 'static void nac_snapshot_')):
            index += 1
            continue
        start = index
        depth = 0
        opened = False
        while index < len(lines):
            depth += lines[index].count('{') - lines[index].count('}')
            if '{' in lines[index]:
                opened = True
            index += 1
            if opened and depth == 0:
                break
        functions.append('\n'.join(lines[start:index]))
    return '\n\n'.join(functions)


SEED_HOST = r"""
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <linux/fs.h>
#include <unistd.h>

#ifndef O_BINARY
#define O_BINARY 0
#endif

static void seed_free(char **ptr) { free(*ptr); }
#define g_autofree __attribute__((cleanup(seed_free)))
#define g_malloc malloc

static int qemu_open_old(const char *name, int flags, ...)
{
    if (flags & O_CREAT) {
        va_list ap;
        mode_t mode;

        va_start(ap, flags);
        mode = va_arg(ap, mode_t);
        va_end(ap);
        return open(name, flags, mode);
    }
    return open(name, flags);
}

static ssize_t qemu_write_full(int fd, const void *buf, size_t count)
{
    const char *p = buf;
    size_t done = 0;

    while (done < count) {
        ssize_t n = write(fd, p + done, count - done);
        if (n < 0) {
            if (errno == EINTR) {
                continue;
            }
            return n;
        }
        done += n;
    }
    return (ssize_t)done;
}

#ifdef NAC_FORCE_FALLBACK
static int fake_ioctl(int fd, unsigned long request, ...)
{
    (void)fd;
    (void)request;
    errno = EOPNOTSUPP;
    return -1;
}

static ssize_t fake_copy_file_range(int in_fd, off_t *in_off, int out_fd,
                                    off_t *out_off, size_t len,
                                    unsigned int flags)
{
    (void)in_fd;
    (void)in_off;
    (void)out_fd;
    (void)out_off;
    (void)len;
    (void)flags;
    errno = EOPNOTSUPP;
    return -1;
}

#define ioctl fake_ioctl
#define copy_file_range fake_copy_file_range
#endif
"""

SEED_CHECK = r"""
static void fill_pattern(unsigned char *data, size_t len, unsigned seed)
{
    size_t i;

    for (i = 0; i < len; i++) {
        data[i] = (unsigned char)((i * 131 + seed * 17 + (i >> 8)) & 0xff);
    }
}

static void write_dense(const char *path, size_t size, unsigned seed)
{
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0600);
    unsigned char chunk[8192];
    size_t done = 0;

    assert(fd >= 0);
    while (done < size) {
        size_t want = size - done > sizeof(chunk) ? sizeof(chunk) : size - done;
        fill_pattern(chunk, want, seed + (unsigned)(done >> 13));
        assert(write(fd, chunk, want) == (ssize_t)want);
        done += want;
    }
    assert(close(fd) == 0);
}

static void assert_equal(const char *src, const char *dst, off_t size)
{
    struct stat s_st, d_st;
    unsigned char a[65536], b[65536];
    off_t offset = 0;
    int fa, fb;

    assert(stat(src, &s_st) == 0 && stat(dst, &d_st) == 0);
    assert(s_st.st_size == size && d_st.st_size == size);
    fa = open(src, O_RDONLY);
    fb = open(dst, O_RDONLY);
    assert(fa >= 0 && fb >= 0);
    while (offset < size) {
        size_t want = size - offset < (off_t)sizeof(a) ?
                      (size_t)(size - offset) : sizeof(a);
        ssize_t na = read(fa, a, want);
        ssize_t nb = read(fb, b, want);

        assert(na == (ssize_t)want && nb == na);
        assert(memcmp(a, b, (size_t)na) == 0);
        offset += na;
    }
    {
        unsigned char extra;
        assert(read(fa, &extra, 1) == 0 && read(fb, &extra, 1) == 0);
    }
    close(fa);
    close(fb);
}

static void check_mode(const char *path, mode_t mode)
{
    struct stat st;

    assert(stat(path, &st) == 0);
    assert((st.st_mode & 07777) == mode);
}

static void test_dense(const char *mode)
{
    const size_t size = 2 * 1024 * 1024 + 12345;
    int fd;

    write_dense("src.dense", size, 7);
    write_dense("dst.dense", 4096, 9);
    assert(chmod("dst.dense", 0640) == 0);
    assert(nac_snapshot_seed("src.dense", "dst.dense") == 0);
    assert_equal("src.dense", "dst.dense", (off_t)size);
    check_mode("dst.dense", 0640);
    if (!strcmp(mode, "normal")) {
        struct stat st;
        assert(stat("src.dense", &st) == 0);
        assert((off_t)st.st_blocks * 512 >= st.st_size);
    }

    /* Empty file, destination previously non-empty. */
    fd = open("src.empty", O_WRONLY | O_CREAT | O_TRUNC, 0600);
    assert(fd >= 0 && close(fd) == 0);
    write_dense("dst.empty", 8192, 3);
    assert(chmod("dst.empty", 0604) == 0);
    assert(nac_snapshot_seed("src.empty", "dst.empty") == 0);
    assert_equal("src.empty", "dst.empty", 0);
    check_mode("dst.empty", 0604);
}

static void test_sparse(const char *mode)
{
    const off_t size = 4 * 1024 * 1024;
    unsigned char data[8192];
    struct stat st;
    int fd;

    fill_pattern(data, sizeof(data), 21);
    fd = open("src.sparse", O_WRONLY | O_CREAT | O_TRUNC, 0600);
    assert(fd >= 0);
    assert(ftruncate(fd, size) == 0);
    assert(pwrite(fd, data, 4096, 65536) == 4096);
    assert(pwrite(fd, data, sizeof(data), 2 * 1024 * 1024) ==
           (ssize_t)sizeof(data));
    assert(close(fd) == 0);
    assert(stat("src.sparse", &st) == 0);
    assert((off_t)st.st_blocks * 512 < st.st_size);

    write_dense("dst.sparse", 99999, 5);
    assert(chmod("dst.sparse", 0641) == 0);
    assert(nac_snapshot_seed("src.sparse", "dst.sparse") == 0);
    assert_equal("src.sparse", "dst.sparse", size);
    check_mode("dst.sparse", 0641);
    if (!strcmp(mode, "normal")) {
        assert(stat("dst.sparse", &st) == 0);
        assert((off_t)st.st_blocks * 512 < st.st_size);
    }
}

int main(int argc, char **argv)
{
    const char *mode = argc > 1 ? argv[1] : "normal";

    test_dense(mode);
    test_sparse(mode);
    assert(nac_snapshot_seed("missing.src", "dst.missing") == ENOENT);
    return 0;
}
"""


class NativeSnapshotTest(unittest.TestCase):
    def test_create_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'new'
            root = Path(tmp) / 'root.img'
            with patch.object(subprocess, 'run') as run:
                snapshot.prepare(directory, root, None)
                run.assert_called_once_with(
                    ['qemu-img', 'create', '-f', 'qcow2', '-b', str(root),
                     '-F', 'raw', directory / 'root.qcow2'], check=True)
                with self.assertRaises(snapshot.SnapshotError):
                    snapshot.prepare(directory, root, None)

    def test_prepare_creates_missing_parents(self):
        # The witness default snapshot dir is /tmp/opencode/nac-snap-slot<N>;
        # /tmp/opencode does not exist on a stock macOS host, so prepare must
        # create parents instead of failing before the save lane boots.
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'opencode' / 'nac-snap-slot3'
            root = Path(tmp) / 'root.img'
            with patch.object(subprocess, 'run'):
                snapshot.prepare(directory, root, None)
            self.assertTrue(directory.is_dir())

    def test_reject_incomplete_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'mnt-wt.img').touch()
            (directory / 'root.saved').touch()
            with self.assertRaises(ValueError):
                snapshot.validate(directory, None)
            (directory / 'vuc.saved').touch()
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            with patch.object(subprocess, 'check_output', side_effect=[
                    json.dumps(info), '{"format":"qcow2"}']):
                with self.assertRaises(ValueError):
                    snapshot.validate(directory, 'enabled')

    def test_save_error_keeps_guest_alive(self):
        with patch.object(snapshot, 'Qmp') as connect:
            client = connect.return_value
            client.cmd.return_value = {'return': 'Error: migration blocked'}
            with self.assertRaises(RuntimeError):
                snapshot.save('test')
            self.assertEqual(client.cmd.call_count, 1)
            client.close.assert_called_once()

    def test_save_reuses_an_attached_qmp_client(self):
        """A -qmp unix socket serves ONE client. An observer that already holds
        it (every witness: screendumps + input events) must not make `save`
        open a second connection, which would block on the greeting forever."""
        with patch.object(snapshot, 'Qmp') as connect:
            client = connect.return_value
            client.cmd.side_effect = [{'return': ''}, {'return': {}}]
            snapshot.save('test', client=client)
            connect.assert_not_called()
            client.close.assert_not_called()
            self.assertEqual([c.args[0]['execute'] for c in client.cmd.call_args_list],
                             ['human-monitor-command', 'quit'])

    def test_vuc_sync_vmstate_fields(self):
        # Renamed from a duplicate test_save_error_keeps_guest_alive: the
        # second definition shadowed the QMP save-error test above, so it
        # never ran.
        patch_text = (ROOT / 'tools/patches/qemu-vuc-sync.patch').read_text()
        for field in ('UINT32(vuc_home_seen', 'UINT8(vuc_rx_seq',
                      'TIMER_PTR(vuc_clock'):
            self.assertIn('VMSTATE_' + field, patch_text)
        self.assertNotIn('VMSTATE_TIMER_PTR(vuc_home_poll', patch_text)

    def test_cocoa_dry_run(self):
        cmd = [ROOT / 'run-native-qemu.sh', '--stock-ui', '--display', 'cocoa',
               '--scale', '2', '--loadvm', 'test', '--print-config']
        output = subprocess.check_output(cmd, text=True)
        self.assertIn('display=cocoa,zoom-to-fit=on', output)
        self.assertIn('--loadvm', output)
        self.assertNotEqual(subprocess.run(cmd + ['--savevm', 'test']).returncode, 0)

    def test_seed_patch_is_portable(self):
        """The overlay staging must stay POSIX-first: macOS clonefile(3) is
        only an optional fast path, never a copyfile(3) replacement that
        leaves Linux without a saved state."""
        patch = SEED_PATCH.read_text()
        self.assertNotIn('copyfile', patch)
        self.assertIn('nac_snapshot_seed', patch)
        self.assertIn('FICLONE', patch)
        self.assertIn('copy_file_range', patch)
        self.assertIn('SEEK_DATA', patch)
        self.assertIn('SEEK_HOLE', patch)
        self.assertIn('clonefile', patch)
        self.assertIn('CLONE_NOFOLLOW', patch)
        # The portable 64 KiB read/write loop must remain the final fallback.
        self.assertIn('read(in_fd, buf, 1 << 16)', patch)
        self.assertIn('qemu_write_full(out_fd, buf, n)', patch)
        self.assertIn('link(tmp_filename, saved)', patch)
        self.assertIn('unlink(saved)', patch)
        # block.c is owned by exactly one patch now.
        secure = (ROOT / 'tools/patches/qemu-arm-secure-cp15-migrate.patch').read_text()
        self.assertNotIn('block.c', secure)
        build = (ROOT / 'tools/build_qemu_native.sh').read_text()
        self.assertIn('qemu-snapshot-seed.patch', build)

    @unittest.skipUnless(sys.platform.startswith('linux') and shutil.which('cc'),
                         'requires Linux host cc')
    def test_seed_fast_path_and_fallback_bytes(self):
        """Compile the patch's real seed helper: dense/sparse/empty files
        must be byte exact with mode preserved on both the fast path and the
        forced read/write fallback."""
        functions = _seed_functions()
        self.assertIn('static int nac_snapshot_seed', functions)
        self.assertIn('nac_snapshot_copy_sparse', functions)
        self.assertIn('nac_snapshot_copy_range', functions)
        source = SEED_HOST + functions + SEED_CHECK
        compiler = shutil.which('cc')
        with tempfile.TemporaryDirectory() as tmp:
            source_path = Path(tmp) / 'seed_test.c'
            source_path.write_text(source)
            normal = Path(tmp) / 'seed_normal'
            fallback = Path(tmp) / 'seed_fallback'
            common = [compiler, '-std=gnu11', '-O2', '-Wall', '-Werror',
                      '-D_GNU_SOURCE=1', '-DHAVE_COPY_FILE_RANGE=1',
                      str(source_path)]
            subprocess.run(common + ['-o', str(normal)], check=True)
            subprocess.run(common + ['-o', str(fallback),
                                     '-DNAC_FORCE_FALLBACK', '-DSEEK_DATA=999'],
                           check=True)
            work = Path(tmp) / 'work'
            work.mkdir()
            subprocess.run([str(normal), 'normal'], cwd=work, check=True)
            work_fallback = Path(tmp) / 'work_fallback'
            work_fallback.mkdir()
            subprocess.run([str(fallback), 'fallback'], cwd=work_fallback,
                           check=True)

    def test_qemu_sha256_cache_hit_and_invalidation(self):
        with tempfile.TemporaryDirectory() as tmp:
            qemu = Path(tmp) / 'qemu-system-arm'
            cache = Path(tmp) / 'qemu-sha256.json'
            v1 = b'qemu-fixture-one'
            v2 = b'qemu-fixture-two'
            v3 = b'qemu-fixture-three-longer'
            h1 = hashlib.sha256(v1).hexdigest()
            h2 = hashlib.sha256(v2).hexdigest()
            h3 = hashlib.sha256(v3).hexdigest()
            qemu.write_bytes(v1)
            env = patch.dict(os.environ, NAC_QEMU_SHA256_CACHE=str(cache))
            env.start()
            self.addCleanup(env.stop)
            snapshot._QEMU_SHA256_CACHE.clear()
            self.addCleanup(snapshot._QEMU_SHA256_CACHE.clear)
            with patch.object(hashlib, 'sha256',
                              wraps=hashlib.sha256) as digest:
                self.assertEqual(snapshot.qemu_sha256(qemu), h1)
                self.assertEqual(digest.call_count, 1)
                # In-process cache hit.
                self.assertEqual(snapshot.qemu_sha256(qemu), h1)
                self.assertEqual(digest.call_count, 1)
                # Cross-process cache hit via the small disk cache.
                snapshot._QEMU_SHA256_CACHE.clear()
                self.assertEqual(snapshot.qemu_sha256(qemu), h1)
                self.assertEqual(digest.call_count, 1)
                self.assertTrue(cache.is_file())
                self.assertEqual(
                    json.loads(cache.read_text())[str(qemu.resolve())]
                    ['sha256'], h1)
                # Same size, changed mtime -> rehash.
                qemu.write_bytes(v2)
                st = qemu.stat()
                os.utime(qemu, ns=(st.st_atime_ns,
                                   st.st_mtime_ns + 2_000_000_000))
                self.assertEqual(snapshot.qemu_sha256(qemu), h2)
                self.assertEqual(digest.call_count, 2)
                # Changed size -> rehash.
                qemu.write_bytes(v3)
                self.assertEqual(snapshot.qemu_sha256(qemu), h3)
                self.assertEqual(digest.call_count, 3)

    def test_launcher_snapshot_platform_contract(self):
        """savevm/loadvm are POSIX lanes: no Darwin-only exit, a private
        TMPDIR for the staged child, and a QMP socket on both lanes."""
        text = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertNotIn('= Darwin ] || exit 2', text)
        block = text.split('if [ -n "$snapshot_mode" ]; then', 1)[1]
        block = block.split('if [ -n "${NAC_NATIVE_QMP:-}" ]', 1)[0]
        self.assertIn('Darwin)', block)
        self.assertIn('Linux)', block)
        self.assertIn('TMPDIR=$snapshot_dir', block)
        self.assertIn('NAC_NATIVE_QMP=${NAC_NATIVE_QMP:-$snapshot_dir/qmp}', block)
        # the socket default must not sit only in the --savevm branch
        save_branch = block.split('else', 1)[0]
        self.assertNotIn('NAC_NATIVE_QMP', save_branch)
        self.assertIn('NAC_SNAPSHOT_LOAD dir=$snapshot_dir', block)
        self.assertIn('NAC_VUC_HOME path=$NAC_VUC_HOME_TRIGGER_PATH', block)
        self.assertIn('--loadvm refused', block)
        self.assertIn('--qemu "$qemu"', block)
        self.assertIn('snapshot_topology_args=', block)
        self.assertIn('--usb-mp3 $usb_mp3_flag', block)
        self.assertIn('--nav-map $nav_map_flag', block)
        self.assertIn('--audio-live $audio_live', block)
        self.assertIn('--radio-mock $radio_mock', block)
        self.assertIn('--connectivity-mocks $connectivity_mocks', block)
        self.assertIn('--gal-layer-alpha $gal_layer_alpha', block)
        self.assertIn('check_unix_socket_path', text)
        self.assertIn('gal_layer_alpha=${NAC_STOCK_GAL_LAYER_ALPHA:-0}', text)

    def test_validate_missing_directory_fails_closed(self):
        missing = Path(tempfile.mkdtemp()) / 'no-such-snap'
        with self.assertRaises(snapshot.SnapshotError) as raised:
            snapshot.validate(missing, None)
        self.assertIn('snapshot directory missing', str(raised.exception))
        run = subprocess.run(
            [sys.executable, str(ROOT / 'tools/native_snapshot.py'),
             'validate', str(missing)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn('snapshot directory missing', run.stderr)
        self.assertNotIn('Traceback', run.stderr)

    def test_validate_prepared_but_unsaved_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.qcow2').touch()
            with self.assertRaises(snapshot.SnapshotError) as raised:
                snapshot.validate(directory, None)
            self.assertIn('prepared but never saved', str(raised.exception))

    def test_validate_corrupt_disk_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').write_bytes(b'not-a-qcow2')
            with self.assertRaises(snapshot.SnapshotError) as raised:
                snapshot.validate(directory, None)
            self.assertIn('corrupt snapshot disk', str(raised.exception))
            self.assertIn('expected qcow2', str(raised.exception))

    def test_validate_fails_closed_on_qemu_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            snapshot.write_manifest(
                directory, state='saved', qemu_sha256='a' * 64)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu)
            self.assertIn('snapshot QEMU binary mismatch', str(raised.exception))
            self.assertIn('same qemu-system-arm', str(raised.exception))

    def test_validate_fails_closed_on_host_os_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os='Linux' if snapshot.host_os() != 'Linux' else 'Darwin')
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu)
            self.assertIn('snapshot host OS mismatch', str(raised.exception))

    def test_validate_fails_closed_on_device_topology_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            saved = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '1', 'radio_mock': '0',
                'connectivity_mocks': '0', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology=saved, **saved)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            current = dict(saved, usb_mp3='0', nav_map='1', audio_live='1',
                           audio_device='usb')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu,
                                      topology=current)
            message = str(raised.exception)
            self.assertIn('snapshot device topology mismatch', message)
            self.assertIn('usb_mp3 saved=1 current=0', message)
            self.assertIn('nav_map saved=0 current=1', message)
            self.assertIn('--usb-mp3/--nav-map/--audio-live', message)

    def test_validate_fails_closed_on_full_stack_mock_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            saved = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '0', 'radio_mock': '1',
                'connectivity_mocks': '1', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology=saved, **saved)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            current = dict(saved, radio_mock='0', connectivity_mocks='0',
                           gal_layer_alpha='1')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu,
                                      topology=current)
            message = str(raised.exception)
            self.assertIn('radio_mock saved=1 current=0', message)
            self.assertIn('connectivity_mocks saved=1 current=0', message)
            self.assertIn('gal_layer_alpha saved=0 current=1', message)
            self.assertIn('--connectivity-mocks/--gal-layer-alpha', message)

    def test_validate_fails_closed_when_old_snapshot_omits_enabled_mocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            saved = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '0', 'radio_mock': '0',
                'mem': '2G', 'smp': '4',
            }
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology=saved, **saved)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            current = dict(saved, connectivity_mocks='1', gal_layer_alpha='0')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu,
                                      topology=current)
            self.assertIn('connectivity_mocks saved=0 current=1',
                          str(raised.exception))

    def test_prepare_records_device_topology(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'snap'
            root = Path(tmp) / 'root.img'
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'qemu')
            topology = {
                'gal2d': '1', 'audio_live': '1', 'audio_device': 'usb',
                'nav_map': '1', 'usb_mp3': '1', 'radio_mock': '1',
                'connectivity_mocks': '1', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            with patch.object(subprocess, 'run'):
                snapshot.prepare(directory, root, None, qemu=qemu,
                                 topology=topology)
            manifest = json.loads((directory / 'snapshot.json').read_text())
            self.assertEqual(manifest['topology']['usb_mp3'], '1')
            self.assertEqual(manifest['radio_mock'], '1')
            self.assertEqual(manifest['connectivity_mocks'], '1')
            self.assertEqual(manifest['gal_layer_alpha'], '0')
            self.assertEqual(manifest['gal2d'], '1')
            self.assertEqual(manifest['host_os'], snapshot.host_os())
            self.assertFalse(manifest['installability_verified'])

    def test_gal2d_patch_migrates_register_state(self):
        text = (ROOT / 'tools/patches/qemu-11.1.4-nac-gal2d.patch').read_text()
        self.assertIn('VMStateDescription vmstate_nac_gal2d', text)
        self.assertIn('VMSTATE_UINT32_ARRAY(regs, NacGal2DState, 0x40 / 4)', text)
        self.assertIn('VMSTATE_UINT32(status, NacGal2DState)', text)
        self.assertIn('VMSTATE_UINT32(pixels, NacGal2DState)', text)
        self.assertIn('dc->vmsd = &vmstate_nac_gal2d', text)
        # CMD write runs the blit to completion before the vCPU continues, so
        # savevm cannot observe a half-finished rectangle.
        self.assertIn('nac_gal2d_set_status(s, nac_gal2d_exec(s, (uint32_t)value))',
                      text)

    def test_save_marks_manifest_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            sock = directory / 'qmp'
            qemu = directory / 'qemu-system-arm'
            qemu.write_bytes(b'qemu')
            with patch.object(snapshot, 'Qmp') as connect:
                client = connect.return_value
                client.cmd.side_effect = [{'return': ''}, {'return': {}}]
                snapshot.save(sock, qemu=qemu)
            manifest = json.loads((directory / 'snapshot.json').read_text())
            self.assertEqual(manifest['state'], 'saved')
            self.assertEqual(manifest['qemu_sha256'],
                             snapshot.qemu_sha256(qemu))
            self.assertFalse(manifest['vehicle_tested'])
            self.assertFalse(manifest['installable'])
            self.assertFalse(manifest['installability_verified'])
            self.assertEqual(manifest['host_os'], snapshot.host_os())

    def _inspect_fixture(self, tmp, **manifest):
        directory = Path(tmp)
        qemu = directory / 'qemu-system-arm'
        qemu.write_bytes(b'current-qemu')
        saved = {
            'gal2d': '1', 'audio_live': '1', 'audio_device': 'usb',
            'nav_map': '1', 'usb_mp3': '1', 'radio_mock': '1',
            'connectivity_mocks': '1', 'gal_layer_alpha': '0',
            'mem': '2G', 'smp': '4',
        }
        fields = dict(
            state='saved',
            qemu_sha256=snapshot.qemu_sha256(qemu),
            host_os=snapshot.host_os(),
            host_arch=snapshot.host_arch(),
            topology=saved, **saved)
        fields.update(manifest)
        snapshot.write_manifest(directory, **fields)
        (directory / 'root.saved').touch()
        return directory, qemu, saved

    def test_inspect_reports_full_stack_parity(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory, qemu, saved = self._inspect_fixture(tmp)
            report = snapshot.inspect(directory, qemu=qemu, topology=saved)
            self.assertTrue(report['compatible'])
            self.assertFalse(report['vehicle_tested'])
            self.assertFalse(report['installable'])
            self.assertFalse(report['installability_verified'])
            names = {check['name'] for check in report['checks']}
            for key in ('usb_mp3', 'nav_map', 'audio_live', 'radio_mock',
                        'connectivity_mocks'):
                self.assertIn('topology.%s' % key, names)
            text = snapshot.format_inspect_report(report)
            self.assertIn('compatible: true', text)
            self.assertIn('vehicle_tested=false', text)
            self.assertIn('topology saved:', text)
            self.assertIn('usb_mp3=1', text)
            self.assertIn('nav_map=1', text)
            self.assertTrue(any('Resume with matching flags:' in hint
                                for hint in report['hints']))

    def test_inspect_mismatch_diffs_are_actionable(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory, qemu, saved = self._inspect_fixture(tmp)
            current = dict(saved, usb_mp3='0', radio_mock='0',
                           connectivity_mocks='0', audio_live='0',
                           audio_device='none', nav_map='0')
            report = snapshot.inspect(directory, qemu=qemu, topology=current)
            self.assertFalse(report['compatible'])
            joined = ' '.join(report['mismatches'])
            self.assertIn('topology.usb_mp3 saved=1 current=0', joined)
            self.assertIn('topology.nav_map saved=1 current=0', joined)
            self.assertIn('topology.audio_live saved=1 current=0', joined)
            self.assertIn('topology.radio_mock saved=1 current=0', joined)
            self.assertIn('topology.connectivity_mocks saved=1 current=0', joined)
            self.assertTrue(any('--usb-mp3/--nav-map/--audio-live' in hint
                                for hint in report['hints']))
            run = subprocess.run(
                [sys.executable, str(ROOT / 'tools/native_snapshot.py'),
                 'inspect', str(directory), '--qemu', str(qemu),
                 '--usb-mp3', '0', '--nav-map', '0', '--audio-live', '0',
                 '--audio-device', 'none', '--radio-mock', '0',
                 '--connectivity-mocks', '0', '--gal2d', '1',
                 '--gal-layer-alpha', '0', '--mem', '2G', '--smp', '4'],
                capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertIn('MISMATCH topology.usb_mp3', run.stdout)
            self.assertIn('topology saved:', run.stdout)
            self.assertIn('topology current:', run.stdout)
            self.assertIn('compatible: false', run.stdout)
            self.assertNotIn('Traceback', run.stderr)

    def test_inspect_old_snapshot_omitted_full_stack_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            qemu = directory / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology={'gal2d': '1', 'radio_mock': '0'})
            current = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '1', 'radio_mock': '0',
                'connectivity_mocks': '0', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            report = snapshot.inspect(directory, qemu=qemu, topology=current)
            self.assertFalse(report['compatible'])
            self.assertIn('topology.usb_mp3 saved=0 current=1',
                          ' '.join(report['mismatches']))

    def test_inspect_cli_json_and_host_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory, qemu, saved = self._inspect_fixture(
                tmp, host_os='Linux' if snapshot.host_os() != 'Linux' else 'Darwin')
            run = subprocess.run(
                [sys.executable, str(ROOT / 'tools/native_snapshot.py'),
                 'inspect', str(directory), '--qemu', str(qemu), '--json',
                 '--usb-mp3', '1', '--nav-map', '1', '--audio-live', '1',
                 '--audio-device', 'usb', '--radio-mock', '1',
                 '--connectivity-mocks', '1', '--gal2d', '1',
                 '--gal-layer-alpha', '0', '--mem', '2G', '--smp', '4'],
                capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            payload = json.loads(run.stdout)
            self.assertFalse(payload['compatible'])
            self.assertTrue(any(item.startswith('host_os ')
                                for item in payload['mismatches']))
            self.assertFalse(payload['installability_verified'])

    def test_witness_refuses_to_run_outside_the_gate(self):
        env = {k: v for k, v in os.environ.items() if k != 'NAC_QEMU_GATE_HELD'}
        run = subprocess.run([sys.executable,
                              str(ROOT / 'tools/native_snapshot_witness.py'),
                              '--out', tempfile.mkdtemp()], env=env,
                             capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('qemu_gate.sh', run.stderr)
