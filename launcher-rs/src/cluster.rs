// SPDX-License-Identifier: GPL-3.0-or-later
//! Peugeot 208 display. Signal positions follow cockpit/can-table.txt.
use super::*;

const GEARS: [&str; 10] = ["P", "R", "N", "D", "1", "2", "3", "4", "5", "6"];
const GREEN: u32 = 0x80bb92;
const AMBER: u32 = 0xd5a561;
const RED: u32 = 0xdc6262;

#[derive(Default, Clone, Debug, PartialEq)]
pub struct ClusterState {
    speed_kmh: u16,
    rpm: u16,
    gear: usize,
    reverse: bool,
    fuel_pct: Option<u8>,
    coolant_c: Option<i16>,
    ext_temp_c: Option<f32>,
    ignition: Option<vuc::Ignition>,
    left_blink: bool,
    right_blink: bool,
    headlights: bool,
    doors_open: bool,
    range_km: Option<u16>,
    media_title: Option<String>,
    nav_hint: Option<String>,
    climate: Option<&'static str>,
    low_fuel: bool,
    coolant_alert: bool,
    battery_fault: bool,
    brake_fault: bool,
}

impl ClusterState {
    pub fn decode(&mut self, id: u16, bytes: &[u8]) {
        use vuc::Ignition::*;
        let Ok(d) = <&[u8; 8]>::try_from(bytes) else {
            return;
        };
        let word = |i: usize| u16::from_be_bytes([d[i], d[i + 1]]);
        match id {
            0xf6 => {
                self.ignition = match d[0] & 0x1f {
                    0 => Some(Off),
                    8 => Some(On),
                    14 => Some(Run),
                    _ => None,
                };
                self.coolant_c = (d[1] != 255).then_some(d[1] as i16 - 40);
                self.ext_temp_c = (d[6] != 255).then_some(d[6] as f32 / 2. - 40.);
                self.reverse = d[7] & 128 != 0;
            }
            0xb6 => {
                if word(0) != u16::MAX {
                    self.rpm = word(0) / 8;
                }
                if word(2) != u16::MAX {
                    self.speed_kmh = word(2) / 100;
                }
            }
            0x128 => {
                self.left_blink = d[0] & 2 != 0;
                self.right_blink = d[0] & 4 != 0;
                self.headlights = d[0] & 0x60 != 0;
                // Display convention for injected frames, position in the high nibble.
                self.gear = match d[1] >> 4 {
                    n @ 1..=6 => n as usize + 3,
                    7 => 1,
                    8 => 2,
                    9 => 3,
                    _ => 0,
                };
                self.low_fuel = d[5] & 128 != 0 || d[7] & 8 != 0;
            }
            0x168 => {
                self.coolant_alert = d[0] & 32 != 0;
                self.battery_fault = d[2] & 2 != 0;
                self.brake_fault = d[6] & 1 != 0;
            }
            0x161 => self.fuel_pct = (d[3] <= 100).then_some(d[3]),
            0x221 => self.range_km = (d[0] & 64 == 0 && word(3) != u16::MAX).then_some(word(3)),
            0x236 => self.doors_open = d[5] & 64 != 0,
            0x350 => {
                self.climate = match (d[5] & 15, d[0] & 12) {
                    (1, _) | (_, 8) => Some("A/C off"),
                    (_, 4) => Some("Demist"),
                    (_, 0) => Some("A/C on"),
                    _ => None,
                }
            }
            _ => {}
        }
    }
}

#[derive(Default)]
pub struct Demo {
    speed: Option<u16>,
    gear: Option<usize>,
    fuel: Option<u8>,
}

impl Demo {
    fn display(&self, live: &ClusterState) -> ClusterState {
        let mut s = live.clone();
        if let Some(speed) = self.speed {
            s.speed_kmh = speed;
            s.rpm = 800 + speed * 25;
        }
        if let Some(gear) = self.gear {
            s.gear = gear;
            s.reverse = false;
        }
        if let Some(fuel) = self.fuel {
            s.fuel_pct = Some(fuel);
            s.low_fuel = fuel <= 10;
            // Scale the profile's range, falling back to an illustrative 700 km tank.
            let estimate = match (live.range_km, live.fuel_pct) {
                (Some(range), Some(pct @ 1..)) => range as u32 * fuel as u32 / pct as u32,
                _ => 7 * fuel as u32,
            };
            s.range_km = Some(estimate.min(u16::MAX as u32) as u16);
        }
        s
    }
}

fn row() -> Div {
    div()
        .flex()
        .items_center()
        .justify_between()
        .w_full()
        .flex_shrink_0()
}

fn label(value: impl Into<gpui::SharedString>, color: u32) -> Div {
    div().text_color(rgb(color)).child(value.into())
}

fn gauge(title: &'static str, value: String, fraction: f32, color: u32, detail: String) -> Div {
    div()
        .flex()
        .flex_col()
        .gap_2()
        .w(px(130.))
        .child(label(title, MUTED))
        .child(label(value, TEXT).text_size(px(24.)))
        .child(row().children((0..16).map(|i| {
            div()
                .w(px(6.))
                .h(px(18.))
                .rounded(px(1.))
                .bg(rgb(if (i as f32) < fraction * 16. {
                    color
                } else {
                    LINE
                }))
        })))
        .child(label(detail, MUTED))
}

pub fn view(live: &ClusterState, demo: &Demo, cx: &mut Context<NacLauncher>) -> Div {
    use vuc::Ignition::*;
    let s = demo.display(live);
    let gear = if s.reverse { 1 } else { s.gear };
    let fuel = s.fuel_pct.unwrap_or(0);
    let low = s.low_fuel || s.fuel_pct.is_some_and(|p| p <= 10);
    let hot = s.coolant_alert || s.coolant_c.is_some_and(|c| c >= 110);
    let status = match s.ignition {
        Some(Off) => "Off",
        Some(On) => "Ignition",
        Some(Run) => "Running",
        None => "—",
    };
    let indicator = |on| if on { GREEN } else { MUTED };
    let strip = row()
        .child(label(status, indicator(s.ignition == Some(Run))))
        .child(label(
            s.ext_temp_c.map_or("— °C".into(), |t| format!("{t} °C")),
            TEXT,
        ))
        .child(label("←", indicator(s.left_blink)).text_size(px(20.)))
        .child(label("Lights", indicator(s.headlights)))
        .child(label("→", indicator(s.right_blink)).text_size(px(20.)))
        .child(label(s.climate.unwrap_or("A/C —"), TEXT));
    let center = div()
        .flex()
        .flex_col()
        .items_center()
        .child(
            label(GEARS[gear], TEXT)
                .text_size(px(24.))
                .font_weight(FontWeight::MEDIUM),
        )
        .child(
            label(s.speed_kmh.to_string(), TEXT)
                .text_size(px(82.))
                .line_height(px(92.))
                .font_weight(FontWeight::MEDIUM),
        )
        .child(label("km/h", MUTED));
    let instruments = row()
        .py_4()
        .child(gauge(
            "RPM",
            s.rpm.to_string(),
            s.rpm as f32 / 8000.,
            if s.rpm >= 6500 { RED } else { TEXT },
            s.coolant_c
                .map_or("Coolant —".into(), |t| format!("Coolant  {t} °C")),
        ))
        .child(center)
        .child(gauge(
            "Fuel",
            s.fuel_pct.map_or("—".into(), |p| format!("{p}%")),
            fuel as f32 / 100.,
            if low { AMBER } else { TEXT },
            s.range_km
                .map_or("Range —".into(), |r| format!("Range  {r} km")),
        ));
    let warnings = [
        (s.doors_open, "Door open", AMBER),
        (hot, "Coolant", RED),
        (low, "Low fuel", AMBER),
        (s.battery_fault, "Battery", RED),
        (s.brake_fault, "Brake assist", RED),
    ];
    let mut display = div()
        .flex()
        .flex_col()
        .flex_shrink_0()
        .bg(rgb(SURFACE))
        .rounded(px(10.))
        .p_4()
        .child(strip.border_b_1().border_color(rgb(LINE)).pb_2())
        .child(instruments)
        .child(
            row().children(
                warnings
                    .into_iter()
                    .filter(|w| w.0)
                    .map(|(_, text, color)| label(text, color)),
            ),
        );
    for text in [s.nav_hint, s.media_title].into_iter().flatten() {
        display = display.child(label(text, TEXT).truncate());
    }
    let adjust = |cx: &mut Context<NacLauncher>, id, title, delta: i16, speed: bool| {
        let current_speed = s.speed_kmh;
        button(id, title).on_click(cx.listener(move |this, _, _, cx| {
            let demo = &mut this.controls.demo;
            if speed {
                demo.speed = Some(current_speed.saturating_add_signed(delta).min(240));
            } else {
                demo.fuel = Some(fuel.saturating_add_signed(delta as i8).min(100));
            }
            cx.notify();
        }))
    };
    div()
        .flex()
        .flex_col()
        .flex_shrink_0()
        .gap_3()
        .pt_2()
        .child(row().child("Peugeot 208").child(label(
            if demo.speed.is_some() || demo.gear.is_some() || demo.fuel.is_some() {
                "Local demo"
            } else {
                "BSI / CAN"
            },
            MUTED,
        )))
        .child(display)
        .child(
            row()
                .child(adjust(cx, "speed-down", "−", -10, true))
                .child("Speed")
                .child(adjust(cx, "speed-up", "+", 10, true))
                .child(button("cycle-gear", "Gear  ›").on_click(cx.listener(
                    move |this, _, _, cx| {
                        this.controls.demo.gear = Some((gear + 1) % GEARS.len());
                        cx.notify();
                    },
                )))
                .child(adjust(cx, "fuel-down", "−", -5, false))
                .child("Fuel")
                .child(adjust(cx, "fuel-up", "+", 5, false))
                .child(
                    button("reset-demo", "Reset").on_click(cx.listener(|this, _, _, cx| {
                        this.controls.demo = Demo::default();
                        cx.notify();
                    })),
                ),
        )
        .child(label(
            "Demo changes stay on this display. Reset returns to BSI / CAN.",
            MUTED,
        ))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn baseline_and_bsi_changes() {
        let mut engine = bsi::BsiEngine::default();
        let s = &engine.cluster;
        assert_eq!((s.rpm, s.speed_kmh, s.coolant_c), (800, 0, Some(88)));
        assert_eq!((s.fuel_pct, s.range_km), (Some(62), Some(540)));
        let mut state = engine.state;
        state.exterior = -7;
        state.ignition = vuc::Ignition::On;
        state.ac = vuc::Ac::Off;
        engine.set_state(state);
        assert_eq!(engine.cluster.ext_temp_c, Some(-7.));
        assert_eq!(engine.cluster.ignition, Some(vuc::Ignition::On));
        assert_eq!(engine.cluster.climate, Some("A/C off"));
    }

    #[test]
    fn motion_lamps_and_alerts() {
        let mut s = ClusterState::default();
        s.decode(0xb6, &[0x3e, 0x80, 0x23, 0x28, 0, 0, 0, 0]);
        assert_eq!((s.rpm, s.speed_kmh), (2000, 90));
        s.decode(0x128, &[0x42, 0x40, 0, 0, 0, 128, 0, 0]);
        assert!(s.left_blink && !s.right_blink && s.headlights && s.low_fuel);
        assert_eq!(GEARS[s.gear], "4");
        s.decode(0x168, &[32, 0, 2, 0, 0, 0, 1, 0]);
        s.decode(0x236, &[0, 0, 0, 0, 0, 64, 0, 0]);
        assert!(s.coolant_alert && s.battery_fault && s.brake_fault && s.doors_open);
        s.decode(0x128, &[4, 0, 0, 0, 0, 0, 0, 0]);
        assert!(s.right_blink && !s.left_blink && !s.headlights && !s.low_fuel);
    }

    #[test]
    fn invalid_and_short_frames_are_safe() {
        let mut s = ClusterState::default();
        for id in [0xf6, 0xb6, 0x128, 0x168, 0x350, 0x161, 0x221, 0x236] {
            s.decode(id, &[255; 7]);
        }
        for id in [0x777, 0xb6, 0x161, 0x221] {
            s.decode(id, &[255; 8]);
        }
        assert_eq!(s, ClusterState::default());
    }

    #[test]
    fn demo_overrides_only_selected_readouts() {
        let live = bsi::BsiEngine::default().cluster;
        let demo = Demo {
            speed: Some(100),
            gear: Some(3),
            fuel: Some(31),
        };
        let s = demo.display(&live);
        assert_eq!(
            (s.speed_kmh, GEARS[s.gear], s.range_km),
            (100, "D", Some(270))
        );
        assert_eq!(s.ext_temp_c, live.ext_temp_c);
        assert_eq!(Demo::default().display(&live), live);
        assert_eq!(live.speed_kmh, 0);
    }
}
