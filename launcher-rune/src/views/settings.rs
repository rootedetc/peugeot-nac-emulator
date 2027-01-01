// SPDX-License-Identifier: GPL-3.0-or-later
//! Settings view — light reference style (Settings panel pattern).
//!
//! **Owner: port agent B.** Replace this placeholder with the real settings
//! view (asset paths, emulator options, theme preferences). Do not edit
//! `theme.rs`, `state.rs` or `main.rs` without noting it in the commit message.
//!
//! Layout follows reference #3 (Settings panel): segmented-control tabs,
//! checkbox rows with pink accent, section headers with gray descriptions,
//! one pink accent action button in the footer.

use rune::{Cx, El, col, el, row, text};

use crate::state::AppState;
use crate::theme;

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    // Segmented-control tabs (General / Controls), like the reference.
    let tab = |label: &str, active: bool| {
        el()
            .key(format!("tab-{label}"))
            .role("tab")
            .label(label)
            .focusable(true)
            .px(14.0)
            .py(6.0)
            .radius(theme::R_BTN)
            .fill(if active { theme::surface() } else { theme::surface_subtle() })
            .child(
                text(label)
                    .font(rune::tok::TextStyle::new(theme::TEXT_ROW, if active { 600.0 } else { 400.0 }))
                    .color(if active { theme::ink() } else { theme::ink2() }),
            )
    };

    let tabs = row()
        .gap(2.0)
        .padding(3.0)
        .radius(theme::R_BTN + 3.0)
        .fill(theme::surface_subtle())
        .child(tab("General", true))
        .child(tab("Controls", false));

    let header = row()
        .w_full()
        .center_y()
        .child(
            text("Settings")
                .font(rune::tok::TextStyle::new(theme::TEXT_TITLE, 700.0))
                .color(theme::ink()),
        )
        .child(el().grow(1.0))
        .child(tabs);

    // Checkbox row with pink accent, like the reference.
    let checkbox_row = |label: &str, checked: bool| {
        let box_el = el()
            .size(20.0, 20.0)
            .radius(theme::R_CHECKBOX)
            .fill(if checked { theme::accent() } else { theme::surface() })
            .border(1.0, if checked { theme::accent() } else { theme::border_strong() })
            .child(if checked {
                text("✓")
                    .font(rune::tok::TextStyle::new(12.0, 700.0))
                    .color(theme::accent_ink())
            } else {
                text("")
            });

        row()
            .w_full()
            .py(8.0)
            .gap(10.0)
            .center_y()
            .child(box_el)
            .child(
                text(label)
                    .font(rune::tok::TextStyle::new(theme::TEXT_BODY, 400.0))
                    .color(theme::ink()),
            )
    };

    let section_header = |title: &str, desc: &str| {
        col()
            .w_full()
            .gap(2.0)
            .child(
                text(title)
                    .font(rune::tok::TextStyle::new(theme::TEXT_ROW, 600.0))
                    .color(theme::ink()),
            )
            .child(
                text(desc)
                    .font(rune::tok::TextStyle::new(theme::TEXT_HINT, 400.0))
                    .color(theme::ink2()),
            )
    };

    let divider = || el().w_full().h(1.0).fill(theme::border());

    let body = col()
        .w_full()
        .padding(theme::CARD_PAD)
        .gap(12.0)
        .radius(theme::R_CARD)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .shadow(2.0, 8.0, theme::shadow_color())
        .child(section_header("Global settings", "Applied to every emulator session"))
        .child(checkbox_row("Hardware 2D offload (nac-gal2d)", true))
        .child(checkbox_row("Snapshot mode (snapshot=on)", true))
        .child(checkbox_row("Skip intro splash", false))
        .child(checkbox_row("Show boot log drawer", true))
        .child(divider())
        .child(section_header("QEMU", "Gate slot and memory limits"))
        .child(checkbox_row("Auto-select free gate slot", true))
        .child(checkbox_row("Caffeinate host during boot", false));

    // Footer: hint text + one pink accent action.
    let footer = row()
        .w_full()
        .center_y()
        .child(
            text("Changes apply to the next launch")
                .font(rune::tok::TextStyle::new(theme::TEXT_HINT, 400.0))
                .color(theme::ink2()),
        )
        .child(el().grow(1.0))
        .child(
            el()
                .key("set-defaults")
                .role("button")
                .label("Set defaults")
                .focusable(true)
                .px(16.0)
                .py(8.0)
                .radius(theme::R_BTN)
                .fill(theme::accent())
                .child(
                    text("Set defaults")
                        .font(rune::tok::TextStyle::new(theme::TEXT_ROW, 600.0))
                        .color(theme::accent_ink()),
                )
                .on_press(|s: &mut AppState| s.status = "defaults restored".into()),
        );

    col()
        .w_full()
        .h_full()
        .padding(theme::GUTTER)
        .gap(theme::SECTION_GAP)
        .fill(theme::bg())
        .child(header)
        .child(body)
        .child(el().grow(1.0))
        .child(footer)
        .child(
            text("port pending — settings view")
                .font(rune::tok::TextStyle::new(theme::TEXT_CAPTION, 400.0))
                .color(theme::ink3()),
        )
}
