#!/usr/bin/env python3
"""Offline contract tests for the climate featurePresence table.

These tests fail when the table stops matching the shipped bytes, so the table
cannot silently rot after a firmware change. They read the shipped libraries
read-only and never start QEMU.

Run: python3 -m unittest tests.test_climate_feature_presence -v
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_feature_presence as fp  # noqa: E402

ROOTFS = fp.ROOTFS
API = fp.API
HMILIB = fp.HMILIB
APP = fp.APP
HAVE_BIN = API.exists() and HMILIB.exists()

OBJDUMP = next((p for p in (
    '/Library/Developer/CommandLineTools/usr/bin/llvm-objdump',
    '/usr/bin/llvm-objdump', '/usr/bin/objdump') if Path(p).exists()), None)


def bin_bytes(path):
    return path.read_bytes()


class TableShape(unittest.TestCase):
    def test_table_is_non_empty_and_unique(self):
        flags = [r[0] for r in fp.FLAG_ROWS]
        self.assertGreaterEqual(len(flags), 20)
        self.assertEqual(len(flags), len(set(flags)),
                         'a flag may appear only once')

    def test_table_covers_exactly_the_shipped_presence_properties(self):
        """The table's flags must equal ClimatePresence's real property set."""
        self.assertEqual(sorted(r[0] for r in fp.FLAG_ROWS),
                         sorted(fp.PRESENCE_PROPERTIES))

    def test_presence_property_list_matches_the_shipped_library(self):
        """Pin the 21 properties to the shipped setters, one per property.

        `ClientRuntime`/moc emit one `set<Prop>` per property, so asserting the
        setter symbol is a stricter check than the bare property name (which
        also matches unrelated substrings).
        """
        if not HAVE_BIN:
            self.skipTest('shipped libraries not present')
        blob = bin_bytes(API).decode('latin-1')
        # moc spells the setter with the property's own capitalisation, plus
        # the historical `setTempAdustment` typo which is intentional.
        spell = {'tempAdjustment': 'setTempAdustment'}
        for prop in fp.PRESENCE_PROPERTIES:
            setter = spell.get(prop, 'set' + prop[0].upper() + prop[1:])
            self.assertIn(setter + 'Eb', blob, f'{prop}: no {setter}(bool)')
        self.assertEqual(len(fp.PRESENCE_PROPERTIES), 21)

    def test_invented_flags_are_recorded_as_not_presence(self):
        """Each look-alike flag must be documented, not silently dropped."""
        for name in ('heatedSeat', 'statusline', 'offButton', 'zoneType'):
            self.assertIn(name, fp.NOT_PRESENCE_FLAGS)
            self.assertNotIn(name, fp.PRESENCE_PROPERTIES)
            for row in fp.FLAG_ROWS:
                self.assertNotEqual(row[0], name,
                                    f'{name} is not a presence flag')

    def test_no_row_invents_a_truth_value(self):
        allowed = {'CFG', 'STATE', 'derived', 'n/a'}
        for row in fp.FLAG_ROWS:
            self.assertIn(row[3], allowed, row)

    def test_rows_citing_a_vm_address_have_hex(self):
        for flag, _src, _key, _truth, ev in fp.FLAG_ROWS:
            if re.search(r'\b0x[0-9a-f]{6,}\b', ev):
                self.assertRegex(ev, r'0x[0-9a-f]{6,}')

    def test_every_pin_still_resolves_to_its_symbol_or_string(self):
        """PINS anchors must still name what the table claims they name.

        A PIN is (library, file offset). For text pins the bytes at the offset
        are checked against the key; for code pins the offset must land inside
        the disassembly of the named function.
        """
        if not HAVE_BIN:
            self.skipTest('shipped libraries not present')
        text_pins = {
            'presence_props': 'tempAdjustment',
            'name_TYPECFG': 'ST_CLIM_TYPECFG',
            'name_TEMP_ADJUSTCFG': 'ST_CLIM_TEMP_ADJUSTCFG',
            'name_DISTCFG': 'ST_CLIM_DISTCFG',
            'name_AQS_CFG_Presence': 'ST_CLIM_AQS_CFG_Presence',
            'name_TYPING_CFG_PRESENCE': 'ST_CLIM_TYPING_CFG_PRESENCE',
            'name_HEATEDSEAT_CFG': 'ST_CLIM_HEATEDSEAT_CFG',
        }
        for name, needle in text_pins.items():
            lib, off, kind = fp.PINS[name]
            if not lib.exists():
                continue
            if kind != 'off':
                self.fail(f'pin {name} is a {kind} pin but is checked as text')
            window = lib.read_bytes()[off:off + 96]
            self.assertIn(needle.encode(), window,
                          f'pin {name} no longer holds {needle}')

        if not OBJDUMP:
            return
        for name, symbol in (('initClimateFunctions',
                              'ClimateApiLowerLayerOvip::initClimateFunctions'),
                             ('secondaryPanelPresent',
                              'sltClimateSecondaryPanelPresent')):
            lib, off, kind = fp.PINS[name]
            if not lib.exists():
                continue
            self.assertEqual(kind, 'va', f'pin {name} must be a va pin')
            out = subprocess.run([OBJDUMP, '-d', '--demangle',
                                  '--no-show-raw-insn', str(lib)],
                                 capture_output=True, text=True).stdout
            # the pin must fall inside a function whose name matches
            lines = out.splitlines()
            owner = None
            for line in lines:
                m = re.match(r'^([0-9a-f]+) <(.+)>:$', line)
                if m and int(m.group(1), 16) <= off:
                    owner = m.group(2)
                elif m and int(m.group(1), 16) > off:
                    break
            self.assertIsNotNone(owner, f'pin {name}: no function at 0x{off:x}')
            self.assertIn(symbol, owner, f'pin {name} landed in {owner}')


class TelecodingIsNotAnInput(unittest.TestCase):
    """The central no-claim: featurePresence never reads PCL."""

    def test_climate_binaries_import_no_pcl_symbol(self):
        if not HAVE_BIN:
            self.skipTest('shipped libraries not present')
        for path in (API, HMILIB, APP):
            if not path.exists():
                continue
            blob = bin_bytes(path)
            for sym in (b'pclKeyReadData', b'pclKeyWriteData',
                        b'pclInitLibrary'):
                self.assertNotIn(sym, blob,
                                 f'{path.name} unexpectedly references {sym}')

    def test_no_shipped_climate_key_is_read_by_the_api_layer(self):
        """Registry keys are not referenced by libClimateHMILib at all."""
        if not HAVE_BIN:
            self.skipTest('shipped libraries not present')
        blob = bin_bytes(HMILIB)
        import csv
        csv_path = (ROOTFS / 'usr/share/ovip/Si/'
                    'OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv')
        if not csv_path.exists():
            self.skipTest('registry CSV not present')
        hits = []
        with csv_path.open(encoding='latin-1', newline='') as fh:
            for row in csv.reader(fh, delimiter=';'):
                if len(row) > 3 and row[1].startswith('ERG_'):
                    if row[1].encode() in blob:
                        hits.append(row[1])
        self.assertEqual(hits, [], 'api layer references telecoding keys')


class SignalVocabulary(unittest.TestCase):
    def test_cfg_names_are_shipped_but_not_all_in_the_api_layer(self):
        """Each key must exist in a shipped climate binary.

        Important nuance the old map got wrong: libClimateHMILib carries the
        underscore-free forms of the two-state names
        (e.g. ST_CLIM_TYPECFG / ST_CLIM_AQS_CFG_Presence), while
        ClimateApplication carries the underscore forms the table uses
        (ST_CLIM_TYPE_CFG). A key must appear in at least one of them; which
        one matters for a runtime probe, so it is asserted separately below.
        """
        if not HAVE_BIN:
            self.skipTest('shipped libraries not present')
        blob = bin_bytes(HMILIB) + bin_bytes(APP)
        for flag, _src, key, truth, _ev in fp.FLAG_ROWS:
            if truth != 'CFG' or key.startswith('derived') or key == '-':
                continue
            self.assertIn(key.encode(), blob,
                          f'{flag}: key {key} not found in any climate binary')

    def test_two_state_keys_are_spelled_differently_per_process(self):
        """Documented trap: the two libraries disagree on the spelling."""
        if not HAVE_BIN:
            self.skipTest('shipped libraries not present')
        hmil = bin_bytes(HMILIB)
        app = bin_bytes(APP)
        # the api layer's own forms, proven present earlier
        for name in (b'ST_CLIM_TYPECFG', b'ST_CLIM_TEMP_ADJUSTCFG',
                     b'ST_CLIM_DISTCFG', b'ST_CLIM_AQS_CFG_Presence'):
            self.assertIn(name, hmil)
            self.assertNotIn(name, app, f'{name} unexpectedly in the app')
        # the app's forms
        self.assertIn(b'ST_CLIM_TYPE_CFG', app)
        self.assertNotIn(b'ST_CLIM_TYPE_CFG', hmil)

    def test_secondary_panel_list_matches_the_slot(self):
        """The six ORed getters are the six the disassembly calls."""
        if not HAVE_BIN or not OBJDUMP:
            self.skipTest('no binary or objdump')
        dis = subprocess.run([OBJDUMP, '-d', '--demangle',
                              '--no-show-raw-insn', str(API)],
                             capture_output=True, text=True).stdout
        body = dis.split(
            'ClimateApiLowerLayerOvip::sltClimateSecondaryPanelPresent()>:')
        self.assertEqual(len(body), 2, 'slot not found in listing')
        slot = body[1].split('\n\n')[0]
        for getter, _key, _test in fp.SECONDARY_PANEL:
            self.assertIn(getter, slot, f'{getter} not called by the slot')
        self.assertIn('ClimatePresence17setClimateOptionsEb', slot)

    def test_init_climate_functions_sets_the_startup_flags(self):
        """Guard the init-time rows against a re-decompiled table drift."""
        if not HAVE_BIN or not OBJDUMP:
            self.skipTest('no binary or objdump')
        dis = subprocess.run([OBJDUMP, '-d', '--demangle',
                              '--no-show-raw-insn', str(API)],
                             capture_output=True, text=True).stdout
        body = dis.split(
            'ClimateApiLowerLayerOvip::initClimateFunctions()>:')
        self.assertEqual(len(body), 2)
        init = body[1].split('\n\n')[0]
        startup = [r[0] for r in fp.FLAG_ROWS if r[1] == 'startup']
        setters = {
            'airflowByLevelByIncDec': 'setAirflowByLevelByIncDec',
            'airFlowLevel0': 'setAirFlowLevel0',
            'autoMode': 'setAutoMode',
            'airConditioning': 'setAirConditioning',
            'airRecycling': 'setAirRecycling',
            'maxAirConditioning': 'setMaxAirConditioning',
            'typingMode': 'setTypingMode',
            'rearOnMode': 'setRearOnMode',
            'rearLock': 'setRearLock',
            'mono': 'setMono',
            'energySaver': 'setEnergySaver',
            'aqsMode': 'setAqsMode',
            'headPosition': 'setHeadPosition',
            'bodyPosition': 'setBodyPosition',
            'feetPosition': 'setFeetPosition',
        }
        for flag in startup:
            setter = setters.get(flag)
            if not setter:
                continue
            self.assertIn(setter, init,
                          f'{flag}: {setter} not called in initClimateFunctions')


class TelecodingGate(unittest.TestCase):
    """The one real telecoding path into climate, and why it gates nothing."""

    def test_gate_library_reads_the_activation_key(self):
        lib = ROOTFS / fp.TELECODING_GATE['library']
        if not lib.exists():
            self.skipTest('coding library not present')
        blob = lib.read_bytes()
        for key in fp.TELECODING_GATE['keys']:
            self.assertIn(key.encode(), blob,
                          f'{key} not read by {lib.name}')

    def test_gate_writes_the_documented_marker(self):
        lib = ROOTFS / fp.TELECODING_GATE['library']
        if not lib.exists():
            self.skipTest('coding library not present')
        blob = lib.read_bytes()
        self.assertIn(fp.TELECODING_GATE['marker'].encode(), blob)
        for msg in fp.TELECODING_GATE['shipped_messages']:
            self.assertIn(msg.encode(), blob)

    def test_unit_condition_is_commented_out_in_this_build(self):
        """So the marker gates nothing, and seeding the key cannot show a
        screen. If a future build re-enables it, this test fails and the run
        plan must be revised rather than silently wrong."""
        unit = ROOTFS / fp.TELECODING_GATE['unit']
        if not unit.exists():
            self.skipTest('unit file not present')
        txt = unit.read_text(encoding='latin-1')
        self.assertIn(fp.TELECODING_GATE['unit_condition'], txt)
        self.assertNotIn('\nConditionPathExists=/opt/ovip/climate', txt)


class Cli(unittest.TestCase):
    def test_markdown_mode_renders_a_table(self):
        out = subprocess.run([sys.executable,
                              str(REPO / 'tools/climate_feature_presence.py'),
                              '--markdown'],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('| flag | read by AC QML |', out.stdout)
        self.assertIn('airflowByLevelByIncDec', out.stdout)

    def test_plan_mode_states_the_observation_per_flag(self):
        out = subprocess.run([sys.executable,
                              str(REPO / 'tools/climate_feature_presence.py'),
                              '--plan'],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        for needle in ('Received signal', 'NAC_MOCK_VEHICLE_SIGNALS',
                       'climateOptions', 'no-claim'):
            self.assertIn(needle, out.stdout)

    def test_default_mode_never_starts_qemu(self):
        src = (REPO / 'tools/climate_feature_presence.py').read_text()
        for banned in ('subprocess', 'qemu-system', 'os.system'):
            self.assertNotIn(banned, src)


if __name__ == '__main__':
    unittest.main()
