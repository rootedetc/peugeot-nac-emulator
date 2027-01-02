// SPDX-License-Identifier: GPL-3.0-or-later
//! Native 508 II feedback and VuC stream transport (BSI profile in `tools/data/bsi_profile.txt`).
//!
//! Ported near-verbatim from launcher-rs/src/bsi.rs (GPUI reference, spec
//! §9.1 WP2 / §9.4); requires the `libc` dependency (clock sync) and, for
//! tests, `serde_json` (shared VUC fixture) — see the WP2 port report.
use crate::vuc::{Ac, Bsi, InjectQueue, Paths};
use std::collections::{BTreeMap, HashMap, VecDeque};
use std::fs::{self, File};
use std::io::{self, ErrorKind, Read, Seek, Write};
use std::net::{Ipv4Addr, TcpListener, TcpStream};
#[cfg(test)]
use std::path::Path;
use std::path::PathBuf;
use std::time::{Duration, Instant};

const PROFILE: &str = include_str!("../../tools/data/bsi_profile.txt");
const GAP: Duration = Duration::from_millis(20);
/// Maximum CAN frames per `VucBridge::flush()` batch. QEMU's `vuc_inject_poll`
/// reads into a 1,024 B buffer and `ftruncate`s the rest; 4 frames × 39 B
/// (max RTP payload) = 156 B stays well under that and the 64-word RX FIFO.
const MAX_FLUSH_FRAMES: usize = 4;
/// Minimum wall-clock interval between `VucBridge::flush()` batches so a
/// manually started BSI loop cannot overflow the guest's ECSPI1 RX FIFO.
const FLUSH_INTERVAL: Duration = Duration::from_millis(50);
const READY: &[u8] = &[0x42, 0, 0, 0, 0, 1];
const CATALOGUE: &[u8] = &[0x42, 14, 0];
type Data = [u8; 8];

/// Single-frame CAN IDs the real VuC (44.07.33.32) allows from NAC -> bus.
pub const TX_FRAME_IDS: &[u16] = &[
    0x01C, 0x069, 0x0DB, 0x129, 0x131, 0x15B, 0x165, 0x169, 0x19B, 0x1A5, 0x1A9, 0x1DB, 0x1E5,
    0x1E9, 0x21B, 0x224, 0x25B, 0x264, 0x29B, 0x2DB, 0x2E9, 0x329, 0x35A, 0x364, 0x385, 0x39B,
    0x3A1, 0x3A4,
];

/// Returns `true` if the real VuC firmware allows the NAC to transmit `id` onto CAN.
pub fn is_tx_allowed(id: u16) -> bool {
    TX_FRAME_IDS.contains(&id)
}

pub fn frame_packet(id: u16, data: &[u8]) -> Option<Vec<u8>> {
    if id > 0x7ff || data.len() > 8 {
        return None;
    }
    let [hi, lo] = id.to_be_bytes();
    let mut packet = vec![0x42, 1, hi, lo, data.len() as u8];
    packet.extend(data);
    Some(packet)
}

fn parse_frame(packet: &[u8]) -> Option<(u16, &[u8])> {
    let [0x42, 1 | 2, hi, lo, len, data @ ..] = packet else {
        return None;
    };
    let id = u16::from_be_bytes([*hi, *lo]);
    (id <= 0x7ff && *len <= 8 && data.len() == *len as usize).then_some((id, data))
}

/// Decode one guest->host ECSPI1 TX capture RTP frame.
///
/// The QEMU peer writes one complete validated RTP frame per line; a CAN TX
/// frame is a data frame (control < 32) whose channel-1 payload is a complete
/// VuC `42 01|02 <id> <len> <data>` packet.
pub fn decode_guest_tx_frame(packet: &[u8]) -> Option<(u16, Vec<u8>)> {
    let (control, payload) = crate::vuc::decode_rtp_any(packet)?;
    if control >= 32 {
        return None;
    }
    let packet = payload.strip_prefix(&[crate::vuc::VUC_CAN_CHANNEL])?;
    let (id, data) = parse_frame(packet)?;
    Some((id, data.to_vec()))
}

/// Decode one hex line from `NAC_VUC_TX_CAPTURE_PATH`.
pub fn decode_tx_line(line: &str) -> Option<(u16, Vec<u8>)> {
    let cleaned: Vec<u8> = line
        .split('#')
        .next()
        .unwrap_or_default()
        .bytes()
        .filter(|b| !b.is_ascii_whitespace())
        .collect();
    if cleaned.is_empty() || cleaned.len() % 2 != 0 {
        return None;
    }
    let mut packet = Vec::with_capacity(cleaned.len() / 2);
    for pair in cleaned.chunks_exact(2) {
        let hi = (pair[0] as char).to_digit(16)?;
        let lo = (pair[1] as char).to_digit(16)?;
        packet.push((hi * 16 + lo) as u8);
    }
    decode_guest_tx_frame(&packet)
}

/// Validate an `id:hexdata` manual injection line into a VuC CAN packet.
pub fn parse_inject_line(line: &str) -> Result<Vec<u8>, &'static str> {
    let invalid = "Expected 000–7FF:hexdata (0–8 bytes)";
    let (id, hex) = line.trim().split_once(':').ok_or(invalid)?;
    let id = u16::from_str_radix(id.trim_start_matches("0x"), 16).map_err(|_| invalid)?;
    frame_packet(id, &hex_data(hex).ok_or(invalid)?).ok_or(invalid)
}

pub fn bridge_to_queue(packet: &[u8]) -> Option<Vec<u8>> {
    let payload = [&[1], packet].concat();
    queue_to_bridge(&payload)?;
    Some(payload)
}

pub fn queue_to_bridge(payload: &[u8]) -> Option<&[u8]> {
    let packet = payload.strip_prefix(&[1])?;
    parse_frame(packet)?;
    Some(packet)
}

fn hex_data(s: &str) -> Option<Vec<u8>> {
    if !s.bytes().all(|b| b.is_ascii_hexdigit()) || s.len() > 16 || s.len() % 2 != 0 {
        return None;
    }
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).ok())
        .collect()
}

struct Frame {
    data: Data,
    period: Duration,
    due: Instant,
}

fn profile() -> BTreeMap<u16, Frame> {
    let now = Instant::now();
    let mut frames = BTreeMap::new();
    for line in PROFILE.lines() {
        let mut words = line.split('#').next().unwrap().split_whitespace();
        let Some(id) = words.next() else { continue };
        let id = u16::from_str_radix(id, 16).unwrap();
        let period = Duration::from_millis(words.next().unwrap().parse().unwrap());
        let data = hex_data(words.next().unwrap()).unwrap().try_into().unwrap();
        let frame = Frame {
            data,
            period,
            due: now,
        };
        assert!(id <= 0x7ff);
        assert!(frames.insert(id, frame).is_none());
    }
    frames
}

pub struct BsiEngine {
    pub state: Bsi,
    frames: BTreeMap<u16, Frame>,
    seen: HashMap<u16, Data>,
    before_off: u8,
    clock_offset: libc::time_t,
    last_second: Option<libc::time_t>,
    pub recent: VecDeque<String>,
    /// Strict VuC TX filtering (default `true`): drops disallowed guest TX IDs.
    pub vuc_strict: bool,
    /// Number of guest TX frames that the real VuC would refuse.
    pub vuc_refused_count: u64,
    /// Last refused (or permissive-flagged) CAN ID string, if any.
    pub vuc_last_refused: Option<String>,
}

impl Default for BsiEngine {
    fn default() -> Self {
        let mut engine = Self {
            state: Bsi::default(),
            frames: profile(),
            seen: HashMap::new(),
            before_off: 0,
            clock_offset: 0,
            last_second: None,
            recent: VecDeque::new(),
            vuc_strict: true,
            vuc_refused_count: 0,
            vuc_last_refused: None,
        };
        engine.set_state(engine.state);
        engine.tick();
        engine
    }
}

impl BsiEngine {
    fn update(&mut self, id: u16, change: impl FnOnce(&mut Data)) {
        let frame = self.frames.get_mut(&id).unwrap();
        let old = frame.data;
        change(&mut frame.data);
        if frame.data != old {
            frame.due = Instant::now();
        }
    }

    pub fn set_state(&mut self, state: Bsi) {
        self.state = state;
        for (id, data) in state.frames() {
            self.update(id, |d| {
                // Leave unrelated profile fields and NAC-controlled lights alone.
                let masks = match id {
                    0xf6 => [0x1f, 0, 0, 0, 0, 0, 255, 0x30],
                    0x350 => [0x2c, 0, 0, 0xdf, 31, 255, 255, 0],
                    0x2ad => [0x1c, 0, 0, 0, 0, 0, 0, 0],
                    0x227 => [0, 0, 0, 0x0c, 0, 0, 0, 0],
                    _ => unreachable!(),
                };
                for i in 0..8 {
                    d[i] = d[i] & !masks[i] | data[i] & masks[i];
                }
            });
        }
    }

    fn press(&mut self, button: u16) {
        let s = &mut self.state;
        if s.fan == 1 {
            s.fan = self.before_off;
            return;
        }
        match button {
            253..=256 => s.adjust_temp(
                ((button - 253) / 2) as usize,
                if button % 2 == 1 { 1 } else { -1 },
            ),
            257 | 258 => {
                let base = if s.fan == 0 { 3 } else { s.fan };
                s.fan = if button == 257 { base + 1 } else { base - 1 }.clamp(2, 9);
            }
            259..=261 => {
                // Index bits: face, feet, windscreen. No outlets returns to AUTO.
                let raw = [0, 3, 2, 5, 4, 7, 6, 8];
                let mask = raw.iter().position(|&v| v == s.direction[0]).unwrap_or(0);
                s.direction = [raw[mask ^ [2, 1, 4][(button - 259) as usize]]; 2];
            }
            262 => s.recirc ^= true,
            263 => s.aqs ^= true,
            264 => s.mono ^= true,
            265 => s.ac = if s.ac == Ac::Off { Ac::On } else { Ac::Off },
            266 => {
                s.ac = Ac::On;
                s.fan = 0;
                s.direction = [0; 2];
            }
            270 => s.max(),
            278 => {
                self.before_off = s.fan;
                s.fan = 1;
            }
            _ => unreachable!(),
        }
    }

    fn receive(&mut self, id: u16, d: Data) {
        let prior = self.seen.insert(id, d);
        let old = prior.unwrap_or_default();
        let rising = |i: usize, mask: u8| d[i] & !old[i] & mask != 0;
        match id {
            0x364 => {
                for n in 0..14 {
                    if rising(n / 8, 0x80 >> (n % 8)) {
                        self.press(253 + n as u16);
                    }
                }
                if rising(2, 64) {
                    self.press(270);
                }
                if rising(4, 1) {
                    self.press(278);
                }
                self.set_state(self.state);
            }
            0x15b => self.update(0x260, |out| {
                if d[0] & 128 != 0 {
                    out[0] = out[0] & 128 | d[0] & 127;
                    out[1] = out[1] & 63 | d[1] & 0xc0;
                }
                if d[1] & 4 != 0 {
                    out[1] = out[1] & 0xc4 | d[1] & 0x3b;
                    out[2..].copy_from_slice(&d[2..]);
                }
            }),
            // The first sample establishes the NAC's baseline.
            _ if prior.is_none() || old == d => (),
            0x1a9 => {
                for (bit, trip) in [(2, 0x2a1), (1, 0x261)] {
                    if rising(0, bit) {
                        self.update(trip, |out| *out = [0; 8]);
                    }
                }
                self.update(0x227, |out| {
                    for (i, key, j, mask) in [
                        (0, 4, 3, 0x60u8),
                        (3, 32, 2, 3),
                        (3, 16, 1, 48),
                        (3, 8, 3, 16),
                        (3, 4, 0, 192),
                        (6, 128, 3, 12),
                    ] {
                        if rising(i, key) {
                            if out[j] & mask == 0 {
                                out[j] |= 1 << mask.trailing_zeros()
                            } else {
                                out[j] &= !mask
                            }
                        }
                    }
                });
                self.state.stop_start_off = self.frames[&0x227].data[3] & 12 != 0;
            }
            0x21b | 0x19b | 0x1db => {
                let dest = match id {
                    0x21b => 0x220,
                    0x19b => 0x267,
                    _ => 0x2a7,
                };
                self.update(dest, |out| {
                    // Only changed signals, not every bit of a changed byte.
                    let fields = if dest == 0x220 {
                        [
                            (1, 14),
                            (1, 240),
                            (1, 1),
                            (2, 192),
                            (2, 32),
                            (5, 32),
                            (7, 16),
                        ]
                    } else {
                        [
                            (0, 255),
                            (1, 255),
                            (2, 255),
                            (3, 255),
                            (4, 255),
                            (5, 255),
                            (6, 128),
                        ]
                    };
                    for (i, mask) in fields {
                        if (old[i] ^ d[i]) & mask != 0 {
                            out[i] = out[i] & !mask | d[i] & mask;
                        }
                    }
                });
            }
            0x39b if d[1] & 15 != 0 => {
                // mktime/localtime_r match the host timezone and DST rules.
                // SAFETY: zero is valid for tm fields, mktime takes a writable tm.
                let mut t: libc::tm = unsafe { std::mem::zeroed() };
                t.tm_year = 100 + i32::from(d[0] & 127);
                t.tm_mon = i32::from(d[1] & 15) - 1;
                t.tm_mday = i32::from(d[2] & 63);
                t.tm_hour = i32::from(d[3] & 31);
                t.tm_min = i32::from(d[4] & 63);
                t.tm_isdst = -1;
                let wanted = unsafe { libc::mktime(&mut t) };
                if wanted != -1 {
                    self.clock_offset = wanted - wall();
                    self.last_second = None;
                    self.update(0x276, |out| out[0] = out[0] & 127 | d[0] & 128);
                    self.tick();
                }
            }
            _ => (),
        }
    }

    fn tick(&mut self) {
        let now = wall() + self.clock_offset;
        if self.last_second == Some(now) {
            return;
        }
        self.last_second = Some(now);
        // SAFETY: localtime_r initializes the supplied tm on success.
        let mut t = std::mem::MaybeUninit::uninit();
        let t = unsafe {
            if libc::localtime_r(&now, t.as_mut_ptr()).is_null() {
                return;
            }
            t.assume_init()
        };
        self.update(0x276, |out| {
            let values = [
                t.tm_year - 100,
                t.tm_mon + 1,
                t.tm_mday,
                t.tm_hour,
                t.tm_min,
            ];
            for (i, mask) in [127, 15, 63, 31, 63].into_iter().enumerate() {
                out[i] = out[i] & !mask | values[i] as u8 & mask;
            }
        });
    }

    /// Handle one guest TX frame subject to `self.vuc_strict`.
    /// Returns `true` if the frame was accepted into the simulated car state.
    pub fn handle_guest_tx(&mut self, id: u16, data: &[u8]) -> bool {
        if !is_tx_allowed(id) {
            self.vuc_refused_count = self.vuc_refused_count.saturating_add(1);
            self.vuc_last_refused = Some(format!("0x{id:03X}"));
            if self.vuc_strict {
                self.log("REF", id, data);
                return false;
            }
            self.log("OPN", id, data);
        } else {
            self.log("NAC", id, data);
        }
        if let Ok(bytes) = data.try_into() {
            self.receive(id, bytes);
        }
        true
    }

    fn log(&mut self, direction: &str, id: u16, bytes: &[u8]) {
        use std::fmt::Write;
        let mut line = format!("{direction}  {id:03X}:");
        for byte in bytes {
            write!(line, "{byte:02X}").unwrap();
        }
        if self.recent.len() == 256 {
            self.recent.pop_front();
        }
        self.recent.push_back(line);
    }
}

/// Tail `NAC_VUC_TX_CAPTURE_PATH`, parsing complete framed lines as they are
/// appended. Partial trailing lines stay buffered for the next poll, and a
/// truncated/replaced file restarts from offset zero.
#[derive(Debug, Clone)]
pub struct TxCapture {
    path: PathBuf,
    offset: u64,
    identity: Option<(u64, u64)>,
    modified: Option<std::time::SystemTime>,
    pending: Vec<u8>,
}

impl TxCapture {
    pub fn new(path: impl Into<PathBuf>) -> Self {
        Self {
            path: path.into(),
            offset: 0,
            identity: None,
            modified: None,
            pending: Vec::new(),
        }
    }

    #[cfg(test)]
    pub fn path(&self) -> &Path {
        &self.path
    }

    pub fn feed(&mut self, bytes: &[u8]) -> Vec<(u16, Vec<u8>)> {
        self.pending.extend_from_slice(bytes);
        let mut frames = Vec::new();
        while let Some(pos) = self.pending.iter().position(|&b| b == b'\n') {
            let line: Vec<u8> = self.pending.drain(..=pos).collect();
            let text = String::from_utf8_lossy(&line[..line.len() - 1]);
            if let Some(frame) = decode_tx_line(&text) {
                frames.push(frame);
            }
        }
        frames
    }

    pub fn poll(&mut self) -> Vec<(u16, Vec<u8>)> {
        let Ok(meta) = fs::metadata(&self.path) else {
            return Vec::new();
        };
        let size = meta.len();
        let modified = meta.modified().ok();
        #[cfg(unix)]
        let identity = {
            use std::os::unix::fs::MetadataExt;
            Some((meta.dev(), meta.ino()))
        };
        #[cfg(not(unix))]
        let identity = None;
        let truncated = size < self.offset;
        let replaced = self.identity.is_some() && self.identity != identity;
        let rewritten = size == self.offset
            && self.offset > 0
            && self.modified.is_some()
            && self.modified != modified;
        if truncated || replaced || rewritten {
            self.offset = 0;
            self.pending.clear();
        }
        self.identity = identity;
        self.modified = modified;
        if size <= self.offset {
            return Vec::new();
        }
        let Ok(mut file) = File::open(&self.path) else {
            return Vec::new();
        };
        if file.seek(io::SeekFrom::Start(self.offset)).is_err() {
            return Vec::new();
        }
        let mut bytes = Vec::new();
        if file.read_to_end(&mut bytes).is_err() {
            return Vec::new();
        }
        self.offset += bytes.len() as u64;
        if let Ok(after) = fs::metadata(&self.path) {
            self.modified = after.modified().ok();
            #[cfg(unix)]
            {
                use std::os::unix::fs::MetadataExt;
                self.identity = Some((after.dev(), after.ino()));
            }
        }
        self.feed(&bytes)
    }
}

/// Bidirectional bridge between the launcher BSI engine and the guest's VUC
/// ECSPI1 peer: paced channel-1 RTP frames are appended atomically to the
/// inject queue, and guest TX capture frames are parsed back into the engine.
pub struct VucBridge {
    queue: Option<InjectQueue>,
    tx: Option<TxCapture>,
    last: HashMap<u16, Instant>,
    last_flush: Option<Instant>,
    pub error: Option<String>,
}

impl VucBridge {
    pub fn new(queue: Option<PathBuf>, tx_capture: Option<PathBuf>) -> Self {
        Self {
            queue: queue.and_then(|path| InjectQueue::new(path, 1)),
            tx: tx_capture.map(TxCapture::new),
            last: HashMap::new(),
            last_flush: None,
            error: None,
        }
    }

    pub fn from_paths(paths: &Paths) -> Option<Self> {
        (paths.queue.is_some() || paths.tx.is_some())
            .then(|| Self::new(paths.queue.clone(), paths.tx.clone()))
    }

    pub fn has_queue(&self) -> bool {
        self.queue.is_some()
    }

    #[cfg(test)]
    pub fn has_tx(&self) -> bool {
        self.tx.is_some()
    }

    #[cfg(test)]
    pub fn queue_path(&self) -> Option<&Path> {
        self.queue.as_ref().map(|q| q.path.as_path())
    }

    #[cfg(test)]
    pub fn tx_path(&self) -> Option<&Path> {
        self.tx.as_ref().map(TxCapture::path)
    }

    fn eligible(&self, id: u16, now: Instant) -> bool {
        self.last
            .get(&id)
            .is_none_or(|&last| now >= last + GAP)
    }

    fn enqueue_payload(&mut self, payload: &[u8]) -> io::Result<Option<Vec<u8>>> {
        let Some(queue) = self.queue.as_mut() else {
            return Ok(None);
        };
        let frames = queue.send_payloads(&[payload])?;
        Ok(frames.into_iter().next())
    }

    /// Encode one complete VuC CAN packet as a channel-1 RTP frame and append
    /// it to the inject queue under the shared flock.
    pub fn enqueue_packet(&mut self, packet: &[u8]) -> io::Result<Option<Vec<u8>>> {
        let payload = bridge_to_queue(packet)
            .ok_or_else(|| io::Error::new(ErrorKind::InvalidInput, "Invalid VuC CAN packet"))?;
        self.enqueue_payload(&payload)
    }

    /// Send one `id:hexdata` manual injection packet to the queue.
    pub fn inject_line(&mut self, line: &str) -> Result<(), &'static str> {
        if !self.has_queue() {
            return Err("No VUC injection queue configured");
        }
        let packet = parse_inject_line(line)?;
        let payload = bridge_to_queue(&packet).ok_or("Invalid CAN frame")?;
        self.enqueue_payload(&payload)
            .map_err(|_| "Cannot write VUC queue")?;
        Ok(())
    }

    /// Append up to `MAX_FLUSH_FRAMES` BSI engine frames due now, paced per
    /// CAN ID at `GAP` and per batch at `FLUSH_INTERVAL`. Capping each batch
    /// keeps the write under QEMU's 1,024 B `vuc_inject_poll` buffer and the
    /// 64-word ECSPI1 RX FIFO so manual BSI loop use cannot trigger
    /// `ftruncate` truncation or `RX FIFO has overflowed`.
    pub fn flush(&mut self, engine: &mut BsiEngine) -> io::Result<usize> {
        if self.queue.is_none() {
            return Ok(0);
        }
        let now = Instant::now();
        // Enforce the minimum inter-batch interval.
        if let Some(last) = self.last_flush {
            if now < last + FLUSH_INTERVAL {
                return Ok(0);
            }
        }
        let mut payloads: Vec<Vec<u8>> = Vec::new();
        let mut metas: Vec<(u16, Duration, Data)> = Vec::new();
        for (&id, frame) in engine.frames.iter() {
            if payloads.len() >= MAX_FLUSH_FRAMES {
                break;
            }
            if now >= frame.due && self.eligible(id, now) {
                if let Some(packet) = frame_packet(id, &frame.data) {
                    if let Some(payload) = bridge_to_queue(&packet) {
                        payloads.push(payload);
                        metas.push((id, frame.period, frame.data));
                    }
                }
            }
        }
        if payloads.is_empty() {
            return Ok(0);
        }
        let refs: Vec<&[u8]> = payloads.iter().map(Vec::as_slice).collect();
        match self.queue.as_mut().unwrap().send_payloads(&refs) {
            Ok(_) => {
                self.last_flush = Some(now);
                let count = metas.len();
                for (id, period, data) in metas {
                    self.last.insert(id, now);
                    if let Some(frame) = engine.frames.get_mut(&id) {
                        frame.due = now + period;
                    }
                    engine.log("BSI", id, &data);
                }
                Ok(count)
            }
            Err(err) => {
                self.error = Some(err.to_string());
                Err(err)
            }
        }
    }

    /// Tail the guest TX capture and feed frames back into the BSI engine.
    pub fn poll_tx(&mut self, engine: &mut BsiEngine) -> usize {
        let Some(tx) = self.tx.as_mut() else {
            return 0;
        };
        let frames = tx.poll();
        let mut count = 0;
        for (id, data) in frames {
            if engine.handle_guest_tx(id, &data) {
                count += 1;
            }
        }
        count
    }
}

fn wall() -> libc::time_t {
    // SAFETY: a null out-parameter requests only the return value.
    unsafe { libc::time(std::ptr::null_mut()) }
}

#[derive(Default)]
struct Session {
    ready: bool,
    ack: bool,
    input: Vec<u8>,
    tail: Vec<u8>,
    completing: Option<Vec<u8>>,
    last: HashMap<u16, Instant>,
    manual: VecDeque<Vec<u8>>,
}

impl Session {
    fn feed(&mut self, engine: &mut BsiEngine, bytes: &[u8]) -> io::Result<()> {
        self.input.extend(bytes);
        let mut start = 0;
        while self.input.len() - start >= 2 {
            let size = u16::from_be_bytes([self.input[start], self.input[start + 1]]) as usize;
            if !(2..=13).contains(&size) {
                return Err(ErrorKind::InvalidData.into());
            }
            if self.input.len() - start < size + 2 {
                break;
            }
            let packet = &self.input[start + 2..start + 2 + size];
            match packet {
                READY | [0x42, 13] => {
                    self.ready = packet == READY;
                    self.ack = self.ready;
                    self.manual.clear();
                    engine.seen.clear();
                    let now = Instant::now();
                    for f in engine.frames.values_mut() {
                        f.due = now;
                    }
                }
                [0x42, 15, _] => (),
                _ => {
                    let (id, data) = parse_frame(packet).ok_or(ErrorKind::InvalidData)?;
                    engine.handle_guest_tx(id, data);
                }
            }
            start += size + 2;
        }
        self.input.drain(..start);
        Ok(())
    }

    fn eligible(&self, id: u16, now: Instant) -> bool {
        self.last.get(&id).is_none_or(|&last| now >= last + GAP)
    }

    // Only a record already started owns a tail. A new READY cannot interrupt
    // it. Measure the next gap from completion, even after a stalled write.
    fn finish_with(
        &mut self,
        engine: &mut BsiEngine,
        writer: &mut impl Write,
        mut vuc: Option<&mut VucBridge>,
    ) -> io::Result<()> {
        while !self.tail.is_empty() {
            match writer.write(&self.tail) {
                Ok(0) => return Err(ErrorKind::WriteZero.into()),
                Ok(n) => {
                    self.tail.drain(..n);
                }
                Err(e) if e.kind() == ErrorKind::Interrupted => continue,
                Err(e) => return Err(e),
            }
        }
        if let Some(packet) = self.completing.take() {
            let (id, data) = parse_frame(&packet).unwrap();
            self.last.insert(id, Instant::now());
            engine.log("BSI", id, data);
            if let Some(vuc) = vuc.as_deref_mut() {
                if let Err(err) = vuc.enqueue_packet(&packet) {
                    vuc.error = Some(err.to_string());
                }
            }
        }
        Ok(())
    }

    #[cfg(test)]
    fn finish(&mut self, engine: &mut BsiEngine, writer: &mut impl Write) -> io::Result<()> {
        self.finish_with(engine, writer, None)
    }

    fn start(&mut self, writer: &mut impl Write, packet: &[u8]) -> io::Result<()> {
        let mut record = [0; 15];
        record[..2].copy_from_slice(&(packet.len() as u16).to_be_bytes());
        record[2..2 + packet.len()].copy_from_slice(packet);
        let record = &record[..2 + packet.len()];
        let n = writer.write(record)?;
        if n == 0 {
            return Err(ErrorKind::WriteZero.into());
        }
        self.tail.extend(&record[n..]);
        if packet != CATALOGUE {
            self.completing = Some(packet.to_vec());
        }
        Ok(())
    }

    fn flush_with(
        &mut self,
        engine: &mut BsiEngine,
        writer: &mut impl Write,
        mut vuc: Option<&mut VucBridge>,
    ) -> io::Result<()> {
        self.finish_with(engine, writer, vuc.as_deref_mut())?;
        if !self.ready {
            return Ok(());
        }
        if self.ack {
            self.start(writer, CATALOGUE)?;
            self.ack = false;
            self.finish_with(engine, writer, vuc.as_deref_mut())?;
        }
        engine.tick();
        let now = Instant::now();
        let mut i = 0;
        while i < self.manual.len() {
            // Visit in FIFO order, skipping paced IDs without blocking others.
            let packet = &self.manual[i];
            if self.eligible(parse_frame(packet).unwrap().0, now) {
                let packet = packet.clone();
                self.start(writer, &packet)?;
                self.manual.remove(i);
                self.finish_with(engine, writer, vuc.as_deref_mut())?;
            } else {
                i += 1;
            }
        }
        // Dirty frames remain due on WouldBlock. Retry the latest state only.
        let due: Vec<_> = engine
            .frames
            .iter()
            .filter_map(|(&id, f)| (now >= f.due && self.eligible(id, now)).then_some(id))
            .collect();
        for id in due {
            let f = engine.frames.get_mut(&id).unwrap();
            self.start(writer, &frame_packet(id, &f.data).unwrap())?;
            f.due = now + f.period;
            self.finish_with(engine, writer, vuc.as_deref_mut())?;
        }
        Ok(())
    }

    #[cfg(test)]
    fn flush(&mut self, engine: &mut BsiEngine, writer: &mut impl Write) -> io::Result<()> {
        self.flush_with(engine, writer, None)
    }

    fn poll_with(
        &mut self,
        engine: &mut BsiEngine,
        stream: &mut TcpStream,
        vuc: Option<&mut VucBridge>,
    ) -> io::Result<()> {
        let mut buf = [0; 4096];
        for _ in 0..64 {
            match stream.read(&mut buf) {
                Ok(0) => return Err(ErrorKind::UnexpectedEof.into()),
                Ok(n) => self.feed(engine, &buf[..n])?,
                Err(e) if e.kind() == ErrorKind::WouldBlock => break,
                Err(e) if e.kind() == ErrorKind::Interrupted => continue,
                Err(e) => return Err(e),
            }
        }
        self.flush_with(engine, stream, vuc)
    }

}

pub struct Server {
    listener: TcpListener,
    pub port: u16,
    peer: Option<(TcpStream, Session)>,
    vuc: Option<VucBridge>,
    vuc_paths: (Option<PathBuf>, Option<PathBuf>),
}

impl Server {
    pub fn bind(port: u16) -> io::Result<Self> {
        let listener = TcpListener::bind((Ipv4Addr::LOCALHOST, port))?;
        listener.set_nonblocking(true)?;
        Ok(Self {
            port: listener.local_addr()?.port(),
            listener,
            peer: None,
            vuc: None,
            vuc_paths: (None, None),
        })
    }

    pub fn status(&self) -> &'static str {
        match &self.peer {
            None => "Listening",
            Some((_, s)) if s.ready => "Ready",
            _ => "Waiting for READY",
        }
    }

    /// Attach or refresh the VUC inject queue and guest TX capture paths.
    pub fn configure_vuc(&mut self, paths: &Paths) {
        let wanted = (paths.queue.clone(), paths.tx.clone());
        if self.vuc_paths == wanted {
            return;
        }
        self.vuc_paths = wanted;
        self.vuc = VucBridge::from_paths(paths);
    }

    #[cfg(test)]
    pub fn set_vuc_paths(&mut self, queue: Option<PathBuf>, tx_capture: Option<PathBuf>) {
        let paths = Paths {
            queue,
            tx: tx_capture,
            ..Paths::default()
        };
        self.configure_vuc(&paths);
    }

    pub fn vuc_error(&self) -> Option<&str> {
        self.vuc.as_ref().and_then(|v| v.error.as_deref())
    }

    pub fn inject(&mut self, line: &str) -> Result<(), &'static str> {
        let packet = parse_inject_line(line)?;
        if let Some((_, session)) = self.peer.as_mut().filter(|(_, s)| s.ready) {
            if session.manual.len() >= 256 {
                return Err("Send queue full");
            }
            session.manual.push_back(packet);
            return Ok(());
        }
        if let Some(vuc) = self.vuc.as_mut() {
            if vuc.has_queue() {
                return vuc.inject_line(line);
            }
        }
        Err("Waiting for READY")
    }

    pub fn poll(&mut self, engine: &mut BsiEngine) -> io::Result<()> {
        if self.peer.is_none() {
            match self.listener.accept() {
                Ok((stream, _)) => {
                    stream.set_nonblocking(true)?;
                    stream.set_nodelay(true)?;
                    self.peer = Some((stream, Session::default()));
                }
                Err(e) if e.kind() == ErrorKind::WouldBlock => {}
                Err(e) => return Err(e),
            }
        }
        let Server {
            peer, vuc, ..
        } = self;
        let (outcome, peer_ready) = match peer.as_mut() {
            Some((stream, session)) => {
                let outcome = session.poll_with(engine, stream, vuc.as_mut());
                (Some(outcome), session.ready)
            }
            None => (None, false),
        };
        if let Some(vuc) = vuc.as_mut() {
            vuc.poll_tx(engine);
            if !peer_ready {
                let _ = vuc.flush(engine);
            }
        }
        match outcome {
            None => Ok(()),
            Some(Ok(())) => Ok(()),
            Some(Err(e)) if matches!(e.kind(), ErrorKind::WouldBlock | ErrorKind::Interrupted) => {
                Ok(())
            }
            Some(Err(e)) => {
                *peer = None;
                Err(e)
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::vuc::Ignition;

    #[test]
    fn embedded_profile_and_ignition() {
        let p = profile();
        assert_eq!(p.len(), 71);
        assert_eq!(p[&0xb6].period, Duration::from_millis(100));
        assert_eq!(p[&0x3b6].period, Duration::from_secs(1));
        let mut e = BsiEngine::default();
        for (ignition, status, exterior, raw) in [
            (Ignition::Off, 0, -40, 0),
            (Ignition::On, 8, 15, 110),
            (Ignition::Run, 14, 85, 250),
        ] {
            e.set_state(Bsi {
                ignition,
                exterior,
                centre: 7,
                ..Bsi::default()
            });
            assert_eq!(e.frames[&0xf6].data, [status, 128, 3, 148, 71, 0, raw, 16]);
            assert_eq!(e.frames[&0x2ad].data, [28, 0, 0, 0, 0, 200, 0, 3]);
        }
    }

    #[test]
    fn buttons_rise_once_and_max_restores() {
        let mut e = BsiEngine::default();
        for (key, temps) in [
            (128, [12, 11]),
            (64, [11, 11]),
            (32, [11, 12]),
            (16, [11, 11]),
        ] {
            for _ in 0..2 {
                e.receive(0x364, [key, 0, 0, 0, 0, 0, 0, 0]);
            }
            assert_eq!(e.frames[&0x350].data[3..5], temps);
            e.receive(0x364, [0; 8]);
        }
        let max = [0, 0, 64, 0, 0, 0, 0, 0];
        e.receive(0x364, max);
        assert_eq!(e.frames[&0x350].data[3..5], [128, 0]);
        e.receive(0x364, [0; 8]);
        e.receive(0x364, max);
        assert_eq!(e.frames[&0x350].data[3..5], [11, 11]);
    }

    #[test]
    fn climate_outlets_fan_off_wake_and_auto() {
        let mut e = BsiEngine::default();
        e.receive(0x364, [9, 0x70, 0, 0, 0, 0, 0, 0]);
        assert_eq!(e.frames[&0x350].data, [1, 0, 0, 75, 11, 0xb4, 0x33, 0]);
        e.receive(0x364, [0, 0, 0, 0, 1, 0, 0, 0]);
        assert_eq!(e.state.fan, 1);
        e.receive(0x364, [128, 0, 0, 0, 0, 0, 0, 0]);
        assert_eq!((e.state.fan, e.state.temp[0]), (4, 11));
        e.receive(0x364, [0, 4, 0, 0, 0, 0, 0, 0]);
        assert_eq!((e.state.fan, e.state.direction), (0, [0, 0]));
    }

    #[test]
    fn personalization_groups_are_independent() {
        let mut e = BsiEngine::default();
        let initial = e.frames[&0x260].data;
        e.receive(0x15b, [0; 8]);
        assert_eq!(e.frames[&0x260].data, initial);
        e.receive(0x15b, [0x97, 0x80, 1, 2, 3, 4, 5, 6]);
        assert_eq!(
            e.frames[&0x260].data,
            [0x97, 0xb4, 0x85, 0xaa, 64, 0xd0, 0x52, 4]
        );
        e.receive(0x15b, [0, 0x0d, 1, 2, 3, 4, 5, 6]);
        assert_eq!(e.frames[&0x260].data, [0x97, 0x8d, 1, 2, 3, 4, 5, 6]);
    }

    #[test]
    fn led_edges_and_trips_survive_climate_changes() {
        let mut e = BsiEngine::default();
        e.receive(0x1a9, [0; 8]);
        let keys = [7, 0, 0, 0x3c, 0, 0, 128, 0];
        for _ in 0..2 {
            e.receive(0x1a9, keys);
        }
        e.set_state(e.state);
        assert_eq!(e.frames[&0x227].data, [64, 16, 16, 36, 0, 0, 0, 0]);
        for id in [0x261, 0x2a1] {
            assert_eq!(e.frames[&id].data, [0; 8]);
        }
        e.receive(0x1a9, [0; 8]);
        e.receive(0x1a9, keys);
        assert_eq!(e.frames[&0x227].data, [0, 0, 17, 16, 0, 0, 0, 0]);
    }

    #[test]
    fn mirrors_copy_changed_fields_and_clock_syncs() {
        let mut e = BsiEngine::default();
        for (id, dest) in [(0x19b, 0x267), (0x1db, 0x2a7)] {
            e.receive(id, [0; 8]);
            assert_eq!(e.frames[&dest].data[0], 50);
            e.receive(id, [44, 0, 0, 0, 0, 0, 127, 255]);
            assert_eq!(e.frames[&dest].data, [44, 70, 80, 90, 110, 130, 128, 0]);
        }
        e.receive(0x21b, [0; 8]);
        e.receive(0x21b, [255, 255, 32, 255, 255, 255, 255, 255]);
        assert_eq!(e.frames[&0x220].data, [0, 255, 160, 0, 0, 32, 0, 16]);
        e.receive(0x39b, [0; 8]);
        e.receive(0x39b, [26, 12, 28, 15, 37, 0, 0, 0]);
        assert_eq!(e.frames[&0x276].data, [26, 12, 28, 15, 37, 0, 0, 0]);
        e.clock_offset += 60;
        e.tick();
        assert_eq!(e.frames[&0x276].data[4], 38);
    }

    #[test]
    fn queue_adapter_and_invalid_frames() {
        let p = frame_packet(0x7ff, &[1, 2]).unwrap();
        let q = bridge_to_queue(&p).unwrap();
        assert_eq!(q, [1, 66, 1, 7, 255, 2, 1, 2]);
        assert_eq!(queue_to_bridge(&q), Some(p.as_slice()));
        assert!(queue_to_bridge(&p).is_none());
        assert!(frame_packet(2048, &[]).is_none());
        assert!(frame_packet(0, &[0; 9]).is_none());
        assert!(bridge_to_queue(&p[..6]).is_none());
        assert!(parse_frame(&[66, 2, 8, 0, 0]).is_none());
        assert!(hex_data("f").is_none());
        assert!(hex_data("aaé").is_none());
    }

    fn record(p: &[u8]) -> Vec<u8> {
        [&(p.len() as u16).to_be_bytes()[..], p].concat()
    }

    #[test]
    fn fragmented_ready_and_shutdown() {
        let mut s = Session::default();
        let mut e = BsiEngine::default();
        assert!(s.feed(&mut e, &[0, 14]).is_err());
        let mut s = Session::default();
        for byte in record(READY) {
            s.feed(&mut e, &[byte]).unwrap();
        }
        assert!(s.ready && s.ack);
        s.feed(&mut e, &[0, 3, 66, 15, 0, 0, 2, 66, 13]).unwrap();
        assert!(!s.ready && !s.ack);
        let mut output = vec![];
        s.flush(&mut e, &mut output).unwrap();
        assert!(output.is_empty());
    }

    #[test]
    fn partial_write_survives_ready_and_paces_from_completion() {
        let mut s = Session::default();
        let mut e = BsiEngine::default();
        let packet = frame_packet(0x350, &[1; 8]).unwrap();
        let mut prefix = [0; 3];
        s.start(&mut &mut prefix[..], &packet).unwrap();
        struct Blocked;
        impl Write for Blocked {
            fn write(&mut self, _: &[u8]) -> io::Result<usize> {
                Err(ErrorKind::WouldBlock.into())
            }
            fn flush(&mut self) -> io::Result<()> {
                Ok(())
            }
        }
        assert_eq!(
            s.finish(&mut e, &mut Blocked).unwrap_err().kind(),
            ErrorKind::WouldBlock
        );
        assert!(s.last.is_empty());
        s.feed(&mut e, &record(READY)).unwrap();
        let mut out = prefix.to_vec();
        s.finish(&mut e, &mut out).unwrap();
        assert_eq!(out, record(&packet));
        let t = s.last[&0x350];
        assert!(!s.eligible(0x350, t + Duration::from_millis(19)));
        assert!(s.eligible(0x350, t + Duration::from_millis(20)));
        assert!(s.eligible(0x351, t));
        assert!(s.flush(&mut e, &mut Blocked).is_err());
        assert!(s.ready && s.ack);
    }

    #[test]
    fn reconnect_requires_fresh_ready_and_resets_edges() {
        let mut server = Server::bind(0).unwrap();
        let mut e = BsiEngine::default();
        for expected in [12, 13] {
            let mut client = TcpStream::connect((Ipv4Addr::LOCALHOST, server.port)).unwrap();
            let deadline = Instant::now() + Duration::from_secs(2);
            while server.peer.is_none() {
                server.poll(&mut e).unwrap();
                assert!(Instant::now() < deadline);
            }
            assert!(server.inject("123:00").is_err());
            let mut input = record(READY);
            input.extend(record(
                &frame_packet(0x364, &[128, 0, 0, 0, 0, 0, 0, 0]).unwrap(),
            ));
            client.write_all(&input).unwrap();
            while e.state.temp[0] != expected {
                server.poll(&mut e).unwrap();
                assert!(Instant::now() < deadline);
            }
            drop(client);
            while server.peer.is_some() {
                let _ = server.poll(&mut e);
                assert!(Instant::now() < deadline);
            }
        }
    }

    fn temp_paths(label: &str) -> (PathBuf, PathBuf, PathBuf) {
        let root = std::env::temp_dir().join(format!(
            "bsi-{label}-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(&root).unwrap();
        (root.clone(), root.join("queue.hex"), root.join("tx.hex"))
    }

    fn hex_of(bytes: &[u8]) -> String {
        bytes.iter().map(|b| format!("{b:02x}")).collect()
    }

    fn queue_can(path: &Path) -> Vec<(u16, Vec<u8>)> {
        fs::read_to_string(path)
            .unwrap_or_default()
            .lines()
            .filter(|line| !line.is_empty())
            .map(|line| {
                let bytes: Vec<u8> = (0..line.len())
                    .step_by(2)
                    .map(|i| u8::from_str_radix(&line[i..i + 2], 16).unwrap())
                    .collect();
                let (control, payload) = crate::vuc::decode_rtp_any(&bytes).unwrap();
                assert!(control < 32);
                let packet = payload.strip_prefix(&[1]).unwrap();
                let (id, data) = parse_frame(packet).unwrap();
                (id, data.to_vec())
            })
            .collect()
    }

    fn tx_capture_line(seq: u8, id: u16, data: &[u8]) -> String {
        let packet = frame_packet(id, data).unwrap();
        let payload = bridge_to_queue(&packet).unwrap();
        let frame = crate::vuc::record_frame(seq, 1, &payload, 1).unwrap();
        hex_of(&frame)
    }

    #[test]
    fn vuc_bridge_flushes_paced_channel1_frames_and_roundtrips_capture() {
        let (root, queue, tx) = temp_paths("bridge");
        let mut engine = BsiEngine::default();
        let far = Instant::now() + Duration::from_secs(3600);
        for frame in engine.frames.values_mut() {
            frame.due = far;
        }
        engine.set_state(Bsi {
            temp: [12, 11],
            ..engine.state
        });
        let mut bridge = VucBridge::new(Some(queue.clone()), Some(tx.clone()));
        assert!(bridge.has_queue() && bridge.has_tx());
        assert_eq!(bridge.queue_path(), Some(queue.as_path()));
        assert_eq!(bridge.tx_path(), Some(tx.as_path()));

        let sent = bridge.flush(&mut engine).unwrap();
        assert!(sent >= 1);
        let lines: Vec<_> = fs::read_to_string(&queue)
            .unwrap()
            .lines()
            .map(str::to_owned)
            .collect();
        assert_eq!(lines.len(), sent);
        // Whole-line framing parity with tools/native_vuc_rtp.py, starting at 0.
        assert!(lines[0].starts_with("aaaa00"));
        let decoded = queue_can(&queue);
        assert!(decoded.iter().any(|(id, data)| *id == 0x350 && data[3] & 0x1f == 12));
        // Same ID cannot be queued again inside GAP even if it is marked due.
        // Reset last_flush so the per-ID GAP (not the batch interval) is tested.
        engine.frames.get_mut(&0x350).unwrap().due = Instant::now();
        bridge.last_flush = None;
        assert_eq!(bridge.flush(&mut engine).unwrap(), 0);
        bridge.last.insert(0x350, Instant::now() - GAP);
        bridge.last_flush = None;
        assert_eq!(bridge.flush(&mut engine).unwrap(), 1);
        let lines: Vec<_> = fs::read_to_string(&queue).unwrap().lines().map(str::to_owned).collect();
        assert!(lines.last().unwrap().starts_with("aaaa"));

        // Guest TX capture feeds back into engine history and state, across a
        // partial trailing line that only completes on the next poll.
        let first = tx_capture_line(0, 0x364, &[128, 0, 0, 0, 0, 0, 0, 0]);
        fs::write(&tx, format!("{first}\n")).unwrap();
        assert_eq!(bridge.poll_tx(&mut engine), 1);
        assert_eq!(engine.state.temp[0], 13);
        assert!(engine.recent.iter().any(|line| line == "NAC  364:8000000000000000"));
        let second = tx_capture_line(1, 0x364, &[0; 8]);
        fs::write(&tx, format!("{first}\n{}", &second[..10])).unwrap();
        assert_eq!(bridge.poll_tx(&mut engine), 0);
        {
            let mut file = fs::OpenOptions::new().append(true).open(&tx).unwrap();
            file.write_all(format!("{}\n", &second[10..]).as_bytes()).unwrap();
        }
        assert_eq!(bridge.poll_tx(&mut engine), 1);

        // Manual injection encodes the same channel-1 framing and sequence.
        bridge.inject_line("701:dead").unwrap();
        let decoded = queue_can(&queue);
        assert_eq!(decoded.last().unwrap(), &(0x701, vec![0xde, 0xad]));
        assert!(bridge.inject_line("800:00").is_err());
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn vuc_bridge_flush_caps_batch_size_and_enforces_inter_batch_interval() {
        let (root, queue, _tx) = temp_paths("flush-cap");
        let mut engine = BsiEngine::default();
        // Mark every frame due now so a single flush would otherwise send all 71.
        let now = Instant::now();
        for frame in engine.frames.values_mut() {
            frame.due = now;
        }
        let mut bridge = VucBridge::new(Some(queue.clone()), None);

        // First flush: capped at MAX_FLUSH_FRAMES (4), not all 71 due frames.
        let sent = bridge.flush(&mut engine).unwrap();
        assert_eq!(sent, MAX_FLUSH_FRAMES);
        assert!(sent <= 4);
        let lines: Vec<_> = fs::read_to_string(&queue)
            .unwrap()
            .lines()
            .map(str::to_owned)
            .collect();
        assert_eq!(lines.len(), MAX_FLUSH_FRAMES);

        // Immediate second flush: blocked by FLUSH_INTERVAL, sends nothing.
        let sent2 = bridge.flush(&mut engine).unwrap();
        assert_eq!(sent2, 0);
        let lines: Vec<_> = fs::read_to_string(&queue)
            .unwrap()
            .lines()
            .map(str::to_owned)
            .collect();
        assert_eq!(lines.len(), MAX_FLUSH_FRAMES); // unchanged

        // After the interval elapses (simulated by rewinding last_flush),
        // the next batch of up to 4 frames goes out.
        bridge.last_flush = Some(Instant::now() - FLUSH_INTERVAL - Duration::from_millis(1));
        let sent3 = bridge.flush(&mut engine).unwrap();
        assert_eq!(sent3, MAX_FLUSH_FRAMES);
        let lines: Vec<_> = fs::read_to_string(&queue)
            .unwrap()
            .lines()
            .map(str::to_owned)
            .collect();
        assert_eq!(lines.len(), MAX_FLUSH_FRAMES * 2);

        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn server_injects_to_queue_and_tails_guest_tx_into_history() {
        let (root, queue, tx) = temp_paths("server");
        let mut server = Server::bind(0).unwrap();
        server.set_vuc_paths(Some(queue.clone()), Some(tx.clone()));
        let mut engine = BsiEngine::default();
        // No TCP peer is connected: manual injection uses the VUC queue.
        server.inject("701:dead").unwrap();
        assert!(server.inject("800:00").is_err());
        let decoded = queue_can(&queue);
        assert_eq!(decoded, vec![(0x701, vec![0xde, 0xad])]);

        let line = tx_capture_line(0, 0x364, &[128, 0, 0, 0, 0, 0, 0, 0]);
        fs::write(&tx, format!("{line}\n")).unwrap();
        server.poll(&mut engine).unwrap();
        assert_eq!(engine.state.temp[0], 12);
        assert!(engine.recent.iter().any(|line| line == "NAC  364:8000000000000000"));
        assert!(server.vuc_error().is_none());
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn server_mirrors_tcp_session_snapshot_and_manual_frames_to_queue() {
        let (root, queue, _tx) = temp_paths("mirror");
        let mut server = Server::bind(0).unwrap();
        server.set_vuc_paths(Some(queue.clone()), None);
        let mut engine = BsiEngine::default();
        let mut client = TcpStream::connect((Ipv4Addr::LOCALHOST, server.port)).unwrap();
        client
            .set_read_timeout(Some(Duration::from_secs(2)))
            .unwrap();
        client.write_all(&record(READY)).unwrap();
        let deadline = Instant::now() + Duration::from_secs(3);
        while server.status() != "Ready" {
            server.poll(&mut engine).unwrap();
            assert!(Instant::now() < deadline);
        }
        while queue_can(&queue).len() < engine.frames.len() {
            server.poll(&mut engine).unwrap();
            assert!(Instant::now() < deadline);
        }
        let mirrored = queue_can(&queue);
        assert!(mirrored.iter().any(|(id, data)| *id == 0x350 && data[3] & 0x1f == 11));
        assert!(mirrored.iter().any(|(id, _)| *id == 0xf6));

        server.inject("701:dead").unwrap();
        while !queue_can(&queue).contains(&(0x701, vec![0xde, 0xad])) {
            server.poll(&mut engine).unwrap();
            assert!(Instant::now() < deadline);
        }
        // Drain the client so the server's writes cannot back up.
        let mut buf = [0; 4096];
        client
            .set_read_timeout(Some(Duration::from_millis(10)))
            .unwrap();
        while client.read(&mut buf).is_ok() {}
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn tx_capture_handles_malformed_and_rotated_files() {
        let (root, _queue, tx) = temp_paths("tail");
        let mut tail = TxCapture::new(&tx);
        assert_eq!(tail.path(), tx.as_path());
        let line = tx_capture_line(0, 0x350, &[1, 2]);
        // Incomplete, malformed and admin/other-channel lines are ignored.
        let bad = format!("zz\n{}\n", hex_of(&crate::vuc::rtp_frame(0x60, b"", 1).unwrap()));
        let frames = tail.feed(format!("{bad}{line}\n").as_bytes());
        assert_eq!(frames, vec![(0x350, vec![1, 2])]);
        assert!(tail.feed(format!("{line}\n").as_bytes()).len() == 1);
        fs::write(&tx, format!("{line}\n")).unwrap();
        assert_eq!(tail.poll(), vec![(0x350, vec![1, 2])]);
        // Truncating/rewriting the capture restarts from offset zero.
        let shorter = tx_capture_line(1, 0x701, &[0xde, 0xad]);
        fs::write(&tx, format!("{shorter}\n")).unwrap();
        assert_eq!(tail.poll(), vec![(0x701, vec![0xde, 0xad])]);
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn localhost_round_trip_snapshot_feedback_and_manual_send() {
        let mut server = Server::bind(0).unwrap();
        let mut e = BsiEngine::default();
        let mut client = TcpStream::connect((Ipv4Addr::LOCALHOST, server.port)).unwrap();
        client
            .set_read_timeout(Some(Duration::from_secs(2)))
            .unwrap();
        client.write_all(&record(READY)).unwrap();
        let deadline = Instant::now() + Duration::from_secs(3);
        while server.status() != "Ready" {
            server.poll(&mut e).unwrap();
            assert!(Instant::now() < deadline);
        }
        let mut read = || {
            let mut size = [0; 2];
            client.read_exact(&mut size).unwrap();
            let mut p = vec![0; u16::from_be_bytes(size) as usize];
            client.read_exact(&mut p).unwrap();
            p
        };
        assert_eq!(read(), CATALOGUE);
        for (&id, f) in &e.frames {
            assert_eq!(read(), frame_packet(id, &f.data).unwrap());
        }
        let mut key = frame_packet(0x364, &[128, 0, 0, 0, 0, 0, 0, 0]).unwrap();
        key[1] = 2;
        client.write_all(&record(&key)).unwrap();
        assert!(server.inject("800:00").is_err());
        server.inject("701:dead").unwrap();
        let mut response = Vec::new();
        let mut buf = [0; 4096];
        client.set_nonblocking(true).unwrap();
        let expected = record(&frame_packet(0x350, &[1, 0, 0, 12, 11, 16, 0, 0]).unwrap());
        while !response.windows(expected.len()).any(|p| p == expected) {
            assert!(Instant::now() < deadline);
            server.poll(&mut e).unwrap();
            match client.read(&mut buf) {
                Ok(n) => response.extend_from_slice(&buf[..n]),
                Err(err) if err.kind() == ErrorKind::WouldBlock => {
                    std::thread::sleep(Duration::from_millis(1))
                }
                Err(err) => panic!("{err}"),
            }
        }
        assert!(response.starts_with(&record(&frame_packet(0x701, &[222, 173]).unwrap())));
        assert!(e.recent.iter().any(|line| line.starts_with("NAC  364:")));
    }

    #[test]
    fn vuc_strict_mode_drops_disallowed_tx_and_permissive_passes() {
        let mut e = BsiEngine::default();
        assert!(e.vuc_strict);
        assert!(e.handle_guest_tx(0x364, &[0; 8]));
        assert_eq!(e.vuc_refused_count, 0);

        // 0x268 and VuC-owned 0x3F1 are refused in strict mode.
        assert!(!e.handle_guest_tx(0x268, &[1; 8]));
        assert_eq!(e.vuc_refused_count, 1);
        assert_eq!(e.vuc_last_refused.as_deref(), Some("0x268"));
        assert!(e.recent.iter().any(|l| l.starts_with("REF  268:")));

        // Permissive mode lets it through while still counting/flagging it.
        e.vuc_strict = false;
        assert!(e.handle_guest_tx(0x3F1, &[2; 8]));
        assert_eq!(e.vuc_refused_count, 2);
        assert_eq!(e.vuc_last_refused.as_deref(), Some("0x3F1"));
        assert!(e.recent.iter().any(|l| l.starts_with("OPN  3F1:")));
    }
}
