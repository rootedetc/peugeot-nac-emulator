// SPDX-License-Identifier: GPL-3.0-or-later
//! Native queue writer. Wire profiles from tools/native_vuc_rtp.py and
//! DrumSlayers' cockpit/{keys,can_bridge,car/bsi}.py.
use std::{
    fmt::Write as _,
    fs::{self, OpenOptions},
    io::{self, Write},
    path::{Path, PathBuf},
};

#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Paths {
    pub home: Option<PathBuf>,
    pub queue: Option<PathBuf>,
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
        // QEMU restamps the sequence and checksum. Each batch uses one channel.
        let mut batch = String::new();
        for (seq, payload) in payloads.iter().enumerate() {
            let size = payload.len() as u8;
            let seq = seq as u8 & 31;
            let mut check = seq ^ size;
            write!(batch, "aaaa{seq:02x}{size:02x}").unwrap();
            for byte in *payload {
                check ^= byte;
                write!(batch, "{byte:02x}").unwrap();
            }
            writeln!(batch, "{check:02x}").unwrap();
        }
        let mut queue = OpenOptions::new().append(true).create(true).open(path)?;
        queue.try_lock()?;
        queue.write_all(batch.as_bytes())
    }

    pub fn event(&self, key: Key, phase: Phase) -> io::Result<()> {
        let frames: Vec<_> = key
            .codes(phase)
            .iter()
            .map(|&code| [5, 1, key as u8, code])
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
        assert_eq!(p.home.unwrap(), Path::new("/tmp/My VM/home.count"));
        assert_eq!(p.queue.unwrap(), Path::new("/tmp/My VM/inject.hex"));
    }

    #[test]
    fn home_and_locked_rtp_appends() {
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
