// SPDX-License-Identifier: GPL-3.0-or-later
//! Native 508 II feedback and VuC stream transport. See cockpit/car/{bsi,vehicle}.py.
use crate::vuc::{Ac, Bsi};
use std::collections::{BTreeMap, HashMap, VecDeque};
use std::io::{self, ErrorKind, Read, Write};
use std::net::{Ipv4Addr, TcpListener, TcpStream};
use std::time::{Duration, Instant};

const PROFILE: &str = include_str!("../../cockpit/car/profile.txt");
const GAP: Duration = Duration::from_millis(20);
const READY: &[u8] = &[0x42, 0, 0, 0, 0, 1];
const CATALOGUE: &[u8] = &[0x42, 14, 0];
type Data = [u8; 8];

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
    pub cluster: crate::cluster::ClusterState,
    frames: BTreeMap<u16, Frame>,
    seen: HashMap<u16, Data>,
    before_off: u8,
    clock_offset: libc::time_t,
    last_second: Option<libc::time_t>,
    pub recent: VecDeque<String>,
}

impl Default for BsiEngine {
    fn default() -> Self {
        let mut engine = Self {
            state: Bsi::default(),
            cluster: Default::default(),
            frames: profile(),
            seen: HashMap::new(),
            before_off: 0,
            clock_offset: 0,
            last_second: None,
            recent: VecDeque::new(),
        };
        engine.set_state(engine.state);
        engine.tick();
        for (id, frame) in &engine.frames {
            engine.cluster.decode(*id, &frame.data);
        }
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
            self.cluster.decode(id, &self.frames[&id].data);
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
                    engine.cluster.decode(id, data);
                    engine.log("NAC", id, data);
                    if let Ok(d) = data.try_into() {
                        engine.receive(id, d);
                    }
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
    fn finish(&mut self, engine: &mut BsiEngine, writer: &mut impl Write) -> io::Result<()> {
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
        }
        Ok(())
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

    fn flush(&mut self, engine: &mut BsiEngine, writer: &mut impl Write) -> io::Result<()> {
        self.finish(engine, writer)?;
        if !self.ready {
            return Ok(());
        }
        if self.ack {
            self.start(writer, CATALOGUE)?;
            self.ack = false;
            self.finish(engine, writer)?;
        }
        engine.tick();
        let now = Instant::now();
        let mut i = 0;
        while i < self.manual.len() {
            // Visit in FIFO order, skipping paced IDs without blocking others.
            let packet = &self.manual[i];
            let (id, _) = parse_frame(packet).unwrap();
            if self.eligible(id, now) {
                let packet = packet.clone();
                self.start(writer, &packet)?;
                engine.cluster.decode(id, parse_frame(&packet).unwrap().1);
                self.manual.remove(i);
                self.finish(engine, writer)?;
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
            self.finish(engine, writer)?;
        }
        Ok(())
    }

    fn poll(&mut self, engine: &mut BsiEngine, stream: &mut TcpStream) -> io::Result<()> {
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
        self.flush(engine, stream)
    }
}

pub struct Server {
    listener: TcpListener,
    pub port: u16,
    peer: Option<(TcpStream, Session)>,
}

impl Server {
    pub fn bind(port: u16) -> io::Result<Self> {
        let listener = TcpListener::bind((Ipv4Addr::LOCALHOST, port))?;
        listener.set_nonblocking(true)?;
        Ok(Self {
            port: listener.local_addr()?.port(),
            listener,
            peer: None,
        })
    }

    pub fn status(&self) -> &'static str {
        match &self.peer {
            None => "Listening",
            Some((_, s)) if s.ready => "Ready",
            _ => "Waiting for READY",
        }
    }

    pub fn inject(&mut self, line: &str) -> Result<(), &'static str> {
        let invalid = "Expected 000–7FF:hexdata (0–8 bytes)";
        let (id, hex) = line.trim().split_once(':').ok_or(invalid)?;
        let id = u16::from_str_radix(id.trim_start_matches("0x"), 16).map_err(|_| invalid)?;
        let packet = frame_packet(id, &hex_data(hex).ok_or(invalid)?).ok_or(invalid)?;
        let (_, session) = self
            .peer
            .as_mut()
            .filter(|(_, s)| s.ready)
            .ok_or("Waiting for READY")?;
        if session.manual.len() >= 256 {
            return Err("Send queue full");
        }
        session.manual.push_back(packet);
        Ok(())
    }

    pub fn poll(&mut self, engine: &mut BsiEngine) -> io::Result<()> {
        if self.peer.is_none() {
            match self.listener.accept() {
                Ok((stream, _)) => {
                    stream.set_nonblocking(true)?;
                    stream.set_nodelay(true)?;
                    self.peer = Some((stream, Session::default()));
                }
                Err(e) if e.kind() == ErrorKind::WouldBlock => return Ok(()),
                Err(e) => return Err(e),
            }
        }
        let (stream, session) = self.peer.as_mut().unwrap();
        match session.poll(engine, stream) {
            Err(e) if matches!(e.kind(), ErrorKind::WouldBlock | ErrorKind::Interrupted) => Ok(()),
            Err(e) => {
                self.peer = None;
                Err(e)
            }
            Ok(()) => Ok(()),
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
    fn cluster_tracks_guest_and_manual_frames_across_periodic_output() {
        let mut session = Session::default();
        let mut engine = BsiEngine::default();
        session.feed(&mut engine, &record(READY)).unwrap();
        let mut expected = engine.cluster.clone();
        let motion = [0x19, 0, 0x13, 0x88, 0, 0, 0, 0];
        let lamps = [0x42, 0, 0, 0, 0, 0, 0, 0];
        session
            .feed(&mut engine, &record(&frame_packet(0xb6, &motion).unwrap()))
            .unwrap();
        expected.decode(0xb6, &motion);
        assert_eq!(engine.cluster, expected);
        session
            .manual
            .push_back(frame_packet(0x128, &lamps).unwrap());
        session.flush(&mut engine, &mut Vec::new()).unwrap();
        expected.decode(0x128, &lamps);
        assert_eq!(engine.cluster, expected);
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
}
