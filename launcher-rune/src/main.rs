// SPDX-License-Identifier: GPL-3.0-or-later
//! PSA NAC Emulator native launcher — Rune port shell (WP0 + WP4 core).
//!
//! One window titled "PSA NAC Emulator", 600x720 pt default, 560x480 pt
//! minimum, light theme (near-white background, pink accent, gradient primary
//! action). Views switch via the segmented-control rail; headless snapshots
//! use `--scene main|controls|settings|setup`.
//!
//! This file owns the shared shell: module wiring, window config, view
//! switching, keybinding dispatch (spec §3), and the shutdown/signal chain
//! (spec §5.3) — window close, app quit, and SIGHUP/SIGINT/SIGTERM all funnel
//! into `AppState::shutdown()`, which kills both process groups so no
//! orphaned QEMU holds a gate slot lock.
//!
//! Build:  `cargo build --release` (from `launcher-rune/`)
//! Run:    `cargo run --release`
//! Snap:   `cargo run --release -- --snap /tmp/rune-spike/main.png --scene main`
//!         (scenes: `main`, `controls`, `settings`, `setup`)

// `deny` (not `forbid`) so the two scoped, documented unsafe sites can opt
// back in with targeted `#[allow(unsafe_code)]`: the `bsi` module's clock-sync
// libc calls (WP2 decision, see docs/RUNE-PORT.md) and the process-group /
// signal libc calls in `runner.rs` and below. Everything else stays
// unsafe-free.
#![deny(unsafe_code)]

mod architecture;
#[allow(unsafe_code)] // bsi.rs clock-sync libc calls (mktime/localtime_r/time) — WP2 integration decision, documented in docs/RUNE-PORT.md
mod bsi;
mod config;
mod runner;
mod setup; // WP3 — asset inspection/validation/preparation + prepare-assets CLI (docs/RUNE-PORT.md Stable API)
mod state;
mod theme;
mod ui_logic;
mod updater; // WP3 — release check / verified download+install / relaunch (docs/RUNE-PORT.md Stable API)
mod vuc;
mod views;

use std::sync::atomic::{AtomicBool, Ordering};

use rune::{AppSpec, Cx, El, Key, KeyEvent, Tx, Waker, col, el, row, text};

use state::{AppState, View};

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

/// Root view: a segmented-control view switcher on top of the active view.
fn view(s: &AppState, cx: &mut Cx<AppState>) -> El {
    let body = match s.view {
        View::Main => views::main::view(s, cx),
        View::Controls => views::controls::view(s, cx),
        View::Settings => views::settings::view(s, cx),
        View::Setup => views::setup::view(s, cx),
    };

    // Segmented-control view switcher, styled like the reference Settings
    // panel tabs: gray track, white active segment.
    let switcher = row()
        .w_full()
        .justify_center()
        .padding(theme::GUTTER)
        .pb(0.0)
        .fill(theme::bg())
        .child(
            row()
                .gap(2.0)
                .padding(3.0)
                .radius(theme::R_BTN + 3.0)
                .fill(theme::surface_subtle())
                .children(View::ALL.iter().map(|v| {
                    let active = *v == s.view;
                    el()
                        .key(v.name())
                        .role("tab")
                        .label(v.name())
                        .focusable(true)
                        .px(14.0)
                        .py(6.0)
                        .radius(theme::R_BTN)
                        .fill(if active { theme::surface() } else { theme::surface_subtle() })
                        .shadow(if active { 1.0 } else { 0.0 }, if active { 4.0 } else { 0.0 }, theme::shadow_color())
                        .child(
                            text(v.name())
                                .font(rune::tok::TextStyle::new(
                                    theme::TEXT_ROW,
                                    if active { 600.0 } else { 400.0 },
                                ))
                                .color(if active { theme::ink() } else { theme::ink2() }),
                        )
                        .on_press(move |s: &mut AppState| s.view = *v)
                })),
        );

    col()
        .w_full()
        .h_full()
        .fill(theme::bg())
        .child(switcher)
        .child(body)
}

fn main() {
    // Closing a terminal or logging out sends SIGHUP/SIGTERM. Convert them
    // into a normal quit so the teardown stops the emulator's process group.
    #[cfg(unix)]
    install_signal_handlers();

    let spec = AppSpec::<AppState> {
        min_size: Some((theme::MIN_WINDOW_W, theme::MIN_WINDOW_H)),
        scenes: &[
            ("main", |s| s.view = View::Main),
            ("controls", |s| s.view = View::Controls),
            ("settings", |s| s.view = View::Settings),
            ("setup", |s| s.view = View::Setup),
        ],
        setup: Some(setup),
        poll: Some(state::poll),
        on_key: Some(on_key),
        ..AppSpec::new(
            "PSA NAC Emulator",
            (theme::WINDOW_W, theme::WINDOW_H),
            AppState::new,
            view,
        )
    };

    // Shutdown chain (spec §5.3): window close and app quit both stop both
    // process groups. `ManagedProcess::drop` is a further backstop. The
    // signal path arrives via `state::poll` → `Tx::quit` → `on_quit`.
    rune::App::new(spec)
        .on_close(|s: &mut AppState, _| s.shutdown())
        .on_quit(|s: &mut AppState, _| s.shutdown())
        .run();
}
