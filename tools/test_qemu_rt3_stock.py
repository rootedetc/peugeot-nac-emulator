#!/usr/bin/env python3
"""Host-only smoke tests for the stock-systemd lane's host side (no QEMU).

Boots nothing: it drives tools/qemu_rt3.py's pure functions (argv construction,
the diagnostic guest entry line, the marker parser, the isolated runner) and
checks that the default diagnostic lane is unchanged while the stock lane is
opt-in. Run it alongside tools/rt_stock_witness.py (static guest gate) and
tools/stock_sidecar_check.py (guest script behaviour).

    /usr/bin/python3 tools/test_qemu_rt3_stock.py

Exit 0 prints "QEMU-RT3 STOCK TESTS PASS".
"""
import io
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.dont_write_bytecode = True
import qemu_rt3 as q  # noqa: E402

results = []


def check(name, ok, detail=''):
    results.append((name, ok))
    print(f'{"ok  " if ok else "FAIL"} {name}' + (f' -- {detail}' if detail and not ok else ''))


def diagnostic_argv_unchanged():
    run = Path('/tmp/nac-rt3-test-run')
    got = q.qemu_argv('Q', run, q.RT / 'rt.cpio.gz', q.IMG / 'board-rt.dtb')
    want = ('Q -M sabrelite -accel tcg,thread=multi -smp 1 -m 1G -device '
            'loader,addr=0x02098000,data=0x349,data-len=4 -display none -monitor none '
            '-nic user,model=imx.enet -qmp unix:/tmp/nac-rt3-test-run/qmp.sock,'
            'server=on,wait=off -serial stdio -kernel ' + str(q.IMG / 'zImage') +
            ' -dtb ' + str(q.IMG / 'board-rt.dtb') + ' -initrd ' + str(q.RT / 'rt.cpio.gz') +
            ' -append console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog '
            'root=/dev/mmcblk3 rootwait -drive file=' + str(q.ROOTFS_SD) +
            ',if=none,id=nacroot,format=raw,snapshot=on -device sd-card,drive=nacroot,'
            'bus=sd-bus -device usb-tablet,bus=usb-bus.3')
    check('diagnostic argv is the historical one', ' '.join(got) == want,
          ' '.join(got))
    check('diagnostic guest entry line unchanged',
          q.guest_entry_command({'NAC_GUEST_ENTRY': 'rt-start.sh'}) ==
          'export PATH=/bin:/sbin:/usr/bin:/usr/sbin; [ -c /dev/null ] || '
          '/bin/mount -t devtmpfs devtmpfs /dev; NAC_GUEST_ENTRY=rt-start.sh '
          '/bin/sh /nac/enter-guest.sh &')


def stock_argv():
    run = Path('/tmp/nac-rt3-test-run')
    got = q.qemu_argv('Q', run, q.RT / 'rt-stock.cpio.gz', q.IMG / 'board-headless.dtb')
    joined = ' '.join(got)
    check('stock lane boots rt-stock.cpio.gz',
          '-initrd ' + str(q.RT / 'rt-stock.cpio.gz') in joined)
    check('stock lane keeps -nic user (sidecar streaming)', '-nic user,model=imx.enet' in joined)
    check('stock lane uses the 4-slot SD card (same rootfs device as the firmware)',
          'sd-card,drive=nacroot,bus=sd-bus' in joined)
    check('stock lane reserves usb-tablet', '-device usb-tablet,bus=usb-bus.3' in joined)
    check('stock lane SD rootfs snapshot=on only',
          'snapshot=on' in joined and 'rootfs-sd.img' in joined)
    check('stock lane never writes the SD image (no rw drive)',
          'format=raw,snapshot=on' in joined)
    check('thin stock variant has no SD drive',
          'rootfs-sd' not in ' '.join(
              q.qemu_argv('Q', run, q.IMG / 'earlyaudio-dynamic-emmc.cpio',
                          q.IMG / 'board-headless.dtb', rootfs_sd=False)))


def exit_cmd():
    check('stock --diagnostics never uses chroot',
          q._guest_command('cat /proc/cmdline', False) == "exec /bin/sh -c 'cat /proc/cmdline'")
    check('diagnostic extra.cmd still uses chroot',
          q._guest_command('x', True) == "chroot /mnt/root /bin/sh -c x")


MARKERS = b'''\
[    3.3] [init] Switching root (init:/sbin/init)
NAC_STOCK_SIDECAR_BEGIN pid=1
NAC_STOCK_INITRD_HANDOFF found=1 waited=3s
NAC_STOCK_SIDECAR_STAGE stage=initrd status=done
NAC_STOCK_SIDECAR_STAGE stage=galcore status=done
NAC_STOCK_CATCHUP_BEGIN deadline=900s
NAC_STOCK_SIDECAR_STAGE stage=catchup status=ran
NAC_STOCK_SIDECAR_STAGE stage=catchup status=done
NAC_STOCK_SIDECAR_STAGE stage=bus status=up
NAC_STOCK_SIDECAR_STAGE stage=xvfb status=done
NAC_STOCK_SIDECAR_STAGE stage=display status=done
NAC_STOCK_SIDECAR_STAGE stage=stack status=done
NAC_STOCK_SIDECAR_STAGE stage=hmi status=done
NAC_STOCK_SUMMARY failed=0 stages_complete=7 galcore=observe stream_ok=1 \
stock_graphics=impossible sidecar_pixels=1
NAC_STOCK_SIDECAR_READY
'''


def marker_parsing():
    tmp = Path(tempfile.mkdtemp(prefix='nac-rt3-marks-'))
    (tmp / 'console.log').write_bytes(MARKERS)
    out = io.StringIO()
    rc = q.read_stock_markers(tmp / 'console.log', 'unit test', out)
    text = out.getvalue()
    check('a complete boot passes the marker gate', rc == 0, text)
    check('the pass summary names the hand-off + ready + summary',
          'handoff=True sidecar_ready=True summary=True' in text, text)
    check('the summary line is echoed', 'stock_graphics=impossible' in text)

    broken = MARKERS.replace(b'NAC_STOCK_SIDECAR_READY\n', b'')
    (tmp / 'console.log').write_bytes(broken)
    out = io.StringIO()
    check('a boot without NAC_STOCK_SIDECAR_READY fails',
          q.read_stock_markers(tmp / 'console.log', 'unit test', out) == 1, out.getvalue())
    check('the failure names the missing stage list',
          'missing sidecar stages' in out.getvalue() or 'sidecar_ready=False' in out.getvalue())

    (tmp / 'console.log').write_bytes(b'')
    check('an empty console log fails',
          q.read_stock_markers(tmp / 'console.log', 'unit test', io.StringIO()) == 1)


def reattach_isolated():
    """--reattach must read a finished boot without starting QEMU."""
    tmp = Path(tempfile.mkdtemp(prefix='nac-rt3-reattach-'))
    (tmp / 'console.log').write_bytes(MARKERS)
    out = io.StringIO()
    rc = q.reattach(tmp / 'console.log', 0, out)
    check('reattach reads a finished boot', rc == 0, out.getvalue())
    check('reattach never needs a qemu binary', 'STOCK WITNESS PASS' in out.getvalue())
    try:
        q.reattach(tmp / 'missing' / 'console.log', 0, io.StringIO())
        check('reattach refuses a missing log', False, 'no error raised')
    except RuntimeError:
        check('reattach refuses a missing log', True)


def fifo_helper():
    tmp = Path(tempfile.mkdtemp(prefix='nac-rt3-fifo-'))
    fifo = tmp / 'console.fifo'
    q.make_fifo(fifo)
    import stat
    check('serial FIFO is created as a FIFO', stat.S_ISFIFO(fifo.stat().st_mode))
    q.make_fifo(fifo)   # idempotent
    check('serial FIFO helper is idempotent', stat.S_ISFIFO(fifo.stat().st_mode))
    plain = tmp / 'plain'
    plain.write_text('x')
    try:
        q.make_fifo(plain)
        check('serial FIFO refuses an existing non-FIFO', False, 'no error raised')
    except RuntimeError:
        check('serial FIFO refuses an existing non-FIFO', True)


def main():
    diagnostic_argv_unchanged()
    stock_argv()
    exit_cmd()
    marker_parsing()
    reattach_isolated()
    fifo_helper()
    failed = [name for name, ok in results if not ok]
    print()
    if failed:
        print(f'QEMU-RT3 STOCK TESTS FAIL ({len(failed)}/{len(results)}): ' + ', '.join(failed))
        return 1
    print(f'QEMU-RT3 STOCK TESTS PASS ({len(results)} checks)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
