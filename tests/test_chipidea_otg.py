"""Run the actual role handlers from the patch with a tiny offline C fixture."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class RoleTests(unittest.TestCase):
    def test_registers(self):
        patch = (Path(__file__).resolve().parents[1] /
                 'tools/patches/qemu-11.1.4-chipidea-otg.patch').read_text()
        self.assertIn('i == 0 && !g_strcmp0(g_getenv("NAC_CHIPIDEA_OTG"), "1")', patch)
        added = '\n'.join(line[1:] for line in patch.splitlines() if line.startswith('+'))
        handlers = added[added.index('static uint64_t nac_role_read'):
                         added.index('static const MemoryRegionOps nac_role_ops')]
        source = """
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t hwaddr;
typedef struct { unsigned nac_otg, nac_usbmode, nac_otgsc; } EHCIState;
typedef struct { struct { EHCIState ehci; } parent_obj; } ChipideaState;
""" + handlers + """
int main(void) {
    ChipideaState ci = {0};
    nac_role_write(&ci, 4, 2, 4);
    assert(!nac_role_read(&ci, 4, 4) && !nac_role_read(&ci, 0, 4));
    ci.parent_obj.ehci.nac_otg = 1;
    assert(!nac_role_read(&ci, 4, 4));
    nac_role_write(&ci, 4, 3, 4);
    assert(nac_role_read(&ci, 4, 4) == 3);
    nac_role_write(&ci, 4, 2, 4);
    assert(nac_role_read(&ci, 4, 4) == 2);
    nac_role_write(&ci, 0, 0xffffffff, 4);
    assert(nac_role_read(&ci, 0, 4) == 0x7f0011ff);
    assert(!nac_role_read(&ci, 8, 4));
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'roles'
            subprocess.run(['cc', '-x', 'c', '-', '-o', exe], input=source,
                           text=True, check=True)
            result = subprocess.run([exe], capture_output=True, text=True, check=True)
            self.assertIn('USBMODE role 3 -> 2', result.stderr)
            self.assertEqual(result.stderr.count('USBMODE role'), 2)
