// SPDX-License-Identifier: GPL-3.0-or-later
//! PSA NAC Emulator native launcher — Rune port shell (WP0 + WP4 core).
//!
//! Main owns the session controls. Other workspaces share a return bar.
//! Logs temporarily take the place of the Main or Settings editor.
//!
//! This file owns the shared shell: module wiring, window config, view
//! switching, keybinding dispatch (spec §3), and the shutdown/signal chain
//! (spec §5.3) — window close, app quit, and SIGHUP/SIGINT/SIGTERM all funnel
//! into `AppState::shutdown()`, which kills both process groups so no
//! orphaned QEMU holds a gate slot lock.
//!
//! Build:  `cargo build --release` (from `launcher-rune/`)
//! Run:    `cargo run --release`
//! Snap:   `cargo run -- --snap /tmp/rune-spike/main.png --scene main`
//!         (scenes: `main`, `controls`, `settings`, `setup`)

// `deny` (not `forbid`) so the two scoped, documented unsafe sites can opt
// back in with targeted `#[allow(unsafe_code)]`: the `bsi` module's clock-sync
// libc calls (WP2 decision, see docs/RUNE-PORT.md) and the process-group /
// signal libc calls in `runner.rs` and below. Everything else stays
// unsafe-free.
#![deny(unsafe_code)]

mod architecture;
#[allow(unsafe_code)]
// bsi.rs clock-sync libc calls (mktime/localtime_r/time) — WP2 integration decision, documented in docs/RUNE-PORT.md
mod bsi;
mod config;
mod runner;
mod setup; // WP3 — asset inspection/validation/preparation + prepare-assets CLI (docs/RUNE-PORT.md Stable API)
mod state;
mod theme;
mod ui_logic;
mod updater; // WP3 — release check / verified download+install / relaunch (docs/RUNE-PORT.md Stable API)
mod views;
mod vnc;
mod vuc;

use std::sync::atomic::{AtomicBool, Ordering};

use rune::tok::TextStyle;
use rune::{col, el, row, text, AppSpec, Color, Cx, El, Key, KeyEvent, ScrollSpec, Tx, Waker};

use crate::architecture::EmulationArch;
use crate::runner::{ActionState, ProcessSnapshot};
use crate::state::{AppState, SourceKind, UpdateState, View};
use crate::ui_logic::LogSeverity;

/// Set by the SIGHUP/SIGINT/SIGTERM handler; polled by `state::poll` (100 ms)
/// and by the watcher thread spawned in `AppState::set_waker`, which wakes the
/// UI so the quit happens even while the app is idle (spec §4.4, §5.3).
#[cfg(unix)]
pub(crate) static SHUTDOWN_REQUESTED: AtomicBool = AtomicBool::new(false);

#[cfg(unix)]
extern "C" fn on_shutdown_signal(_: libc::c_int) {
    SHUTDOWN_REQUESTED.store(true, Ordering::SeqCst);
}

/// Convert SIGHUP/SIGINT/SIGTERM into a normal quit so the window teardown
/// stops the emulator's process group instead of leaving an orphaned QEMU
/// holding the gate lock (mirrors launcher-rs/src/main.rs:3558-3575).
#[cfg(unix)]
#[allow(unsafe_code)] // libc::signal registration; handler body is async-signal-safe
fn install_signal_handlers() {
    // SAFETY: the handler only stores to an AtomicBool, which is
    // async-signal-safe.
    unsafe {
        for signal in [libc::SIGHUP, libc::SIGINT, libc::SIGTERM] {
            libc::signal(
                signal,
                on_shutdown_signal as *const () as libc::sighandler_t,
            );
        }
    }
}

/// AppSpec::setup — attach the UI waker to the background machinery.
fn setup(s: &mut AppState, waker: Waker) {
    s.set_waker(waker);
}

/// Global keybinding dispatch (spec §3). `Key::Command(c)` is Cmd on macOS
/// and Ctrl elsewhere, so one match arm covers both platforms. Launch/Stop
/// and Back yield to the Controls CAN input when it holds focus (spec §3
/// focus-yield policy).
fn on_key(s: &mut AppState, ev: &KeyEvent, tx: &mut Tx) -> bool {
    match &ev.key {
        Key::Command('q') => {
            tx.quit();
            true
        }
        Key::Command('k') => {
            s.act_open_controls();
            true
        }
        Key::Command(',') => {
            s.act_open_settings();
            true
        }
        Key::Command('l') => {
            s.act_toggle_logs();
            true
        }
        Key::Command('r') => {
            s.act_recheck();
            true
        }
        Key::Enter if ev.mods.cmd => {
            if s.can_input_focused(tx) {
                return false; // yield: Enter sends the typed CAN frame
            }
            s.act_launch_stop();
            true
        }
        Key::Escape => {
            if s.can_input_focused(tx) {
                return false; // yield: Escape clears the typed CAN frame
            }
            s.act_back();
            true
        }
        _ => false,
    }
}

// ---------------------------------------------------------------------------
// Shared chrome for the session and tool workspaces.

const APP_TITLE: &str = "PSA NAC Emulator";
const GITHUB_URL: &str = "https://github.com/rootedetc/psa-nac-emulation";
const ISSUES_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/issues";

const HEADER_H: f32 = 48.0;
const FOOTER_H: f32 = 36.0;

const TEXT_FOOTER: f32 = 11.5;
const TEXT_MONO: f32 = 11.0;
const TEXT_LOG: f32 = 11.0;

fn hairline() -> El {
    el().w_full().h(1.0).fill(theme::border())
}

fn kbd(hint: &'static str) -> El {
    text(hint)
        .font(TextStyle::new(TEXT_MONO, 400.0).mono())
        .color(theme::ink3())
}

/// Small bordered secondary button for the header and logs bar.
fn chrome_button_sm(key: &'static str, label: &'static str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(30.0)
        .px(12.0)
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .hover(theme::selection())
        .press(theme::border())
        .child(
            text(label)
                .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                .color(theme::ink2()),
        )
}

fn file_url(path: &std::path::Path) -> String {
    format!("file://{}", path.to_string_lossy().replace(' ', "%20"))
}

// ---------------------------------------------------------------------------
// Header (GPUI render header, main.rs:3253-3330)
// ---------------------------------------------------------------------------

fn titlebar_strip(inset: f32) -> El {
    let left = (inset + 20.0).max(theme::GUTTER);
    row()
        .key("titlebar-strip")
        .w_full()
        .h(38.0)
        .fill(theme::surface_subtle())
        .window_drag()
        .center_y()
        .pl(left)
        .pr(theme::GUTTER)
        .child(
            text(APP_TITLE)
                .font(TextStyle::new(theme::TEXT_CAPTION, 500.0))
                .color(theme::ink3()),
        )
}

/// 30px draggable traffic-light strip for the embedded Workspace view
/// (Task D) — same pattern as `titlebar_strip` but shorter, so the VM
/// display gets maximum vertical room in the 1280×780 window.
fn workspace_strip(inset: f32) -> El {
    let left = (inset + 14.0).max(theme::GUTTER);
    row()
        .key("workspace-strip")
        .w_full()
        .h(30.0)
        .window_drag()
        .center_y()
        .pl(left)
        .pr(theme::GUTTER)
        .child(
            text(APP_TITLE)
                .font(TextStyle::new(theme::TEXT_CAPTION, 500.0))
                .color(theme::ink3()),
        )
}

fn header(s: &AppState, inset: f32) -> El {
    let (title, icon) = match s.view {
        View::Main => return el(),
        View::Controls => ("Controls", theme::WHEEL),
        View::Settings => ("Settings", theme::ADJUST),
        View::Setup => ("Asset setup", "M2 6h7l2 2h11v12H2zM12 17v-6m-3 3 3-3 3 3"),
        // Workspace renders its own 30px strip in `view()` — no tool header.
        View::Workspace => return el(),
    };
    let top = row()
        .key("header-top")
        .w_full()
        .h(if inset > 0.0 { 36.0 } else { 10.0 })
        .window_drag();
    let mut title_row = row()
        .w_full()
        .h(46.0)
        .center_y()
        .gap(10.)
        .px(theme::GUTTER)
        .child(theme::symbol(icon, 22., theme::accent()))
        .child(
            text(title)
                .font(TextStyle::new(22., 600.))
                .color(theme::ink()),
        )
        .child(el().grow(1.));
    title_row = title_row.child(
        chrome_button_sm("header-back", "Back")
            .on_press(AppState::act_back),
    );
    col()
        .key("tool-header")
        .w_full()
        .fill(theme::surface_subtle())
        .child(top)
        .child(title_row)
        .child(hairline())
}
// ---------------------------------------------------------------------------
// Logs drawer (GPUI logs_panel, main.rs:1853-1968) — Main and Settings only.
// stick_bottom keeps the view pinned to the newest output (WP1 note,
// integration fix: Rune ScrollSpec::stick_bottom).
// ---------------------------------------------------------------------------

fn severity_color(line: &str) -> Color {
    match ui_logic::classify_log_line(line) {
        LogSeverity::Error => theme::fault(),
        LogSeverity::Warn => theme::warning_ink(),
        LogSeverity::Success => theme::success_ink(),
        LogSeverity::Normal => theme::ink2(),
    }
}

fn logs_panel(s: &AppState) -> El {
    let snap = if s.show_build {
        s.build_proc.snapshot()
    } else {
        s.emu_proc.snapshot()
    };
    let log_path = if s.show_build {
        s.build_proc.log_path()
    } else {
        s.emu_proc.log_path()
    }
    .map(|p| p.to_owned());
    let file_name = if s.show_build {
        "last-build.log"
    } else {
        "last-run.log"
    };

    // Card header: drawer toggle, shortcut hint, then the same bordered
    // secondary buttons the rest of the app uses.
    let mut bar = row()
        .w_full()
        .center_y()
        .gap(8.0)
        .px(12.0)
        .py(10.0);
    bar = bar.child(
        row()
            .key("logs-toggle")
            .role("button")
            .label("Toggle logs")
            .focusable(true)
            .center_y()
            .gap(6.0)
            .px(5.0)
            .py(2.0)
            .radius(4.0)
            .hover(theme::surface_subtle())
            .child(theme::symbol(theme::LOG, 16., theme::ink2()))
            .child(
                text(format!("Logs · {file_name}"))
                    .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                    .color(theme::ink()),
            )
            .on_press(|s: &mut AppState| s.act_toggle_logs()),
    );
    bar = bar.child(el().grow(1.0));
    bar = bar.child(kbd(if cfg!(target_os = "macos") {
        "⌘L"
    } else {
        "Ctrl L"
    }));
    if let Some(error) = &snap.log_error {
        bar = bar.child(
            text(error.clone())
                .font(TextStyle::new(theme::TEXT_ROW, 400.0))
                .color(theme::ink3())
                .truncate(),
        );
    } else if let Some(path) = log_path {
        bar = bar.child(chrome_button_sm("logs-open", "Open log").on_press(
            move |_: &mut AppState, tx: &mut Tx| {
                let _ = tx.open_url(&file_url(&path));
            },
        ));
    }
    if !snap.logs.is_empty() {
        bar = bar.child(chrome_button_sm("logs-copy", "Copy").on_press(
            |s: &mut AppState, tx: &mut Tx| {
                let logs = if s.show_build {
                    s.build_proc.snapshot().logs
                } else {
                    s.emu_proc.snapshot().logs
                };
                tx.copy(logs.join("\n"));
            },
        ));
    }
    bar = bar.child(
        chrome_button_sm("logs-close", "Close")
            .on_press(|s: &mut AppState| s.act_toggle_logs()),
    );

    let mut body = col()
        .key("workspace")
        .w_full()
        .grow(1.)
        .min_h(0.)
        .scroll(ScrollSpec { stick_bottom: true })
        .px(12.0)
        .py(12.0);
    if snap.logs.is_empty() {
        body = body.child(
            text("No log output yet — launch the emulator to see live logs here.")
                .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                .color(theme::ink3())
                .wrap(),
        );
    } else {
        for line in &snap.logs {
            body = body.child(
                text(line.clone())
                    .font(TextStyle::new(TEXT_LOG, 400.0).mono().lh(16.0))
                    .color(severity_color(line))
                    .wrap()
                    .wrap_anywhere(),
            );
        }
    }

    // White surface card with a subtle border, inset by the standard gutter
    // like the Asset setup / Settings content.
    col()
        .key("logs-panel")
        .w_full()
        .grow(1.)
        .min_h(0.)
        .px(theme::GUTTER)
        .py(12.0)
        .child(
            col()
                .w_full()
                .grow(1.)
                .min_h(0.)
                .fill(theme::surface())
                .border(1.0, theme::border())
                .radius(theme::R_BTN)
                .child(bar)
                .child(hairline())
                .child(body),
        )
}

// ---------------------------------------------------------------------------
// Footer (GPUI render footer + message priority, main.rs:3380-3556) — full
// spec §1.1 priority including the per-view branches (items 6-8), which the
// view-scoped footer could not reach.
// ---------------------------------------------------------------------------

fn footer_message(s: &AppState, snap: &ProcessSnapshot) -> String {
    if let Some(error) = &s.error_message {
        return error.clone();
    }
    let running = s.emu_proc.snapshot().running;
    let building = s.build_proc.snapshot().running;
    if running {
        let arch = if s.config.arch == EmulationArch::FastUsermode {
            "Fast VM"
        } else {
            "Native ARM"
        };
        return match s.launch_instant {
            Some(instant) => format!(
                "Running · {arch} · {}",
                ui_logic::format_elapsed(instant.elapsed())
            ),
            None => format!("Running · {arch}"),
        };
    }
    if building {
        return "Building QEMU…".into();
    }
    if s.setup_running {
        return "Preparing assets…".into();
    }
    if s.setup_online_running {
        return "Setting up NAC assets…".into();
    }
    match s.view {
        View::Settings => {
            return ui_logic::shorten_home_path(
                &s.config_path.to_string_lossy(),
                dirs::home_dir().as_deref(),
            );
        }
        View::Controls => {
            // BSI loop endpoint when running, else the connection status
            // (whose third arm is already "Waiting for VM…").
            if let Some(endpoint) = views::controls::bsi_endpoint(s) {
                return endpoint;
            }
            return views::controls::connection_status(s).0.to_string();
        }
        View::Setup => {
            if let Some(report) = &s.setup_report {
                let issues = report.validation.issues.len();
                return if report.validation.ready {
                    "Setup finished · assets ready".into()
                } else {
                    format!(
                        "Setup finished with {issues} issue{}",
                        if issues == 1 { "" } else { "s" }
                    )
                };
            }
            if let Some(insp) = &s.setup_inspection {
                let kind = match insp.kind {
                    SourceKind::Extracted => "extracted",
                    SourceKind::Prepared => "prepared",
                    SourceKind::Unknown => "unrecognized",
                };
                return format!("Source inspected · {kind}");
            }
            if s.setup_online_running {
                return "Online pipeline running · see log above".into();
            }
            if !s.setup_online_log.is_empty() {
                return "Online pipeline finished · see log above".into();
            }
            return "Choose a source and output, or use the online update pipeline".into();
        }
        View::Main => {}
        View::Workspace => {}
    }
    if let Some(code) = snap.exit_code.filter(|code| *code != 0) {
        return format!(
            "{} exited with code {code}",
            if s.show_build {
                "QEMU build"
            } else {
                "Emulator"
            }
        );
    }
    let status = s.status();
    if !status.firmware_ready {
        return String::new();
    }
    if s.config.arch == EmulationArch::Native && !status.qemu_ready {
        return String::new();
    }
    if matches!(s.update_state, UpdateState::Checking) {
        return "Checking for updates…".into();
    }
    if matches!(s.update_state, UpdateState::UpToDate) {
        return "Up to date".into();
    }
    let hooks = views::main::hooks_phrase(s);
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let ready = if fast {
        status.firmware_ready && !s.probing && s.fast_probe.as_ref().is_some_and(|p| p.ready)
    } else {
        status.action_state == ActionState::Ready
    };
    if ready && !fast && views::main::needs_rebuild(s) {
        return String::new();
    }
    if ready {
        let path = status
            .firmware_path
            .as_ref()
            .map(|p| p.to_string_lossy().into_owned())
            .unwrap_or_else(|| s.config.firmware_dir.clone());
        let short = ui_logic::shorten_home_path(&path, dirs::home_dir().as_deref());
        return format!("Ready · {short} · {} memory · {hooks}", s.config.memory);
    }
    format!("{} memory · {hooks}", s.config.memory)
}

fn footer_link(id: &'static str, label: &'static str, url: &'static str) -> El {
    // Rune's TextStyle has no underline and `hover` paints fill only (never
    // text color), so the link affordance is a 1px underline bar under the
    // label plus a subtle hover background.
    col()
        .key(id)
        .role("link")
        .label(label)
        .focusable(true)
        .center_y()
        .px(5.0)
        .py(2.0)
        .radius(4.0)
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(TEXT_FOOTER, 400.0))
                .color(theme::ink2()),
        )
        .child(el().w_full().h(1.0).fill(theme::ink2()))
        .on_press(move |_: &mut AppState, tx: &mut Tx| {
            let _ = tx.open_url(url);
        })
}

fn footer(s: &AppState, snap: &ProcessSnapshot, compact: bool) -> El {
    let message = footer_message(s, snap);
    // Mono message font on Settings/Controls (GPUI render footer).
    let style = if matches!(s.view, View::Settings | View::Controls) {
        TextStyle::new(TEXT_FOOTER, 400.0).mono()
    } else {
        TextStyle::new(TEXT_FOOTER, 400.0)
    };
    let message_text = text(message.clone())
        .key("footer-message")
        .help(message)
        .font(style)
        .color(theme::ink3())
        .truncate();
    let mut paging = row().gap(4.).center_y();
    // Always-visible, operable page controls at small window heights, even
    // when the OS is configured to hide scrollbars until the first gesture.
    if compact {
        for (label, path, delta) in [("Page up", theme::UP, -1), ("Page down", theme::DOWN, 1)] {
            paging = paging.child(
                row()
                    .key(label)
                    .role("button")
                    .label(label)
                    .help(label)
                    .focusable(true)
                    .size(26., 26.)
                    .center_y()
                    .justify_center()
                    .radius(4.)
                    .fill(theme::surface_subtle())
                    .hover(theme::selection())
                    .child(theme::symbol(path, 16., theme::ink()))
                    .on_press(move |_: &mut AppState, tx: &mut Tx| {
                        tx.scroll_page("workspace", delta)
                    }),
            );
        }
    }
    col().w_full().child(hairline()).child(
        row()
            .w_full()
            .center_y()
            .gap(14.0)
            .h(FOOTER_H)
            .px(theme::GUTTER)
            .child(el().grow(1.0).min_w(0.0).child(message_text))
            .child(
                text(format!("v{}", env!("CARGO_PKG_VERSION")))
                    .font(TextStyle::new(TEXT_FOOTER, 400.0))
                    .color(theme::ink3()),
            )
            .child(footer_link("footer-github", "GitHub", GITHUB_URL))
            .child(footer_link("footer-issues", "Issues", ISSUES_URL))
            .child(paging),
    )
}

// ---------------------------------------------------------------------------
// Root view — shared chrome around the active view (spec §1.1). All view
// switches route through AppState methods; the segmented switcher was
// removed in the integration pass (it duplicated the header buttons and
// bypassed open_setup, leaving Setup inspection stuck).
// ---------------------------------------------------------------------------

fn view(s: &AppState, cx: &mut Cx<AppState>) -> El {
    cx.focus_ring(2., 2., theme::accent());
    let compact = cx.window_size().1 < theme::WINDOW_H;
    let body = match s.view {
        View::Main => views::main::view(s, cx),
        View::Settings if s.logs_open => logs_panel(s),
        View::Controls => views::controls::view(s, cx),
        View::Settings => views::settings::view(s, cx),
        View::Setup => views::setup::view(s, cx),
        View::Workspace => views::workspace::view(s, cx),
    };
    let snap = if s.show_build {
        s.build_proc.snapshot()
    } else {
        s.emu_proc.snapshot()
    };
    let mut root = col().w_full().h_full().fill(theme::bg());
    let inset = cx.titlebar_inset();
    if s.view == View::Main {
        if inset > 0.0 {
            root = root.child(titlebar_strip(inset));
        }
    } else if s.view == View::Workspace {
        // Task D: the embedded VM workspace gets a slim 30px draggable
        // strip instead of the full tool header, so the display fills the
        // 1280×780 window cleanly.
        if inset > 0.0 {
            root = root.child(workspace_strip(inset));
        }
    } else {
        root = root.child(header(s, inset));
    }
    root.child(body)
        .child(footer(s, &snap, compact).key("footer"))
}

fn main() {
    // Closing a terminal or logging out sends SIGHUP/SIGTERM. Convert them
    // into a normal quit so the teardown stops the emulator's process group.
    #[cfg(unix)]
    install_signal_handlers();

    let spec = AppSpec::<AppState> {
        min_size: Some((theme::MIN_WINDOW_W, theme::MIN_WINDOW_H)),
        // Scenes route through the same AppState methods the UI uses, so a
        // headless Setup snap kicks source inspection exactly like a real
        // entry (integration fix: the old switcher set `view` directly and
        // left Setup stuck on "Inspecting source…").
        scenes: &[
            ("main", |s| s.act_back()),
            ("controls", |s| s.act_open_controls()),
            ("settings", |s| s.act_open_settings()),
            ("setup", |s| s.open_setup()),
            ("workspace", |s| s.view = View::Workspace),
        ],
        setup: Some(setup),
        poll: Some(state::poll),
        on_key: Some(on_key),
        ..AppSpec::new(
            APP_TITLE,
            (theme::WINDOW_W, theme::WINDOW_H),
            AppState::new,
            view,
        )
    };

    // Shutdown chain (spec §5.3): window close and app quit both stop both
    // process groups. `ManagedProcess::drop` is a further backstop. The
    // signal path arrives via `state::poll` → `Tx::quit` → `on_quit`.
    rune::App::new(spec)
        // Integrated transparent titlebar with modern macOS traffic-light margin.
        .chrome(rune::Chrome {
            traffic_lights: Some((14.0, 12.0)),
            ..rune::Chrome::DEFAULT
        })
        .on_close(|s: &mut AppState, _| s.shutdown())
        .on_quit(|s: &mut AppState, _| s.shutdown())
        .run();
}
