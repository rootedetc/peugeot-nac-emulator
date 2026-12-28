// SPDX-License-Identifier: GPL-3.0-or-later
use super::*;
use gpui::MouseButton::Left;
use vuc::{Ac, Bsi, Ignition, Key, Paths, Phase, Rotary};

#[derive(Default)]
pub(super) struct Controls {
    cluster_open: bool,
    pub(super) demo: cluster::Demo,
    engine: bsi::BsiEngine,
    server: Option<bsi::Server>,
    polling: Option<gpui::Task<()>>,
    sender: Option<gpui::FocusHandle>,
    input: String,
    feedback: Option<String>,
    held: Option<(Key, gpui::Task<()>)>,
    long: bool,
    error: Option<String>,
}

impl Controls {
    pub fn reset_vm(&mut self) {
        self.held = None;
        self.demo = Default::default();
        self.error = None;
        if self.server.is_none() {
            self.engine = bsi::BsiEngine::default();
        }
    }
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
        let mut next = self.controls.engine.state;
        change(&mut next);
        if self.controls.server.is_some()
            || self.dispatch(cx, |p| {
                p.send(&next.packets().each_ref().map(|f| f.as_slice()))
            })
        {
            self.controls.engine.set_state(next);
            cx.notify();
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
            .id(if self.controls.cluster_open {
                "cluster-panel"
            } else {
                "control-panel"
            })
            .flex_1()
            .h_full()
            .min_h_0()
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .gap_1()
            .px(px(20.))
            .py_2()
            .text_size(px(12.))
            .child(
                strip().children(["Controls", "Cluster"].into_iter().enumerate().map(
                    |(i, label)| {
                        button(("controls-tab", i), label)
                            .when(self.controls.cluster_open == (i == 1), active)
                            .on_click(cx.listener(move |this, _, _, cx| {
                                this.controls.cluster_open = i == 1;
                                cx.notify();
                            }))
                    },
                )),
            );
        if self.controls.cluster_open {
            return panel.child(cluster::view(
                &self.controls.engine.cluster,
                &self.controls.demo,
                cx,
            ));
        }
        panel = panel
            .child(
                hint(if ready {
                    "Press and hold a button just as you would in the car."
                } else if self.emu_proc.is_running() {
                    "Controls connect automatically when the VM reports its VuC paths."
                } else {
                    "Launch the VM for panel controls or start the BSI loop below for CAN over TCP."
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
        let ready = ready || self.controls.server.is_some();
        let s = self.controls.engine.state;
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
        let values: [(&str, String, fn(&mut Bsi, i8)); 5] = [
            ("Temp L", degrees(s.temp[0]), |s, d| s.adjust_temp(0, d)),
            ("Temp R", degrees(s.temp[1]), |s, d| s.adjust_temp(1, d)),
            ("Centre", s.centre.to_string(), |s, d| {
                s.centre = s.centre.saturating_add_signed(d).min(7)
            }),
            ("Fan", fan, |s, d| {
                s.fan = s.fan.saturating_add_signed(d).min(9)
            }),
            ("Outside", format!("{} °C", s.exterior), |s, d| {
                s.exterior = (s.exterior + d).clamp(-40, 85)
            }),
        ];
        panel
            .child(strip().children(values.map(|(label, value, step)| {
                let adjust = |cx: &mut Context<Self>, sign: &'static str, d: i8| {
                    button((label, (d > 0) as usize), sign)
                        .px_2()
                        .when(!ready, |b| b.opacity(0.45).cursor_default())
                        .when(ready, |b| {
                            b.on_click(cx.listener(move |this, _, _, cx| {
                                this.change_bsi(cx, |s| step(s, d))
                            }))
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
            .child(self.can_panel(cx))
    }

    fn toggle_loop(&mut self, cx: &mut Context<Self>) {
        self.controls.feedback = None;
        if self.controls.server.take().is_some() {
            self.controls.polling = None;
        } else {
            match bsi::Server::bind(0) {
                Err(e) => self.controls.feedback = Some(e.to_string()),
                Ok(server) => {
                    self.controls.server = Some(server);
                    self.controls.polling = Some(cx.spawn(async move |this, cx| {
                        let mut redraw = std::time::Instant::now();
                        loop {
                            cx.background_executor()
                                .timer(Duration::from_millis(5))
                                .await;
                            if this
                                .update(cx, |this, cx| {
                                    let c = &mut this.controls;
                                    if let Some(server) = &mut c.server {
                                        if let Err(e) = server.poll(&mut c.engine) {
                                            c.feedback = Some(format!("CAN · {e}"));
                                        }
                                    }
                                    if this.view == ActiveView::Controls
                                        && redraw.elapsed() >= Duration::from_millis(100)
                                    {
                                        redraw = std::time::Instant::now();
                                        cx.notify();
                                    }
                                })
                                .is_err()
                            {
                                break;
                            }
                        }
                    }));
                }
            }
        }
        cx.notify();
    }

    fn send_can(&mut self, cx: &mut Context<Self>) {
        let c = &mut self.controls;
        if let Some(server) = &mut c.server {
            c.feedback = server.inject(&c.input).err().map(String::from);
            if c.feedback.is_none() {
                c.input.clear();
            }
        }
        cx.notify();
    }

    fn can_panel(&mut self, cx: &mut Context<Self>) -> Div {
        let c = &mut self.controls;
        let running = c.server.is_some();
        let status = c
            .server
            .as_ref()
            .map(|s| format!("127.0.0.1:{} · {}", s.port, s.status()))
            .unwrap_or_default();
        let mut panel = div()
            .flex()
            .flex_col()
            .flex_shrink_0()
            .gap_1()
            .mt_1()
            .pt_1()
            .border_t_1()
            .border_color(rgb(LINE))
            .child(
                strip()
                    .child("CAN / BSI Loop")
                    .child(div().flex_1().text_color(rgb(MUTED)).child(status))
                    .child(
                        button(
                            "bsi-toggle",
                            if running {
                                "Stop BSI Loop"
                            } else {
                                "Start BSI Loop"
                            },
                        )
                        .on_click(cx.listener(|this, _, _, cx| this.toggle_loop(cx))),
                    ),
            );
        if running {
            let focus = c.sender.get_or_insert_with(|| cx.focus_handle()).clone();
            let input = div()
                .id("can-input")
                .track_focus(&focus)
                .cursor_text()
                .flex_1()
                .bg(rgb(SURFACE))
                .border_1()
                .border_color(rgb(LINE))
                .rounded(px(5.))
                .px_2()
                .py_1()
                .focus(|d| d.border_color(rgb(MUTED)))
                .child(if c.input.is_empty() {
                    "id:hexdata".into()
                } else {
                    c.input.clone()
                })
                .on_mouse_down(Left, move |_, window, cx| window.focus(&focus, cx))
                .on_key_down(cx.listener(|this, event: &gpui::KeyDownEvent, _, cx| {
                    let key = &event.keystroke;
                    let input = &mut this.controls.input;
                    match key.key.as_str() {
                        "backspace" => {
                            input.pop();
                        }
                        "escape" => input.clear(),
                        "enter" => return this.send_can(cx),
                        "v" if key.modifiers.platform || key.modifiers.control => {
                            if let Some(text) =
                                cx.read_from_clipboard().and_then(|item| item.text())
                            {
                                *input = text.trim().chars().take(22).collect();
                            }
                        }
                        _ => {
                            let text = key.key_char.as_deref().unwrap_or(&key.key);
                            if input.len() < 22
                                && text.len() == 1
                                && (text.as_bytes()[0].is_ascii_hexdigit()
                                    || matches!(text, ":" | "x"))
                            {
                                input.push_str(text);
                            }
                        }
                    }
                    cx.notify();
                }));
            panel = panel
                .child(
                    strip().child(input).child(
                        button("can-send", "Send")
                            .on_click(cx.listener(|this, _, _, cx| this.send_can(cx))),
                    ),
                )
                .child(
                    div()
                        .id("can-history")
                        .h(px(64.))
                        .overflow_y_scroll()
                        .bg(rgb(SURFACE))
                        .px_2()
                        .text_color(rgb(MUTED))
                        .children(
                            c.engine
                                .recent
                                .iter()
                                .rev()
                                .map(|line| div().child(line.clone())),
                        ),
                );
        }
        if let Some(message) = &c.feedback {
            panel = panel.child(div().text_color(rgb(MUTED)).child(message.clone()));
        }
        panel
    }
}
