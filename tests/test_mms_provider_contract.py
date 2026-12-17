#!/usr/bin/env python3
"""Offline pins for the Media/Settings *provider* layer.

These tests hold the one static fact that decides the whole task: the two
`*DataService.xml` interfaces the task names are the apps' OWN inter-HMI proxy
objects (busname == the app's own name), so they cannot feed a list. The real
Media content provider is com.contiautomotive.Multimedia (IMediaServices).

Run: python3 -m unittest tests.test_mms_provider_contract -v
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import firmware_assets  # noqa: E402

# The firmware tree is gitignored; resolve it through NAC_ASSETS first (see
# tools/firmware_assets.py) so these pins verify in secondary worktrees too.
FW = firmware_assets.fw_root() / "firmware/w4-44.07.33.32/unpacked"
ROOTFS = FW / "rootfs-nand/ubifs-root"


def read(p: Path) -> str:
    return p.read_text(errors="replace")


def need_rootfs(case) -> None:
    """Skip cleanly when the gitignored firmware tree is absent everywhere.

    With NAC_ASSETS pointing at the pinned checkout (or in the primary
    checkout itself) the tree is present and every pin below runs for real.
    """
    if not ROOTFS.is_dir():
        case.skipTest('firmware tree absent: set NAC_ASSETS to the pinned '
                      'checkout (see ASSETS.md)')


class MediaDataServiceIsAppProxy(unittest.TestCase):
    """MediaDataService.xml describes the app's own proxy, not a content feed."""

    def setUp(self):
        need_rootfs(self)
        self.xml = read(ROOTFS / "usr/share/ovip/AppFwk/Media/MediaDataService.xml")

    def test_interface_name(self):
        self.assertIn(
            "<name>continental.services.MediaDataServiceInterface</name>", self.xml
        )

    def test_busname_is_the_apps_own_hmi_name(self):
        self.assertIn(
            "<customproperty key=\"busname\">com.ovip.interHMI.Communication.MediaHMI"
            "</customproperty>",
            self.xml,
        )

    def test_plugin_is_a_qsf_proxy(self):
        self.assertIn("libMediaHMIServicePlugin.so", self.xml)

    def test_adaptor_exports_the_same_name_on_the_same_path(self):
        # The shipped adaptor inside MediaApp owns this busname/path; that is why
        # owning it from outside would fight the app instead of feeding it.
        so = ROOTFS / "usr/lib/ovip/AppFwk/Domains/libMediaHMIServiceAdaptor.so"
        data = so.read_bytes()
        self.assertIn(b"com.ovip.interHMI.Communication.MediaHMI", data)
        self.assertIn(b"/com/ovip/interHMI/Communication/MediaHMI", data)


class SettingsDataServiceIsAppProxy(unittest.TestCase):
    def setUp(self):
        need_rootfs(self)
        self.xml = read(ROOTFS / "usr/share/ovip/AppFwk/Settings/SettingsDataService.xml")

    def test_interface_name(self):
        self.assertIn(
            "<name>continental.services.SettingsDataServiceInterface</name>", self.xml
        )

    def test_busname_is_the_apps_own_hmi_name(self):
        self.assertIn(
            "<customproperty key=\"busname\">com.ovip.interHMI.Communication.SettingsHMI"
            "</customproperty>",
            self.xml,
        )


class MediaContentProvider(unittest.TestCase):
    """The real content boundary the shipped app crosses."""

    def setUp(self):
        need_rootfs(self)

    def test_imediaservices_bus_is_mms(self):
        xml = read(ROOTFS / "usr/share/ovip/AppFwk/Media/MediaAppFrameworkService.xml")
        self.assertIn("IMediaServices", xml)
        self.assertIn(
            "<customproperty key=\"busname\">com.contiautomotive.Multimedia"
            "</customproperty>",
            xml,
        )
        self.assertIn("libAfwMediaAppFrameworkService.so", xml)

    def test_framework_proxies_to_the_mms_name_and_path(self):
        so = ROOTFS / "usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so"
        data = so.read_bytes()
        self.assertIn(b"com.contiautomotive.Multimedia", data)
        self.assertIn(b"/com/contiautomotive/Multimedia", data)
        for name in (b"Manager", b"File", b"Playback", b"Bookmark", b"Capture"):
            self.assertIn(b"com.contiautomotive.Multimedia." + name, data)

    def test_mms_config_paths(self):
        conf = read(ROOTFS / "etc/mms.conf")
        self.assertIn("jukebox_path=/media/datastore_rw/jukebox", conf)
        self.assertIn("mms_rw_dir=/var/lib/mms", conf)

    def test_media_0008_binds_its_model_to_mediaapi(self):
        qml = read(
            FW / "ui/media/datastore/ui/HMIApplications/Media/qml/MediaHMILib/"
                 "MEDIA_0008SkinLogic.qml"
        )
        self.assertIn("MediaApi.listControllerM0008.model", qml)
        self.assertIn("MediaApi.listControllerM0008.modelAvailability", qml)


class MockIsAStandInNotAReplacement(unittest.TestCase):
    """The mock may never shadow a working MMS: it owns the name only if free."""

    def setUp(self):
        self.src = read(ROOT / "emulator-rt/guest-src/nac_mms_mock.c")

    def test_requests_the_pinned_name_and_path(self):
        self.assertIn('#define MMS_NAME "com.contiautomotive.Multimedia"', self.src)
        self.assertIn('#define MMS_PATH "/com/contiautomotive/Multimedia"', self.src)

    def test_stands_down_when_name_is_taken(self):
        self.assertIn("NAC_MMS_MOCK_NAME_BUSY", self.src)
        self.assertIn("DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER", self.src)

    def test_records_calls_before_answering(self):
        # Measurement-first: the call log must exist so the contract can be
        # learned from evidence instead of guessed.
        self.assertIn("NAC_MMS_MOCK_CALL", self.src)
        self.assertIn("NAC_MMS_MOCK_UNHANDLED", self.src)

    def test_introspection_declares_only_answered_members(self):
        # Introspection may name a member only after handle_call answers it.
        # That keeps the tree honest: the shipped framework introspects the
        # object before it builds its proxies.
        node = re.search(r'k_introspect\[\]\s*=\s*(.*?);', self.src, re.S)
        self.assertIsNotNone(node)
        declared = set(re.findall(r'<method name=\\?"([^\\"]+)\\?"', node.group(1)))
        self.assertTrue(declared, "introspection declares no members")
        handled = set(re.findall(r'cstreq\(member,\s*\\?"([^\\"]+)\\?"\)', self.src))
        self.assertEqual(declared - handled, set(),
                         "introspection names a member the mock does not answer")

    def test_declares_the_pinned_interfaces(self):
        for name in ("Manager", "File", "Playback", "Bookmark", "Capture"):
            self.assertIn(f"com.contiautomotive.Multimedia.{name}", self.src)

    def test_answers_the_source_list_with_a_fixture_device(self):
        self.assertIn("NAC_MMS_MOCK_DEVICE", self.src)
        self.assertIn("NAC_MMS_MOCK_FIXTURE key=device", self.src)

    def test_list_devices_uses_the_pinned_sdevice_struct(self):
        # SDevice's wire form is (ssssiu), pinned by the shipped demarshaller
        # com::contiautomotive::Multimedia::operator>>(QDBusArgument&, SDevice&)
        # at 0x37c7af60: four QStrings, an int, a uint. A plain `as` reply
        # would be misparsed by the shipped proxy, so the mock must emit the
        # struct and must not emit an array of bare strings.
        self.assertIn('type=\\"a(ssssiu)\\"', self.src)
        self.assertIn('"(ssssiu)"', self.src)
        self.assertNotIn('"s", ar', self.src)
        for bad in ("reply_string_array",):
            self.assertNotIn(bad, self.src)

    def test_no_pcl_and_no_host_drawing(self):
        for bad in ("pclKeyWriteData", "pclKeyReadData", "QPainter", "render"):
            self.assertNotIn(bad, self.src)


class SettingsProfileNameGate(unittest.TestCase):
    """TabProfile only leaves the placeholder when SettingsApi supplies a name."""

    def setUp(self):
        need_rootfs(self)

    def test_profile_name_falls_back_to_placeholder(self):
        qml = read(
            FW / "ui/settings/datastore/ui/HMIApplications/Settings/qml/SettingsHMILib/"
                 "TabProfile.qml"
        ) if (
            FW / "ui/settings/datastore/ui/HMIApplications/Settings/qml/SettingsHMILib/"
                 "TabProfile.qml"
        ).exists() else None
        if qml is None:
            hits = list(FW.glob("ui/**/TabProfile.qml"))
            self.assertTrue(hits, "TabProfile.qml not found")
            qml = read(hits[0])
        self.assertIn("SettingsApi.selectedUserName", qml)
        self.assertIn("custom_1305_Button_Profile1Name", qml)


class MediaLauncherHook(unittest.TestCase):
    """The tile launcher starts the provider *before* the app, and only opt-in."""

    def setUp(self):
        self.sh = read(ROOT / "emulator-rt/guest/nac-tile-apps.sh")

    def test_hook_defined_and_media_wired(self):
        self.assertIn("start_media_provider()", self.sh)
        # The media branch of start_one's service-prep dispatch calls the
        # provider. It now sits behind the stock-writer indexer's conditional
        # stand-down, so the literal `media) start_media_provider ;;` no longer
        # exists; the call itself must still be wired.
        self.assertRegex(self.sh, r"\n\s+start_media_provider\n")

    def test_opt_in_only(self):
        # Default must be off so every other lane's behaviour is unchanged.
        # The knob is NAC_TILE_*-prefixed so the gate's export preamble and
        # hmi-start.sh's diag env actually carry it into the guest.
        self.assertIn('[ "${NAC_TILE_MMS_MODE:-${NAC_MMS_MODE:-off}}" = mock ]', self.sh)
        self.assertIn('NAC_MMS_PROVIDER_OFF', self.sh)
        hmi = read(ROOT / "emulator-rt/guest/hmi-start.sh")
        diag = read(ROOT / "emulator-rt/guest/nac-tile-diag-env.sh")
        # The writer/reader key list is shared, so the Media knob is persisted
        # by the helper that hmi-start.sh invokes.
        self.assertIn("nac_tile_diag_write", hmi)
        self.assertIn("NAC_TILE_MMS_MODE=%s", diag)

    def test_provider_starts_before_app_launch(self):
        hook = self.sh.index("start_media_provider() {")
        # The media branch of start_one's service-prep dispatch calls the
        # provider. It may sit behind the stock-writer indexer's conditional
        # stand-down (NAC_TILE_MMS_INDEX), but the call must still be there,
        # inside start_one, ahead of the launch.
        call = self.sh.index("                start_media_provider\n")
        launch = self.sh.index("NAC_TILE_APP_LAUNCH tile=$t")
        self.assertLess(hook, call)
        self.assertLess(call, launch)
        self.assertLess(self.sh.index("start_one() {"), call)

    def test_waits_for_the_name_before_launching(self):
        self.assertIn("NAC_MMS_PROVIDER_READY", self.sh)
        self.assertIn("NAC_MMS_PROVIDER_TIMEOUT", self.sh)


    def test_port_offset_is_plumbed_guest_side(self):
        # The launcher shifts its stream ports from NAC_TILE_PORT_BASE, which
        # qemu_slots.env_for_slot() exports; there must be exactly ONE shifting
        # mechanism (a second offset would double-shift a slot-2 lane).
        self.assertIn("NAC_TILE_PORT_BASE", self.sh)
        self.assertNotIn("NAC_TILE_PORT_OFFSET", self.sh)
        hmi = read(ROOT / "emulator-rt/guest/hmi-start.sh")
        self.assertNotIn("NAC_TILE_PORT_OFFSET", hmi)


class MediaModeIsForwardedToTheGuest(unittest.TestCase):
    """The root cause of data-fleet-2..7: the knob never reached the guest.

    hmi-start.sh and nac-tile-apps.sh both read NAC_TILE_MMS_MODE, but
    qemu_rt3.py forwards only the names in its NAC_RT_* and verbatim lists. The
    knob was in neither, so the guest always fell back to its :-off default and
    the provider declined (NAC_MMS_PROVIDER_ENV mode=off) while the host passed
    mock. A source scan is the honest check: the lists are literals, and a
    behavioural test would have to boot QEMU.
    """

    def setUp(self):
        self.src = read(ROOT / "tools/qemu_rt3.py")

    def test_verbatim_passthrough_forwards_the_media_mode(self):
        import re
        m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?'\):\n", self.src, re.S)
        self.assertIsNotNone(m, "the verbatim passthrough list moved; update this test")
        self.assertIn("'NAC_TILE_MMS_MODE'", m.group(0))

    def test_every_nac_tile_name_read_in_the_guest_is_forwarded(self):
        """Any NAC_TILE_* the guest scripts read must be forwarded here."""
        import re
        guest = ""
        for name in ("hmi-start.sh", "nac-tile-apps.sh", "rt-start.sh"):
            guest += read(ROOT / "emulator-rt/guest" / name)
        # Names the guest reads that a host knob sets.
        for knob in ("NAC_TILE_MMS_MODE",):
            self.assertIn(knob, guest, f"{knob} is not read by the guest scripts")
            m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?'\):\n", self.src, re.S)
            self.assertIn(f"'{knob}'", m.group(0),
                          f"{knob} is read in the guest but not forwarded by qemu_rt3")


class WitnessIsMeasurementOnly(unittest.TestCase):
    def setUp(self):
        self.src = read(ROOT / "tools/mms_provider_witness.py")

    def test_main_does_not_shadow_qemu_slots_helpers(self):
        """A function-local import binds the name for the WHOLE of main().

        `from qemu_slots import ... resolve_slot` placed inside main() made the
        earlier `slot = resolve_slot()` at the top raise UnboundLocalError, so
        the witness died immediately after the gate handed it a slot and before
        QEMU started. That is exactly what data-fleet-4/5 looked like from the
        outside: a granted slot and an empty console log."""
        import ast
        tree = ast.parse(self.src)
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        imported = set()
        for node in ast.walk(main):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    imported.add(alias.asname or alias.name.split(".")[0])
        # Only names that main() would otherwise resolve from module scope
        # matter; recomputing them in place is the bug, shadowing is the cause.
        shadowing = imported & {"qemu_slots", "resolve_slot", "env_for_slot",
                                "lane_args", "port_for", "run_visible_emu"}
        self.assertFalse(shadowing, f"main() shadows module-level imports: {shadowing}")

    def test_no_host_drawing(self):
        for bad in ("QPainter", "drawRect", "fillRect", "QImage("):
            self.assertNotIn(bad, self.src)

    def test_captures_provider_contract_and_stream(self):
        self.assertIn("provider-calls-", self.src)
        self.assertIn("NAC_MMS_MOCK_CALL", self.src)
        self.assertIn("stream_frames", self.src)

    def test_ports_come_from_the_shared_map(self):
        # One definition of "which window am I in" fleet-wide: tools/qemu_slots.
        # The witness must not hand-roll its own arithmetic any more.
        self.assertIn("from qemu_slots import", self.src)
        self.assertIn("resolve_slot()", self.src)
        self.assertIn("lane_args(slot)", self.src)
        self.assertIn("env_for_slot(slot)", self.src)
        self.assertNotIn("100 * (slot - 1)", self.src)

    def test_binds_the_full_seven_port_set(self):
        # NAC_RT_APPS=auto needs hmi + six app listeners before boot.
        import sys
        sys.path.insert(0, str(ROOT / "tools"))
        from qemu_slots import LANE_STREAMS, slot_ports
        self.assertEqual(len(LANE_STREAMS), 7)
        self.assertEqual(slot_ports(1), list(range(5555, 5562)))
        self.assertEqual(slot_ports(2), list(range(5655, 5662)))
        import qemu_slots
        self.assertEqual(qemu_slots.LANE_STREAMS,
                         ('hmi', 'media', 'nav', 'settings', 'phone', 'apps',
                          'drive'))

    def test_fails_closed_without_a_frame(self):
        self.assertIn("'no-show'", self.src)
        self.assertIn("finish('pass', True)", self.src)

    def test_verdict_requires_the_provider_to_have_served(self):
        # data-fleet-2 "passed" on the CAROUSEL (10712 px) while the provider
        # was never started. A populated screen may only be claimed when the
        # provider owned the name AND the shipped chain called it.
        self.assertIn("reason == 'provider_served_the_app'", self.src)
        for reason in ("provider_never_started",
                       "provider_started_but_never_called",
                       "provider_called_but_no_frame",
                       "media_app_never_launched"):
            self.assertIn(reason, self.src)

    def test_frame_capture_requires_the_app_stream_connection(self):
        # The 5556 port can hold a stale/HMI frame before the app connects.
        self.assertIn("NAC_RT_STREAM_CONNECTED", self.src)
        self.assertIn("st.get('connected') and nb >= a.threshold", self.src)

    def test_disables_the_instant_park_probe(self):
        # run4 died because the probe hostfwd (base+50) collided with another
        # lane. This lane never restores, so it must not add that forward.
        self.assertIn("'NAC_RT_STREAM_PARK': '0'", self.src)

    def test_sends_the_prefixed_mode_to_the_guest(self):
        self.assertIn("os.environ['NAC_TILE_MMS_MODE'] = mode", self.src)

    def test_disables_the_park_probe(self):
        # Fleet brief: every lane except instant-boot sets NAC_RT_STREAM_PARK=0,
        # otherwise qemu_rt3 adds hostfwd <base+50> and two lanes on one slot
        # collide on that host port.
        self.assertIn("'NAC_RT_STREAM_PARK': '0'", self.src)


class MediaListIsServedByTheCasDatabase(unittest.TestCase):
    """The MEDIA_0008 track list is read from a local CAS database, not D-Bus.

    This is the fact that stops us over-claiming: a mock on
    com.contiautomotive.Multimedia can prove the device/source row and the
    playback/control members, but the track rows come from MMS_DB_* in-process.
    """

    def setUp(self):
        need_rootfs(self)

    def test_framework_imports_the_mms_db_symbols(self):
        so = (ROOTFS / "usr/lib/ovip/AppFwk/Domains/"
              "libAfwMediaAppFrameworkService.so")
        data = so.read_bytes()
        for sym in (b"MMS_DB_open_database", b"MMS_DB_query",
                    b"MMS_DB_get_num_tracks"):
            self.assertIn(sym, data)

    def test_libcas_mms_provides_them(self):
        cas = (ROOTFS / "usr/lib/libcas-mms.so").read_bytes()
        self.assertIn(b"MMS_DB_open_database", cas)

    def test_app_logic_browses_through_its_own_cas_adapter(self):
        data = (ROOTFS / "usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0").read_bytes()
        for sym in (b"browseDeviceGetTrackInfo",
                    b"browseDeviceGetAllTrackIDs",
                    b"DALocalBrowseByAlbums"):
            self.assertIn(sym, data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
