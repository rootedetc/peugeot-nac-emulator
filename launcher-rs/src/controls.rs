// SPDX-License-Identifier: GPL-3.0-or-later
use super::*;
use gpui::MouseButton::Left;
use vuc::{Ac, Bsi, Ignition, Key, Paths, Phase, Rotary};

#[derive(Default)]
pub(super) struct Controls {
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
        self.error = None;
        if self.server.is_none() {
            self.engine = bsi::BsiEngine::default();
        }
    }
}

// ---------------------------------------------------------------------------
// Bezel-styled controls components
// ---------------------------------------------------------------------------

/// Flex row strip for laying out keys and controls.
fn strip() -> Div {
    div()
        .flex()
        .items_center()
        .gap(px(6.))
        .w_full()
        .flex_shrink_0()
}

/// A single pressable key: BEZEL 30h, RULE border, INK label.
fn key_button(id: impl Into<gpui::ElementId>, label: impl Into<SharedString>) -> Stateful<Div> {
    div()
        .id(id)
        .flex()
        .items_center()
        .justify_center()
        .h(px(BUTTON_H))
        .px(px(4.))
        .rounded(px(6.))
        .bg(rgb(BEZEL))
        .border_1()
        .border_color(rgb(RULE))
        .text_size(px(TEXT_ROW))
        .text_color(rgb(INK))
        .whitespace_nowrap()
        .cursor_pointer()
        .hover(|style| style.border_color(rgb(RULE_HI)))
        .child(label.into())
}

/// Held-key style: BACKLIGHT border + text (outlined, not filled).
fn held_style(b: Stateful<Div>) -> Stateful<Div> {
    b.border_color(rgb(BACKLIGHT))
        .text_color(rgb(BACKLIGHT))
        .hover(|b| b.border_color(rgb(BACKLIGHT)))
}

/// On-toggle style: filled RULE_HI background, INK text.
fn on_style(b: Stateful<Div>) -> Stateful<Div> {
    b.bg(rgb(RULE_HI))
        .border_color(rgb(RULE_HI))
        .font_weight(FontWeight::MEDIUM)
        .hover(|b| b.bg(rgb(RULE_HI)))
}

/// Disabled style for keys when the VM is not connected.
fn disabled_style(b: Stateful<Div>) -> Stateful<Div> {
    b.opacity(0.45).cursor_default()
}

/// Section group container with a bottom rule.
fn control_group() -> Div {
    div()
        .flex()
        .flex_col()
        .flex_shrink_0()
        .mx(px(GUTTER))
        .py(px(12.))
        .border_b_1()
        .border_color(rgb(RULE))
}

/// Group header: sentence-case semibold label + optional INK3 caption.
fn group_header(label: &'static str, caption: Option<&str>) -> Div {
    div()
        .flex()
        .items_center()
        .gap(px(8.))
        .pb(px(8.))
        .child(
            div()
                .text_size(px(TEXT_ROW))
                .font_weight(FontWeight::SEMIBOLD)
                .text_color(rgb(INK2))
                .child(label),
        )
        .when_some(caption, |d, cap| {
            d.child(
                div()
                    .text_size(px(TEXT_HINT))
                    .text_color(rgb(INK3))
                    .child(cap.to_string()),
            )
        })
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

    /// Connection status string + color for the header and footer.
    pub(super) fn controls_connection_status(&mut self) -> (&'static str, u32) {
        let paths = self.paths();
        let ready = paths.queue.is_some();
        if !ready && paths.home.is_some() {
            ("Connected · HOME only", AMBER)
        } else if ready {
            ("Connected", GO)
        } else {
            ("Waiting for VM…", INK3)
        }
    }

    /// BSI loop server endpoint (port + status) when the loop is running.
    pub(super) fn bsi_server_endpoint(&self) -> Option<String> {
        self.controls
            .server
            .as_ref()
            .map(|s| format!("127.0.0.1:{} · {}", s.port, s.status()))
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
        let home_only = !ready && paths.home.is_some();
        let (status_text, _status_color) = self.controls_connection_status();

        let mut panel = div()
            .id("control-panel")
            .flex_1()
            .min_h_0()
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .text_size(px(TEXT_ROW))
            .child(
                div()
                    .mx(px(GUTTER))
                    .pt(px(12.))
                    .pb(px(4.))
                    .child(hint(if ready {
                        "Press and hold a button just as you would in the car."
                    } else if self.emu_proc.is_running() {
                        "Controls connect automatically when the VM reports its VuC paths."
                    } else {
                        "Launch the VM for panel controls or start the BSI loop below for CAN over TCP."
                    })),
            )
            .on_mouse_up(Left, cx.listener(|this, _, _, cx| this.release(cx)))
            .on_mouse_up_out(Left, cx.listener(|this, _, _, cx| this.release(cx)));

        // --- Front panel ---
        let status_detail = if ready || home_only {
            self.controls
                .error
                .clone()
                .unwrap_or_else(|| status_text.to_string())
        } else {
            status_text.to_string()
        };
        let mut front = control_group().child(group_header("Front panel", Some(&status_detail)));
        for keys in [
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
        ] {
            front = front.child(strip().children(keys.map(|(label, key)| {
                let held = self.controls.held.as_ref().is_some_and(|(k, _)| *k == key);
                let b = key_button(("key", key as usize), label)
                    .flex_1()
                    .when(key == Home || held, held_style);
                if key == Home && (ready || home_only) {
                    b.on_click(cx.listener(|this, _, _, cx| {
                        this.dispatch(cx, Paths::home);
                    }))
                } else if ready {
                    b.on_mouse_down(Left, cx.listener(move |this, _, _, cx| this.press(key, cx)))
                } else {
                    disabled_style(b)
                }
            })));
        }
        // Volume rotary + Vol key strips, split into two rows (S6): seven
        // buttons in one strip are marginal at the 560px minimum width.
        front = front.child(
            strip().mt(px(6.)).children(
                [
                    ("Vol key −", VolDown),
                    ("Vol key +", VolUp),
                    ("Vol press", Volume),
                ]
                .map(|(label, key)| {
                    let b = key_button(("volkey", key as usize), label).flex_1();
                    if !ready {
                        disabled_style(b)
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
            ),
        );
        front = front.child(
            strip().mt(px(6.)).children(
                [
                    ("Vol −", Rotary::Volume, -1),
                    ("Vol +", Rotary::Volume, 1),
                    ("Knob −", Rotary::Wheel, -1),
                    ("Knob +", Rotary::Wheel, 1),
                ]
                .into_iter()
                .enumerate()
                .map(|(i, (label, rotary, steps))| {
                    let b = key_button(("rotary", i), label).flex_1();
                    if ready {
                        b.on_click(cx.listener(move |this, _, _, cx| {
                            this.dispatch(cx, |p| p.send(&[&rotary.turn(steps)]));
                        }))
                    } else {
                        disabled_style(b)
                    }
                }),
            ),
        );
        panel = panel.child(front);

        // --- Steering wheel ---
        let mut wheel = control_group().child(group_header(
            "Steering wheel",
            Some("Hold for 0.8 s for a long press"),
        ));
        for keys in [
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
        ] {
            wheel = wheel.child(strip().children(keys.map(|(label, key)| {
                let held = self.controls.held.as_ref().is_some_and(|(k, _)| *k == key);
                let b = key_button(("key", key as usize), label)
                    .flex_1()
                    .when(held, held_style);
                if ready {
                    b.on_mouse_down(Left, cx.listener(move |this, _, _, cx| this.press(key, cx)))
                } else {
                    disabled_style(b)
                }
            })));
        }
        panel = panel.child(wheel);

        // --- BSI / Climate ---
        let bsi_ready = ready || self.controls.server.is_some();
        let s = self.controls.engine.state;
        let can_status = self
            .controls
            .server
            .as_ref()
            .map(|srv| format!("CAN / BSI loop · 127.0.0.1:{}", srv.port))
            .unwrap_or_else(|| "CAN / BSI loop stopped".to_string());

        let mut bsi_group = control_group().child(group_header("BSI / Climate", Some(&can_status)));

        // Ignition segments row.
        bsi_group = bsi_group.child(
            div()
                .flex()
                .items_center()
                .gap(px(KEY_GAP))
                .min_h(px(ROW_H))
                .child(
                    div()
                        .w(px(KEY_W))
                        .flex_shrink_0()
                        .text_size(px(TEXT_ROW))
                        .font_weight(FontWeight::MEDIUM)
                        .text_color(rgb(INK2))
                        .child("Ignition"),
                )
                .child(
                    div()
                        .flex()
                        .bg(rgb(GLASS))
                        .border_1()
                        .border_color(rgb(RULE))
                        .rounded(px(R_BTN))
                        .p(px(2.))
                        .children(
                            [
                                ("Off", Ignition::Off),
                                ("On", Ignition::On),
                                ("Run", Ignition::Run),
                            ]
                            .into_iter()
                            .enumerate()
                            .map(|(i, (label, ign))| {
                                let selected = ign == s.ignition;
                                let seg = div()
                                    .id(("ignition", i))
                                    .flex()
                                    .items_center()
                                    .justify_center()
                                    .min_w(px(62.))
                                    .h(px(24.))
                                    .px(px(11.))
                                    .rounded(px(R_THUMB))
                                    .text_size(px(TEXT_ROW))
                                    .text_color(rgb(if selected { INK } else { INK2 }))
                                    .when(selected, |d| {
                                        d.bg(rgb(RULE_HI)).font_weight(FontWeight::MEDIUM)
                                    })
                                    .child(label);
                                if bsi_ready {
                                    seg.cursor_pointer().on_click(cx.listener(
                                        move |this, _, _, cx| {
                                            this.change_bsi(cx, |s| s.ignition = ign)
                                        },
                                    ))
                                } else {
                                    seg.opacity(0.45).cursor_default()
                                }
                            }),
                        ),
                )
                .child(div().flex_1()),
        );

        // Climate toggles, wrapped 4 + 3 like the mockup's 4-column grid
        // (S6): seven buttons in one strip clip "Rear defrost" at both the
        // 600px default and the 560px minimum width.
        let toggles: [(&'static str, bool, fn(&mut Bsi)); 7] = [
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
        let mut toggle_column = div().flex().flex_col().gap(px(6.));
        for (row_idx, chunk) in [&toggles[..4], &toggles[4..]].into_iter().enumerate() {
            let buttons: Vec<Stateful<Div>> = chunk
                .iter()
                .copied()
                .enumerate()
                .map(|(i, (label, on, change))| {
                    let b = key_button(("toggle", row_idx * 4 + i), label)
                        .flex_1()
                        .when(on, on_style);
                    if bsi_ready {
                        b.on_click(cx.listener(move |this, _, _, cx| this.change_bsi(cx, change)))
                    } else {
                        disabled_style(b)
                    }
                })
                .collect();
            toggle_column = toggle_column.child(strip().children(buttons));
        }
        bsi_group = bsi_group.child(
            div()
                .flex()
                .gap(px(KEY_GAP))
                .child(
                    div()
                        .w(px(KEY_W))
                        .h(px(BUTTON_H))
                        .flex_shrink_0()
                        .flex()
                        .items_center()
                        .text_size(px(TEXT_ROW))
                        .font_weight(FontWeight::MEDIUM)
                        .text_color(rgb(INK2))
                        .child("Climate"),
                )
                .child(toggle_column.flex_1()),
        );

        // Value steppers, split 3 + 2 (S6): five columns in one row need
        // ~584px but have ~446px at the 600px default width (less at the
        // 560px minimum), so every stepper clipped.
        let fan = match s.fan {
            0 => "AUTO".into(),
            1 => "OFF".into(),
            n => n.to_string(),
        };
        let make_stepper = |label: &'static str,
                            value: String,
                            step: fn(&mut Bsi, i8),
                            cx: &mut Context<NacLauncher>| {
            let adjust = |cx: &mut Context<NacLauncher>, sign: &'static str, d: i8| {
                let b = key_button((label, (d > 0) as usize), sign).px(px(8.));
                if bsi_ready {
                    b.on_click(
                        cx.listener(move |this, _, _, cx| this.change_bsi(cx, |s| step(s, d))),
                    )
                } else {
                    disabled_style(b)
                }
            };
            div()
                .flex()
                .flex_col()
                .gap(px(4.))
                .child(
                    div()
                        .text_size(px(TEXT_HINT))
                        .text_color(rgb(INK3))
                        .child(label),
                )
                .child(
                    strip()
                        .child(adjust(cx, "−", -1))
                        .child(
                            div()
                                .font_family(MONO)
                                .text_size(px(TEXT_MONO))
                                .text_color(rgb(INK))
                                .min_w(px(44.))
                                .text_center()
                                .child(value),
                        )
                        .child(adjust(cx, "+", 1)),
                )
        };
        let steppers_top = div()
            .flex()
            .gap(px(16.))
            .child(make_stepper(
                "Temp L",
                degrees(s.temp[0]),
                |s, d| s.adjust_temp(0, d),
                cx,
            ))
            .child(make_stepper(
                "Temp R",
                degrees(s.temp[1]),
                |s, d| s.adjust_temp(1, d),
                cx,
            ))
            .child(make_stepper(
                "Centre",
                s.centre.to_string(),
                |s, d| s.centre = s.centre.saturating_add_signed(d).min(7),
                cx,
            ));
        let steppers_bottom = div()
            .flex()
            .gap(px(16.))
            .child(make_stepper(
                "Fan",
                fan,
                |s, d| s.fan = s.fan.saturating_add_signed(d).min(9),
                cx,
            ))
            .child(make_stepper(
                "Outside",
                format!("{} °C", s.exterior),
                |s, d| s.exterior = (s.exterior + d).clamp(-40, 85),
                cx,
            ));
        bsi_group = bsi_group.child(
            div()
                .flex()
                .flex_col()
                .gap(px(8.))
                .pt(px(8.))
                .pb(px(4.))
                .ml(px(HINT_INDENT))
                .child(steppers_top)
                .child(steppers_bottom),
        );

        panel = panel.child(bsi_group).child(self.can_panel(cx));
        panel
    }

    fn toggle_loop(&mut self, cx: &mut Context<Self>) {
        self.controls.feedback = None;
        if self.controls.server.take().is_some() {
            self.controls.polling = None;
        } else {
            let paths = self.paths();
            match bsi::Server::bind(0) {
                Err(e) => self.controls.feedback = Some(e.to_string()),
                Ok(mut server) => {
                    server.configure_vuc(&paths);
                    self.controls.server = Some(server);
                    self.controls.polling = Some(cx.spawn(async move |this, cx| {
                        let mut redraw = std::time::Instant::now();
                        loop {
                            cx.background_executor()
                                .timer(Duration::from_millis(5))
                                .await;
                            if this
                                .update(cx, |this, cx| {
                                    let paths = if this.emu_proc.is_running() {
                                        this.emu_proc.vuc_paths()
                                    } else {
                                        vuc::Paths::default()
                                    };
                                    let c = &mut this.controls;
                                    if let Some(server) = &mut c.server {
                                        server.configure_vuc(&paths);
                                        if let Err(e) = server.poll(&mut c.engine) {
                                            c.feedback = Some(format!("CAN · {e}"));
                                        }
                                        if let Some(err) = server.vuc_error() {
                                            c.feedback = Some(format!("VUC · {err}"));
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
            .gap(px(6.))
            .mx(px(GUTTER))
            .py(px(12.))
            .child(
                strip()
                    .child(
                        div()
                            .text_size(px(TEXT_ROW))
                            .font_weight(FontWeight::SEMIBOLD)
                            .text_color(rgb(INK2))
                            .child("CAN / BSI Loop"),
                    )
                    .child(
                        div()
                            .flex_1()
                            .font_family(MONO)
                            .text_size(px(TEXT_MONO))
                            .text_color(rgb(INK3))
                            .child(status),
                    )
                    .child(
                        button_sm(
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
                .bg(rgb(GLASS))
                .border_1()
                .border_color(rgb(RULE))
                .rounded(px(R_THUMB))
                .px(px(8.))
                .py(px(4.))
                .font_family(MONO)
                .text_size(px(TEXT_MONO))
                .text_color(rgb(INK))
                .focus(|d| d.border_color(rgb(BACKLIGHT)))
                .child(if c.input.is_empty() {
                    div().text_color(rgb(INK3)).child("id:hexdata".to_string())
                } else {
                    div().child(c.input.clone())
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
                        button_sm("can-send", "Send")
                            .on_click(cx.listener(|this, _, _, cx| this.send_can(cx))),
                    ),
                )
                .child(
                    div()
                        .id("can-history")
                        .h(px(64.))
                        .overflow_y_scroll()
                        .bg(rgb(GLASS))
                        .border_1()
                        .border_color(rgb(RULE))
                        .rounded(px(R_THUMB))
                        .px(px(8.))
                        .py(px(4.))
                        .font_family(MONO)
                        .text_size(px(TEXT_MONO))
                        .text_color(rgb(INK3))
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
            panel = panel.child(
                div()
                    .text_size(px(TEXT_HINT))
                    .text_color(rgb(AMBER))
                    .child(message.clone()),
            );
        }
        panel
    }
}
