#!/usr/bin/env python3
"""B21 (2026-12-09 climate-a2): the tile port window must reach the guest.

``tools/climate_witness.py`` (and the other tile lanes) set the BARE names
``NAC_TILE_PORT_BASE`` / ``NAC_TILE_CLIMATE_PORT``; ``nac-tile-apps.sh`` reads
exactly those (``_tile_base=${NAC_TILE_PORT_BASE:-5555}``,
``climate ${NAC_TILE_CLIMATE_PORT:-$(_shift 7)}``). ``tools/qemu_rt3.py``
assembles the guest environment from two tuples:

* ``for name in (...): key = 'NAC_RT_' + name``  -> emits ``NAC_RT_<name>``
* a second tuple of VERBATIM names              -> emits ``<name>`` exactly

``TILE_PORT_BASE`` / ``TILE_CLIMATE_PORT`` lived only in the first tuple, which
emits ``NAC_RT_TILE_PORT_BASE`` / ``NAC_RT_TILE_CLIMATE_PORT`` -- names nothing
in the guest reads. So the climate bridge dialled its slot-1 default 5562 while
the host listened on slot 6's 6062: ECONNREFUSED and no climate stream frame.

These tests read the STRUCTURE of the source with ``ast`` (through
``tools/env_forwarding_audit.py``), never a substring grep, so the bare
spelling must really be in the verbatim tuple.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import env_forwarding_audit as AUDIT  # noqa: E402
import qemu_rt3  # noqa: E402
import qemu_slots  # noqa: E402

# The bare names a host harness sets and the guest reads from its env.
BARE_KNOBS = (
    'NAC_TILE_PORT_BASE',          # nac-tile-apps.sh:91 (media=base+1..climate=base+7)
    'NAC_TILE_CLIMATE_PORT',       # nac-tile-apps.sh:99 (explicit climate dial port)
    'NAC_TILE_MAX_APPS',           # nac-tile-apps.sh:44 (g2 lane pins it)
    'NAC_TILE_FAIL_FAST_SECS',     # nac-tile-apps.sh:166 (climate witness pins it)
    'NAC_TILE_CLIMATE_WAIT_SECS',  # nac-tile-apps.sh:1974 (climate witness pins it)
    'NAC_W1_BROKER_SECS',          # services.d/15-app-services.sh:37 (g2 lane pins it)
)


class BareKnobForwarding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefixed, cls.verbatim = AUDIT.forward_lists(ROOT / 'tools' / 'qemu_rt3.py')

    def test_the_audit_found_both_tuples(self):
        # A refactor that renames main() must fail loudly, not pass vacuously.
        self.assertTrue(self.prefixed)
        self.assertTrue(self.verbatim)

    def test_bare_knobs_are_forwarded_verbatim(self):
        missing = [k for k in BARE_KNOBS if k not in self.verbatim]
        self.assertEqual(
            missing, [],
            'these names are read bare in the guest but are not in qemu_rt3\'s '
            'verbatim forward tuple: ' + ', '.join(missing))

    def test_port_base_is_not_only_the_prefixed_route(self):
        # The old route still exists and emits the OTHER spelling; the bare
        # name must classify as verbatim, not be satisfied by the prefix.
        self.assertEqual(
            AUDIT.classify('NAC_TILE_PORT_BASE', self.prefixed, self.verbatim),
            AUDIT.FORWARDED_VERBATIM)
        self.assertEqual(
            AUDIT.classify('NAC_RT_TILE_PORT_BASE', self.prefixed, self.verbatim),
            AUDIT.FORWARDED_PREFIXED)
        self.assertNotIn('NAC_TILE_PORT_BASE', self.prefixed)

    def test_tile_names_ride_the_diag_preamble_not_the_entry_line(self):
        # NAC_TILE_* is in DIAG_ENV_PREFIXES: forwarding them must not consume
        # the 1015-byte serial entry-line budget.
        prefixes = AUDIT.diag_prefixes(ROOT / 'tools' / 'qemu_rt3.py')
        for name in BARE_KNOBS:
            if name.startswith('NAC_TILE_'):
                self.assertTrue(name.startswith(prefixes), name)
        preamble, inline = qemu_rt3.split_diag_env(dict.fromkeys(BARE_KNOBS, '1'))
        self.assertEqual(sorted(preamble),
                         sorted(k for k in BARE_KNOBS if k.startswith('NAC_TILE_')))
        self.assertEqual(sorted(inline), ['NAC_W1_BROKER_SECS'])

    def test_guest_reads_the_bare_names(self):
        # The guest-side half of the contract: if these reads are renamed, the
        # forward above stops being the thing the launcher consumes.
        sh = (ROOT / 'emulator-rt' / 'guest' / 'nac-tile-apps.sh').read_text()
        self.assertIn('_tile_base=${NAC_TILE_PORT_BASE:-5555}', sh)
        self.assertIn('climate ${NAC_TILE_CLIMATE_PORT:-$(_shift 7)}', sh)

    def test_base_is_the_hmi_port_so_the_tile_table_matches_the_streams(self):
        # NAC_TILE_PORT_BASE is the HMI port (rt-start.sh: base ?= nac_hmi_port;
        # the launcher adds 1..7). Pin the arithmetic against qemu_slots for a
        # shifted slot: base+7 must be the climate stream, base+1 the media one.
        for slot in (1, 6, 10):
            base = qemu_slots.port_for('hmi', slot)
            self.assertEqual(base + 1, qemu_slots.port_for('media', slot))
            self.assertEqual(base + 7, qemu_slots.port_for('climate', slot))
        env = qemu_slots.env_for_slot(6)
        self.assertEqual(env['NAC_TILE_PORT_BASE'],
                         str(qemu_slots.port_for('hmi', 6)))
        self.assertEqual(env['NAC_TILE_CLIMATE_PORT'],
                         str(qemu_slots.port_for('climate', 6)))


if __name__ == '__main__':
    unittest.main()
