// SPDX-License-Identifier: GPL-3.0-or-later
//! Native queue writer. Wire profiles from tools/native_vuc_rtp.py and
//! DrumSlayers' cockpit/{keys,can_bridge,car/bsi}.py.
//!
//! Ported near-verbatim from launcher-rs/src/vuc.rs (GPUI reference, spec
//! §9.1 WP2 / §9.4); wire bytes are fixture-verified against
//! tests/fixtures/vuc_rtp_vectors.json.
use std::{
    fmt::Write as _,
    fs::{self, OpenOptions},
    io::{self, Write},
    path::{Path, PathBuf},
};

pub const VUC_KEY_CHANNEL: u8 = 5;
pub const VUC_CAN_CHANNEL: u8 = 1;
pub const MAX_SEQ: u8 = 32;

/// Encode one complete Continental RTP frame, matching
/// `tools/native_vuc_rtp.py`'s `frame()` byte for byte.
pub fn rtp_frame(control: u8, payload: &[u8], crc_type: u8) -> Option<Vec<u8>> {
    if control >= 128 || payload.len() > 251 {
        return None;
    }
    // Admin (control >= 0x20) carries no payload; data (control < 0x20) does.
    let admin = control >> 5 != 0;
    if admin == !payload.is_empty() {
        return None;
    }
    let mut frame = Vec::with_capacity(payload.len() + 5);
    frame.extend_from_slice(&[0xaa, 0xaa, control, payload.len() as u8]);
    frame.extend_from_slice(payload);
    let check = match crc_type {
        1 => frame[2..].iter().fold(0u8, |acc, &byte| acc ^ byte),
        2 => {
            let sum: u32 = frame[2..].iter().map(|&byte| u32::from(byte)).sum();
            (((sum << 3) | 1) & 0xff) as u8
        }
        _ => return None,
    };
    frame.push(check);
    Some(frame)
}

/// Validate one complete RTP frame with the selected checksum type.
pub fn decode_rtp(packet: &[u8], crc_type: u8) -> Option<(u8, &[u8])> {
    if packet.len() < 5 {
        return None;
    }
    let control = packet[2];
    let payload = &packet[4..packet.len() - 1];
    (rtp_frame(control, payload, crc_type).as_deref() == Some(packet))
        .then_some((control, payload))
}

/// Validate one complete RTP frame with either negotiated checksum type.
pub fn decode_rtp_any(packet: &[u8]) -> Option<(u8, &[u8])> {
    decode_rtp(packet, 1).or_else(|| decode_rtp(packet, 2))
}

/// Validate a wire payload whose first byte is the VUC channel.
pub fn record_payload(channel: u8, body: &[u8]) -> Option<&[u8]> {
    (channel > 0
        && channel < MAX_SEQ
        && !body.is_empty()
        && body[0] == channel
        && body.len() <= 251)
        .then_some(body)
}

/// Encode one data frame on `channel`, matching `record_frame()`.
pub fn record_frame(seq: u8, channel: u8, body: &[u8], crc_type: u8) -> Option<Vec<u8>> {
    if seq >= MAX_SEQ {
        return None;
    }
    let payload = record_payload(channel, body)?;
    rtp_frame(seq, payload, crc_type)
}

/// Per-channel 5-bit RTP data sequence, wrapping 31 -> 0.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Sequencer {
    start: u8,
    next: [u8; MAX_SEQ as usize],
}

impl Sequencer {
    pub fn new() -> Self {
        Self {
            start: 0,
            next: [0; MAX_SEQ as usize],
        }
    }

    #[cfg(test)]
    pub fn with_start(start: u8) -> Option<Self> {
        (start < MAX_SEQ).then(|| Self {
            start,
            next: [start; MAX_SEQ as usize],
        })
    }

    pub fn take(&mut self, channel: u8) -> Option<u8> {
        if channel == 0 || channel >= MAX_SEQ {
            return None;
        }
        let seq = self.next[channel as usize];
        self.next[channel as usize] = (seq + 1) % MAX_SEQ;
        Some(seq)
    }

    #[cfg(test)]
    pub fn peek(&self, channel: u8) -> Option<u8> {
        (channel > 0 && channel < MAX_SEQ).then_some(self.next[channel as usize])
    }
}

impl Default for Sequencer {
    fn default() -> Self {
        Self::new()
    }
}

/// Append complete frames as lowercase hex lines under the shared queue's
/// exclusive `flock`, matching Python `InjectQueue.send_frames()`.
pub fn append_queue_block(path: &Path, block: &str) -> io::Result<()> {
    if block.is_empty() {
        return Ok(());
    }
    if let Some(parent) = path.parent() {
        if !parent.as_os_str().is_empty() {
            fs::create_dir_all(parent)?;
        }
    }
    let mut file = OpenOptions::new().append(true).create(true).open(path)?;
    // The QEMU peer reads/rewrites under LOCK_EX|LOCK_NB; a blocking LOCK_EX
    // here serializes with it and with other host writers without losing a
    // whole line. The lock is released when `file` drops.
    file.lock()?;
    file.write_all(block.as_bytes())?;
    file.flush()
}

/// Append-only RTP frame queue backed by `NAC_VUC_INJECT_PATH`.
#[derive(Clone, Debug)]
pub struct InjectQueue {
    pub path: PathBuf,
    pub crc_type: u8,
    pub sequencer: Sequencer,
}

impl InjectQueue {
    pub fn new(path: impl Into<PathBuf>, crc_type: u8) -> Option<Self> {
        matches!(crc_type, 1 | 2).then(|| Self {
            path: path.into(),
            crc_type,
            sequencer: Sequencer::new(),
        })
    }

    pub fn encode_record(&mut self, channel: u8, body: &[u8]) -> Option<Vec<u8>> {
        let seq = self.sequencer.take(channel)?;
        record_frame(seq, channel, body, self.crc_type)
    }

    pub fn encode_payload(&mut self, payload: &[u8]) -> Option<Vec<u8>> {
        let channel = *payload.first()?;
        self.encode_record(channel, payload)
    }

    #[cfg(test)]
    pub fn pending(&self) -> u64 {
        fs::metadata(&self.path).map(|m| m.len()).unwrap_or(0)
    }

    pub fn send_frames(&self, frames: &[Vec<u8>]) -> io::Result<()> {
        let mut block = String::new();
        for frame in frames {
            for byte in frame {
                write!(block, "{byte:02x}").unwrap();
            }
            block.push('\n');
        }
        append_queue_block(&self.path, &block)
    }

    pub fn send_payloads(&mut self, payloads: &[&[u8]]) -> io::Result<Vec<Vec<u8>>> {
        let mut frames = Vec::with_capacity(payloads.len());
        for payload in payloads {
            let frame = self
                .encode_payload(payload)
                .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidInput, "Invalid VUC payload"))?;
            frames.push(frame);
        }
        self.send_frames(&frames)?;
        Ok(frames)
    }
}

#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Paths {
    pub home: Option<PathBuf>,
    pub queue: Option<PathBuf>,
    pub tx: Option<PathBuf>,
}

impl Paths {
    pub fn observe(&mut self, line: &str) {
        let Some((marker, path)) = line.trim().split_once(" path=") else {
            return;
        };
        let path = Path::new(path);
        if !path.is_absolute() || path.file_name().is_none() {
            return;
        }
        match marker {
            "NAC_VUC_HOME" => self.home = Some(path.into()),
            "NAC_VUC_INJECT" => self.queue = Some(path.into()),
            "NAC_VUC_TX" | "NAC_VUC_TX_CAPTURE" => self.tx = Some(path.into()),
            _ => {}
        }
    }

    pub fn home(&self) -> io::Result<()> {
        let Some(path) = &self.home else {
            return self.send(&[&Key::Home.fmux()]);
        };
        let sibling = |suffix: &str| {
            let mut name = path.as_os_str().to_owned();
            name.push(suffix);
            PathBuf::from(name)
        };
        let lock = OpenOptions::new()
            .append(true)
            .create(true)
            .open(sibling(".lock"))?;
        lock.try_lock()?;
        let next = fs::read_to_string(path)?
            .trim()
            .parse::<u64>()
            .ok()
            .and_then(|n| n.checked_add(1))
            .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidData, "Invalid HOME counter"))?;
        let tmp = sibling(".tmp");
        // The lock serializes writers, so a leftover .tmp from an earlier
        // crashed run is stale and must not block every future HOME press.
        let mut file = OpenOptions::new()
            .write(true)
            .create(true)
            .truncate(true)
            .open(&tmp)?;
        let result = writeln!(file, "{next}").and_then(|_| fs::rename(&tmp, path));
        if result.is_err() {
            let _ = fs::remove_file(tmp);
        }
        result
    }

    pub fn send(&self, payloads: &[&[u8]]) -> io::Result<()> {
        if payloads.is_empty() {
            return Ok(());
        }
        let path = self
            .queue
            .as_ref()
            .ok_or_else(|| io::Error::new(io::ErrorKind::NotConnected, "Waiting for VM…"))?;
        // QEMU restamps the sequence and checksum. Each batch starts at zero.
        let mut batch = String::new();
        for (seq, payload) in payloads.iter().enumerate() {
            let frame = rtp_frame(seq as u8 & 31, payload, 1)
                .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidInput, "Invalid VUC payload"))?;
            for byte in frame {
                write!(batch, "{byte:02x}").unwrap();
            }
            batch.push('\n');
        }
        let mut queue = OpenOptions::new().append(true).create(true).open(path)?;
        queue.try_lock()?;
        queue.write_all(batch.as_bytes())?;
        queue.flush()
    }

    pub fn event(&self, key: Key, phase: Phase) -> io::Result<()> {
        let frames: Vec<_> = key
            .codes(phase)
            .iter()
            .map(|&code| [VUC_KEY_CHANNEL, 1, key as u8, code])
            .collect();
        self.send(&frames.iter().map(|f| f.as_slice()).collect::<Vec<_>>())
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
#[repr(u8)]
pub enum Key {
    Home = 0x24,
    Media = 3,
    Climate = 0,
    Options = 0x22,
    Nav = 1,
    Drive = 2,
    Phone = 6,
    Web = 4,
    Config = 5,
    Amplify = 0x20,
    Volume = 0x1d,
    VolDown = 0x66,
    VolUp = 0x65,
    Voice = 0x1e,
    Source = 0x11,
    List = 0x0f,
    SeekDown = 0x0b,
    SeekUp = 0x0a,
    Wheel = 0x10,
    WheelPhone = 0x16,
    Mute = 0x1b,
    WheelDown = 0x0d,
    WheelUp = 0x0c,
}

#[derive(Clone, Copy)]
pub enum Phase {
    Down,
    Short,
    Held,
    Release,
}

impl Key {
    pub fn fmux(self) -> [u8; 5] {
        [5, 1, self as u8, 5, 1]
    }
    fn codes(self, phase: Phase) -> &'static [u8] {
        use Phase::*;
        match (self, phase) {
            (_, Down) => &[0],
            (Self::Voice, Short) => &[0x10],
            (Self::Voice, Held) => &[0x0f],
            (Self::Voice, Release) => &[],
            (Self::SeekDown | Self::SeekUp, Short) => &[0x10, 5],
            (Self::SeekDown | Self::SeekUp, Held) => &[2],
            (Self::SeekDown | Self::SeekUp, Release) => &[0x0b],
            (_, Short) => &[5],
            (_, Held) => &[0x0d],
            (_, Release) => &[6],
        }
    }
}

#[derive(Clone, Copy)]
pub enum Rotary {
    Volume,
    Wheel,
}
impl Rotary {
    pub fn turn(self, steps: i8) -> [u8; 4] {
        assert!(steps != 0 && steps != i8::MIN);
        match self {
            Self::Volume => [5, 2, 0, steps as u8],
            Self::Wheel => [5, 2, 1, (-steps) as u8],
        }
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Ignition {
    Off,
    On,
    Run,
}
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Ac {
    On,
    Demist,
    Off,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Bsi {
    pub ignition: Ignition,
    pub exterior: i8,
    pub ac: Ac,
    pub mono: bool,
    pub fan: u8,
    pub temp: [u8; 2],
    pub recirc: bool,
    pub aqs: bool,
    pub centre: u8,
    pub direction: [u8; 2],
    pub rear: bool,
    pub stop_start_off: bool,
    pub before_max: Option<([u8; 2], Ac)>,
}
impl Default for Bsi {
    fn default() -> Self {
        Self {
            ignition: Ignition::Run,
            exterior: 15,
            ac: Ac::On,
            mono: false,
            fan: 0,
            temp: [11; 2],
            recirc: false,
            aqs: false,
            centre: 3,
            direction: [0; 2],
            rear: false,
            stop_start_off: false,
            before_max: None,
        }
    }
}
impl Bsi {
    pub fn max(&mut self) {
        if let Some((temp, ac)) = self.before_max.take() {
            self.temp = temp;
            self.ac = ac;
        } else {
            self.before_max = Some((self.temp, self.ac));
            self.temp = [0; 2];
            self.ac = Ac::On;
        }
    }
    pub fn demist(&mut self) {
        (self.ac, self.fan) = if self.ac == Ac::Demist {
            (Ac::On, 0)
        } else {
            (Ac::Demist, 8)
        };
        self.direction = [u8::from(self.ac == Ac::Demist); 2];
    }
    pub fn adjust_temp(&mut self, side: usize, step: i8) {
        self.before_max = None;
        self.temp[side] = self.temp[side].saturating_add_signed(step).min(22);
    }

    // Channel 1 + complete CanPlugIn packet. Preserve unrelated bits of
    // cockpit/car/profile.txt (508 II, stationary), including AC_TYPE.
    pub fn packets(&self) -> [[u8; 14]; 4] {
        self.frames().map(|(id, data)| {
            let packet = crate::bsi::frame_packet(id, &data).unwrap();
            crate::bsi::bridge_to_queue(&packet)
                .unwrap()
                .try_into()
                .unwrap()
        })
    }

    pub fn frames(&self) -> [(u16, [u8; 8]); 4] {
        let status = match self.ignition {
            Ignition::Off => 0,
            Ignition::On => 8,
            Ignition::Run => 14,
        };
        let ext = ((self.exterior as i16 + 40) * 2) as u8;
        let mode = match self.ac {
            Ac::On => 0,
            Ac::Demist => 4,
            Ac::Off => 8,
        };
        let left = (self.before_max.is_some() as u8) << 7 | (self.mono as u8) << 6 | self.temp[0];
        let blower = (self.aqs as u8) << 7 | if self.recirc { 0x30 } else { 0x10 } | self.fan;
        let dir = self.direction[0] << 4 | self.direction[1];
        [
            (0xf6, [status, 0x80, 3, 0x94, 0x47, 0, ext, 0x10]),
            (
                0x350,
                [
                    1 | mode | (self.rear as u8) << 5,
                    0,
                    0,
                    left,
                    self.temp[1],
                    blower,
                    dir,
                    0,
                ],
            ),
            (0x2ad, [self.centre << 2, 0, 0, 0, 0, 0xc8, 0, 3]),
            (
                0x227,
                [
                    0,
                    0,
                    0x11,
                    0x10 | (self.stop_start_off as u8) << 2,
                    0,
                    0,
                    0,
                    0,
                ],
            ),
        ]
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use Key::*;
    use Phase::*;

    #[test]
    fn every_flux_and_press_profile() {
        for (key, flux) in [
            (Home, 36),
            (Climate, 0),
            (Nav, 1),
            (Drive, 2),
            (Media, 3),
            (Web, 4),
            (Config, 5),
            (Phone, 6),
            (Options, 34),
            (Amplify, 32),
            (Volume, 29),
            (VolUp, 101),
            (VolDown, 102),
            (Voice, 30),
            (Source, 17),
            (List, 15),
            (SeekDown, 11),
            (SeekUp, 10),
            (Wheel, 16),
            (WheelPhone, 22),
            (Mute, 27),
            (WheelUp, 12),
            (WheelDown, 13),
        ] {
            assert_eq!(key.fmux(), [5, 1, flux, 5, 1]);
            let short = [key.codes(Down), key.codes(Short)].concat();
            let long = [key.codes(Down), key.codes(Held), key.codes(Release)].concat();
            match key {
                Voice => {
                    assert_eq!(short, [0, 16]);
                    assert_eq!(long, [0, 15]);
                    assert!(key.codes(Release).is_empty());
                }
                SeekUp | SeekDown => {
                    assert_eq!(short, [0, 16, 5]);
                    assert_eq!(long, [0, 2, 11]);
                }
                _ => {
                    assert_eq!(short, [0, 5]);
                    assert_eq!(long, [0, 13, 6]);
                }
            }
        }
    }

    #[test]
    fn rotary_sign_and_limits() {
        for (steps, pos, neg) in [(1, 1, 255), (3, 3, 253), (127, 127, 129)] {
            assert_eq!(Rotary::Volume.turn(steps), [5, 2, 0, pos]);
            assert_eq!(Rotary::Volume.turn(-steps), [5, 2, 0, neg]);
            assert_eq!(Rotary::Wheel.turn(steps), [5, 2, 1, neg]);
            assert_eq!(Rotary::Wheel.turn(-steps), [5, 2, 1, pos]);
        }
    }

    #[test]
    fn markers_keep_spaces_and_ignore_help_and_dry_run() {
        let mut p = Paths::default();
        for line in [
            "NAC_VUC_INJECT path=per-run",
            "NAC_VUC_HOME path=",
            "example NAC_VUC_HOME path=/tmp/test",
            "NAC_VUC_INJECT_PATH=/tmp/path",
        ] {
            p.observe(line)
        }
        assert_eq!(p, Paths::default());
        p.observe("NAC_VUC_HOME path=/tmp/My VM/home.count\r\n");
        p.observe("NAC_VUC_INJECT path=/tmp/My VM/inject.hex");
        p.observe("NAC_VUC_TX path=/tmp/My VM/tx.hex");
        assert_eq!(p.home.unwrap(), Path::new("/tmp/My VM/home.count"));
        assert_eq!(p.queue.unwrap(), Path::new("/tmp/My VM/inject.hex"));
        assert_eq!(p.tx.unwrap(), Path::new("/tmp/My VM/tx.hex"));
    }

    #[test]
    fn home_and_locked_rtp_appends() {
        // Queue-file flock test: hold the crate-wide test I/O mutex so no
        // other lock-taking test runs concurrently (integration fix, see
        // state::test_io_lock / docs/RUNE-PORT.md).
        let _io_guard = crate::state::test_io_lock();
        let root = std::env::temp_dir().join(format!(
            "vuc-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir(&root).unwrap();
        let home = root.join("home");
        let queue = root.join("inject");
        let mut p = Paths {
            home: Some(home.clone()),
            queue: Some(queue.clone()),
            ..Paths::default()
        };
        fs::write(&home, "41\n").unwrap();
        p.home().unwrap();
        assert_eq!(fs::read_to_string(&home).unwrap(), "42\n");
        assert!(!root.join("home.tmp").exists() && !queue.exists());
        fs::write(&home, "broken").unwrap();
        assert!(p.home().is_err());
        assert_eq!(fs::read_to_string(&home).unwrap(), "broken");
        fs::write(&home, "7\n").unwrap();
        fs::write(root.join("home.tmp"), "stale partial write").unwrap();
        p.home().unwrap();
        assert_eq!(fs::read_to_string(&home).unwrap(), "8\n");
        assert!(!root.join("home.tmp").exists());
        p.home = None;
        p.home().unwrap();
        p.event(SeekDown, Down).unwrap();
        p.event(SeekDown, Short).unwrap();
        p.send(&[&Rotary::Wheel.turn(1)]).unwrap();
        let lock = fs::File::open(&queue).unwrap();
        lock.lock().unwrap();
        assert!(p.home().is_err());
        assert_eq!(
            fs::read_to_string(queue).unwrap(),
            concat!(
                "aaaa0005050124050121\n",
                "aaaa000405010b000b\n",
                "aaaa000405010b101b\n",
                "aaaa010405010b050f\n",
                "aaaa0004050201fffd\n"
            )
        );
        fs::remove_dir_all(root).unwrap();
    }

    fn fixture() -> serde_json::Value {
        let path = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../tests/fixtures/vuc_rtp_vectors.json");
        serde_json::from_str(&fs::read_to_string(path).unwrap()).unwrap()
    }

    fn unhex(text: &str) -> Vec<u8> {
        (0..text.len())
            .step_by(2)
            .map(|i| u8::from_str_radix(&text[i..i + 2], 16).unwrap())
            .collect()
    }

    #[test]
    fn rtp_framing_matches_shared_python_vectors() {
        let fixture = fixture();
        for entry in fixture["frames"].as_array().unwrap() {
            let control = entry["control"].as_u64().unwrap() as u8;
            let payload = unhex(entry["payload_hex"].as_str().unwrap());
            let crc_type = entry["crc_type"].as_u64().unwrap() as u8;
            let expected = entry["packet_hex"].as_str().unwrap();
            let packet = rtp_frame(control, &payload, crc_type).unwrap();
            assert_eq!(packet.iter().map(|b| format!("{b:02x}")).collect::<String>(), expected,
                       "{}", entry["name"]);
            assert_eq!(decode_rtp(&packet, crc_type), Some((control, payload.as_slice())));
            assert!(decode_rtp_any(&packet).is_some());
        }
        for entry in fixture["records"].as_array().unwrap() {
            let seq = entry["seq"].as_u64().unwrap() as u8;
            let channel = entry["channel"].as_u64().unwrap() as u8;
            let body = unhex(entry["body_hex"].as_str().unwrap());
            let crc_type = entry["crc_type"].as_u64().unwrap() as u8;
            let expected = entry["packet_hex"].as_str().unwrap();
            let packet = record_frame(seq, channel, &body, crc_type).unwrap();
            assert_eq!(packet.iter().map(|b| format!("{b:02x}")).collect::<String>(), expected,
                       "{}", entry["name"]);
        }
        assert!(rtp_frame(0x60, b"\x01", 1).is_none());
        assert!(rtp_frame(0, b"", 1).is_none());
        assert!(rtp_frame(128, b"", 1).is_none());
        assert!(rtp_frame(0, &[1; 252], 1).is_none());
        assert!(rtp_frame(0, b"\x01", 3).is_none());
        assert!(record_frame(0, 0, &[1], 1).is_none());
        assert!(record_frame(0, 1, &[2], 1).is_none());
    }

    #[test]
    fn sequencer_is_per_channel_and_wraps() {
        let mut seq = Sequencer::with_start(0).unwrap();
        assert_eq!([seq.take(5), seq.take(5), seq.take(5)], [Some(0), Some(1), Some(2)]);
        assert_eq!(seq.take(1), Some(0));
        assert_eq!(seq.peek(5), Some(3));
        let mut wrap = Sequencer::with_start(30).unwrap();
        assert_eq!([wrap.take(1), wrap.take(1), wrap.take(1), wrap.take(1)],
                   [Some(30), Some(31), Some(0), Some(1)]);
        assert!(Sequencer::with_start(32).is_none());
        assert_eq!(Sequencer::new().take(0), None);
        assert_eq!(Sequencer::new().take(32), None);
        assert_eq!(Sequencer::new().peek(0), None);
    }

    #[test]
    fn inject_queue_matches_python_framing_and_persists_sequence() {
        let _io_guard = crate::state::test_io_lock(); // flock test isolation
        let root = std::env::temp_dir().join(format!(
            "vuc-queue-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        let path = root.join("nested").join("vuc-inject.hex");
        let mut queue = InjectQueue::new(&path, 1).unwrap();
        assert_eq!(queue.pending(), 0);
        let first = queue.send_payloads(&[&[1, 2, 2]]).unwrap();
        assert_eq!(first[0], unhex("aaaa000301020202"));
        let fixture = fixture();
        for entry in fixture["can_frames"].as_array().unwrap() {
            let expected = entry["rtp_hex"].as_str().unwrap();
            let payload = unhex(entry["channel1_payload_hex"].as_str().unwrap());
            let mut one = InjectQueue::new(&path, entry["crc_type"].as_u64().unwrap() as u8).unwrap();
            one.sequencer = Sequencer::with_start(entry["seq"].as_u64().unwrap() as u8).unwrap();
            let frame = one.encode_payload(&payload).unwrap();
            assert_eq!(frame.iter().map(|b| format!("{b:02x}")).collect::<String>(), expected,
                       "{}", entry["name"]);
        }
        let second = queue.send_payloads(&[&[1, 2, 2]]).unwrap();
        assert_eq!(second[0], unhex("aaaa010301020203"));
        let lines: Vec<_> = fs::read_to_string(&path).unwrap().lines().map(str::to_owned).collect();
        assert_eq!(lines, vec![
            "aaaa000301020202".to_string(),
            "aaaa010301020203".to_string()
        ]);
        assert_eq!(queue.pending(), 34);
        let frames = vec![unhex("aaaa000301020202")];
        queue.send_frames(&frames).unwrap();
        queue.send_frames(&[]).unwrap();
        assert_eq!(fs::read_to_string(&path).unwrap().lines().count(), 3);
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn inject_queue_append_blocks_on_flock_and_is_whole_line_atomic() {
        use std::sync::mpsc;
        use std::time::Duration;

        let _io_guard = crate::state::test_io_lock(); // flock test isolation
        let root = std::env::temp_dir().join(format!(
            "vuc-lock-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(&root).unwrap();
        let path = root.join("queue.hex");
        let locked = OpenOptions::new()
            .read(true)
            .write(true)
            .create(true)
            .truncate(true)
            .open(&path)
            .unwrap();
        locked.lock().unwrap();
        let (locked_tx, locked_rx) = mpsc::channel();
        let (release_tx, release_rx) = mpsc::channel();
        let holder = std::thread::spawn(move || {
            locked_tx.send(()).unwrap();
            release_rx.recv().unwrap();
            drop(locked);
        });
        locked_rx.recv().unwrap();
        let write_path = path.clone();
        let writer = std::thread::spawn(move || {
            let mut queue = InjectQueue::new(write_path, 1).unwrap();
            queue.send_payloads(&[&[1, 2, 2]])
        });
        std::thread::sleep(Duration::from_millis(50));
        assert!(!writer.is_finished(), "writer must wait for LOCK_EX");
        release_tx.send(()).unwrap();
        let frames = writer.join().unwrap().unwrap();
        holder.join().unwrap();
        assert_eq!(fs::read_to_string(&path).unwrap(),
                   format!("{}\n", frames[0].iter().map(|b| format!("{b:02x}")).collect::<String>()));

        // Concurrent writers each append complete lines, never interleaved bytes.
        let path = std::sync::Arc::new(path);
        let mut handles = Vec::new();
        for n in 0..8u8 {
            let path = std::sync::Arc::clone(&path);
            handles.push(std::thread::spawn(move || {
                let mut queue = InjectQueue::new(path.as_path(), 1).unwrap();
                queue.sequencer = Sequencer::with_start(n).unwrap();
                for _ in 0..8 {
                    queue.send_payloads(&[&[5, 1, 0x24, 5, 1]]).unwrap();
                }
            }));
        }
        for handle in handles {
            handle.join().unwrap();
        }
        let text = fs::read_to_string(path.as_path()).unwrap();
        let lines: Vec<_> = text.lines().collect();
        assert_eq!(lines.len(), 1 + 64);
        for line in lines {
            let bytes = unhex(line);
            assert!(decode_rtp_any(&bytes).is_some(), "corrupt line {line}");
        }
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn profile_packets_include_channel_type_id_dlc_and_preserved_bits() {
        assert_eq!(
            Bsi::default().packets(),
            [
                [1, 66, 1, 0, 246, 8, 14, 128, 3, 148, 71, 0, 110, 16],
                [1, 66, 1, 3, 80, 8, 1, 0, 0, 11, 11, 16, 0, 0],
                [1, 66, 1, 2, 173, 8, 12, 0, 0, 0, 0, 200, 0, 3],
                [1, 66, 1, 2, 39, 8, 0, 0, 17, 16, 0, 0, 0, 0],
            ]
        );
    }

    #[test]
    fn ignition_and_exterior_bounds() {
        for (ignition, ext, status, raw) in [
            (Ignition::Off, -40, 0, 0),
            (Ignition::On, 0, 8, 80),
            (Ignition::Run, 85, 14, 250),
        ] {
            let frame = Bsi {
                ignition,
                exterior: ext,
                ..Bsi::default()
            }
            .packets()[0];
            assert_eq!((frame[6], frame[12]), (status, raw));
        }
    }

    #[test]
    fn climate_modes_setpoints_and_led() {
        let mut s = Bsi {
            ac: Ac::Off,
            temp: [22, 1],
            fan: 9,
            mono: true,
            recirc: true,
            rear: true,
            stop_start_off: true,
            ..Bsi::default()
        };
        assert_eq!(&s.packets()[1][6..], &[0x29, 0, 0, 0x56, 1, 0x39, 0, 0]);
        assert_eq!(s.packets()[3][9], 0x14);
        let saved = s;
        s.max();
        assert_eq!(&s.packets()[1][6..], &[0x21, 0, 0, 0xc0, 0, 0x39, 0, 0]);
        s.max();
        assert_eq!(s, saved);
        s.demist();
        assert_eq!(&s.packets()[1][6..], &[0x25, 0, 0, 0x56, 1, 0x38, 0x11, 0]);
        s.demist();
        assert_eq!((s.ac, s.fan), (Ac::On, 0));
        s.fan = 1;
        assert_eq!(s.packets()[1][11], 0x31);
        s.adjust_temp(0, 1);
        s.adjust_temp(1, -1);
        s.adjust_temp(1, -1);
        assert_eq!(s.temp, [22, 0]);
    }
}
