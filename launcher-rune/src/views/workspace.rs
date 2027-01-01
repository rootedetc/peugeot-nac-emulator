// SPDX-License-Identifier: GPL-3.0-or-later.
//! Unified embedded VM workspace (Task C): the live NAC display beside BSI
//! telemetry and quick controls, with a collapsible emulator-log drawer.
//!
//! Layout (designed for a 1280×780 window; the root is a fixed, non-scrolling
//! flex layout that degrades by shrinking the display bezel):
//!
//! ```text
//! ┌─────────────────────────────────────────┬──────────────┐
//! │ main area (grows)                       │ sidebar 300  │
//! │  ┌───────────────────────────────────┐  │ ┌──────────┐ │
//! │  │ dark bezel #0E1319                │  │ │ BSI      │ │
//! │  │  live screen via pixels_fit       │  │ │ Telemetry│ │
//! │  │  or "Connecting…" placeholder     │  │ └──────────┘ │
//! │  └───────────────────────────────────┘  │ ┌──────────┐ │
//! │  [Stop] (status pill)        [Logs]     │ │ Quick    │ │
//! │                                         │ │ Controls │ │
//! ├─────────────────────────────────────────┴──────────────┤
//! │ logs drawer · 130pt · stick-bottom (workspace_logs_open) │
//! └─────────────────────────────────────────────────────────┘
//! ```
//!
//! ## AppState contract (Task D adds these to `state.rs`)
//!
//! * `pub vm_screen: rune::Pixels` — the live VNC frame handle. At the pinned
//!   Rune rev `Pixels::set` / `Pixels::update_rects` (rune-image
//!   `src/pixels/update.rs`) update the handle in place from any thread and
//!   wake the windows showing it, so the VNC client clones this handle (as
//!   `vnc.rs::VncClient::connect(addr, pixels, waker)` does) and frames flow
//!   without replacing the field or re-running this view.
//! * `pub fn vnc_connected(&self) -> bool`
//! * `pub fn vnc_frame_size(&self) -> (u16, u16)` — must agree with
//!   `vm_screen.size()` while connected: the pointer mapping below inverts
//!   the drawn image using this size. `(1920, 720)` when not connected.
//! * `pub fn vnc_pointer(&mut self, x: u16, y: u16, down: bool)` — forward to
//!   the VNC server. Must deliver the button release even when a degenerate
//!   mapping event was skipped, and release the button on disconnect.
//! * `pub workspace_logs_open: bool` — logs drawer toggle (default false).
//!
//! Stop uses the existing `AppState::shutdown()` — there is no
//! `stop_emulator`/`act_stop` in `state.rs`; `shutdown` is what
//! views/main.rs's "Stop emulator" button calls (it stops both process
//! groups, which is the safe teardown).
//!
//! ## Verified Rune APIs (pinned rev fa5b145)
//!
//! * `el().pixels_fit(&pixels, SurfaceFit::Fit)` draws the image centred and
//!   letterboxed — `SurfacePlace::CENTRED` is the default `surface_place`
//!   (rune-el `el/visual/cold.rs`). Its exact inverse is
//!   `SurfaceFit::Fit.source_point_clamped_scaled(SurfacePlace::CENTRED,
//!   [w, h], image_size, [x, y], scale)`: the `_scaled` variant because
//!   `Drag`/`PointerEvent` coordinates are logical layout points and
//!   `tx.scale()` is the display scale, while the unscaled
//!   `source_point_clamped` assumes device pixels at scale 1.0. Documented
//!   caveat: at a non-zero window origin the inversion can be off by ±1
//!   device pixel — irrelevant for touch mapping.
//! * `on_pressing_change` is strictly passive and carries no position, and
//!   `on_pointer_move_local` does not fire on press-down (the runtime hit-
//!   targets the press directly instead of dispatching a move). The gesture
//!   handler is therefore `on_drag`: the runtime queues its `Phase::Down`
//!   immediately on press whenever `on_drag` is present (rune-runtime
//!   `input/pointer/press.rs`), then `Move`s, then `Up` — `Up` also ends a
//!   cancelled gesture — each carrying element-local `x`, `y`, `w`, `h`.
//!
//! ## Mirrors of `views/controls.rs` privates
//!
//! Task C may not edit `controls.rs`, so `paths_of`, `toggle_bsi_loop`, the
//! press/hold/release helpers, `dispatch` and `degrees` are re-implemented
//! here against the same public `vuc`/`bsi` APIs with identical wire
//! behaviour (same `Paths::event`/`Paths::home`/`Paths::send` calls, same
//! 800 ms hold threshold, same `ControlsState.held`/`long` bookkeeping).
//! `controls::connection_status` and `controls::bsi_endpoint` are pub and
//! are reused directly.

use std::time::Duration;

use rune::tok::TextStyle;
use rune::{
    col, el, row, text, Color, Cx, Drag, El, Phase, ScrollSpec, SurfaceFit, SurfacePlace, Tx,
};

use crate::bsi;
use crate::state::AppState;
use crate::theme;
use crate::ui_logic::{self, LogSeverity};
use crate::vuc::{self, Ac, Ignition};

use super::controls;

// ---------------------------------------------------------------------------
// Metrics
// ---------------------------------------------------------------------------

/// Right sidebar width (pt).
const SIDEBAR_W: f32 = 300.0;
/// Logs drawer height (pt) — fixed, so opening it never reflows its content.
const LOG_DRAWER_H: f32 = 130.0;
/// Newest log lines rendered in the drawer (the rest stays in the log file).
const LOG_TAIL: usize = 60;
/// Quick-control key height (pt).
const KEY_H: f32 = 24.0;
/// Long-press threshold — matches the cockpit's assumed 800 ms and
/// `views/controls.rs`.
const HOLD_THRESHOLD: Duration = Duration::from_millis(800);

// Dark bezel inks (the light theme.rs carries no dark surface; the brief
// specifies the bezel color, these are its text/edge companions).
fn bezel() -> Color {
    Color::srgb(0x0E1319)
}
fn bezel_edge() -> Color {
    Color::srgb(0x232D3A)
}
fn bezel_ink() -> Color {
    Color::srgb(0xE6EDF3)
}
fn bezel_dim() -> Color {
    Color::srgb(0x8A98A8)
}

// ---------------------------------------------------------------------------
// Shared small pieces
// ---------------------------------------------------------------------------

fn hairline() -> El {
    el().w_full().h(1.0).fill(theme::border())
}

/// Mirror of `views/controls.rs::paths_of` (private there): the emulator's
/// observed VUC paths while it runs, else default. Render-safe (snapshot).
fn paths_of(s: &AppState) -> vuc::Paths {
    let snap = s.emu_proc.snapshot();
    if snap.running {
        snap.vuc
    } else {
        vuc::Paths::default()
    }
}

/// Mirror of `views/controls.rs::dispatch`: run one send, record the error
/// on `controls.error`, report success.
fn dispatch(
    s: &mut AppState,
    paths: &vuc::Paths,
    send: impl FnOnce(&vuc::Paths) -> std::io::Result<()>,
) -> bool {
    let result = send(paths);
    s.controls.error = result.err().map(|e| format!("Control failed · {e}"));
    s.controls.error.is_none()
}

/// Mirror of `views/controls.rs::press_down` (Down on press begin).
fn press_down(s: &mut AppState, key: vuc::Key) {
    if s.controls.held.is_some() {
        return;
    }
    let paths = paths_of(s);
    if !dispatch(s, &paths, |p| p.event(key, vuc::Phase::Down)) {
        return;
    }
    s.controls.long = false;
    s.controls.held = Some(key);
}

/// Mirror of `views/controls.rs::press_held` (Held once past the threshold).
fn press_held(s: &mut AppState, key: vuc::Key) {
    if s.controls.held != Some(key) {
        return;
    }
    let paths = paths_of(s);
    s.controls.long = dispatch(s, &paths, |p| p.event(key, vuc::Phase::Held));
}

/// Mirror of `views/controls.rs::press_release` (Short, or Release when the
/// hold threshold was passed).
fn press_release(s: &mut AppState) {
    let Some(key) = s.controls.held.take() else {
        return;
    };
    let phase = if s.controls.long {
        vuc::Phase::Release
    } else {
        vuc::Phase::Short
    };
    let paths = paths_of(s);
    dispatch(s, &paths, |p| p.event(key, phase));
}

/// Mirror of `views/controls.rs::toggle_loop` (private there). Starting only
/// binds + configures the server; the 5 ms poll is driven from `state::poll`
/// while `s.controls.server` exists, so it keeps running cross-view.
fn toggle_bsi_loop(s: &mut AppState) {
    s.controls.feedback = None;
    if s.controls.server.take().is_some() {
        // Stopped: state::poll stops polling once the server is gone.
    } else {
        let paths = paths_of(s);
        match bsi::Server::bind(0) {
            Err(e) => s.controls.feedback = Some(e.to_string()),
            Ok(mut server) => {
                server.configure_vuc(&paths);
                s.controls.server = Some(server);
            }
        }
    }
}

/// Temperature code → label. Verbatim table from `views/controls.rs::degrees`
/// (private there; copied so this view renders the same labels). The `.get()`
/// guard keeps the render path panic-free if a state code ever exceeds the
/// table (controls.rs indexes directly).
fn degrees(code: u8) -> String {
    const TABLE: [f32; 22] = [
        0., 14., 15., 16., 17., 18., 18.5, 19., 19.5, 20., 20.5, 21., 21.5, 22., 22.5, 23., 23.5,
        24., 25., 26., 27., 28.,
    ];
    match code {
        0 => "LO".into(),
        22 => "HI".into(),
        _ => match TABLE.get(code as usize) {
            Some(t) => format!("{t}°"),
            None => code.to_string(),
        },
    }
}

fn on_off(on: bool) -> &'static str {
    if on {
        "On"
    } else {
        "Off"
    }
}

/// Map an element-local logical point to a clamped source texel of the drawn
/// frame — the exact inverse of `pixels_fit(.., SurfaceFit::Fit)` (see the
/// module doc). Returns `None` only for degenerate sizes/points.
fn source_texel(s: &AppState, scale: f32, elem: [f32; 2], pt: [f32; 2]) -> Option<(u16, u16)> {
    let (fw, fh) = s.vnc_frame_size();
    if fw == 0 || fh == 0 {
        return None;
    }
    let [sx, sy] = SurfaceFit::Fit.source_point_clamped_scaled(
        SurfacePlace::CENTRED,
        elem,
        (u32::from(fw), u32::from(fh)),
        pt,
        scale,
    )?;
    // Continuous source coords → texel index, clamped into `0..size-1`.
    let x = sx.floor().clamp(0.0, f32::from(fw) - 1.0) as u16;
    let y = sy.floor().clamp(0.0, f32::from(fh) - 1.0) as u16;
    Some((x, y))
}

/// Log line severity color — mirrors the shell's private `severity_color`
/// (main.rs) over the pub `ui_logic::classify_log_line`.
fn severity_color(line: &str) -> Color {
    match ui_logic::classify_log_line(line) {
        LogSeverity::Error => theme::fault(),
        LogSeverity::Warn => theme::warning_ink(),
        LogSeverity::Success => theme::success_ink(),
        LogSeverity::Normal => theme::ink2(),
    }
}

// ---------------------------------------------------------------------------
// Building blocks
// ---------------------------------------------------------------------------

fn strip(children: Vec<El>) -> El {
    row().w_full().gap(6.0).children(children)
}

/// Card container: white surface, hairline border, standard radius.
fn card(key: &'static str, children: Vec<El>) -> El {
    col()
        .key(key)
        .w_full()
        .padding(10.0)
        .gap(6.0)
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .children(children)
}

/// Card header: semibold title + grow spacer + trailing element.
fn card_title(title: &'static str, trailing: El) -> El {
    row()
        .w_full()
        .center_y()
        .gap(8.0)
        .child(
            text(title)
                .font(TextStyle::new(theme::TEXT_ROW, 600.0))
                .color(theme::ink()),
        )
        .child(el().grow(1.0))
        .child(trailing)
}

/// One telemetry row: muted label column + mono value.
fn tele_row(label: &'static str, value: String) -> El {
    row()
        .w_full()
        .center_y()
        .gap(8.0)
        .child(
            text(label)
                .font(TextStyle::new(12.0, 400.0))
                .color(theme::ink3())
                .w(92.0),
        )
        .child(
            text(value)
                .font(TextStyle::new(12.5, 500.0).mono())
                .color(theme::ink())
                .truncate()
                .grow(1.0),
        )
}

/// Base visual for a pressable quick-control key. `outlined` = accent border
/// + text (held / HOME style, as in `views/controls.rs`).
fn key_base(id: String, label: &'static str, outlined: bool) -> El {
    row()
        .key(id)
        .role("button")
        .focusable(true)
        .label(label)
        .w(0.)
        .grow(1.0)
        .h(KEY_H)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(
            1.0,
            if outlined {
                theme::accent()
            } else {
                theme::border_strong()
            },
        )
        .hover(theme::selection())
        .press(theme::border())
        .child(
            text(label)
                .font(TextStyle::new(12.0, 500.0))
                .color(if outlined {
                    theme::accent()
                } else {
                    theme::ink()
                }),
        )
}

fn disabled_key(id: String, label: &'static str) -> El {
    row()
        .key(id)
        .role("button")
        .label(label)
        .disabled(true)
        .w(0.)
        .grow(1.)
        .h(KEY_H)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(12.0, 500.0))
                .color(theme::ink3()),
        )
}

/// Press-and-hold key: Down on press begin, Held at 800 ms, Short/Release on
/// press end — identical wire behaviour to `views/controls.rs::hold_key`.
fn hold_key(id: String, label: &'static str, key: vuc::Key, ready: bool, held: bool) -> El {
    if !ready {
        return disabled_key(id, label);
    }
    key_base(id, label, held)
        .on_pressing_change(move |s: &mut AppState, pressing, _tx| {
            if pressing {
                press_down(s, key);
            } else {
                press_release(s);
            }
        })
        .on_long_press(move |s: &mut AppState, _ev, _tx| press_held(s, key))
        .long_press_delay(HOLD_THRESHOLD)
}

/// Click-to-send key (HOME, Vol −/+): one frame on click.
fn click_key(
    id: String,
    label: &'static str,
    outlined: bool,
    enabled: bool,
    send: impl Fn(&vuc::Paths) -> std::io::Result<()> + Copy + 'static,
) -> El {
    if !enabled {
        return disabled_key(id, label);
    }
    key_base(id, label, outlined).on_press(move |s: &mut AppState| {
        let paths = paths_of(s);
        dispatch(s, &paths, send);
    })
}

/// BSI Loop start/stop button (mirrors `views/controls.rs::small_button`).
fn loop_button(running: bool) -> El {
    let label = if running {
        "Stop BSI Loop"
    } else {
        "Start BSI Loop"
    };
    row()
        .key("ws-bsi-loop")
        .role("button")
        .focusable(true)
        .label(label)
        .h(24.0)
        .px(10.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(if running {
            theme::surface_subtle()
        } else {
            theme::accent()
        })
        .hover(if running {
            theme::selection()
        } else {
            theme::accent_hover()
        })
        .press(if running {
            theme::border()
        } else {
            theme::pressed()
        })
        .child(
            text(label)
                .font(TextStyle::new(11.5, 500.0))
                .color(if running {
                    theme::ink()
                } else {
                    theme::accent_ink()
                }),
        )
        .on_press(|s: &mut AppState, _tx: &mut Tx| toggle_bsi_loop(s))
}

// ---------------------------------------------------------------------------
// Main area: display bezel + action strip
// ---------------------------------------------------------------------------

/// Dark bezel holding either the live screen (with pointer mapping) or the
/// connecting/offline placeholder — never a dead black rectangle.
fn display_area(s: &AppState) -> El {
    let connected = s.vnc_connected();
    let running = s.emu_proc.snapshot().running;
    let inner = if connected {
        el().key("ws-screen")
            .w_full()
            .grow(1.0)
            .min_h(0.0)
            .radius(6.0)
            .pixels_fit(&s.vm_screen, SurfaceFit::Fit)
            .on_drag(|s: &mut AppState, d: &mut Drag, tx: &mut Tx| {
                if !s.vnc_connected() {
                    return;
                }
                // Down and Move carry the button as down; Up (including a
                // cancelled gesture) releases it. Task D's `vnc_pointer`
                // must still deliver the release if this mapping is degenerate.
                let down = d.phase != Phase::Up;
                if let Some((x, y)) = source_texel(s, tx.scale(), [d.w, d.h], [d.x, d.y]) {
                    s.vnc_pointer(x, y, down);
                }
            })
    } else {
        let (title, hint, dot) = if running {
            (
                "Connecting to NAC display…",
                "The emulator is running — the live picture appears as soon as the display stream connects.",
                bezel_ink(),
            )
        } else {
            (
                "NAC display offline",
                "Launch the emulator to see the live NAC screen here.",
                bezel_dim(),
            )
        };
        col()
            .w_full()
            .grow(1.0)
            .min_h(0.0)
            .center()
            .gap(8.0)
            .child(
                row()
                    .center_y()
                    .gap(8.0)
                    .child(el().size(8.0, 8.0).radius(theme::R_PILL).fill(dot))
                    .child(
                        text(title)
                            .font(TextStyle::new(15.0, 500.0))
                            .color(bezel_ink()),
                    ),
            )
            .child(
                text(hint)
                    .font(TextStyle::new(12.5, 400.0))
                    .color(bezel_dim())
                    .wrap(),
            )
    };
    col()
        .key("ws-bezel")
        .w_full()
        .h(355.0)
        .padding(0.0)
        .radius(8.0)
        .fill(bezel())
        .border(1.0, bezel_edge())
        .child(inner)
}

/// Compact strip under the display: Stop, live status pill, Logs toggle.
fn action_strip(s: &AppState) -> El {
    let running = s.emu_proc.snapshot().running;
    let connected = s.vnc_connected();
    let (fw, fh) = s.vnc_frame_size();

    // Stop — bordered danger button, disabled while nothing runs. Uses
    // `AppState::shutdown` (the existing "Stop emulator" action).
    let stop = if running {
        row()
            .key("ws-stop")
            .role("button")
            .focusable(true)
            .label("Stop")
            .h(30.0)
            .px(14.0)
            .center_y()
            .justify_center()
            .radius(theme::R_BTN)
            .border(1.0, theme::fault())
            .hover(theme::selection())
            .press(theme::border())
            .child(
                text("Stop")
                    .font(TextStyle::new(13.0, 600.0))
                    .color(theme::fault()),
            )
            .on_press(|s: &mut AppState, _tx: &mut Tx| s.shutdown())
    } else {
        row()
            .key("ws-stop")
            .role("button")
            .label("Stop")
            .disabled(true)
            .h(30.0)
            .px(14.0)
            .center_y()
            .justify_center()
            .radius(theme::R_BTN)
            .border(1.0, theme::border())
            .child(
                text("Stop")
                    .font(TextStyle::new(13.0, 600.0))
                    .color(theme::ink3()),
            )
    };

    // Status pill: three honest states (connected / connecting / offline).
    let (dot, pill_text, pill_ink) = if connected {
        (
            theme::success_ink(),
            format!("Connected · {fw}×{fh}"),
            theme::ink2(),
        )
    } else if running {
        (
            theme::warning_ink(),
            "Connecting…".to_string(),
            theme::ink3(),
        )
    } else {
        (theme::ink3(), "Display offline".to_string(), theme::ink3())
    };
    let pill = row()
        .key("ws-status")
        .h(30.0)
        .px(10.0)
        .center_y()
        .gap(6.0)
        .radius(theme::R_BTN)
        .fill(theme::surface_subtle())
        .border(1.0, theme::border())
        .child(el().size(7.0, 7.0).radius(theme::R_PILL).fill(dot))
        .child(
            text(pill_text)
                .font(TextStyle::new(12.0, 500.0).mono())
                .color(pill_ink),
        );

    // Logs toggle — accent-outlined while the drawer is open.
    let open = s.workspace_logs_open;
    let logs_toggle = row()
        .key("ws-logs-toggle")
        .role("button")
        .focusable(true)
        .label("Logs")
        .checked(open)
        .h(30.0)
        .px(12.0)
        .center_y()
        .justify_center()
        .gap(6.0)
        .radius(theme::R_BTN)
        .fill(if open {
            theme::selection()
        } else {
            theme::surface()
        })
        .border(
            1.0,
            if open {
                theme::accent()
            } else {
                theme::border()
            },
        )
        .hover(theme::selection())
        .press(theme::border())
        .child(theme::symbol(
            theme::LOG,
            15.0,
            if open { theme::accent() } else { theme::ink2() },
        ))
        .child(
            text("Logs")
                .font(TextStyle::new(13.0, 500.0))
                .color(if open { theme::accent() } else { theme::ink() }),
        )
        .on_press(|s: &mut AppState, _tx: &mut Tx| {
            s.workspace_logs_open = !s.workspace_logs_open;
        });

    row()
        .w_full()
        .center_y()
        .gap(10.0)
        .child(stop)
        .child(pill)
        .child(el().grow(1.0))
        .child(logs_toggle)
}

fn main_area(s: &AppState) -> El {
    col()
        .grow(1.0)
        .min_w(0.0)
        .min_h(0.0)
        .padding(16.0)
        .gap(10.0)
        .child(display_area(s))
        .child(action_strip(s))
}

// ---------------------------------------------------------------------------
// Right sidebar: BSI telemetry + quick controls
// ---------------------------------------------------------------------------

/// BSI Telemetry card: read-only grid over `s.controls.engine.state` plus
/// the BSI Loop start/stop button.
fn bsi_card(s: &AppState) -> El {
    let st = s.controls.engine.state;
    let loop_running = s.controls.server.is_some();
    let vuc_strict = s.controls.engine.vuc_strict;
    let refused = s.controls.engine.vuc_refused_count;
    let preset_spec = s.config.car_preset_spec();

    let fan = match st.fan {
        0 => "AUTO".to_string(),
        1 => "OFF".to_string(),
        n => n.to_string(),
    };
    let ac = match st.ac {
        Ac::On => "On",
        Ac::Demist => "Demist",
        Ac::Off => "Off",
    };
    let ac = if st.before_max.is_some() {
        format!("{ac} MAX")
    } else {
        ac.to_string()
    };
    let ignition = match st.ignition {
        Ignition::Off => "Off",
        Ignition::On => "On",
        Ignition::Run => "Run",
    };

    let (caption, caption_color) = if let Some(error) = &s.controls.feedback {
        (error.clone(), theme::warning_ink())
    } else if let Some(srv) = &s.controls.server {
        (format!("Loop active · 127.0.0.1:{}", srv.port), theme::ink3())
    } else {
        ("Local vehicle state".to_string(), theme::ink3())
    };

    let rows = [
        ("Ignition", ignition.to_string()),
        ("Exterior", format!("{} °C", st.exterior)),
        ("Cabin L", degrees(st.temp[0])),
        ("Cabin R", degrees(st.temp[1])),
        ("Fan", fan),
        ("A/C", ac),
        ("Recirc", on_off(st.recirc).to_string()),
        ("Rear defrost", on_off(st.rear).to_string()),
        (
            "Start/Stop",
            if st.stop_start_off {
                "Disabled"
            } else {
                "Enabled"
            }
            .to_string(),
        ),
        (
            "Preset",
            preset_spec.unwrap_or_else(|| "dump".to_string()),
        ),
    ];

    let vuc_label = if refused > 0 {
        format!(
            "VuC: {} ({} {})",
            if vuc_strict { "Strict" } else { "Open" },
            refused,
            if vuc_strict { "blocked" } else { "flagged" }
        )
    } else {
        format!("VuC: {}", if vuc_strict { "Strict" } else { "Open" })
    };
    let vuc_toggle = row()
        .key("ws-vuc-filter")
        .role("button")
        .focusable(true)
        .label("Toggle VuC CAN filter")
        .h(22.0)
        .px(8.0)
        .center_y()
        .justify_center()
        .radius(theme::R_PILL)
        .fill(if vuc_strict {
            theme::surface_subtle()
        } else {
            theme::selection()
        })
        .hover(theme::selection())
        .press(theme::border())
        .child(
            text(vuc_label)
                .font(TextStyle::new(10.5, 600.0).mono())
                .color(if vuc_strict {
                    theme::ink2()
                } else {
                    theme::warning_ink()
                }),
        )
        .on_press(|s: &mut AppState, _tx: &mut Tx| {
            let next = !s.controls.engine.vuc_strict;
            s.controls.engine.vuc_strict = next;
            s.config.vuc_strict = next;
            s.persist();
        });

    card(
        "ws-bsi-card",
        vec![
            card_title("BSI Telemetry", loop_button(loop_running)),
            row().w_full().center_y().gap(6.0).child(
                text(caption)
                    .font(TextStyle::new(11.0, 400.0).mono())
                    .color(caption_color)
                    .truncate(),
            ),
            row().w_full().center_y().child(vuc_toggle),
            col().w_full().gap(2.0).children(
                rows.into_iter()
                    .map(|(label, value)| tele_row(label, value))
                    .collect::<Vec<_>>(),
            ),
        ],
    )
}

/// Quick Controls card: compact grid of the key front-panel / steering-wheel
/// buttons, reusing the same `vuc` trigger paths as `views/controls.rs`.
fn quick_card(s: &AppState) -> El {
    use vuc::Key as K;

    let paths = paths_of(s);
    let ready = paths.queue.is_some();
    let home_only = !ready && paths.home.is_some();
    let (status_text, status_color) = controls::connection_status(s);
    // Mirror controls.rs's status detail: a send error overrides the
    // connection status while the panel is usable.
    let (caption, caption_color) = if ready || home_only {
        match &s.controls.error {
            Some(error) => (error.clone(), theme::fault()),
            None => (status_text.to_string(), status_color),
        }
    } else {
        (status_text.to_string(), status_color)
    };

    let held_key = s.controls.held;
    let is_held = |key: vuc::Key| held_key == Some(key);
    let key_id = |key: vuc::Key| format!("ws-key-{:02x}", key as u8);

    let grid = col().w_full().gap(4.0).children(vec![
        strip(vec![
            click_key(key_id(K::Home), "HOME", true, ready || home_only, |p| {
                p.home()
            }),
            hold_key(
                key_id(K::Media),
                "Media",
                K::Media,
                ready,
                is_held(K::Media),
            ),
        ]),
        strip(vec![
            hold_key(key_id(K::Nav), "Nav", K::Nav, ready, is_held(K::Nav)),
            hold_key(
                key_id(K::Phone),
                "Phone",
                K::Phone,
                ready,
                is_held(K::Phone),
            ),
        ]),
        strip(vec![
            hold_key(
                key_id(K::Climate),
                "Climate",
                K::Climate,
                ready,
                is_held(K::Climate),
            ),
            hold_key(
                key_id(K::Config),
                "Settings",
                K::Config,
                ready,
                is_held(K::Config),
            ),
        ]),
        strip(vec![
            hold_key(
                key_id(K::Options),
                "Back",
                K::Options,
                ready,
                is_held(K::Options),
            ),
            hold_key(key_id(K::Mute), "Mute", K::Mute, ready, is_held(K::Mute)),
        ]),
        strip(vec![
            click_key(key_id(K::VolDown), "Vol −", false, ready, |p| {
                p.send(&[&K::VolDown.fmux()])
            }),
            click_key(key_id(K::VolUp), "Vol +", false, ready, |p| {
                p.send(&[&K::VolUp.fmux()])
            }),
        ]),
    ]);

    let mut children = vec![
        card_title("Quick Controls", el()),
        text(caption)
            .font(TextStyle::new(11.0, 400.0).mono())
            .color(caption_color)
            .truncate(),
        grid,
    ];
    if ready {
        children.push(
            text("Hold a button just like in the car.")
                .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                .color(theme::ink3())
                .wrap(),
        );
    }
    card("ws-quick-card", children)
}

fn sidebar(s: &AppState) -> El {
    col()
        .w(SIDEBAR_W)
        .min_h(0.0)
        .scroll(ScrollSpec::default())
        .child(
            col()
                .w_full()
                .padding(10.0)
                .gap(8.0)
                .child(bsi_card(s))
                .child(quick_card(s)),
        )
}

// ---------------------------------------------------------------------------
// Bottom logs drawer
// ---------------------------------------------------------------------------

/// Repetitive heartbeat/polling log fragments hidden from the Workspace Logs
/// drawer so real boot milestones, errors, and warnings stay readable.
/// Full raw output is still preserved in `ManagedProcess` and `last-run.log`.
const LOG_SPAM_PATTERNS: &[&str] = &[
    "NAC_MOCK_RADIO_TX",
    "NAC_MOCK_RADIO_RX",
    "NAC_MOCK_RADIO_CMD",
    "Time has been changed",
    "NAC_VUC_TX",
    "NAC_VUC_RX",
    "NAC_VUC_INJECT",
    "VUC ECSPI1",
    "BSI_TX",
    "NAC_STOCK_FB",
    "NAC_BOOT_SPLASH",
    "nac-boot-splash",
    "LC: Error opening RTP",
    "WFAP508",
    "fileCreated/tmp//sem is not present",
    "RX FIFO has overflowed",
    "NAC_MOCK_VEHICLE_SET",
];

fn is_workspace_log_spam(line: &str) -> bool {
    LOG_SPAM_PATTERNS.iter().any(|pat| line.contains(pat))
}

/// Fixed-height log drawer over the emulator's run log. `stick_bottom` keeps
/// the view pinned to the newest line, so appending output never jumps.
fn logs_drawer(s: &AppState) -> El {
    let snap = s.emu_proc.snapshot();
    // `ProcessSnapshot` carries `logs` (there is no `log_lines` field).
    // Filter repetitive heartbeat/polling spam from the drawer display while
    // keeping full raw output intact in `ManagedProcess` and `last-run.log`.
    let filtered: Vec<&String> = snap
        .logs
        .iter()
        .filter(|line| !is_workspace_log_spam(line))
        .collect();
    let tail = &filtered[filtered.len().saturating_sub(LOG_TAIL)..];
    let copy_text: String = tail
        .iter()
        .map(|line| line.as_str())
        .collect::<Vec<_>>()
        .join("\n");

    let header = row()
        .w_full()
        .h(30.0)
        .center_y()
        .gap(8.0)
        .px(12.0)
        .child(theme::symbol(theme::LOG, 15.0, theme::ink2()))
        .child(
            text("Emulator log")
                .font(TextStyle::new(theme::TEXT_ROW, 600.0))
                .color(theme::ink()),
        )
        .child(
            text("last-run.log")
                .font(TextStyle::new(11.0, 400.0).mono())
                .color(theme::ink3()),
        )
        .child(el().grow(1.0))
        .child(
            row()
                .key("ws-logs-copy")
                .role("button")
                .focusable(true)
                .label("Copy")
                .h(24.0)
                .px(10.0)
                .center_y()
                .justify_center()
                .radius(theme::R_BTN)
                .fill(theme::surface())
                .border(1.0, theme::border())
                .hover(theme::selection())
                .press(theme::border())
                .child(
                    text("Copy")
                        .font(TextStyle::new(12.0, 500.0))
                        .color(theme::ink2()),
                )
                .on_press(move |_: &mut AppState, tx: &mut Tx| {
                    tx.copy(copy_text.clone());
                }),
        )
        .child(
            row()
                .key("ws-logs-close")
                .role("button")
                .focusable(true)
                .label("Close")
                .h(24.0)
                .px(10.0)
                .center_y()
                .justify_center()
                .radius(theme::R_BTN)
                .fill(theme::surface())
                .border(1.0, theme::border())
                .hover(theme::selection())
                .press(theme::border())
                .child(
                    text("Close")
                        .font(TextStyle::new(12.0, 500.0))
                        .color(theme::ink2()),
                )
                .on_press(|s: &mut AppState, _tx: &mut Tx| s.workspace_logs_open = false),
        );

    let mut body = col()
        .key("ws-logs-body")
        .w_full()
        .grow(1.0)
        .min_h(0.0)
        .scroll(ScrollSpec { stick_bottom: true })
        .selection_group(true)
        .px(12.0)
        .py(6.0)
        .gap(1.0);
    if tail.is_empty() {
        body = body.child(
            text("No log output yet — launch the emulator to see live logs here.")
                .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                .color(theme::ink3())
                .wrap(),
        );
    } else {
        for &line in tail {
            body = body.child(
                text(line.clone())
                    .font(TextStyle::new(11.0, 400.0).mono().lh(15.0))
                    .color(severity_color(line))
                    .selectable(true)
                    .wrap()
                    .wrap_anywhere(),
            );
        }
    }

    col()
        .key("ws-logs")
        .w_full()
        .h(220.0)
        .fill(theme::surface())
        .child(hairline())
        .child(header)
        .child(hairline())
        .child(body)
}

// ---------------------------------------------------------------------------
// View
// ---------------------------------------------------------------------------

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    let mut root = col().w_full().grow(1.0).min_h(0.0).fill(theme::bg()).child(
        row()
            .w_full()
            .grow(1.0)
            .min_h(0.0)
            .child(main_area(s))
            .child(el().w(1.0).fill(theme::border()))
            .child(sidebar(s)),
    );
    if s.workspace_logs_open {
        root = root.child(logs_drawer(s));
    }
    root
}
