#!/usr/bin/env python3
"""Offline pins for the stock lane's AudioSystemAdapter resource-table staging.

The failure this file pins was observed in one gated run
(``/tmp/opencode/live-vcar-slot1/console.log``, 2026-12-21):

    sh[6702]: NAC_STOCK_AUDIO_RCT error=persistence_mount_absent
    nac-audio-rct.service: main process exited, code=exited, status=1/FAILURE
    [FAILED] Failed to start NAC disposable AudioSystemAdapter persistence data.
    [DEPEND] Dependency failed for "AudioSystemAdapter".

The lane's persist staging was skipped (host-side guest ``ntw.ko`` missing), so
``/Data/mnt-wt`` stayed a plain tmpfs directory. ``stage-audio-rct.sh`` is right
to refuse to write there - that is its own hard guard (``never populate the
underlying root filesystem``) - but the *unit* turned "nothing to stage" into a
failed unit, and its ``Requires=`` dependents (the offline audio adapter drop-in)
were failed with it.

The fix is systemd's own idiom for "not applicable here": a
``ConditionPathIsMountPoint=`` on the persistence volume. With a staged medium
the unit runs exactly as before; without one it is *skipped* (not failed), so a
skipped requirement no longer cascades, and the adapter carries the same
condition because its only persistence input is the table this unit writes.
Nothing claims success: the script still exits non-zero when it is run by hand
without the volume.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import stock_full_boot as sfb  # noqa: E402

OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'
SYSTEMD = OVERLAY / 'run/systemd/system'
LAUNCHER = ROOT / 'run-native-qemu.sh'
AUDIO = OVERLAY / 'vuc-audio'
RCT_UNIT = AUDIO / 'nac-audio-rct.service'
RCT_SCRIPT = AUDIO / 'stage-audio-rct.sh'
PERSIST_UNIT = OVERLAY / 'vuc-persist/nac-vuc-persist.service'
PERSIST_SCRIPT = OVERLAY / 'vuc-persist/nac-vuc-persist.sh'
MOUNT_POINT = '/Data/mnt-wt'
CONDITION = f'ConditionPathIsMountPoint={MOUNT_POINT}'
ADAPTER_DROPIN = ('nac-full/run/systemd/system/'
                  'ovip-core-audio-system-adapter.service.d/'
                  'zz-nac-vuc-audio-offline.conf')


def unit_data(path):
    """Flatten a unit file / drop-in into ``{'Unit.After': [...]}``."""
    return sfb.parse_unit(path)


def dependencies(data, key):
    values = set()
    for value in data.get(key, []):
        values.update(value.split())
    return values


def launcher_vuc_audio_overlay(tmp):
    """Run the launcher's own vuc-audio overlay recipe and pack its files.

    ``run-native-qemu.sh`` only stages this overlay after compiling the ARM shim
    and the RCT fixture with zig; the *unit* and *drop-in* text it writes is
    plain shell heredoc text, so this helper executes that exact fragment from
    the launcher source against the real unit/script files and then packs the
    result the way the launcher does (``cd <dir> && find nac-full | cpio``).
    """
    source = LAUNCHER.read_text()
    start = source.index('cat > "$adapter_dropin/zz-nac-vuc-audio-offline.conf"')
    end = source.index('EOF\n', start) + len('EOF\n')
    fragment = source[start:end]
    base = Path(tmp)
    work = base / 'vuc-audio'
    nac_full = work / 'nac-full'
    adapter_dropin = nac_full / 'run/systemd/system/' \
        'ovip-core-audio-system-adapter.service.d'
    (nac_full / 'scripts').mkdir(parents=True)
    (nac_full / 'run/systemd/system').mkdir(parents=True)
    adapter_dropin.mkdir(parents=True)
    (nac_full / 'scripts/stage-audio-rct.sh').write_bytes(RCT_SCRIPT.read_bytes())
    (nac_full / 'run/systemd/system/nac-audio-rct.service').write_bytes(
        RCT_UNIT.read_bytes())
    script = base / 'fragment.sh'
    script.write_text('set -eu\nwork=' + str(work) + '\nadapter_dropin='
                      + str(adapter_dropin) + '\n' + fragment)
    subprocess.run(['/bin/sh', str(script)], check=True, timeout=10,
                   text=True, capture_output=True)
    archive = base / 'vuc-audio.cpio'
    names = subprocess.run(['find', 'nac-full', '-print'], cwd=work,
                           capture_output=True, text=True, check=True,
                           timeout=10).stdout
    with archive.open('wb') as handle:
        subprocess.run(['cpio', '-o', '-H', 'newc'], cwd=work, stdout=handle,
                       stderr=subprocess.DEVNULL, input=names, text=True,
                       check=True, timeout=10)
    return {record['name']: record['body'].decode('latin-1')
            for record in sfb.cpio_parse(archive.read_bytes())}


def run_staging_script(mount, mounts_text, app):
    """Execute stage-audio-rct.sh against a fixture mount table."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        mounts = tmp / 'mounts'
        mounts.write_text(mounts_text)
        fixture = tmp / 'audio-adapter.itz'
        fixture.write_bytes(b'fixture')
        bindir = tmp / 'bin'
        bindir.mkdir()
        owner = bindir / 'chown'
        owner.write_text('#!/bin/sh\nexit 0\n')
        owner.chmod(0o755)
        text = RCT_SCRIPT.read_text().replace(MOUNT_POINT, str(mount))
        text = text.replace('/proc/mounts', str(mounts))
        text = text.replace('/tmp/nac/audio-adapter.itz', str(fixture))
        env = {'PATH': f'{bindir}:/usr/bin:/bin',
               'NAC_AUDIO_RCT_APP_ROOT': str(app)}
        return subprocess.run(['sh', '-c', text], env=env,
                              capture_output=True, text=True, timeout=10)


class AudioRctUnitTest(unittest.TestCase):
    def test_unit_is_skipped_without_a_persistence_mount(self):
        unit = unit_data(RCT_UNIT)
        self.assertEqual(unit.get('Unit.ConditionPathIsMountPoint'),
                         [MOUNT_POINT])
        # A condition must never be promoted to an assert: that would keep the
        # failure (and the cascade) exactly as it was.
        self.assertNotIn('Unit.AssertPathIsMountPoint', unit)

    def test_unit_still_runs_only_after_the_mount_exists(self):
        unit = unit_data(RCT_UNIT)
        after = dependencies(unit, 'Unit.After')
        self.assertIn('nac-prepare.service', after)
        self.assertIn('Data-mnt-wt.service', after)
        # The unit that actually mounts the medium in this lane.
        self.assertIn('nac-vuc-persist.service', after)
        self.assertNotIn('nac-vuc-persist.service',
                         dependencies(unit, 'Unit.Before'))
        self.assertEqual(unit['Service.Type'], ['oneshot'])
        self.assertEqual(unit['Service.RemainAfterExit'], ['yes'])
        self.assertEqual(unit['Service.ExecStart'],
                         ['/bin/sh /run/nac-full/stage-audio-rct.sh'])

    def test_staging_script_still_fails_closed_when_run_by_hand(self):
        # The unit condition is the only new gate; the script keeps its own
        # guard so a manual run without the volume cannot write to the rootfs.
        self.assertIn('persistence_mount_absent', RCT_SCRIPT.read_text())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            mount = tmp / 'mnt-wt'
            app = mount / 'ovip-core-audio-system-adapter'
            app.mkdir(parents=True)
            absent = run_staging_script(mount, '', app)
            self.assertEqual(absent.returncode, 1, absent)
            self.assertIn('persistence_mount_absent', absent.stderr)
            self.assertFalse((app / 'resource-table-cfg.itz').exists())
            present = run_staging_script(
                mount, f'device {mount} ext4 rw 0 0\n', app)
            self.assertEqual(present.returncode, 0, present.stderr)
            self.assertTrue((app / 'resource-table-cfg.itz').is_file())

    def test_persist_helper_mounts_before_it_publishes_the_marker(self):
        helper = PERSIST_SCRIPT.read_text()
        self.assertLess(
            helper.index('mount -t ext4 /dev/persist "$MOUNT_POINT"'),
            helper.index(': >"$MOUNT_MARKER"'))
        self.assertNotIn('nac-audio-rct.service', helper)
        self.assertIn('Before=Data-mnt\\x2dwt.mount Data-mnt-wt.service',
                      PERSIST_UNIT.read_text())

    @unittest.skipUnless(shutil.which('cpio'), 'requires cpio')
    def test_launcher_overlay_carries_the_shim_and_the_same_condition(self):
        with tempfile.TemporaryDirectory() as tmp:
            members = launcher_vuc_audio_overlay(tmp)
        unit = members['nac-full/run/systemd/system/nac-audio-rct.service']
        self.assertIn(CONDITION, unit)
        dropin = members[ADAPTER_DROPIN]
        # The adapter's only persistence input is the table the staging unit
        # writes, so it carries the same condition instead of starting (or
        # cascading a failure) on a lane with no persistence volume.
        self.assertIn(CONDITION, dropin)
        self.assertIn('Requires=nac-audio-rct.service', dropin)
        self.assertIn('Environment=LD_PRELOAD=/tmp/nac/libNacVucAudioOffline.so',
                      dropin)
        self.assertIn('nac-full/scripts/stage-audio-rct.sh', members)

    def test_unit_keyfile_parses_with_the_repo_reader(self):
        data = unit_data(RCT_UNIT)
        self.assertTrue(data)
        for key in data:
            self.assertRegex(key, r'^[A-Za-z]+\.\w+$')


if __name__ == '__main__':
    unittest.main()
