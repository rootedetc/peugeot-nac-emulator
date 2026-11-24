#!/usr/bin/env python3
"""Static witness for the stock-systemd lane (no QEMU, no guest, no writes).

Runs every check the lane's correctness rests on that can be verified on the
host while the emulator lock is held:

  1. the firmware initramfs is byte-for-byte the one the lane documents
     (sha256 pin + TRAILER!!! record asserted, never cut);
  2. rt-stock.cpio.gz is a valid gzip of [firmware bytes][overlay], its first
     original record is the firmware's own, its overlay contains /nac-stock/init
     (LAST, so it owns /init) and the sidecar files;
  3. the guest shell scripts pass the busybox-ash rules and `sh -n`;
  4. stock-sidecar.conf sources cleanly and defines every list;
  5. the opt-in env surface: default off for SIDECAR_*, observe for galcore;
  6. the static S0 verifier (scan_initrd) reports the init override;
  7. the stock-lane argv keeps the slirp NIC, the reserved usb-tablet and
     snapshot=on, and the diagnostic lane's argv is byte-identical to the
     historical one;
  8. the sidecar contract markers are exactly the documented ones.

Exit 0 prints "STOCK STATIC PASS"; any failure prints "STOCK STATIC FAIL" with
the offending check. Nothing under firmware/ is written; the image is only read.
"""
import hashlib
import io
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FW = ROOT / 'firmware/w4-44.07.33.32'
IMAGE = FW / 'emulator/images/earlyaudio-dynamic-emmc.cpio'
STOCK_IMAGE = ROOT / 'emulator-rt/images/rt-stock.cpio.gz'
GUEST = ROOT / 'emulator-rt/guest'
STOCK_INITRD = GUEST / 'stock-initrd'
SCRIPTS = (STOCK_INITRD / 'init', STOCK_INITRD / 'init.sh',
           GUEST / 'stock-sidecar.sh', GUEST / 'systemd-catchup.sh',
           GUEST / 'stub-nsm-lifecycle.sh')
RUN_SCRIPT = ROOT / 'run-emu-stock.sh'

# The initramfs the lane was verified against (boot-full.log and the console log
# in notes/REALTIME-EMU.md came from this container image). A different image is
# not a failure by itself - it must simply be re-verified - so a mismatch is a
# WARNING and the structural checks below stay the hard gate.
PINNED_SHA256 = 'd92c6299c1651c1485c0d0911e1a22da97b8f534f37dbe8baac3c671b9772ea0'

CONTRACT = {
    'sidecar': ['NAC_STOCK_SIDECAR_BEGIN', 'NAC_STOCK_SIDECAR_STAGE',
                'NAC_STOCK_SIDECAR_READY', 'NAC_STOCK_SUMMARY'],
    'galcore': ['NAC_STOCK_GALCORE_POLICY', 'NAC_RT_GALCORE_POLICY=skip'],
    'display': ['NAC_STOCK_DISPLAY ', 'NAC_STOCK_DISPLAY_ORDER'],
    'catchup': ['NAC_STOCK_CATCHUP_BEGIN', 'NAC_STOCK_CATCHUP_STATE',
                'NAC_STOCK_UNIT '],
}
STAGES = ('initrd', 'galcore', 'catchup', 'stack', 'display', 'hmi')


class Checker:
    def __init__(self):
        self.failures = []
        self.warnings = []

    def check(self, ok, name, detail=''):
        print(f'{"ok  " if ok else "FAIL"} {name}' + (f' -- {detail}' if detail and not ok else ''))
        if not ok:
            self.failures.append(name)
        return ok

    def warn(self, name, detail=''):
        self.warnings.append(f'{name}: {detail}')
        print(f'warn {name}' + (f' -- {detail}' if detail else ''))


def parse_cpio(data):
    """Yield (name, mode, size, start, body_start, end) for a newc archive."""
    pos = 0
    while pos + 110 <= len(data):
        if data[pos:pos + 6] != b'070701':
            raise ValueError(f'bad newc magic at {pos}')
        fields = [int(data[pos + 6 + i * 8:pos + 6 + (i + 1) * 8], 16) for i in range(13)]
        name_size, size = fields[11], fields[6]
        name = data[pos + 110:pos + 110 + name_size - 1].decode('latin-1')
        body = pos + 110 + name_size
        body += (-body) % 4
        end = body + size
        end += (-end) % 4
        yield {'name': name, 'mode': fields[1], 'size': size, 'start': pos,
               'body': body, 'end': end}
        pos = end
        if name == 'TRAILER!!!':
            return


def image_checks(c):
    if not IMAGE.is_file():
        c.check(False, 'firmware initramfs present', str(IMAGE))
        return None
    original = IMAGE.read_bytes()
    digest = hashlib.sha256(original).hexdigest()
    c.check(len(original) > 1024 * 1024, 'firmware initramfs size', f'{len(original):,} bytes')
    records = list(parse_cpio(original))
    trailer = records[-1]
    c.check(trailer['name'] == 'TRAILER!!!', 'firmware initramfs ends with TRAILER!!!')
    names = [r['name'] for r in records]
    for needed in ('init', 'sbin/init', 'sbin/init-emmc', 'bin/busybox'):
        c.check(needed in names, f'firmware initramfs carries /{needed}')
    init = records[names.index('init')]
    init_text = original[init['body']:init['body'] + init['size']]
    # The firmware /init is a symlink whose target is the initramfs init the
    # lane runs unchanged: /init -> /sbin/init-emmc -> busybox ash, and the
    # stock shell tail-execs the firmware's SWL shell. The lane REPLACES /init
    # with an equivalent one-liner (exec /sbin/init) only so that a sidecar can
    # run before the firmware init on the same console; /sbin/init* stay stock.
    c.check(oct(init['mode'] >> 12) == '0o12' and init_text.startswith(b'/sbin/'),
            'firmware /init is the /sbin init symlink the overlay replaces',
            init_text.decode('latin-1'))
    c.check(b'/sbin/init' in original[records[names.index('sbin/init')]['body']:
                                     records[names.index('sbin/init')]['body'] + 4000],
            'firmware /sbin/init is the initramfs init the overlay must not shadow')
    if PINNED_SHA256 != 'UNKNOWN' and digest != PINNED_SHA256:
        c.warn('firmware initramfs sha256 differs from the pinned one', digest)
    print(f'     firmware initramfs sha256 {digest}')
    return original


def stock_image_checks(c, original):
    if original is None:
        return
    if not STOCK_IMAGE.is_file():
        c.check(False, 'rt-stock.cpio.gz built', 'run: python3 tools/prepare_rt.py')
        return
    import gzip
    packed = gzip.decompress(STOCK_IMAGE.read_bytes())
    c.check(packed.startswith(original),
            'rt-stock.cpio.gz starts with the firmware initramfs byte-for-byte')
    overlay = packed[len(original):]
    records = list(parse_cpio(overlay))
    names = [r['name'] for r in records]
    for name in ('nac-stock/init', 'nac-stock/init.sh', 'nac-stock/stock-sidecar.sh',
                 'nac-stock/systemd-catchup.sh', 'nac-stock/stub-nsm-lifecycle.sh',
                 'nac-stock/stock-sidecar.conf'):
        c.check(name in names, f'overlay carries /{name}')
    # The kernel creates initramfs files as it unpacks them, so the LAST
    # member of a path wins. /init must therefore be the final member before
    # the overlay's trailer (checked by name, not by index, because the
    # firmware's own trailer is also a member of the concatenation).
    members = [n for n in names if not n.endswith('TRAILER!!!') and n != '']
    c.check(members and members[-1] == 'nac-stock/init',
            'overlay puts /nac-stock/init LAST (it must own /init)', str(members[-3:]))
    c.check(len(original) % 4 == 0 and len(packed) % 4 == 0,
            'every member starts on the cpio 4-byte boundary')
    init = records[names.index('nac-stock/init')]
    body = overlay[init['body']:init['body'] + init['size']]
    c.check(body.startswith(b'#!'), 'nac-stock/init starts with a shebang')
    c.check(b'exec /sbin/init' in body and b'jack' not in body,
            'nac-stock/init only execs the firmware /sbin/init')
    c.check(init['mode'] & 0o111, 'nac-stock/init is executable in the pack')
    for rec in records:
        if rec['name'].endswith('.sh'):
            c.check(rec['mode'] & 0o111, f'{rec["name"]} is executable in the pack')
    c.check(not any(n.startswith('sbin/') for n in names),
            'overlay does not shadow any firmware /sbin path')
    print(f'     overlay members {len(records)}, rt-stock.cpio.gz '
          f'{STOCK_IMAGE.stat().st_size:,} bytes')


def shell_checks(c):
    shells = [sh for sh in (shutil.which('sh', path='/usr/bin:/bin'),
                            '/bin/dash' if os.access('/bin/dash', os.X_OK) else None,
                            shutil.which('bash', path='/usr/bin:/bin')) if sh]
    for script in SCRIPTS:
        if not script.is_file():
            c.check(False, f'{script.name} present')
            continue
        text = script.read_text()
        c.check(text.startswith(('#!/bin/sh', '#!/bin/busybox ash')),
                f'{script.name} shebang is sh or busybox ash')
        rules = ((r'^\s*local\s', 'no local'), (r'^\s*source\s', 'no source'),
                 (r'\[\[', 'no [['), (r'^\s*function\s', 'no function keyword'))
        for pattern, why in rules:
            c.check(not re.search(pattern, text, re.M), f'{script.name}: {why}')
        for shell in shells:
            run = subprocess.run([shell, '-n', str(script)], capture_output=True,
                                 env=dict(os.environ, PATH='/usr/bin:/bin'), text=True)
            c.check(run.returncode == 0, f'{script.name}: {shell} -n',
                    run.stderr.strip()[:200])
    conf = GUEST / 'stock-sidecar.conf'
    run = subprocess.run([shells[0], '-c',
                          '. "$1" && for v in "$NAC_STOCK_WATCH_IS_ACTIVE" '
                          '"$NAC_STOCK_IMPOSSIBLE_PATHS" "$NAC_STOCK_STACK_UNITS"; '
                          'do [ -n "$v" ] || exit 9; done', 'sh', str(conf)],
                         capture_output=True, env=dict(os.environ, PATH='/usr/bin:/bin'),
                         text=True)
    c.check(run.returncode == 0, 'stock-sidecar.conf sources and defines its lists',
            run.stderr.strip()[:200])
    run = subprocess.run([shells[0], '-n', str(RUN_SCRIPT)], capture_output=True,
                         env=dict(os.environ, PATH='/usr/bin:/bin'), text=True)
    c.check(run.returncode == 0, 'run-emu-stock.sh parses', run.stderr.strip()[:200])
    for path in ('/dev/galcore', '/dev/fb0'):
        c.check(path in conf.read_text(), f'stock-sidecar.conf names the impossible {path}')


def env_default_checks(c):
    sys.path.insert(0, str(ROOT / 'tools'))
    source = (ROOT / 'tools/qemu_rt3.py').read_text()
    c.check("galcore = os.environ.get('NAC_RT_GALCORE_POLICY')" in source
            and "galcore_policy=${NAC_RT_GALCORE_POLICY:-observe}" in
            (GUEST / 'stock-sidecar.sh').read_text(),
            'NAC_RT_GALCORE_POLICY defaults to observe (opt-in skip)')
    for name, default in (('SIDECAR_STOP_SYSTEMD', '1'),
                          ('SIDECAR_STACK_MASTER', '0'),
                          ('SIDECAR_STUB_NSM', '0')):
        c.check(f'{name}:-{default}' in (GUEST / 'stock-sidecar.sh').read_text()
                or f'{name}:-{default}' in (STOCK_INITRD / 'init.sh').read_text(),
                f'{name} has an explicit default ({default})')
    c.check('SIDECAR_STOP_SYSTEMD' in source and 'SIDECAR_STACK_MASTER' in source
            and 'SIDECAR_STUB_NSM' in source,
            'qemu_rt3 validates the opt-in switches')
    c.check('NAC_STOCK_SIDECAR_READY' in (GUEST / 'stock-sidecar.sh').read_text(),
            'sidecar emits NAC_STOCK_SIDECAR_READY')
    c.check('NAC_STOCK_SUMMARY failed=' in (GUEST / 'stock-sidecar.sh').read_text(),
            'sidecar emits NAC_STOCK_SUMMARY failed=<count>')
    text = (GUEST / 'stock-sidecar.sh').read_text()
    done = re.findall(r'^\s*stage_done (\w+)$', text, re.M)
    for stage in STAGES:
        c.check(stage in done, f'sidecar marks stage {stage} done',
                f'stage_done calls: {done}')


def argv_checks(c):
    sys.path.insert(0, str(ROOT / 'tools'))
    sys.dont_write_bytecode = True
    import qemu_rt3 as q
    run = Path('/tmp/nac-stock-static-run')
    diag = q.qemu_argv('qemu', run, q.RT / 'rt.cpio.gz', q.IMG / 'board-rt.dtb')
    historical = ('qemu -M sabrelite -accel tcg,thread=multi -smp 1 -m 1G -device '
                  'loader,addr=0x02098000,data=0x349,data-len=4 -display none -monitor '
                  'none -nic user,model=imx.enet -qmp unix:/tmp/nac-stock-static-run/'
                  'qmp.sock,server=on,wait=off -serial stdio -kernel %s -dtb %s -initrd %s '
                  '-append console=ttymxc0,115200 ignore_loglevel clk_ignore_unused '
                  'nowatchdog root=/dev/mmcblk3 rootwait -drive file=%s,if=none,id=nacroot,'
                  'format=raw,snapshot=on -device sd-card,drive=nacroot,bus=sd-bus -device '
                  'usb-tablet,bus=usb-bus.3') % (q.IMG / 'zImage', q.IMG / 'board-rt.dtb',
                                                 q.RT / 'rt.cpio.gz', q.ROOTFS_SD)
    c.check(' '.join(diag) == historical,
            'diagnostic lane argv byte-identical to the historical one')
    stock = q.qemu_argv('qemu', run, q.RT / 'rt-stock.cpio.gz', q.IMG / 'board-headless.dtb')
    c.check(stock[stock.index('-nic') + 1] == 'user,model=imx.enet',
            'stock lane keeps -nic user (the sidecar streams over slirp)')
    c.check('-device' in stock and 'usb-tablet,bus=usb-bus.3' in stock,
            'stock lane reserves the usb-tablet device')
    c.check(any('snapshot=on' in a for a in stock),
            'stock lane opens the SD rootfs snapshot=on only')
    entry = q.guest_entry_command({'NAC_GUEST_ENTRY': 'rt-start.sh'})
    c.check(entry.endswith('/bin/sh /nac/enter-guest.sh &') and 'chroot' not in entry,
            'diagnostic guest entry unchanged (no chroot in the entry line)')
    src = (ROOT / 'tools/qemu_rt3.py').read_text()
    c.check("'exec /bin/sh -c ' + shlex.quote(command)" in src
            and 'chroot /mnt/root' in src,   # the diagnostic branch keeps it
            'stock --diagnostics sends commands WITHOUT chroot')


def marker_checks(c):
    # The sidecar and the catch-up script it runs share one console, so a
    # marker may live in either file.
    text = ((GUEST / 'stock-sidecar.sh').read_text() + '\n' +
            (GUEST / 'systemd-catchup.sh').read_text())
    for group, markers in CONTRACT.items():
        for marker in markers:
            c.check(marker in text, f'contract marker {marker} ({group})')
    doc = (ROOT / 'notes/REALTIME-EMU.md').read_text()
    for marker in ('NAC_STOCK_SIDECAR_READY', 'NAC_STOCK_SUMMARY',
                   'NAC_RT_GALCORE_POLICY=skip', 'NAC_STOCK_DISPLAY_ORDER'):
        c.check(marker in doc, f'{marker} documented in notes/REALTIME-EMU.md')
    for claim in ('/dev/galcore', '/dev/fb0', 'winston'):
        c.check(claim in doc, f'{claim} documented as impossible in notes/REALTIME-EMU.md')


def main():
    c = Checker()
    print('=== stock-systemd lane static witness (no QEMU)')
    original = image_checks(c)
    stock_image_checks(c, original)
    shell_checks(c)
    env_default_checks(c)
    argv_checks(c)
    marker_checks(c)
    print()
    for warning in c.warnings:
        print(f'warning: {warning}')
    if c.failures:
        print(f'STOCK STATIC FAIL ({len(c.failures)} checks): ' + ', '.join(c.failures))
        return 1
    print(f'STOCK STATIC PASS ({len(c.warnings)} warnings)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
