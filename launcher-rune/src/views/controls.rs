// SPDX-License-Identifier: GPL-3.0-or-later
//! Controls view — port of `launcher-rs/src/controls.rs` (spec §1.3, actions
//! #27-30) to the light Rune theme.
//!
//! **Owner: port agent B (WP2).** Owned file; do not edit `theme.rs`,
//! `state.rs`, `main.rs` or any other file.
//!
//! Parity notes (spec §9.4):
//!
//! * Connection status is the exact three-way of
//!   `controls_connection_status` (controls.rs:144-155): queue path →
//!   "Connected", home path only → "Connected · HOME only", else
//!   "Waiting for VM…".
//! * Press-and-hold keys send `Phase::Down` on press begin, `Phase::Held`
//!   once the press passes the 800 ms threshold, and `Phase::Short` /
//!   `Phase::Release` on press end — the same `vuc::Paths::event` calls the
//!   GPUI original makes (controls.rs:175-202), so the wire bytes are
//!   identical. Rune mechanisms: `El::on_pressing_change` (press begin/end,
//!   including release anywhere, cancellation and unmount) +
//!   `El::on_long_press` with `El::long_press_delay(800 ms)` (fires once at
//!   the threshold while the press is still held, and suppresses the click
//!   on lift — matching the GPUI task-cancel semantics).
//! * HOME is click-to-send via `Paths::home` and works in home-only mode;
//!   Vol key −/+ send a single FMUX frame on click; rotary strips send
//!   `Rotary::turn` frames on click (controls.rs:217-300).
//! * BSI / Climate changes go through `change_bsi` (controls.rs:204-215):
//!   mutate a copy of `engine.state`, send all `state.packets()` via the VUC
//!   queue (or commit locally when the loop server exists), then
//!   `engine.set_state` — identical CAN frames.
//! * CAN / BSI Loop: `bsi::Server::bind(0)` + `configure_vuc` on start
//!   (controls.rs:602-653), `server.inject(input)` on Send/Enter
//!   (controls.rs:655-664), input validation exactly as the GPUI
//!   `on_key_down` (22 chars, hex/:/x only, backspace edits, escape clears,
//!   enter sends, paste replaces trimmed to 22 chars), history =
//!   `engine.recent` newest first, Escape/Enter consumed by the focused
//!   input so the global Back/LaunchStop handlers never see them (spec §3;
//!   Rune routes element `on_key` before the app-level `AppSpec::on_key`).
//!
//! ## Deviations (deliberate, reported to the orchestrating thread)
//!
//! 1. **BSI loop polling is view-scoped.** The GPUI original polls the
//!    server from a 5 ms background task that runs regardless of the active
//!    view. Rune has no per-frame mutable hook available to a view file, so
//!    the poll is driven by a zero-size sentinel element whose `on_mount`
//!    fires once per frame (its key varies per view run; a `Tx::frame_id`
//!    guard bounds work to one poll per frame) and re-arms
//!    `Tx::wake_after(5 ms)`. Consequence: the loop is polled only while
//!    the Controls view is visible. The idiomatic home for this poll is
//!    `state::poll` (the `ControlsState` doc in `state.rs` already describes
//!    it that way) — moving it there is a shared-state change for the
//!    foundation owner.
//! 2. Key/toggle labels use the 12 pt caption size (GPUI used 12 pt
//!    `TEXT_ROW` for these strips) so nothing clips at the 560 pt minimum
//!    width; the light type scale's 14 pt row size clips "Rear defrost" in
//!    the 4-column climate grid at 560 pt.
//! 3. Key buttons are pointer-driven, not focusable — same as the GPUI
//!    original's plain divs (no keyboard activation, no tab stops).

use std::sync::atomic::{AtomicU64, Ordering};
use std::time::Duration;

use rune::tok::TextStyle;
use rune::{Cx, El, Key, KeyEvent, ScrollSpec, Tx, col, el, row, text};

use crate::bsi;
use crate::state::{AppState, ControlsState};
use crate::theme;
use crate::vuc::{self, Ac, Bsi, Ignition, Phase, Rotary};

// ---------------------------------------------------------------------------
// Metrics (GPUI ui_tokens values the light theme.rs does not carry)
// ---------------------------------------------------------------------------

const KEY_W: f32 = 104.0;
const KEY_GAP: f32 = 10.0;
const HINT_INDENT: f32 = 114.0;
const BUTTON_H: f32 = 30.0;
const SMALL_H: f32 = 26.0;
const R_KEY: f32 = 6.0;
const R_SEG: f32 = 5.0;

/// Long-press threshold — matches the cockpit's assumed 800 ms
/// (controls.rs:180-186).
const HOLD_THRESHOLD: Duration = Duration::from_millis(800);
/// BSI loop poll interval (spec §4.4: 5 ms poll).
const BSI_POLL_INTERVAL: Duration = Duration::from_millis(5);

/// Frame guard for the poll sentinel: one server poll per frame.
static LAST_POLL_FRAME: AtomicU64 = AtomicU64::new(0);
/// Varies the sentinel's element key per view run so `on_mount` re-fires
/// every frame while the loop runs.
static POLL_SENTINEL_SEQ: AtomicU64 = AtomicU64::new(0);

// ---------------------------------------------------------------------------
// State access helpers
// ---------------------------------------------------------------------------

/// Mirror of `NacLauncher::paths` (controls.rs:135-141): the emulator's
/// observed VUC paths while it runs, else default. Render-safe (snapshot).
fn paths_of(s: &AppState) -> vuc::Paths {
    let snap = s.emu_proc.snapshot();
    if snap.running { snap.vuc } else { vuc::Paths::default() }
}

/// The three-way connection status over synthesized paths (pure; the
/// AppState wrapper below feeds it the observed paths).
fn status_of(paths: &vuc::Paths) -> (&'static str, rune::Color) {
    if paths.queue.is_some() {
        ("Connected", theme::success_ink())
    } else if paths.home.is_some() {
        ("Connected · HOME only", theme::warning_ink())
    } else {
        ("Waiting for VM…", theme::ink3())
    }
}

/// Mirror of `controls_connection_status` (controls.rs:144-155).
fn connection_status(s: &AppState) -> (&'static str, rune::Color) {
    status_of(&paths_of(s))
}

// ---------------------------------------------------------------------------
// Action handlers (mirrors of the GPUI Controls impl; kept AppState-light so
// they are unit-testable against a bare `ControlsState` + `Paths`)
// ---------------------------------------------------------------------------

/// Mirror of `dispatch` (controls.rs:164-173).
fn dispatch(
    c: &mut ControlsState,
    paths: &vuc::Paths,
    send: impl FnOnce(&vuc::Paths) -> std::io::Result<()>,
) -> bool {
    let result = send(paths);
    c.error = result.err().map(|e| format!("Control failed · {e}"));
    c.error.is_none()
}

/// Mirror of `press` (controls.rs:175-186): Down on press begin; the Held
/// timer is Rune's `on_long_press` instead of a spawned task.
fn press_down(c: &mut ControlsState, paths: &vuc::Paths, key: vuc::Key) {
    if c.held.is_some() || !dispatch(c, paths, |p| p.event(key, Phase::Down)) {
        return;
    }
    c.long = false;
    c.held = Some(key);
}

/// Mirror of the 800 ms hold timer body (controls.rs:181-185).
fn press_held(c: &mut ControlsState, paths: &vuc::Paths, key: vuc::Key) {
    if c.held != Some(key) {
        return;
    }
    c.long = dispatch(c, paths, |p| p.event(key, Phase::Held));
}

/// Mirror of `release` (controls.rs:188-196): Short, or Release when the
/// hold threshold was passed.
fn press_release(c: &mut ControlsState, paths: &vuc::Paths) {
    if let Some(key) = c.held.take() {
        let phase = if c.long { Phase::Release } else { Phase::Short };
        dispatch(c, paths, |p| p.event(key, phase));
    }
}

/// Mirror of `change_bsi` (controls.rs:204-215).
fn change_bsi(c: &mut ControlsState, paths: &vuc::Paths, change: impl FnOnce(&mut Bsi)) {
    let mut next = c.engine.state;
    change(&mut next);
    let packets = next.packets();
    let sent = c.server.is_some()
        || dispatch(c, paths, |p| p.send(&packets.each_ref().map(|f| f.as_slice())));
    if sent {
        c.engine.set_state(next);
    }
}

/// AppState-level wrapper for view closures.
fn change_bsi_app(s: &mut AppState, change: impl FnOnce(&mut Bsi)) {
    let paths = paths_of(s);
    change_bsi(&mut s.controls, &paths, change);
}

/// Mirror of `send_can` (controls.rs:655-664).
fn send_can(c: &mut ControlsState) {
    if let Some(server) = &mut c.server {
        let result = server.inject(&c.input);
        c.feedback = result.err().map(String::from);
        if c.feedback.is_none() {
            c.input.clear();
        }
    }
}

/// Mirror of the CAN input `on_key_down` (controls.rs:733-762): backspace
/// edits, escape clears, enter sends, hex/:/x only, max 22 chars. Returns
/// true when the key is consumed (Escape/Enter never reach the global
/// Back/LaunchStop handlers while the input holds focus — spec §3).
fn can_input_key(c: &mut ControlsState, ev: &KeyEvent) -> bool {
    match &ev.key {
        Key::Backspace => {
            c.input.pop();
            true
        }
        Key::Escape => {
            c.input.clear();
            true
        }
        Key::Enter if ev.mods.cmd => false, // app-level handler yields to the input
        Key::Enter => {
            send_can(c);
            true
        }
        Key::Command(_) => false, // ⌘Q/⌘K/⌘, keep working while typing
        Key::Text(t) => {
            let bytes = t.as_bytes();
            if c.input.len() < 22
                && bytes.len() == 1
                && (bytes[0].is_ascii_hexdigit() || bytes[0] == b':' || bytes[0] == b'x')
            {
                c.input.push(bytes[0] as char);
            }
            true
        }
        _ => false,
    }
}

/// Mirror of the CAN input paste (controls.rs:745-750): replaces the input
/// with the clipboard text trimmed to 22 chars.
fn can_paste(c: &mut ControlsState, text: &str) {
    c.input = text.trim().chars().take(22).collect();
}

/// Mirror of `toggle_loop` (controls.rs:602-653). The GPUI 5 ms polling
/// task becomes the view-scoped sentinel (see the module doc, deviation 1).
fn toggle_loop(s: &mut AppState, tx: &mut Tx) {
    s.controls.feedback = None;
    if s.controls.server.take().is_some() {
        // Stopped: the poll sentinel unmounts and the wake chain ends.
    } else {
        let paths = paths_of(s);
        match bsi::Server::bind(0) {
            Err(e) => s.controls.feedback = Some(e.to_string()),
            Ok(mut server) => {
                server.configure_vuc(&paths);
                s.controls.server = Some(server);
                tx.wake_after(BSI_POLL_INTERVAL);
            }
        }
    }
}

/// One BSI loop poll tick (the GPUI polling-task body, controls.rs:624-646):
/// re-configure VUC paths, poll the server into the engine, surface
/// CAN/VUC feedback. Bounded to one poll per frame; re-arms the frame wake
/// while the loop runs.
fn poll_bsi_loop(s: &mut AppState, tx: &mut Tx) {
    tx.wake_after(BSI_POLL_INTERVAL);
    let frame = tx.frame_id();
    if frame != 0 && LAST_POLL_FRAME.swap(frame, Ordering::Relaxed) == frame {
        return;
    }
    let paths = paths_of(s);
    let c = &mut s.controls;
    let Some(server) = &mut c.server else {
        return;
    };
    server.configure_vuc(&paths);
    if let Err(e) = server.poll(&mut c.engine) {
        let msg = format!("CAN · {e}");
        if c.feedback.as_deref() != Some(msg.as_str()) {
            c.feedback = Some(msg);
        }
    }
    if let Some(err) = server.vuc_error() {
        let msg = format!("VUC · {err}");
        if c.feedback.as_deref() != Some(msg.as_str()) {
            c.feedback = Some(msg);
        }
    }
}

/// Temperature code → label (controls.rs:127-134).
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

// ---------------------------------------------------------------------------
// Light-theme building blocks
// ---------------------------------------------------------------------------

fn label_style() -> TextStyle {
    TextStyle::new(theme::TEXT_CAPTION, 500.0)
}

fn mono_style() -> TextStyle {
    TextStyle::new(theme::TEXT_CAPTION, 400.0).mono()
}

fn hint_text(copy: &str) -> El {
    text(copy.to_string())
        .font(TextStyle::new(theme::TEXT_HINT, 400.0))
        .color(theme::ink3())
}

/// White card container for a control group (light reference language).
fn card(content: El) -> El {
    col()
        .w_full()
        .padding(theme::CARD_PAD)
        .gap(10.0)
        .radius(theme::R_CARD)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .shadow(2.0, 8.0, theme::shadow_color())
        .child(content)
}

/// Group header: semibold label + optional INK3 caption (controls.rs:88-110).
fn group_header(label: &'static str, caption: Option<String>) -> El {
    let mut header = row()
        .w_full()
        .gap(8.0)
        .center_y()
        .child(
            text(label)
                .font(TextStyle::new(theme::TEXT_ROW, 600.0))
                .color(theme::ink()),
        );
    if let Some(caption) = caption {
        header = header.child(
            text(caption)
                .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                .color(theme::ink3()),
        );
    }
    header
}

fn strip(children: Vec<El>) -> El {
    row().w_full().gap(6.0).children(children)
}

/// Base visual for a pressable key (controls.rs:38-55 restyled light).
/// `outlined` = the GPUI held/HOME style (accent border + text).
fn key_base(id: String, label: &'static str, outlined: bool) -> El {
    row()
        .key(id)
        .role("button")
        .label(label)
        .grow(1.0)
        .h(BUTTON_H)
        .center_y()
        .justify_center()
        .radius(R_KEY)
        .fill(theme::surface())
        .border(
            1.0,
            if outlined {
                theme::accent()
            } else {
                theme::border_strong()
            },
        )
        .child(
            text(label)
                .font(label_style())
                .color(if outlined { theme::accent() } else { theme::ink() }),
        )
}

fn disabled_key(id: String, label: &'static str, outlined: bool) -> El {
    key_base(id, label, outlined).disabled(true).opacity(0.45)
}

/// Press-and-hold key: Down on press begin, Held at 800 ms, Short/Release
/// on press end (spec §1.3, §2 action #27).
fn hold_key(id: String, label: &'static str, key: vuc::Key, ready: bool, held: bool) -> El {
    if !ready {
        return disabled_key(id, label, held);
    }
    key_base(id, label, held)
        .on_pressing_change(move |s: &mut AppState, pressing, _tx| {
            let paths = paths_of(s);
            if pressing {
                press_down(&mut s.controls, &paths, key);
            } else {
                press_release(&mut s.controls, &paths);
            }
        })
        .on_long_press(move |s: &mut AppState, _ev, _tx| {
            let paths = paths_of(s);
            press_held(&mut s.controls, &paths, key);
        })
        .long_press_delay(HOLD_THRESHOLD)
}

/// Click-to-send key (HOME, Vol key −/+, rotary turns).
fn click_key(
    id: String,
    label: &'static str,
    outlined: bool,
    enabled: bool,
    send: impl Fn(&vuc::Paths) -> std::io::Result<()> + Copy + 'static,
) -> El {
    if !enabled {
        return disabled_key(id, label, outlined);
    }
    key_base(id, label, outlined).on_press(move |s: &mut AppState| {
        let paths = paths_of(s);
        dispatch(&mut s.controls, &paths, send);
    })
}

/// Small bordered button (GPUI `button_sm` restyled light).
fn small_button(
    id: &'static str,
    label: &'static str,
    on_press: impl Fn(&mut AppState, &mut Tx) + Copy + 'static,
) -> El {
    row()
        .key(id)
        .role("button")
        .label(label)
        .h(SMALL_H)
        .px(10.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border_strong())
        .child(text(label).font(label_style()).color(theme::ink()))
        .on_press(on_press)
}

/// Segmented control (GPUI `segments`, controls.rs:303-330 / main.rs:2971,
/// restyled light: gray track, white selected segment).
fn segment_track(
    id: &'static str,
    labels: &[&'static str],
    selected: &str,
    enabled: bool,
    on_pick: impl Fn(&mut AppState, usize) + Copy + 'static,
) -> El {
    row()
        .gap(2.0)
        .padding(3.0)
        .radius(theme::R_BTN + 3.0)
        .fill(theme::surface_subtle())
        .children(labels.iter().enumerate().map(|(i, label)| {
            let is_selected = *label == selected;
            let seg = row()
                .key(format!("{id}-{i}"))
                .role("button")
                .label(*label)
                .px(12.0)
                .py(5.0)
                .center_y()
                .justify_center()
                .radius(R_SEG)
                .fill(if is_selected {
                    theme::surface()
                } else {
                    theme::surface_subtle()
                })
                .shadow(
                    if is_selected { 1.0 } else { 0.0 },
                    if is_selected { 4.0 } else { 0.0 },
                    theme::shadow_color(),
                )
                .child(
                    text(*label)
                        .font(TextStyle::new(
                            theme::TEXT_CAPTION,
                            if is_selected { 600.0 } else { 400.0 },
                        ))
                        .color(if is_selected { theme::ink() } else { theme::ink2() }),
                );
            if enabled {
                seg.on_press(move |s: &mut AppState, _tx: &mut Tx| on_pick(s, i))
            } else {
                seg.disabled(true).opacity(0.45)
            }
        }))
}

// ---------------------------------------------------------------------------
// View
// ---------------------------------------------------------------------------

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    use vuc::Key as K;

    let snap = s.emu_proc.snapshot();
    let emu_running = snap.running;
    let paths = if emu_running { snap.vuc.clone() } else { vuc::Paths::default() };
    let ready = paths.queue.is_some();
    let home_only = !ready && paths.home.is_some();
    let (status_text, _) = connection_status(s);

    // Top hint (controls.rs:232-240).
    let hint = if ready {
        "Press and hold a button just as you would in the car."
    } else if emu_running {
        "Controls connect automatically when the VM reports its VuC paths."
    } else {
        "Launch the VM for panel controls or start the BSI loop below for CAN over TCP."
    };

    let held_key = s.controls.held;
    let is_held = |key: vuc::Key| held_key == Some(key);

    // --- Front panel ---
    let status_detail = if ready || home_only {
        s.controls
            .error
            .clone()
            .unwrap_or_else(|| status_text.to_string())
    } else {
        status_text.to_string()
    };
    let front = card(
        col()
            .w_full()
            .gap(10.0)
            .child(group_header("Front panel", Some(status_detail)))
            .child(strip(
                [
                    ("HOME", K::Home),
                    ("Media", K::Media),
                    ("Climate", K::Climate),
                    ("Options", K::Options),
                    ("Nav", K::Nav),
                ]
                .into_iter()
                .map(|(label, key)| {
                    if key == K::Home {
                        // HOME is click-to-send and works in home-only mode;
                        // it always carries the outlined style
                        // (controls.rs:262-268).
                        click_key(
                            format!("key-{}", key as u8),
                            label,
                            true,
                            ready || home_only,
                            |p| p.home(),
                        )
                    } else {
                        hold_key(format!("key-{}", key as u8), label, key, ready, is_held(key))
                    }
                })
                .collect(),
            ))
            .child(strip(
                [
                    ("Drive", K::Drive),
                    ("Phone", K::Phone),
                    ("Web", K::Web),
                    ("Config", K::Config),
                    ("Amplify", K::Amplify),
                ]
                .into_iter()
                .map(|(label, key)| {
                    hold_key(format!("key-{}", key as u8), label, key, ready, is_held(key))
                })
                .collect(),
            ))
            .child(
                row()
                    .w_full()
                    .gap(6.0)
                    .mt(6.0)
                    .children(
                        [
                            ("Vol key −", K::VolDown),
                            ("Vol key +", K::VolUp),
                            ("Vol press", K::Volume),
                        ]
                        .into_iter()
                        .map(|(label, key)| {
                            if key == K::Volume {
                                hold_key(
                                    format!("volkey-{}", key as u8),
                                    label,
                                    key,
                                    ready,
                                    is_held(key),
                                )
                            } else {
                                // Vol key −/+ send a single FMUX frame on click.
                                click_key(
                                    format!("volkey-{}", key as u8),
                                    label,
                                    false,
                                    ready,
                                    move |p| p.send(&[&key.fmux()]),
                                )
                            }
                        })
                        .collect::<Vec<_>>(),
                    ),
            )
            .child(
                row()
                    .w_full()
                    .gap(6.0)
                    .mt(6.0)
                    .children(
                        [
                            ("Vol −", Rotary::Volume, -1i8),
                            ("Vol +", Rotary::Volume, 1i8),
                            ("Knob −", Rotary::Wheel, -1i8),
                            ("Knob +", Rotary::Wheel, 1i8),
                        ]
                        .into_iter()
                        .enumerate()
                        .map(|(i, (label, rotary, steps))| {
                            click_key(
                                format!("rotary-{i}"),
                                label,
                                false,
                                ready,
                                move |p| p.send(&[&rotary.turn(steps)]),
                            )
                        })
                        .collect::<Vec<_>>(),
                    ),
            ),
    );

    // --- Steering wheel ---
    let wheel = card(
        col()
            .w_full()
            .gap(10.0)
            .child(group_header(
                "Steering wheel",
                Some("Hold for 0.8 s for a long press".to_string()),
            ))
            .child(strip(
                [
                    ("Voice", K::Voice),
                    ("Source", K::Source),
                    ("List", K::List),
                    ("Seek −", K::SeekDown),
                    ("Seek +", K::SeekUp),
                ]
                .into_iter()
                .map(|(label, key)| {
                    hold_key(format!("key-{}", key as u8), label, key, ready, is_held(key))
                })
                .collect(),
            ))
            .child(strip(
                [
                    ("Wheel", K::Wheel),
                    ("Wheel Phone", K::WheelPhone),
                    ("Mute", K::Mute),
                    ("Vol −", K::WheelDown),
                    ("Vol +", K::WheelUp),
                ]
                .into_iter()
                .map(|(label, key)| {
                    hold_key(format!("key-{}", key as u8), label, key, ready, is_held(key))
                })
                .collect(),
            )),
    );

    // --- BSI / Climate ---
    let bsi_ready = ready || s.controls.server.is_some();
    let st = s.controls.engine.state;
    let can_status = s
        .controls
        .server
        .as_ref()
        .map(|srv| format!("CAN / BSI loop · 127.0.0.1:{}", srv.port))
        .unwrap_or_else(|| "CAN / BSI loop stopped".to_string());

    let ignition_row = row()
        .w_full()
        .gap(KEY_GAP)
        .center_y()
        .child(
            row()
                .w(KEY_W)
                .child(text("Ignition").font(label_style()).color(theme::ink2())),
        )
        .child(segment_track(
            "ignition",
            &["Off", "On", "Run"],
            match st.ignition {
                Ignition::Off => "Off",
                Ignition::On => "On",
                Ignition::Run => "Run",
            },
            bsi_ready,
            |s: &mut AppState, i| {
                let ign = match i {
                    0 => Ignition::Off,
                    1 => Ignition::On,
                    _ => Ignition::Run,
                };
                change_bsi_app(s, move |b| b.ignition = ign);
            },
        ))
        .child(el().grow(1.0));

    let toggles: [(&'static str, bool, fn(&mut Bsi)); 7] = [
        ("A/C", st.ac == Ac::On, |b| {
            b.ac = if b.ac == Ac::On { Ac::Off } else { Ac::On }
        }),
        ("A/C MAX", st.before_max.is_some(), Bsi::max),
        ("Mono", st.mono, |b| b.mono ^= true),
        ("Recirc", st.recirc, |b| b.recirc ^= true),
        ("Demist", st.ac == Ac::Demist, Bsi::demist),
        ("Rear defrost", st.rear, |b| b.rear ^= true),
        ("S&S off", st.stop_start_off, |b| b.stop_start_off ^= true),
    ];
    let toggle_grid = col().w_full().gap(6.0).children(
        [&toggles[..4], &toggles[4..]]
            .into_iter()
            .enumerate()
            .map(|(row_idx, chunk)| {
                strip(
                    chunk
                        .iter()
                        .enumerate()
                        .map(|(i, &(label, on, change))| {
                            let base = row()
                                .key(format!("toggle-{}", row_idx * 4 + i))
                                .role("button")
                                .label(label)
                                .grow(1.0)
                                .h(BUTTON_H)
                                .center_y()
                                .justify_center()
                                .radius(R_KEY)
                                .fill(if on { theme::accent() } else { theme::surface() })
                                .border(
                                    1.0,
                                    if on { theme::accent() } else { theme::border_strong() },
                                )
                                .child(
                                    text(label).font(label_style()).color(if on {
                                        theme::accent_ink()
                                    } else {
                                        theme::ink()
                                    }),
                                );
                            if bsi_ready {
                                base.on_press(move |s: &mut AppState, _tx: &mut Tx| {
                                    change_bsi_app(s, change);
                                })
                            } else {
                                base.disabled(true).opacity(0.45)
                            }
                        })
                        .collect(),
                )
            })
            .collect::<Vec<_>>(),
    );
    let climate_row = row()
        .w_full()
        .gap(KEY_GAP)
        .child(
            row()
                .w(KEY_W)
                .h(BUTTON_H)
                .center_y()
                .child(text("Climate").font(label_style()).color(theme::ink2())),
        )
        .child(toggle_grid.grow(1.0));

    let fan = match st.fan {
        0 => "AUTO".to_string(),
        1 => "OFF".to_string(),
        n => n.to_string(),
    };
    let stepper = |label: &'static str, value: String, step: fn(&mut Bsi, i8)| {
        let btn = |sign: &'static str, d: i8| {
            let base = row()
                .key(format!("step-{label}-{sign}"))
                .role("button")
                .label(sign)
                .h(BUTTON_H)
                .px(8.0)
                .center_y()
                .justify_center()
                .radius(R_KEY)
                .fill(theme::surface())
                .border(1.0, theme::border_strong())
                .child(text(sign).font(label_style()).color(theme::ink()));
            if bsi_ready {
                base.on_press(move |s: &mut AppState, _tx: &mut Tx| {
                    change_bsi_app(s, move |b| step(b, d));
                })
            } else {
                base.disabled(true).opacity(0.45)
            }
        };
        col()
            .gap(4.0)
            .child(
                text(label)
                    .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                    .color(theme::ink3()),
            )
            .child(
                row()
                    .gap(6.0)
                    .center_y()
                    .child(btn("−", -1))
                    .child(
                        row()
                            .w(44.0)
                            .justify_center()
                            .child(text(value).font(mono_style()).color(theme::ink())),
                    )
                    .child(btn("+", 1)),
            )
    };
    let steppers = col()
        .w_full()
        .gap(8.0)
        .pt(8.0)
        .ml(HINT_INDENT)
        .child(
            row()
                .gap(16.0)
                .child(stepper("Temp L", degrees(st.temp[0]), |b, d| {
                    b.adjust_temp(0, d)
                }))
                .child(stepper("Temp R", degrees(st.temp[1]), |b, d| {
                    b.adjust_temp(1, d)
                }))
                .child(stepper("Centre", st.centre.to_string(), |b, d| {
                    b.centre = b.centre.saturating_add_signed(d).min(7);
                })),
        )
        .child(
            row()
                .gap(16.0)
                .child(stepper("Fan", fan, |b, d| {
                    b.fan = b.fan.saturating_add_signed(d).min(9);
                }))
                .child(stepper("Outside", format!("{} °C", st.exterior), |b, d| {
                    b.exterior = (b.exterior + d).clamp(-40, 85);
                })),
        );

    let bsi_group = card(
        col()
            .w_full()
            .gap(10.0)
            .child(group_header("BSI / Climate", Some(can_status)))
            .child(ignition_row)
            .child(climate_row)
            .child(steppers),
    );

    // --- CAN / BSI Loop panel (controls.rs:666-802) ---
    let loop_running = s.controls.server.is_some();
    let loop_status = s
        .controls
        .server
        .as_ref()
        .map(|srv| format!("127.0.0.1:{} · {}", srv.port, srv.status()))
        .unwrap_or_default();

    let mut can_body = col()
        .w_full()
        .gap(6.0)
        .child(
            row()
                .w_full()
                .gap(8.0)
                .center_y()
                .child(
                    text("CAN / BSI Loop")
                        .font(TextStyle::new(theme::TEXT_ROW, 600.0))
                        .color(theme::ink()),
                )
                .child(
                    row()
                        .grow(1.0)
                        .child(text(loop_status).font(mono_style()).color(theme::ink3())),
                )
                .child(small_button(
                    "bsi-toggle",
                    if loop_running {
                        "Stop BSI Loop"
                    } else {
                        "Start BSI Loop"
                    },
                    |s: &mut AppState, tx: &mut Tx| toggle_loop(s, tx),
                )),
        );

    if loop_running {
        let input_el = row()
            .key("can-input")
            .role("textbox")
            .label("CAN frame input")
            .grow(1.0)
            .h(28.0)
            .px(8.0)
            .center_y()
            .radius(theme::R_INPUT)
            .fill(theme::surface())
            .border(1.0, theme::border_strong())
            .focusable(true)
            .on_key(|s: &mut AppState, ev: &KeyEvent, _tx| {
                can_input_key(&mut s.controls, ev)
            })
            .on_paste(|s: &mut AppState, pasted: &str, _tx| {
                can_paste(&mut s.controls, pasted);
            })
            .child(if s.controls.input.is_empty() {
                text("id:hexdata").font(mono_style()).color(theme::ink3())
            } else {
                text(s.controls.input.clone())
                    .font(mono_style())
                    .color(theme::ink())
            });
        can_body = can_body
            .child(
                row()
                    .w_full()
                    .gap(6.0)
                    .center_y()
                    .child(input_el)
                    .child(small_button("can-send", "Send", |s: &mut AppState, _tx: &mut Tx| {
                        send_can(&mut s.controls);
                    })),
            )
            .child(
                col()
                    .key("can-history")
                    .w_full()
                    .h(64.0)
                    .scroll(ScrollSpec::default())
                    .px(8.0)
                    .py(4.0)
                    .gap(2.0)
                    .radius(theme::R_INPUT)
                    .fill(theme::surface_subtle())
                    .border(1.0, theme::border())
                    .children(
                        s.controls
                            .engine
                            .recent
                            .iter()
                            .rev()
                            .map(|line| text(line.clone()).font(mono_style()).color(theme::ink3()))
                            .collect::<Vec<_>>(),
                    ),
            );
    }
    if let Some(message) = &s.controls.feedback {
        can_body = can_body.child(
            text(message.clone())
                .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                .color(theme::warning_ink()),
        );
    }
    let can_panel = card(can_body);

    // --- Root ---
    let mut content = col()
        .w_full()
        .padding(theme::GUTTER)
        .gap(theme::SECTION_GAP)
        .child(hint_text(hint))
        .child(front)
        .child(wheel)
        .child(bsi_group)
        .child(can_panel);

    if loop_running {
        // Poll sentinel: a zero-size element whose key varies per view run so
        // `on_mount` re-fires every frame and drives one server poll per
        // frame (see the module doc, deviation 1).
        let seq = POLL_SENTINEL_SEQ.fetch_add(1, Ordering::Relaxed);
        content = content.child(
            el()
                .key(format!("bsi-poll-{seq}"))
                .size(0.0, 0.0)
                .on_mount(poll_bsi_loop),
        );
    }

    col()
        .w_full()
        .h_full()
        .fill(theme::bg())
        .scroll(ScrollSpec::default())
        .child(content)
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Read;
    use std::path::PathBuf;

    fn temp_queue(label: &str) -> PathBuf {
        let nanos = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        std::env::temp_dir().join(format!("rune_wp2_controls_{label}_{nanos}.queue"))
    }

    fn queue_paths(file: &PathBuf) -> vuc::Paths {
        vuc::Paths {
            queue: Some(file.clone()),
            ..vuc::Paths::default()
        }
    }

    fn read_queue(file: &PathBuf) -> String {
        let mut s = String::new();
        std::fs::File::open(file)
            .unwrap()
            .read_to_string(&mut s)
            .unwrap();
        s
    }

    /// Hex lines `Paths::send` writes for one key event, computed
    /// independently through the ported framing (vuc.rs `rtp_frame`). The
    /// phase → code table for `Key::Media` is pinned from vuc.rs
    /// (`Key::codes`, vuc.rs:329-346): Down → [0], Short → [5],
    /// Held → [0x0d], Release → [6].
    fn expected_event_lines(codes: &[u8]) -> String {
        let mut out = String::new();
        for (seq, code) in codes.iter().enumerate() {
            let payload = [vuc::VUC_KEY_CHANNEL, 1, vuc::Key::Media as u8, *code];
            let rtp = vuc::rtp_frame(seq as u8 & 31, &payload, 1).unwrap();
            for byte in rtp {
                out.push_str(&format!("{byte:02x}"));
            }
            out.push('\n');
        }
        out
    }

    #[test]
    fn degrees_mapping_matches_gpui() {
        assert_eq!(degrees(0), "LO");
        assert_eq!(degrees(22), "HI");
        assert_eq!(degrees(1), "14°");
        assert_eq!(degrees(11), "21°");
        assert_eq!(degrees(21), "28°");
    }

    #[test]
    fn connection_status_three_way_copy() {
        let none = vuc::Paths::default();
        assert_eq!(status_of(&none).0, "Waiting for VM…");
        let home_only = vuc::Paths {
            home: Some(PathBuf::from("/tmp/home-counter")),
            ..vuc::Paths::default()
        };
        assert_eq!(status_of(&home_only).0, "Connected · HOME only");
        let full = vuc::Paths {
            queue: Some(PathBuf::from("/tmp/inject-queue")),
            ..vuc::Paths::default()
        };
        assert_eq!(status_of(&full).0, "Connected");
    }

    /// Send-dependent scenarios retry on a fresh queue file: a concurrently
    /// running test that spawns a child process inherits this process's open
    /// fds (`std::process::Command` does not close them), so a foreign child
    /// can hold this test's queue-file flock for a few ms and make one send
    /// return WouldBlock. A persistent failure still fails after the retries.
    fn with_send_retry(body: impl Fn() -> bool) {
        for _ in 0..8 {
            if body() {
                return;
            }
            std::thread::sleep(Duration::from_millis(25));
        }
        panic!("scenario did not pass after 8 attempts (persistent failure)");
    }

    #[test]
    fn press_hold_release_writes_gpui_wire_bytes() {
        with_send_retry(|| {
            let file = temp_queue("hold");
            let paths = queue_paths(&file);
            let mut c = ControlsState::default();
            let key = vuc::Key::Media;

            // Short press: Down then Short.
            press_down(&mut c, &paths, key);
            if c.held != Some(key) || c.long {
                return false;
            }
            press_release(&mut c, &paths);
            if c.held.is_some() {
                return false;
            }
            if read_queue(&file)
                != format!("{}{}", expected_event_lines(&[0]), expected_event_lines(&[5]))
            {
                let _ = std::fs::remove_file(&file);
                return false;
            }

            // Long press: Down, Held at the threshold, Release on lift.
            std::fs::write(&file, "").unwrap();
            press_down(&mut c, &paths, key);
            press_held(&mut c, &paths, key);
            if !c.long {
                let _ = std::fs::remove_file(&file);
                return false;
            }
            press_release(&mut c, &paths);
            let ok = read_queue(&file)
                == format!(
                    "{}{}{}",
                    expected_event_lines(&[0]),
                    expected_event_lines(&[0x0d]),
                    expected_event_lines(&[6])
                );
            let _ = std::fs::remove_file(&file);
            ok
        });
    }

    #[test]
    fn press_while_held_is_ignored() {
        with_send_retry(|| {
            let file = temp_queue("reentrant");
            let paths = queue_paths(&file);
            let mut c = ControlsState::default();
            press_down(&mut c, &paths, vuc::Key::Media);
            press_down(&mut c, &paths, vuc::Key::Nav);
            let ok = c.held == Some(vuc::Key::Media);
            let _ = std::fs::remove_file(&file);
            ok
        });
    }

    #[test]
    fn dispatch_failure_records_control_error() {
        let paths = vuc::Paths::default(); // no queue → NotConnected
        let mut c = ControlsState::default();
        press_down(&mut c, &paths, vuc::Key::Media);
        assert_eq!(c.held, None);
        assert_eq!(c.error.as_deref(), Some("Control failed · Waiting for VM…"));
    }

    #[test]
    fn can_input_validation_matches_gpui() {
        let mut c = ControlsState::default();
        let key = |k: Key| KeyEvent { key: k, mods: Default::default() };

        // Hex, ':' and 'x' accepted; other characters rejected.
        for ch in ["1", "a", "F", ":", "x"] {
            assert!(can_input_key(&mut c, &key(Key::Text(ch.to_string()))));
        }
        assert_eq!(c.input, "1aF:x");
        can_input_key(&mut c, &key(Key::Text("g".to_string())));
        can_input_key(&mut c, &key(Key::Text("z".to_string())));
        assert_eq!(c.input, "1aF:x");

        // Backspace edits, escape clears.
        can_input_key(&mut c, &key(Key::Backspace));
        assert_eq!(c.input, "1aF:");
        can_input_key(&mut c, &key(Key::Escape));
        assert_eq!(c.input, "");

        // 22-char cap.
        for _ in 0..30 {
            can_input_key(&mut c, &key(Key::Text("a".to_string())));
        }
        assert_eq!(c.input.len(), 22);

        // Enter sends (no server → no-op) and is consumed; ⌘-Enter yields.
        assert!(can_input_key(&mut c, &key(Key::Enter)));
        let mut cmd = KeyEvent { key: Key::Enter, mods: Default::default() };
        cmd.mods.cmd = true;
        assert!(!can_input_key(&mut c, &cmd));

        // App shortcuts are not consumed while typing.
        assert!(!can_input_key(&mut c, &key(Key::Command('q'))));
    }

    #[test]
    fn can_paste_replaces_trimmed_to_22() {
        let mut c = ControlsState::default();
        c.input = "old".to_string();
        can_paste(&mut c, "  123:abcdef  \n");
        assert_eq!(c.input, "123:abcdef");
        can_paste(&mut c, &"a".repeat(40));
        assert_eq!(c.input.len(), 22);
    }

    #[test]
    fn change_bsi_sends_state_packets_and_commits() {
        with_send_retry(|| {
            let file = temp_queue("bsi");
            let paths = queue_paths(&file);
            let mut c = ControlsState::default();
            let before = c.engine.state;
            change_bsi(&mut c, &paths, |b| b.recirc = true);
            if !c.engine.state.recirc || c.engine.state == before {
                let _ = std::fs::remove_file(&file);
                return false;
            }
            // All four state packets were written through the VUC queue with
            // the same framing `Paths::send` uses (rtp_frame, crc type 1,
            // batch seq).
            let written = read_queue(&file);
            let expected: String = c
                .engine
                .state
                .packets()
                .iter()
                .enumerate()
                .map(|(seq, frame)| {
                    let rtp = vuc::rtp_frame(seq as u8 & 31, frame, 1).unwrap();
                    let mut line = String::new();
                    for byte in rtp {
                        line.push_str(&format!("{byte:02x}"));
                    }
                    line.push('\n');
                    line
                })
                .collect();
            let ok = written == expected;
            let _ = std::fs::remove_file(&file);
            ok
        });
    }

    #[test]
    fn change_bsi_commits_locally_when_server_exists() {
        let mut c = ControlsState::default();
        c.server = Some(bsi::Server::bind(0).unwrap());
        // No VUC queue at all: with a server the change still commits.
        change_bsi(&mut c, &vuc::Paths::default(), |b| b.mono = true);
        assert!(c.engine.state.mono);
        assert_eq!(c.error, None);
    }
}

