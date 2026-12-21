"""Continental ntw.ko RTP frames (offline) and the ECSPI1 VUC inject queue.

The QEMU ECSPI1 VUC peer (``tools/patches/qemu-vuc-sync.patch``, opt-in via
``NAC_NATIVE_VUC_SYNC=1``) has two independent host-side inputs:

* ``NAC_VUC_HOME_TRIGGER_PATH`` — the original single-purpose HOME counter
  (kept byte-for-byte compatible: one channel-5 HOME press per increment);
* ``NAC_VUC_INJECT_PATH`` — the generalized queue added here: complete,
  already-framed RTP packets, one hex line per frame, that the peer clocks to
  the guest exactly like guest-side ECSPI1 traffic.

Everything in this module is offline: it encodes frames and (optionally)
appends them to a queue file. No guest, no QEMU run, no firmware bytes.

The host CLI writes one frame per invocation into a running guest's queue:

    python3 tools/native_vuc_rtp.py --queue PATH home
    python3 tools/native_vuc_rtp.py --queue PATH can <hex>
    python3 tools/native_vuc_rtp.py --queue PATH chan 7 <hex>

A fresh process per frame means the encoded data sequence restarts at 0 every
invocation, so it is only advisory: the QEMU peer stamps the link's own
``s->vuc_rx_seq`` and recomputes the negotiated checksum on every data frame it
clocks to the guest (admin frames, e.g. SYNC ``0x60``, travel verbatim). The
appends are taken under ``fcntl.flock(LOCK_EX)`` on the queue file, matching the
peer's ``LOCK_EX | LOCK_NB`` read-and-truncate, so no line is ever lost.

``run-native-qemu.sh`` arms that queue (``NAC_NATIVE_VUC_SYNC=1``, ``--stock-ui``,
``--vcar`` or an explicit ``NAC_VUC_INJECT_PATH``) and prints its path in one
``NAC_VUC_INJECT path=...`` marker line on the boot's stderr.

Honesty boundary (see ``notes/re/vuc-sim-emmc-storage-2026-12-12.md``):

* verified: SOF ``aa aa``, FC/control byte, length byte, XOR (type 1) and
  shifted-sum (type 2) checksums, the 32-frame data sequence window, admin
  SYNC ``control 0x60`` / empty payload, channel ``0x05`` = ``/dev/vuc_key``
  with the HOME payload ``05 01 24 05 01``, channel ``0x01`` = ``/dev/vuc_can``
  and the LC lifecycle payload ``01 02 02``;
* NOT verified: the payload bytes of the other steering-wheel / hard keys,
  every CAN payload layout (ignition, life phase, outside temperature,
  vehicle state). Those are *caller-supplied* here — nothing is guessed.

``VUC_KEY_WIRE`` below is the only place a key payload is named. It has one
entry (HOME) because that is the only captured ``/dev/vuc_key`` record in the
repo; a second entry may only be added together with its capture reference
(``notes/re/home-emit-2026-12-04.md`` §3.4,
``notes/re/home-0x20-rootcause-2026-12-12.md`` §2). The other key lines the
shipped clients register (carousel hnetFlux 0x15/0x1e/0xa8 → SOutputLine uid
0x45 or HMI 0x69) exist only as *static registrations* in
``decomp/libHMIInternalApplication.c``: they name a client output, not the RTP
bytes the vehicle puts on the link, so they are not wire mappings and must
never be encoded here.
"""
import argparse
import fcntl
from functools import reduce
from operator import xor


def frame(control, payload=b"", *, crc_type=1):
    """Encode the body at ntw.ko 0x5c98 (admin) or 0x5e30 (data)."""
    if not 0 <= control < 128 or len(payload) > 251:
        raise ValueError("invalid control or length")
    if bool(control >> 5) == bool(payload):
        raise ValueError("admin requires zero length, data requires payload")
    body = bytes([control, len(payload)]) + payload
    if crc_type == 1:
        check = reduce(xor, body)
    elif crc_type == 2:
        check = ((sum(body) << 3) | 1) & 255
    else:
        raise ValueError("select negotiated checksum type 1 or 2")
    return b"\xaa\xaa" + body + bytes([check])


def decode(packet, *, crc_type=1):
    """Validate one complete unpadded frame and return control and payload."""
    if len(packet) < 5 or packet != frame(packet[2], packet[4:-1], crc_type=crc_type):
        raise ValueError("bad RTP frame")
    return packet[2], packet[4:-1]


def user_on_request(payload):
    """Stock LC input signature. ProductLcSession is a downstream NSM output."""
    return len(payload) >= 3 and payload[0] & 63 == 1 and payload[1:3] == b"\x02\x02"


VUC_KEY_CHANNEL = 0x05
VUC_HOME_KEY_PAYLOAD = bytes.fromhex("05 01 24 05 01")
VUC_CAN_CHANNEL = 0x01
VUC_LC_ON_REQUEST_PAYLOAD = bytes.fromhex("01 02 02")
VUC_ADMIN_SYNC_CONTROL = 0x60
MAX_SEQ = 32

#: The complete set of key controls whose channel + payload bytes are captured
#: in this repo. One entry, because HOME is the only ``/dev/vuc_key`` record
#: that was ever observed on the link (name -> (channel, payload, evidence)).
#: Adding a control requires a repo evidence reference, never an inference.
VUC_KEY_WIRE = {
    "HOME": (VUC_KEY_CHANNEL, VUC_HOME_KEY_PAYLOAD,
             "captured vehicle press {0f,01,24,05,01}: "
             "notes/re/home-emit-2026-12-04.md §3.4, "
             "notes/re/home-0x20-rootcause-2026-12-12.md §2"),
}


def key_press_frame(seq, key, *, crc_type=1):
    """Encode a captured channel-5 (/dev/vuc_key) key press by control name."""
    try:
        channel, payload, _evidence = VUC_KEY_WIRE[key]
    except KeyError:
        raise ValueError("%r is not a captured VUC key payload" % (key,)) from None
    return record_frame(seq, channel, payload, crc_type=crc_type)


def home_key_frame(seq, *, crc_type=1):
    """Encode an authentic Continental RTP channel-5 (/dev/vuc_key) HOME press."""
    return key_press_frame(seq, "HOME", crc_type=crc_type)


def admin_sync_frame(*, crc_type=1):
    """The admin SYNC frame the peer answers with (control 0x60, no payload)."""
    return frame(VUC_ADMIN_SYNC_CONTROL, b"", crc_type=crc_type)


def record_payload(channel, body):
    """Validate a wire payload whose first byte is the VUC channel.

    ``channel`` is the first payload byte ntw.ko dispatches on (0x05 key,
    0x01 CAN) and the payload is taken verbatim: nothing is added, so a CAN
    body that happens to start with the same byte value is never mangled. The
    body is caller-supplied — only the HOME key payload and the LC ``01 02 02``
    lifecycle payload are verified; other hard keys and every CAN layout must
    come from the caller, not from a guess in this module.
    """
    if not 0 < channel < MAX_SEQ:
        raise ValueError("VUC channel must be in 1..31")
    body = bytes(body)
    if not body:
        raise ValueError("empty VUC data payload")
    if body[0] != channel:
        raise ValueError("VUC payload must start with its channel byte 0x%02x"
                         % channel)
    if len(body) > 251:
        raise ValueError("VUC data payload exceeds 251 bytes")
    return body


def record_frame(seq, channel, body, *, crc_type=1):
    """Encode one data frame on ``channel`` (default sequence from a stream)."""
    if not 0 <= seq < MAX_SEQ:
        raise ValueError("RTP data sequence must be in 0..31")
    return frame(seq, record_payload(channel, body), crc_type=crc_type)


class Sequencer:
    """Per-stream 5-bit RTP data sequence, wrapping 31 -> 0.

    The guest's ntw.ko tracks the sequence per VUC char device, so the host
    keeps one counter per channel and never shares a counter across streams.
    """

    def __init__(self, start=0):
        if not 0 <= start < MAX_SEQ:
            raise ValueError("sequence start must be in 0..31")
        self._start = start
        self._next = {}

    def take(self, channel):
        """Return the next sequence for ``channel`` and advance it."""
        if not 0 < channel < MAX_SEQ:
            raise ValueError("VUC channel must be in 1..31")
        seq = self._next.get(channel, self._start)
        self._next[channel] = (seq + 1) % MAX_SEQ
        return seq

    def peek(self, channel):
        if not 0 < channel < MAX_SEQ:
            raise ValueError("VUC channel must be in 1..31")
        return self._next.get(channel, self._start)


# --- injection command protocol -------------------------------------------
#
# One command per line, parsed with ``encode_command``. A command produces
# exactly one frame; ``frames_from_script`` runs a whole block through a single
# Sequencer so a batch keeps per-channel sequencing intact.
#
#   home                     verified channel-5 HOME press (/dev/vuc_key)
#   key  <NAME>              captured channel-5 key press by control name
#                            (VUC_KEY_WIRE; today only HOME)
#   key  <payload-hex>       channel-5 key press, payload INCLUDING the 0x05
#                            channel byte (only HOME is a verified payload)
#   can  <payload-hex>       channel-1 CAN frame (/dev/vuc_can), payload
#                            INCLUDING the 0x01 channel byte: ignition, life
#                            phase, outside temperature, vehicle state
#   chan <1..31> <hex>       any other VUC data channel; hex must start with
#                            the same channel byte
#   lc   [payload-hex]       LC input (defaults to the verified 01 02 02)
#   sync                     admin SYNC frame (control 0x60)
#   raw  <frame-hex>         an already-complete RTP frame, re-validated

COMMANDS = ("home", "key", "can", "chan", "lc", "sync", "raw")


def _hex(text):
    cleaned = text.replace(" ", "").replace("\t", "")
    if not cleaned or len(cleaned) % 2:
        raise ValueError("hex payload must be an even, non-empty string")
    try:
        return bytes.fromhex(cleaned)
    except ValueError as exc:
        raise ValueError("hex payload is not hex: %s" % exc) from None


def encode_command(line, sequencer=None, *, crc_type=1, seq=None):
    """Encode one injection command line into a single RTP frame."""
    text = line.split("#", 1)[0].strip()
    if not text:
        raise ValueError("empty injection command")
    name, *rest = text.split()
    body = " ".join(rest)

    def next_seq(channel):
        if seq is not None:
            return seq
        if sequencer is None:
            return 0
        return sequencer.take(channel)

    if name == "home":
        if rest:
            raise ValueError("home takes no argument")
        return home_key_frame(next_seq(VUC_KEY_CHANNEL), crc_type=crc_type)
    if name == "sync":
        if rest:
            raise ValueError("sync takes no argument")
        return admin_sync_frame(crc_type=crc_type)
    if name == "raw":
        packet = _hex(body)
        decode(packet, crc_type=crc_type)
        return packet
    if name == "key":
        words = body.split()
        if not words:
            raise ValueError("key needs a captured control name or a hex payload")
        single = "".join(words)
        if len(words) == 1 and single in VUC_KEY_WIRE:
            # A captured payload owns the whole frame: the name is looked up in
            # VUC_KEY_WIRE and nothing is spliced in from the command line.
            return key_press_frame(next_seq(VUC_KEY_CHANNEL), single,
                                   crc_type=crc_type)
        if len(words) == 1 and single.isalpha():
            raise ValueError(
                "key %r is not captured; named keys: %s (or pass the payload "
                "hex)" % (single, ", ".join(sorted(VUC_KEY_WIRE))))
        payload = _hex(body)
        return record_frame(next_seq(VUC_KEY_CHANNEL), VUC_KEY_CHANNEL, payload,
                            crc_type=crc_type)
    if name == "can":
        return record_frame(next_seq(VUC_CAN_CHANNEL), VUC_CAN_CHANNEL,
                            _hex(body), crc_type=crc_type)
    if name == "lc":
        payload = _hex(body) if body else VUC_LC_ON_REQUEST_PAYLOAD
        return record_frame(next_seq(VUC_CAN_CHANNEL), VUC_CAN_CHANNEL, payload,
                            crc_type=crc_type)
    if name == "chan":
        parts = body.split()
        if len(parts) < 2:
            raise ValueError("chan needs a channel and a hex payload")
        channel = int(parts[0], 0)
        return record_frame(next_seq(channel), channel,
                            _hex("".join(parts[1:])), crc_type=crc_type)
    raise ValueError("unknown injection command %r (expected one of %s)"
                     % (name, ", ".join(COMMANDS)))


def frames_from_script(text, *, crc_type=1, start=0):
    """Encode a multi-line injection script through one per-channel Sequencer."""
    sequencer = Sequencer(start)
    frames = []
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.split("#", 1)[0].strip()
        if not stripped:
            continue
        try:
            frames.append(encode_command(stripped, sequencer, crc_type=crc_type))
        except ValueError as exc:
            raise ValueError("line %d: %s" % (number, exc)) from None
    return frames


def format_queue_entry(packet):
    """One queue line: lowercase hex of a complete frame plus a newline."""
    if not isinstance(packet, (bytes, bytearray)):
        raise ValueError("queue entries are raw frame bytes")
    return bytes(packet).hex() + "\n"


def queue_text(packets):
    """Render frames as the text block the QEMU inject poll consumes."""
    return "".join(format_queue_entry(p) for p in packets)


def trigger_vuc_home(trigger_path, count):
    """Atomically bump the NAC_VUC_HOME_TRIGGER_PATH counter for QEMU ECSPI1."""
    if count < 1:
        raise ValueError("trigger count must be >= 1")
    from pathlib import Path
    p = Path(trigger_path)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(f"{int(count)}\n")
    tmp.replace(p)


def increment_home_counter(path):
    """Advance the running QEMU's HOME counter under the shared writer lock."""
    from pathlib import Path
    counter = Path(path)
    with counter.with_name(counter.name + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        count = int(counter.read_text().strip()) + 1
        trigger_vuc_home(counter, count)
    return count


class InjectQueue:
    """Append-only queue of RTP frames for ``NAC_VUC_INJECT_PATH``.

    The QEMU peer polls the file every 100 ms, clocks every checksum-valid
    whole line to the guest, then truncates what it consumed and leaves a
    partial trailing line queued. Sends are therefore whole-line atomic appends
    (one ``write`` per batch) taken under ``fcntl.flock(LOCK_EX)``, which the
    peer honours with ``LOCK_EX | LOCK_NB``: it skips a tick instead of
    truncating a line while it is being appended. Keep it single-writer and
    never edit the file by hand while a guest is running.

    The RTP data sequence in the encoded frames is only advisory: the peer
    stamps its own ``s->vuc_rx_seq`` (and recomputes the checksum) on every
    data frame, so a fresh CLI process per frame can never collide with the
    sequence ntw.ko already saw.
    """

    def __init__(self, path, *, crc_type=1):
        from pathlib import Path
        self.path = Path(path)
        self.crc_type = crc_type
        self.sequencer = Sequencer()

    def encode(self, *commands, seq=None):
        """Encode commands (not yet queued) into frames."""
        return [encode_command(c, self.sequencer, crc_type=self.crc_type, seq=seq)
                for c in commands]

    def pending(self):
        """Queue length in bytes, for a host-side wait loop."""
        try:
            return self.path.stat().st_size
        except FileNotFoundError:
            return 0

    def send(self, *commands):
        """Encode and append commands; returns the frames that were queued."""
        packets = self.encode(*commands)
        self.send_frames(packets)
        return packets

    def send_frames(self, packets):
        """Append already-framed packets as whole lines under an flock."""
        block = queue_text(packets)
        if not block:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="ascii") as fp:
            fcntl.flock(fp.fileno(), fcntl.LOCK_EX)
            try:
                fp.write(block)
                fp.flush()
            finally:
                fcntl.flock(fp.fileno(), fcntl.LOCK_UN)

    # The peer's poll rewrites the same file; ``enqueue`` names that contract
    # for callers that only care about "append these frames safely".
    def enqueue(self, packets):
        """Locked whole-line append (alias of send_frames)."""
        self.send_frames(packets)


# --- host CLI ---------------------------------------------------------------
#
# One command per invocation, encoded through encode_command() and appended as
# one whole queue line, so a shell script can drive a running guest:
#
#   python3 tools/native_vuc_rtp.py --queue PATH home
#   python3 tools/native_vuc_rtp.py --queue PATH key 05 01 24 05 01
#   python3 tools/native_vuc_rtp.py --queue PATH can 01 03 01 02
#   python3 tools/native_vuc_rtp.py --queue PATH chan 7 07 08
#
# The queue file is the same one the QEMU ECSPI1 VUC peer polls (see
# InjectQueue): whole lines only, one frame per line, single writer.

COMMAND_HELP = ("one injection command: home | key <HOME>|<hex> | lc [hex] | "
                "sync | can <hex> | chan <n> <hex> | raw <frame-hex>")


def build_parser():
    """Argument parser for the host injection CLI (pure, testable)."""
    parser = argparse.ArgumentParser(
        prog="native_vuc_rtp.py",
        description="Queue native VUC RTP frames for a running QEMU guest "
                    "through its NAC_VUC_INJECT_PATH file. One command per "
                    "invocation; the frame is appended as one whole queue "
                    "line and its hex is printed.")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--home-counter", metavar="PATH",
                        help="NAC_VUC_HOME counter of a running interactive guest")
    target.add_argument("--queue", metavar="PATH",
                        help="NAC_VUC_INJECT_PATH file of the running guest "
                             "(the NAC_VUC_INJECT path=... marker line)")
    parser.add_argument("--crc-type", type=int, choices=(1, 2), default=1,
                        help="negotiated RTP checksum type (default 1)")
    parser.add_argument("--seq", type=int, default=None,
                        help="pin the RTP data sequence instead of the queue's "
                             "own per-channel counter")
    parser.add_argument("--start", type=int, default=0,
                        help="first sequence for a fresh queue (default 0)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the frame and queue nothing")
    parser.add_argument("command", nargs="+", metavar="COMMAND",
                        help=COMMAND_HELP)
    return parser


def queue_command(queue_path, command, *, crc_type=1, seq=None, start=0,
                  dry_run=False):
    """Encode one command line and append it to ``queue_path`` (pure-ish).

    Returns the encoded frame. ``dry_run`` encodes and validates but writes
    nothing, which is what the offline tests use.
    """
    if isinstance(command, (list, tuple)):
        command = " ".join(command)
    packet = encode_command(command, Sequencer(start), crc_type=crc_type,
                            seq=seq)
    if not dry_run:
        InjectQueue(queue_path, crc_type=crc_type).send_frames([packet])
    return packet


def main(argv=None):
    """CLI entry point; returns the process exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    line = " ".join(args.command)
    if args.home_counter:
        if line != "home" or args.dry_run or args.seq is not None:
            parser.error("--home-counter accepts only the live home command")
        try:
            count = increment_home_counter(args.home_counter)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"native_vuc_rtp.py: cannot increment HOME counter: {exc}\n")
        print(count)
        return 0

    try:
        packet = queue_command(args.queue, line, crc_type=args.crc_type,
                               seq=args.seq, start=args.start,
                               dry_run=args.dry_run)
    except ValueError as exc:
        parser.error("%s: %s" % (line, exc))
    except OSError as exc:
        parser.exit(1, "native_vuc_rtp.py: cannot queue into %s: %s\n"
                    % (args.queue, exc))
    print(packet.hex())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
