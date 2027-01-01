// SPDX-License-Identifier: GPL-3.0-or-later
//! PSA NAC Emulator native launcher — Rune port foundation.
//!
//! One window titled "PSA NAC Emulator", 600x720 pt default, 560x480 pt
//! minimum, light theme (near-white background, pink accent, gradient primary
//! action). Four placeholder views (Main, Controls, Settings, Setup) switch
//! via the segmented-control rail; headless snapshots use
//! `--scene main|controls|settings|setup` to render each one.
//!
//! Build:  `cargo build --release` (from `launcher-rune/`)
//! Run:    `cargo run --release`
//! Snap:   `cargo run --release -- --snap /tmp/rune-spike/main.png --scene main`
//!         (scenes: `main`, `controls`, `settings`, `setup`)

#![forbid(unsafe_code)]

mod state;
mod theme;
mod views;

use rune::{AppSpec, Cx, El, col, el, row, text};

use state::{AppState, View};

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
    rune::run(AppSpec::<AppState> {
        min_size: Some((theme::MIN_WINDOW_W, theme::MIN_WINDOW_H)),
        scenes: &[
            ("main", |s| s.view = View::Main),
            ("controls", |s| s.view = View::Controls),
            ("settings", |s| s.view = View::Settings),
            ("setup", |s| s.view = View::Setup),
        ],
        ..AppSpec::new(
            "PSA NAC Emulator",
            (theme::WINDOW_W, theme::WINDOW_H),
            AppState::new,
            view,
        )
    });
}
