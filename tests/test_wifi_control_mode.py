"""The G6 WiFi owner switch in 40-nav-internet.sh (offline, no QEMU).

NAC_WIFI_MOCK is the switch qemu_rt3 forwards to the guest;
NAC_MOCK_NET_WIFI_MOCK is the historic local knob and is NOT forwarded. The
A/B control must therefore be NAC_WIFI_MOCK=0 (no WiFi owner at all), never
the unforwarded knob - otherwise Run A silently keeps the legacy empty-reply
stub and is not a no-owner baseline.

The decision is one small shell function inside the hook; the test extracts
and runs exactly that function with a stub environment (the hook itself starts
connmand/apps and is not sourceable in a unit test).
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / 'emulator-rt/guest/services.d/40-nav-internet.sh'


def function_text(name: str) -> str:
    text = HOOK.read_text()
    start = text.index(f'{name}() {{')
    end = text.index('\n}\n', start) + 3
    return text[start:end]


class WifiModeTest(unittest.TestCase):
    def mode(self, **env):
        script = function_text('nac_mock_wifi_mode') + '\nnac_mock_wifi_mode\n'
        base = {'PATH': '/usr/bin:/bin'}
        base.update(env)
        out = subprocess.run(['sh', '-c', script], env=base,
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout.strip()

    def test_typed_mock_is_selected_by_the_forwarded_switch(self):
        self.assertEqual('typed', self.mode(NAC_WIFI_MOCK='1'))
        # The unforwarded legacy knob can never mask the typed mock.
        self.assertEqual('typed', self.mode(NAC_WIFI_MOCK='1',
                                            NAC_MOCK_NET_WIFI_MOCK='0'))

    def test_explicit_zero_is_the_no_owner_control(self):
        self.assertEqual('off', self.mode(NAC_WIFI_MOCK='0'))
        self.assertEqual('off', self.mode(NAC_WIFI_MOCK='0',
                                          NAC_MOCK_NET_WIFI_MOCK='1'))

    def test_unset_keeps_the_historic_legacy_stub(self):
        self.assertEqual('legacy', self.mode())
        self.assertEqual('legacy', self.mode(NAC_MOCK_NET_WIFI_MOCK='1'))
        self.assertEqual('off', self.mode(NAC_MOCK_NET_WIFI_MOCK='0'))

    def test_net_stack_uses_the_mode_and_never_waits_when_off(self):
        text = HOOK.read_text()
        self.assertIn('wifi_mode=$(nac_mock_wifi_mode)', text)
        self.assertIn('NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off', text)


if __name__ == '__main__':
    unittest.main()
