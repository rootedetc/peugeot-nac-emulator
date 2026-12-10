#!/usr/bin/env python3
"""Drive OBC subscription observer: wiring pins + readout semantics.

Pins the 2026-12-10 opt-in read-only subscription observer end to end:

* the `NAC_MOCK_VEHICLE_OBSERVE` knob reaches the guest (mock env line,
  qemu_rt3 verbatim forward, services.d pass-through);
* the built binary must carry the NAC_SENSOR_* markers (build guard);
* `tools/drive_obc_observer.py` distinguishes selected (registered) /
  queued (post-send rc=1) / consumed (sha-pinned CObcLogic lines) and is
  FAIL-CLOSED on missing id-list chunks: an incomplete list can never
  produce a subscribed/delivered claim.
"""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import drive_obc_observer as obs  # noqa: E402


def console(*lines: str) -> str:
    return "\n".join(lines) + "\n"


# 53 ids, chunked 8 per line, exactly the shape the mock prints.
IDS53 = list(range(346, 399))


def chunked_ids_lines(kind: str, conn: int, pid: int, ids: list[int],
                      extra: str, part_base: int = 1) -> list[str]:
    lines = []
    n = len(ids)
    parts = (n + 7) // 8
    for i in range(0, n, 8):
        part = part_base + i // 8
        chunk = ",".join(str(x) for x in ids[i:i + 8])
        lines.append(f"{kind} conn={conn} pid={pid} n={n}{extra} "
                     f"part={part}/{parts} ids={chunk}")
    return lines


class WiringTest(unittest.TestCase):
    def test_knob_is_forwarded_everywhere(self):
        src = (ROOT / "emulator-rt/guest-src/nac_mock_vehicle.c").read_text()
        self.assertIn('getenv("NAC_MOCK_VEHICLE_OBSERVE")', src)
        self.assertIn("NAC_SENSOR_PEER_CONNECT", src)
        self.assertIn("NAC_SENSOR_REGISTER", src)
        self.assertIn("NAC_SENSOR_NOTIFY_SENT", src)

        build = (ROOT / "emulator-rt/guest-src/build_mock_vehicle.sh").read_text()
        self.assertIn("NAC_MOCK_VEHICLE_OBSERVE", build)
        self.assertIn("NAC_SENSOR_NOTIFY_SENT", build)

        service = (ROOT / "emulator-rt/guest/services.d/"
                          "20-vehicle-status.sh").read_text()
        self.assertIn("NAC_MOCK_VEHICLE_OBSERVE", service)

        boot = (ROOT / "tools/stock_full_boot.py").read_text()
        self.assertIn("NAC_MOCK_VEHICLE_OBSERVE", boot)

        rt3 = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'NAC_MOCK_VEHICLE_OBSERVE'", rt3)

    def test_mock_env_lines_forward_the_knob(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import stock_full_boot
        lines = stock_full_boot.mock_env_lines(
            {"NAC_MOCK_VEHICLE_OBSERVE": "1"})
        self.assertIn("NAC_MOCK_VEHICLE_OBSERVE=1", lines)


class ReadoutTest(unittest.TestCase):
    LAUNCH = "NAC_TILE_APP_LAUNCH tile=drive pid=3102 port=6261"

    def selected_lines(self, ids, conn=2, pid=3102):
        return chunked_ids_lines("NAC_SENSOR_REGISTER", conn, pid, ids,
                                 " on=1 nreg_before=0 nreg_after=%d" % len(ids))

    def notify_lines(self, ids, rnd, conn=2, pid=3102, parts_base=1):
        extra = f" round={rnd} nreg_after={len(ids)}"
        return chunked_ids_lines("NAC_SENSOR_NOTIFY", conn, pid, ids,
                                 extra, part_base=parts_base)

    def test_selected_queued_consumed(self):
        import hashlib
        import tempfile
        chunks = [self.LAUNCH]
        chunks += self.selected_lines(IDS53)
        chunks += self.notify_lines(IDS53, rnd=1)
        chunks.append("NAC_SENSOR_NOTIFY_SENT conn=2 pid=3102 round=1 "
                      "path=sensor rc=1")
        chunks.append("NAC_SENSOR_NOTIFY_SENT conn=2 pid=3102 round=1 "
                      "path=sensorserver rc=1")
        with tempfile.NamedTemporaryFile("w", suffix=".log") as tf:
            tf.write("CObcLogic:: update\n")
            tf.flush()
            sha = hashlib.sha256(b"CObcLogic:: update\n").hexdigest()
            rec = obs.classify(console(*chunks), tf.name, sha, {350, 351})
            unpinned = obs.classify(console(*chunks), tf.name, None, {350, 351})
        self.assertEqual(unpinned["consumption"], "unknown")
        self.assertEqual(rec["verdict"], "obc_selected_and_queued")
        self.assertEqual(rec["consumption"], "cobclogic_observed")
        self.assertTrue(rec["drive"]["complete"])
        self.assertFalse(rec["drive"]["unconfirmed_rounds"])
        self.assertEqual(rec["drive"]["n_queued"], 53)

    def test_service_pid_can_differ_from_launcher(self):
        chunks = [self.LAUNCH,
                  "NAC_HOME_TRACE notify_ids cid_str='-3147-0' "
                  "name_str='ovip-sys-veh-drive-app.service'"]
        chunks += self.selected_lines(IDS53, pid=3147)
        rec = obs.classify(console(*chunks), None, None, None)
        self.assertEqual(rec["verdict"], "observed")
        self.assertEqual(rec["drive"]["n_selected"], 53)

    def test_selected_without_sent_is_never_queued(self):
        chunks = [self.LAUNCH]
        chunks += self.selected_lines(IDS53)
        chunks += self.notify_lines(IDS53, rnd=1)  # no SENT line at all
        rec = obs.classify(console(*chunks), None, None, {350})
        self.assertEqual(rec["verdict"], "obc_selected_not_queued")
        self.assertEqual(rec["drive"]["n_queued"], 0)
        self.assertEqual(rec["drive"]["unconfirmed_rounds"], [1])

    def test_send_failure_is_not_queued(self):
        chunks = [self.LAUNCH]
        chunks += self.selected_lines([755])
        chunks += self.notify_lines([755], rnd=1)
        chunks.append("NAC_SENSOR_NOTIFY_SENT conn=2 pid=3102 round=1 "
                      "path=sensor rc=0")
        rec = obs.classify(console(*chunks), None, None, {755})
        self.assertEqual(rec["verdict"], "obc_selected_not_queued")
        self.assertEqual(rec["drive"]["n_queued"], 0)

    def test_missing_chunk_is_fail_closed(self):
        ids = IDS53
        chunks = [self.LAUNCH]
        chunks += self.selected_lines(ids)
        # Drop part 4 of the register list (parts are 1..7): the console lost
        # a chunk. The readout must not claim any subscription.
        lines = self.selected_lines(ids)
        chunks += [l for l in lines if "part=4/" not in l]
        chunks += self.notify_lines(ids, rnd=1)
        rec = obs.classify(console(*chunks), None, None, {350})
        self.assertTrue(rec["truncated_ids"])
        self.assertEqual(rec["verdict"], "obc_indeterminate_incomplete_ids")
        self.assertIn("incomplete_events", rec)

    def test_truncated_chunk_line_is_fail_closed(self):
        # A console that cuts the last chunk mid-list leaves a trailing comma.
        lines = self.selected_lines(IDS53)
        lines[-1] = lines[-1][: lines[-1].rfind(",")] + ","  # truncate ids=
        chunks = [self.LAUNCH] + lines
        rec = obs.classify(console(*chunks), None, None, None)
        self.assertTrue(rec["truncated_ids"])
        self.assertEqual(rec["verdict"], "observed")
        self.assertNotEqual(rec["drive"]["n_selected"], 53)

    def test_unobserved_is_explicit_negative(self):
        rec = obs.classify(console(), None, None, None)
        self.assertEqual(rec["verdict"], "unobserved")
        self.assertEqual(rec["observer_markers"], 0)

    def test_sha_mismatch_blocks_consumption_claim(self):
        chunks = [self.LAUNCH]
        chunks += self.selected_lines(IDS53)
        chunks += self.notify_lines(IDS53, rnd=1)
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".log") as tf:
            tf.write("CObcLogic:: update\n")
            tf.flush()
            rec = obs.classify(console(*chunks), tf.name, "deadbeef", {350})
        self.assertEqual(rec["verdict"], "app_log_mismatch")
        self.assertEqual(rec["consumption"], "unknown")


if __name__ == "__main__":
    unittest.main()
