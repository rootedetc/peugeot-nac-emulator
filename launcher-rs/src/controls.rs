// SPDX-License-Identifier: GPL-3.0-or-later
use super::*;
use gpui::MouseButton::Left;
use vuc::{Ac, Bsi, Ignition, Key, Paths, Phase, Rotary};

#[derive(Default)]
pub(super) struct Controls {
    bsi: Bsi,
    held: Option<(Key, gpui::Task<()>)>,
    long: bool,
    error: Option<String>,
}

fn strip() -> Div {
    div().flex().items_center().gap_1().w_full().flex_shrink_0()
}

fn active(b: gpui::Stateful<Div>) -> gpui::Stateful<Div> {
    b.bg(rgb(TEXT))
        .text_color(rgb(BG))
        .hover(|b| b.bg(rgb(0xdddddf)))
}

fn degrees(code: u8) -> String {
    match code {
        0 => "LO".into(),
        22 => "HI".into(),
        _ => format!(
            "{}°",
            [
                0., 14., 15., 16., 17., 18., 18.5, 19., 19.5, 20., 20.5, 21., 21.5, 22., 22.5, 23.,
                23.5, 24., 25., 26., 27., 28.
            ][code as usize]
        ),
    }
}

impl NacLauncher {
    fn paths(&mut self) -> Paths {
        if self.emu_proc.is_running() {
            self.emu_proc.vuc_paths()
        } else {
            Paths::default()
        }
    }

    fn dispatch(
        &mut self,
        cx: &mut Context<Self>,
        send: impl FnOnce(&Paths) -> std::io::Result<()>,
    ) -> bool {
        let result = send(&self.paths());
        self.controls.error = result.err().map(|e| format!("Control failed · {e}"));
        cx.notify();
        self.controls.error.is_none()
    }

    fn press(&mut self, key: Key, cx: &mut Context<Self>) {
        if self.controls.held.is_some() || !self.dispatch(cx, |p| p.event(key, Phase::Down)) {
            return;
        }
        self.controls.long = false;
        // Match the cockpit's assumed long-press threshold. Dropping the
        // task on mouse-up cancels the pending hold, even outside the key.
        let timer = cx.spawn(async move |this, cx| {
            cx.background_executor()
                .timer(Duration::from_millis(800))
                .await;
            let _ = this.update(cx, |this, cx| {
                this.controls.long = this.dispatch(cx, |p| p.event(key, Phase::Held));
            });
        });
        self.controls.held = Some((key, timer));
    }

    fn release(&mut self, cx: &mut Context<Self>) {
        if let Some((key, _)) = self.controls.held.take() {
            let phase = if self.controls.long {
                Phase::Release
            } else {
                Phase::Short
            };
            self.dispatch(cx, |p| p.event(key, phase));
        }
    }

    fn change_bsi(&mut self, cx: &mut Context<Self>, change: impl FnOnce(&mut Bsi)) {
        let mut next = self.controls.bsi;
        change(&mut next);
        let frames = next.packets();
        if self.dispatch(cx, |p| p.send(&frames.each_ref().map(|f| f.as_slice()))) {
            self.controls.bsi = next;
        }
    }

    pub(super) fn controls_view(&mut self, cx: &mut Context<Self>) -> impl IntoElement {
        use Key::*;
        let paths = self.paths();
        let ready = paths.queue.is_some();
        let status = if !ready && paths.home.is_some() {
            "Connected · HOME only"
        } else if ready {
            "Connected"
        } else {
            "Waiting for VM…"
        };
        let mut panel = div()
            .id("control-panel")
            .flex_1()
            .min_h_0()
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .gap_1()
            .px(px(20.))
            .py_2()
            .text_size(px(12.))
            .child(
                hint(if ready {
                    "Press and hold a button just as you would in the car."
                } else if self.emu_proc.is_running() {
                    "Controls connect automatically when the VM reports its VuC paths."
                } else {
                    "Launch the emulator first. Controls connect automatically during boot."
                })
                .flex_shrink_0(),
            )
            .child(
                strip().justify_between().child("Front panel").child(
                    div()
                        .text_color(rgb(MUTED))
                        .child(if ready || paths.home.is_some() {
                            self.controls.error.clone().unwrap_or_else(|| status.into())
                        } else {
                            status.into()
                        }),
                ),
            )
            .on_mouse_up(Left, cx.listener(|this, _, _, cx| this.release(cx)))
            .on_mouse_up_out(Left, cx.listener(|this, _, _, cx| this.release(cx)));
        for (index, keys) in [
            [
                ("HOME", Home),
                ("Media", Media),
                ("Climate", Climate),
                ("Options", Options),
                ("Nav", Nav),
            ],
            [
                ("Drive", Drive),
                ("Phone", Phone),
                ("Web", Web),
                ("Config", Config),
                ("Amplify", Amplify),
            ],
            [
                ("Voice", Voice),
                ("Source", Source),
                ("List", List),
                ("Seek −", SeekDown),
                ("Seek +", SeekUp),
            ],
            [
                ("Wheel", Wheel),
                ("Wheel Phone", WheelPhone),
                ("Mute", Mute),
                ("Vol −", WheelDown),
                ("Vol +", WheelUp),
            ],
        ]
        .into_iter()
        .enumerate()
        {
            if index == 2 {
                panel = panel.child(
                    strip()
                        .mt_1()
                        .justify_between()
                        .child("Steering wheel")
                        .child(
                            div()
                                .text_color(rgb(MUTED))
                                .child("Hold for 0.8 s for a long press"),
                        ),
                )
            }
            panel = panel.child(strip().children(keys.map(|(label, key)| {
                let b = button(("key", key as usize), label).flex_1().px_1().when(
                    key == Home || self.controls.held.as_ref().is_some_and(|(k, _)| *k == key),
                    active,
                );
                if key == Home && (ready || paths.home.is_some()) {
                    b.on_click(cx.listener(|this, _, _, cx| {
                        this.dispatch(cx, Paths::home);
                    }))
                } else if ready {
                    b.on_mouse_down(Left, cx.listener(move |this, _, _, cx| this.press(key, cx)))
                } else {
                    b.opacity(0.45).cursor_default()
                }
            })));
        }
        panel = panel.child(
            strip()
                .border_t_1()
                .border_color(rgb(LINE))
                .mt_1()
                .pt_1()
                .children(
                    [
                        ("Vol key −", VolDown),
                        ("Vol key +", VolUp),
                        ("Vol press", Volume),
                    ]
                    .map(|(label, key)| {
                        let b = button(label, label).flex_1().px_1();
                        if !ready {
                            b.opacity(0.45).cursor_default()
                        } else if key == Volume {
                            b.on_mouse_down(
                                Left,
                                cx.listener(move |this, _, _, cx| this.press(key, cx)),
                            )
                        } else {
                            b.on_click(cx.listener(move |this, _, _, cx| {
                                this.dispatch(cx, |p| p.send(&[&key.fmux()]));
                            }))
                        }
                    }),
                )
                .children(
                    [
                        ("Vol −", Rotary::Volume, -1),
                        ("Vol +", Rotary::Volume, 1),
                        ("Knob −", Rotary::Wheel, -1),
                        ("Knob +", Rotary::Wheel, 1),
                    ]
                    .map(|(label, rotary, steps)| {
                        button(label, label)
                            .flex_1()
                            .px_1()
                            .when(!ready, |b| b.opacity(0.45).cursor_default())
                            .when(ready, |b| {
                                b.on_click(cx.listener(move |this, _, _, cx| {
                                    this.dispatch(cx, |p| p.send(&[&rotary.turn(steps)]));
                                }))
                            })
                    }),
                ),
        );
        let s = self.controls.bsi;
        let toggles: [(&str, bool, fn(&mut Bsi)); 7] = [
            ("A/C", s.ac == Ac::On, |s| {
                s.ac = if s.ac == Ac::On { Ac::Off } else { Ac::On }
            }),
            ("A/C MAX", s.before_max.is_some(), Bsi::max),
            ("Mono", s.mono, |s| s.mono ^= true),
            ("Recirc", s.recirc, |s| s.recirc ^= true),
            ("Demist", s.ac == Ac::Demist, Bsi::demist),
            ("Rear defrost", s.rear, |s| s.rear ^= true),
            ("S&S off", s.stop_start_off, |s| s.stop_start_off ^= true),
        ];
        panel = panel
            .child(
                strip()
                    .mt_1()
                    .pt_1()
                    .border_t_1()
                    .border_color(rgb(LINE))
                    .child(div().flex_1().child("BSI / Climate"))
                    .child(div().mr_1().text_color(rgb(MUTED)).child("Ignition"))
                    .children(
                        [
                            ("Off", Ignition::Off),
                            ("On", Ignition::On),
                            ("Run", Ignition::Run),
                        ]
                        .map(|(label, i)| {
                            button(label, label)
                                .when(i == s.ignition, active)
                                .when(!ready, |b| b.opacity(0.45).cursor_default())
                                .when(ready, |b| {
                                    b.on_click(cx.listener(move |this, _, _, cx| {
                                        this.change_bsi(cx, |s| s.ignition = i)
                                    }))
                                })
                        }),
                    ),
            )
            .child(strip().children(toggles.map(|(label, on, change)| {
                button(label, label)
                    .flex_1()
                    .px_1()
                    .when(on, active)
                    .when(!ready, |b| b.opacity(0.45).cursor_default())
                    .when(ready, |b| {
                        b.on_click(cx.listener(move |this, _, _, cx| this.change_bsi(cx, change)))
                    })
            })));
        let fan = match s.fan {
            0 => "AUTO".into(),
            1 => "OFF".into(),
            n => n.to_string(),
        };
        let values: [(&str, String, fn(&mut Bsi, i8)); 4] = [
            ("Temp L", degrees(s.temp[0]), |s, d| s.adjust_temp(0, d)),
            ("Temp R", degrees(s.temp[1]), |s, d| s.adjust_temp(1, d)),
            ("Fan", fan, |s, d| {
                s.fan = s.fan.saturating_add_signed(d).min(9)
            }),
            ("Outside", format!("{} °C", s.exterior), |s, d| {
                s.exterior = (s.exterior + d).clamp(-40, 85)
            }),
        ];
        panel.child(strip().children(values.map(|(label, value, step)| {
            let adjust = |cx: &mut Context<Self>, sign: &'static str, d: i8| {
                button((label, (d > 0) as usize), sign)
                    .px_2()
                    .when(!ready, |b| b.opacity(0.45).cursor_default())
                    .when(ready, |b| {
                        b.on_click(
                            cx.listener(move |this, _, _, cx| this.change_bsi(cx, |s| step(s, d))),
                        )
                    })
            };
            div()
                .flex_1()
                .flex()
                .flex_col()
                .items_center()
                .gap_1()
                .child(div().text_color(rgb(MUTED)).child(label))
                .child(
                    strip()
                        .justify_between()
                        .child(adjust(cx, "−", -1))
                        .child(value)
                        .child(adjust(cx, "+", 1)),
                )
        })))
    }
}
