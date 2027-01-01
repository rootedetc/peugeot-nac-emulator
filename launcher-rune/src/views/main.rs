// SPDX-License-Identifier: GPL-3.0-or-later
//! Main view — light reference style (app-home pattern).
//!
//! **Owner: port agent A.** Replace this placeholder with the real main view
//! (launch controls, emulator status, readiness rail). Do not edit `theme.rs`,
//! `state.rs` or `main.rs` without noting it in the commit message.
//!
//! Layout follows reference #4 (app home): identity header with gradient icon
//! + bold title + version pill, subtitle line, one big gradient primary action,
//! quiet status rows below.

use rune::{Cx, El, col, el, row, text};

use crate::state::AppState;
use crate::theme;

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    // Identity header: gradient icon placeholder + title + version pill.
    let icon = el()
        .size(44.0, 44.0)
        .radius(theme::R_CARD)
        .linear_gradient(
            std::f32::consts::FRAC_PI_2,
            [(0.0, theme::gradient_from()), (1.0, theme::gradient_to())],
        );

    let title = text("PSA NAC Emulator")
        .font(rune::tok::TextStyle::new(theme::TEXT_TITLE, 700.0))
        .color(theme::ink());

    let version_pill = el()
        .px(10.0)
        .py(3.0)
        .radius(theme::R_PILL)
        .fill(theme::surface_subtle())
        .child(
            text("v0.1.0-rune")
                .font(rune::tok::TextStyle::new(theme::TEXT_CAPTION, 500.0))
                .color(theme::ink2()),
        );

    let header = row()
        .w_full()
        .gap(12.0)
        .center_y()
        .child(icon)
        .child(title)
        .child(version_pill);

    let subtitle = text("Native launcher for the Peugeot NAC head-unit emulator")
        .font(rune::tok::TextStyle::new(theme::TEXT_HINT, 400.0))
        .color(theme::ink2());

    // Primary action row: big gradient Launch button + secondary button.
    let launch_btn = el()
        .key("launch")
        .role("button")
        .label("Launch emulator")
        .focusable(true)
        .grow(1.0)
        .h(44.0)
        .radius(theme::R_BTN)
        .linear_gradient(
            std::f32::consts::FRAC_PI_2,
            [(0.0, theme::gradient_from()), (1.0, theme::gradient_to())],
        )
        .child(
            text("Launch")
                .font(rune::tok::TextStyle::new(theme::TEXT_ROW, 600.0))
                .color(theme::accent_ink()),
        )
        .on_press(|s: &mut AppState| s.status = "launching…".into());

    let secondary_btn = el()
        .key("prepare")
        .role("button")
        .label("Prepare assets")
        .focusable(true)
        .px(16.0)
        .h(44.0)
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border_strong())
        .child(
            text("Prepare…")
                .font(rune::tok::TextStyle::new(theme::TEXT_ROW, 600.0))
                .color(theme::ink()),
        )
        .on_press(|s: &mut AppState| s.status = "preparing…".into());

    let actions = row()
        .w_full()
        .gap(10.0)
        .child(secondary_btn)
        .child(launch_btn);

    // Quiet status rows below.
    let status_row = |label: &str, value: &str| {
        row()
            .w_full()
            .py(10.0)
            .child(
                text(label)
                    .font(rune::tok::TextStyle::new(theme::TEXT_BODY, 400.0))
                    .color(theme::ink2()),
            )
            .child(el().grow(1.0))
            .child(
                text(value)
                    .font(rune::tok::TextStyle::new(theme::TEXT_BODY, 500.0))
                    .color(theme::ink()),
            )
    };

    let status_card = col()
        .w_full()
        .padding(theme::CARD_PAD)
        .gap(4.0)
        .radius(theme::R_CARD)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .child(status_row("Status", &s.status))
        .child(el().w_full().h(1.0).fill(theme::border()))
        .child(status_row("QEMU slot", "—"))
        .child(el().w_full().h(1.0).fill(theme::border()))
        .child(status_row("Assets", "not configured"));

    col()
        .w_full()
        .h_full()
        .padding(theme::GUTTER)
        .gap(theme::SECTION_GAP)
        .fill(theme::bg())
        .child(header)
        .child(subtitle)
        .child(actions)
        .child(status_card)
        .child(el().grow(1.0))
        .child(
            text("port pending — main view")
                .font(rune::tok::TextStyle::new(theme::TEXT_CAPTION, 400.0))
                .color(theme::ink3()),
        )
}

/// Shared light-style placeholder body for views that don't have a custom
/// layout yet. Renders the view name + "port pending" in a white card.
pub fn placeholder(name: &str, status: &str) -> El {
    let title = text(name)
        .font(rune::tok::TextStyle::new(theme::TEXT_TITLE, 700.0))
        .color(theme::ink());
    let pending = text("port pending")
        .font(rune::tok::TextStyle::new(theme::TEXT_BODY, 400.0))
        .color(theme::ink3());
    let status_line = text(format!("status: {status}"))
        .font(rune::tok::TextStyle::new(theme::TEXT_HINT, 400.0))
        .color(theme::ink2());

    col()
        .w_full()
        .h_full()
        .padding(theme::GUTTER)
        .gap(theme::SECTION_GAP)
        .fill(theme::bg())
        .child(
            col()
                .w_full()
                .padding(theme::CARD_PAD)
                .gap(8.0)
                .radius(theme::R_CARD)
                .fill(theme::surface())
                .border(1.0, theme::border())
                .shadow(2.0, 8.0, theme::shadow_color())
                .child(title)
                .child(pending)
                .child(status_line),
        )
}
