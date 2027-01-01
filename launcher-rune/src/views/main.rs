// SPDX-License-Identifier: GPL-3.0-or-later
//! Main view — WP1 port of the GPUI Main view (spec §1.1–1.2, §9.4 Main parity).
//!
//! **Owner: port agent A (WP1).** This file owns the Main view only. The
//! shared shell (`main.rs`), `state.rs`, `theme.rs` and `views/mod.rs` are
//! foundation-owned and were not edited.
//!
//! Ported from `launcher-rs/src/main.rs`:
//! * shared chrome §1.1 — header (`main.rs:3253-3330`), logs drawer
//!   (`logs_panel`, `main.rs:1853-1968`), footer + message priority
//!   (`main.rs:3380-3556`). The foundation shell does not render this chrome
//!   yet, so the Main view renders its own header / logs drawer / footer;
//!   hoisting them into the shell is a lead decision (see report).
//! * Main view §1.2 — banner priority (`unified_banner`, `main.rs:1056-1172`),
//!   readiness rail (`main.rs:1174-1325`), display well variants
//!   (`main.rs:1327-1657`), the four option rows (`main.rs:1659-1851`), lock
//!   note, and the shared components (`main.rs:2785-3250`).
//!
//! All user-facing copy is identical to the GPUI original; layout structure,
//! copy and behavior parity are the goal. STYLING IS FROZEN (lead notice):
//! plain neutral styling with the existing basic tokens only — no gradients,
//! no decorative accent. Primary actions are a flat solid INK fill; semantic
//! status colors (SUCCESS/WARNING/FAULT token families) are kept where the
//! GPUI original used GO/AMBER/FAULT. A separate design agent will apply the
//! new design system as a restyle pass over this view.
//!
//! Actions wired here (spec §2): #1 launch (well primary + ⌘↩ via the shell's
//! `act_launch_stop`), #3 stop/cancel, #4 build, #5 open_setup, #6 pick_path
//! (Rune `Tx::open_folder` native dialogs with the GPUI dialog titles), #7
//! clear_path, #12/#13 update install/relaunch via WP3's published
//! `views::setup::start_update_install` / `relaunch_now`, #14 Later, #15
//! Retry, #16 Dismiss, #17 logs toggle, #18 open log, #19 copy, #21 arch
//! segments, #22 boot segments, #26 recheck.
//!
//! Focus policy (spec §3): the well's primary action is keyed `"primary"`
//! (matching `AppState::primary_focus_key`) and carries `.default_button()`
//! only while `focus_should_be_armed()` — i.e. Return activates the primary
//! only while idle, never Stop/Cancel while running/building. The focus ring
//! is the light-accent 2pt ring at 2pt offset (`cx.focus_ring`).

use rune::tok::TextStyle;
use rune::{Color, Cx, El, FileDialogOptions, ScrollSpec, Tx, col, el, row, text};

use crate::architecture::{EmulationArch, FastProbe};
use crate::runner::{self, ActionState, ProcessSnapshot, QemuHealth, SetupStatus};
use crate::state::{AppState, UpdateState};
use crate::theme;
use crate::ui_logic::{self, LogSeverity};

// ---------------------------------------------------------------------------
// Copy constants (identical to launcher-rs/src/main.rs)
// ---------------------------------------------------------------------------

const APP_TITLE: &str = "PSA NAC Emulator";
const GITHUB_URL: &str = "https://github.com/rootedetc/psa-nac-emulation";
const ISSUES_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/issues";
const DUMP_GUIDE_URL: &str =
    "https://github.com/rootedetc/psa-nac-emulation/blob/main/docs/DUMP.md";
const FIRMWARE_HINT: &str = "Select a validated asset root, or choose Prepare… to import authorized extracted files into a new folder.";
const HOOKS_HINT: &str = "Optional folder of *.sh scripts that run in RAM after boot.";

// ---------------------------------------------------------------------------
// Metrics not yet in theme.rs (GPUI ui_tokens.rs values; light-theme restyle
// keeps them). The lead may want to hoist these into theme.rs.
// ---------------------------------------------------------------------------

const KEY_W: f32 = 104.0;
const KEY_GAP: f32 = 10.0;
const HINT_INDENT: f32 = 114.0;
const HEADER_H: f32 = 44.0;
const FOOTER_H: f32 = 28.0;
const LOG_BAR_H: f32 = 34.0;
const LOG_BODY_H: f32 = 112.0;
const WELL_PAD: f32 = 18.0;
const BUTTON_H: f32 = 30.0;
const PRIMARY_H: f32 = 34.0;
const SMALL_H: f32 = 26.0;
const R_BANNER: f32 = 9.0;
const R_THUMB: f32 = 5.0;
const TEXT_BUTTON: f32 = 12.5;
const TEXT_FOOTER: f32 = 11.5;
const TEXT_MONO: f32 = 11.0;
const TEXT_LOG: f32 = 11.0;

// ---------------------------------------------------------------------------
// Small shared components (light-theme ports of main.rs:2785-3250)
// ---------------------------------------------------------------------------

fn hairline() -> El {
    el().w_full().h(1.0).fill(theme::border())
}

fn kbd(hint: &'static str) -> El {
    text(hint)
        .font(TextStyle::new(TEXT_MONO, 400.0).mono())
        .color(theme::ink3())
}

fn hint_text(content: &str) -> El {
    text(content.to_string())
        .font(TextStyle::new(theme::TEXT_HINT, 400.0).lh(16.0))
        .color(theme::ink3())
        .wrap()
}

/// Indented hint line below an option row (GPUI `hint(...).ml(HINT_INDENT)`).
fn row_hint(content: &str) -> El {
    hint_text(content).ml(HINT_INDENT)
}

/// One option row's label column + value area (GPUI `row`, main.rs:2811).
fn option_row(label: &'static str) -> El {
    row()
        .w_full()
        .center_y()
        .gap(KEY_GAP)
        .min_h(theme::ROW_H)
        .child(
            text(label)
                .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                .color(theme::ink2())
                .w(KEY_W),
        )
}

/// Mono path value for a row; empty paths show a meaning statement in INK3
/// (GPUI `path_value`, main.rs:2830).
fn path_value(path: &str, empty_text: &'static str) -> El {
    let empty = path.trim().is_empty();
    let content = if empty {
        empty_text.to_string()
    } else {
        let shortened = ui_logic::shorten_home_path(path, dirs::home_dir().as_deref());
        let count = shortened.chars().count();
        if count > 36 {
            format!(
                "…{}",
                shortened.chars().skip(count - 35).collect::<String>()
            )
        } else {
            shortened
        }
    };
    text(content)
        .font(TextStyle::new(TEXT_MONO, 400.0).mono())
        .color(if empty { theme::ink3() } else { theme::ink2() })
        .truncate()
        .grow(1.0)
}

/// Default button: white surface, strong border, ink label (GPUI `button`).
fn button(key: &str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(BUTTON_H)
        .px(12.0)
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border_strong())
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(TEXT_BUTTON, 500.0))
                .color(theme::ink()),
        )
}

fn button_sm(key: &str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(SMALL_H)
        .px(10.0)
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border_strong())
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                .color(theme::ink()),
        )
}

/// Ghost button: transparent, ink2 label (GPUI `button_ghost`).
fn button_ghost(key: &str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(BUTTON_H)
        .px(12.0)
        .radius(theme::R_BTN)
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(TEXT_BUTTON, 500.0))
                .color(theme::ink2()),
        )
}

fn button_ghost_sm(key: &str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(SMALL_H)
        .px(10.0)
        .radius(theme::R_BTN)
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                .color(theme::ink2()),
        )
}

/// Stop button: transparent with a fault outline (GPUI `button_stop`).
fn button_stop(key: &str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(PRIMARY_H)
        .px(18.0)
        .radius(theme::R_BTN)
        .border(1.0, theme::fault())
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(13.0, 600.0))
                .color(theme::fault()),
        )
}

/// The screen's one primary action: flat solid INK fill, white label (style
/// freeze: no gradients; the design agent's restyle pass will re-skin this).
/// Carries default-button status only while the focus policy is armed, so
/// Return can never trigger Stop/Cancel (spec §3).
fn primary_action(
    key: &str,
    label: &str,
    content: El,
    armed: bool,
    on_press: impl Fn(&mut AppState) + 'static,
) -> El {
    let b = row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .justify_center()
        .center_y()
        .gap(6.0)
        .h(PRIMARY_H)
        .px(18.0)
        .radius(theme::R_BTN)
        .fill(theme::ink())
        .child(content)
        .on_press(on_press);
    if armed { b.default_button() } else { b }
}

fn primary_label(label: &str) -> El {
    text(label)
        .font(TextStyle::new(13.0, 600.0))
        .color(theme::accent_ink())
}

/// Segmented control (GPUI `segments`, main.rs:2971): subtle track, white
/// selected segment. Locked segments render without a press handler.
fn segments(
    id: &'static str,
    options: &'static [&'static str],
    selected: &str,
    locked: bool,
    on_change: impl Fn(&mut AppState, &mut Tx, &'static str) + Copy + 'static,
) -> El {
    let mut track = row()
        .gap(2.0)
        .padding(2.0)
        .radius(theme::R_BTN)
        .fill(theme::surface_subtle())
        .border(1.0, theme::border());
    for (i, label) in options.iter().enumerate() {
        let is_selected = *label == selected;
        let seg = row()
            .key(format!("{id}-{i}"))
            .role("button")
            .label(*label)
            .focusable(!locked)
            .justify_center()
            .center_y()
            .min_w(62.0)
            .h(24.0)
            .px(11.0)
            .radius(R_THUMB)
            .fill(if is_selected {
                theme::surface()
            } else {
                theme::surface_subtle()
            })
            .shadow(
                if is_selected { 1.0 } else { 0.0 },
                if is_selected { 3.0 } else { 0.0 },
                theme::shadow_color(),
            )
            .child(
                text(*label)
                    .font(TextStyle::new(
                        theme::TEXT_ROW,
                        if is_selected { 500.0 } else { 400.0 },
                    ))
                    .color(if is_selected { theme::ink() } else { theme::ink2() }),
            );
        let seg = if locked {
            seg
        } else {
            seg.on_press(move |s: &mut AppState, tx: &mut Tx| on_change(s, tx, label))
        };
        track = track.child(seg);
    }
    track
}

// ---------------------------------------------------------------------------
// Banner (GPUI `banner` + `unified_banner`, main.rs:1056-1172, 3020-3072)
// ---------------------------------------------------------------------------

#[derive(Clone, Copy)]
enum BannerKind {
    Fault,
    Warning,
    Success,
}

impl BannerKind {
    fn colors(self) -> (Color, Color, Color) {
        match self {
            // No FAULT_BG token exists; keep GPUI's alpha-tint approach.
            BannerKind::Fault => (
                theme::fault(),
                Color::srgba(0xDC353512),
                Color::srgba(0xDC353547),
            ),
            BannerKind::Warning => (
                theme::warning_ink(),
                theme::warning_bg(),
                Color::srgba(0x664D0340),
            ),
            BannerKind::Success => (
                theme::success_ink(),
                theme::success_bg(),
                Color::srgba(0x0F513340),
            ),
        }
    }
}

fn banner(kind: BannerKind, title: String, detail: Option<String>, actions: El) -> El {
    let (dot, fill, border_color) = kind.colors();
    let mut middle = col()
        .grow(1.0)
        .min_w(0.0)
        .gap(2.0)
        .child(
            text(title)
                .font(TextStyle::new(TEXT_BUTTON, 600.0))
                .color(theme::ink())
                .wrap(),
        );
    if let Some(detail) = detail {
        middle = middle.child(
            text(detail)
                .font(TextStyle::new(theme::TEXT_HINT, 400.0).lh(16.0))
                .color(theme::ink2())
                .wrap(),
        );
    }
    row()
        .w_full()
        .center_y()
        .gap(10.0)
        .mt(12.0)
        .px(12.0)
        .py(10.0)
        .radius(R_BANNER)
        .fill(fill)
        .border(1.0, border_color)
        .child(el().size(8.0, 8.0).radius(theme::R_PILL).fill(dot))
        .child(middle)
        .child(actions)
}

/// Exactly one banner, priority: fault (error message, update error, QEMU
/// health) > update (available / downloading / installing / ready-to-relaunch)
/// > nothing (spec §1.2).
fn unified_banner(s: &AppState, status: &SetupStatus, running: bool, building: bool) -> Option<El> {
    if let Some(error) = &s.error_message {
        return Some(banner(
            BannerKind::Fault,
            error.clone(),
            None,
            button_ghost_sm("banner-dismiss", "Dismiss")
                .on_press(|s: &mut AppState| s.error_message = None),
        ));
    }
    if let UpdateState::Error(err) = &s.update_state {
        return Some(banner(
            BannerKind::Fault,
            "Update failed".to_string(),
            Some(err.clone()),
            button_sm("banner-retry", "Retry").on_press(|s: &mut AppState| s.start_update_check()),
        ));
    }
    let fast = s.config.arch == EmulationArch::FastUsermode;
    if !fast && !running && !building && status.firmware_ready {
        if let Some(health) = &s.qemu_health {
            let (title, detail): (String, Option<String>) = match health {
                QemuHealth::MissingPatches(reason) => (
                    format!("QEMU is missing patches ({reason})"),
                    Some("Rebuild QEMU with the patches included in this app.".to_string()),
                ),
                QemuHealth::Outdated(reason) => (
                    format!("Check QEMU before launch ({reason})"),
                    Some("The installed QEMU may be outdated.".to_string()),
                ),
                QemuHealth::Current => (String::new(), None),
            };
            if !title.is_empty() {
                return Some(banner(
                    BannerKind::Fault,
                    title,
                    detail,
                    button_sm("banner-rebuild", "Rebuild QEMU")
                        .on_press(|s: &mut AppState| s.start_qemu_build()),
                ));
            }
        }
    }
    match &s.update_state {
        UpdateState::Available(info) if !s.update_dismissed => {
            let tag = info.tag.clone();
            let info = info.clone();
            Some(banner(
                BannerKind::Warning,
                format!("Version {tag} is available."),
                Some("Downloads and installs in the background.".to_string()),
                row().center_y().gap(8.0).child(
                    button_sm("banner-download", "Download & install").on_press(
                        move |s: &mut AppState| {
                            // Action #12 — published by WP3 for this banner
                            // (views/setup.rs::start_update_install).
                            crate::views::setup::start_update_install(s, info.clone());
                        },
                    ),
                ).child(
                    button_ghost_sm("banner-later", "Later")
                        .on_press(|s: &mut AppState| s.update_dismissed = true),
                ),
            ))
        }
        UpdateState::Downloading(tag) => Some(banner(
            BannerKind::Warning,
            format!("Downloading {tag}…"),
            Some("Installs automatically when the download finishes.".to_string()),
            el(),
        )),
        UpdateState::Installing => Some(banner(
            BannerKind::Warning,
            "Installing update…".to_string(),
            Some("The launcher will relaunch when installation finishes.".to_string()),
            el(),
        )),
        UpdateState::ReadyToRelaunch => Some(banner(
            BannerKind::Success,
            "Update ready".to_string(),
            Some("Relaunch to run the new version.".to_string()),
            button_sm("banner-relaunch", "Relaunch").on_press(
                // Action #13 — published by WP3 (views/setup.rs::relaunch_now).
                |s: &mut AppState, tx: &mut Tx| crate::views::setup::relaunch_now(s, tx),
            ),
        )),
        _ => None,
    }
}

// ---------------------------------------------------------------------------
// Readiness rail (GPUI `readiness_rail`, main.rs:1174-1325)
// ---------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq, Eq)]
enum Step {
    Done,
    Now,
    Warn,
    Run,
    Pending,
    Spin,
}

fn step_circle(step: Step, number: &str) -> El {
    let (ring, fill, ink, glyph) = match step {
        Step::Done => (
            theme::success_ink(),
            theme::success_ink(),
            theme::bg(),
            "✓".to_string(),
        ),
        Step::Now => (theme::ink(), theme::bg(), theme::ink(), number.to_string()),
        Step::Warn => (
            theme::warning_ink(),
            theme::bg(),
            theme::warning_ink(),
            "!".to_string(),
        ),
        Step::Run => (
            theme::success_ink(),
            theme::bg(),
            theme::success_ink(),
            "●".to_string(),
        ),
        Step::Pending => (
            theme::border_strong(),
            theme::bg(),
            theme::ink3(),
            number.to_string(),
        ),
        Step::Spin => (theme::ink(), theme::bg(), theme::ink(), "↻".to_string()),
    };
    row()
        .size(16.0, 16.0)
        .justify_center()
        .center_y()
        .radius(theme::R_PILL)
        .border(1.0, ring)
        .fill(fill)
        .child(
            text(glyph)
                .font(TextStyle::new(9.0, 600.0).mono())
                .color(ink),
        )
}

fn step_label(step: Step, label: &str) -> El {
    let color = match step {
        Step::Done | Step::Run => theme::ink2(),
        Step::Now | Step::Warn | Step::Spin => theme::ink(),
        Step::Pending => theme::ink3(),
    };
    text(label.to_string())
        .font(TextStyle::new(theme::TEXT_ROW, 400.0))
        .color(color)
        .nowrap()
}

fn rail_connector(done: bool) -> El {
    el()
        .grow(1.0)
        .h(1.0)
        .ml(10.0)
        .mr(10.0)
        .fill(if done { theme::success_ink() } else { theme::border() })
}

fn rail_step(step: Step, number: &str, label: &str) -> El {
    row()
        .center_y()
        .gap(7.0)
        .child(step_circle(step, number))
        .child(step_label(step, label))
}

fn readiness_rail(s: &AppState, status: &SetupStatus, running: bool, building: bool) -> El {
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let assets_done = status.firmware_ready;

    let step1 = if assets_done {
        Step::Done
    } else if status.action_state == ActionState::SetupRequired {
        Step::Warn
    } else {
        Step::Now
    };

    let (step2_label, step2): (String, Step) = if fast {
        let probe_ready = s.fast_probe.as_ref().is_some_and(|p| p.ready);
        if !assets_done {
            ("Fast prerequisites".to_string(), Step::Pending)
        } else if s.probing {
            ("Checking Fast prerequisites…".to_string(), Step::Spin)
        } else if probe_ready {
            ("Fast prerequisites".to_string(), Step::Done)
        } else {
            ("Fast prerequisites".to_string(), Step::Warn)
        }
    } else {
        let health_bad = matches!(
            s.qemu_health,
            Some(QemuHealth::Outdated(_)) | Some(QemuHealth::MissingPatches(_))
        );
        (
            "Patched QEMU".to_string(),
            if !assets_done {
                Step::Pending
            } else if building {
                Step::Now
            } else if !status.qemu_ready {
                Step::Now
            } else if health_bad {
                Step::Warn
            } else {
                Step::Done
            },
        )
    };

    let ready = if fast {
        assets_done && !s.probing && s.fast_probe.as_ref().is_some_and(|p| p.ready)
    } else {
        status.action_state == ActionState::Ready
    };
    let step3 = if running {
        Step::Run
    } else if ready {
        Step::Now
    } else {
        Step::Pending
    };

    row()
        .w_full()
        .center_y()
        .mt(12.0)
        .child(rail_step(step1, "1", "Assets"))
        .child(rail_connector(step1 == Step::Done))
        .child(rail_step(step2, "2", &step2_label))
        .child(rail_connector(step2 == Step::Done))
        .child(rail_step(step3, "3", "Launch"))
}

// ---------------------------------------------------------------------------
// Display well (GPUI `display_well`, main.rs:1327-1657)
// ---------------------------------------------------------------------------

fn well_title(dot: Option<Color>, title: &str) -> El {
    let mut r = row().w_full().center_y().gap(8.0);
    if let Some(color) = dot {
        r = r.child(el().size(8.0, 8.0).radius(theme::R_PILL).fill(color));
    }
    r.child(
        text(title.to_string())
            .font(TextStyle::new(theme::TEXT_TITLE, 600.0).lh(26.0))
            .color(theme::ink())
            .wrap(),
    )
}

fn well_sub(content: &str) -> El {
    text(content.to_string())
        .font(TextStyle::new(theme::TEXT_BODY, 400.0).lh(18.0))
        .color(theme::ink2())
        .mt(4.0)
        .wrap()
}

fn action_row(children: El) -> El {
    row().w_full().center_y().gap(10.0).mt(12.0).child(children)
}

/// Meta strip at the bottom of the display well: label/value pairs
/// (GPUI `meta_strip`, main.rs:3108).
fn meta_strip(items: [(&'static str, String); 3]) -> El {
    let mut strip = row().w_full().gap(18.0).pt(12.0);
    for (label, value) in items {
        strip = strip.child(
            col()
                .gap(2.0)
                .child(
                    text(label)
                        .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                        .color(theme::ink3()),
                )
                .child(
                    text(value)
                        .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                        .color(theme::ink()),
                ),
        );
    }
    col()
        .w_full()
        .mt(14.0)
        .child(hairline())
        .child(strip)
}

/// 4pt progress bar. `Some(fraction)` renders a determinate fill parsed from
/// the build log's `[n/N]`; `None` renders an empty track with a "Working…"
/// caption — an honest indeterminate state, never a fake fill (GPUI
/// `progress_bar`, main.rs:3141).
fn progress_bar(fraction: Option<f32>) -> El {
    let track = row()
        .w_full()
        .h(4.0)
        .radius(theme::R_PILL)
        .fill(theme::border())
        .mt(10.0);
    match fraction {
        Some(f) => {
            let f = f.clamp(0.0, 1.0);
            track
                .child(
                    el()
                        .grow(f)
                        .h_full()
                        .radius(theme::R_PILL)
                        .fill(theme::ink()),
                )
                .child(el().grow(1.0 - f))
        }
        None => col()
            .w_full()
            .child(track)
            .child(
                text("Working…")
                    .font(TextStyle::new(theme::TEXT_HINT, 400.0).lh(16.0))
                    .color(theme::ink3())
                    .mt(4.0),
            ),
    }
}

fn dump_guide_link() -> El {
    row()
        .key("dump-guide-link")
        .role("link")
        .label("Dump guide ↗")
        .focusable(true)
        .center_y()
        .child(
            text("Dump guide ↗")
                .font(TextStyle::new(theme::TEXT_ROW, 500.0))
                .color(theme::ink()),
        )
        .on_press(|_: &mut AppState, tx: &mut Tx| {
            let _ = tx.open_url(DUMP_GUIDE_URL);
        })
}

/// Boot mode label (GPUI `boot_mode`, main.rs:2760-2770).
fn boot_mode(config: &crate::config::LauncherConfig) -> String {
    match (
        config.snapshot_mode.as_str(),
        config.snapshot_dir.is_empty(),
    ) {
        ("load", false) => "Resume".to_string(),
        ("save", false) => "Full OS".to_string(),
        _ if config.light_mode => "Light".to_string(),
        _ => "Full OS".to_string(),
    }
}

fn mode_hint(mode: &str) -> &'static str {
    match mode {
        "Resume" => "Resumes your saved HOME snapshot in about 2 seconds.",
        "Light" => "Boots faster by skipping the SWL installer and MirrorLink.",
        _ => "Boots the unmodified system with all 7 apps in about 5 minutes.",
    }
}

fn display_well(s: &AppState, status: &SetupStatus, running: bool, building: bool, armed: bool) -> El {
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let emu_snap = s.emu_proc.snapshot();
    let build_snap = s.build_proc.snapshot();
    let mode = boot_mode(&s.config);
    let hooks = runner::list_guest_hooks(&s.config.guest_hook_dir);
    let hooks_summary = match hooks.len() {
        0 => "no guest hooks".to_string(),
        1 => "1 guest hook".to_string(),
        n => format!("{n} guest hooks"),
    };
    let arch_summary = if fast { "Fast VM" } else { "Native ARM" };
    let summary = format!(
        "{arch_summary} · {mode} · {} memory · {hooks_summary}",
        s.config.memory
    );

    let mut well = col()
        .w_full()
        .mt(14.0)
        .padding(WELL_PAD)
        .radius(theme::R_CARD)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .shadow(2.0, 8.0, theme::shadow_color());

    if running {
        let elapsed = s
            .launch_instant
            .map(|instant| ui_logic::format_elapsed(instant.elapsed()))
            .unwrap_or_else(|| "00:00".to_string());
        well = well
            .child(well_title(Some(theme::success_ink()), "Running"))
            .child(well_sub(&summary))
            .child(action_row(
                row()
                    .center_y()
                    .gap(10.0)
                    .child(
                        button_stop("well-stop", "Stop emulator")
                            .on_press(|s: &mut AppState| s.shutdown()),
                    )
                    .child(
                        button("well-open-controls", "Open controls")
                            .on_press(|s: &mut AppState| s.act_open_controls()),
                    )
                    .child(el().grow(1.0))
                    .child(
                        text(elapsed)
                            .font(TextStyle::new(TEXT_MONO, 400.0).mono())
                            .color(theme::ink3()),
                    ),
            ));
    } else if building {
        let tail = build_snap.logs.join("\n");
        let progress = ui_logic::parse_build_progress(&tail);
        let last_line = build_snap.logs.last().cloned().unwrap_or_default();
        well = well
            .child(well_title(None, "Building patched QEMU"))
            .child(well_sub(
                "Compiles the patched QEMU binary locally. First builds take several minutes; later builds are incremental.",
            ))
            .child(progress_bar(progress.map(|(done, total)| done as f32 / total as f32)))
            .child(
                row()
                    .w_full()
                    .center_y()
                    .gap(8.0)
                    .mt(6.0)
                    .child(
                        text(if last_line.is_empty() {
                            "Preparing build…".to_string()
                        } else {
                            last_line
                        })
                        .font(TextStyle::new(TEXT_MONO, 400.0).mono())
                        .color(theme::ink3())
                        .truncate()
                        .grow(1.0),
                    ),
            )
            .child(action_row(
                button("well-cancel-build", "Cancel build")
                    .on_press(|s: &mut AppState| s.shutdown()),
            ));
    } else if !status.firmware_ready {
        if fast || status.action_state == ActionState::MissingFirmware {
            well = well
                .child(well_title(None, "Set up your Wave 4 assets"))
                .child(well_sub(
                    "Setup copies files from an authorized, already extracted Wave 4 tree into a new folder, then validates boot artifacts, rootfs files and runtime archives. Your source is never modified or decrypted.",
                ))
                .child(action_row(
                    row()
                        .center_y()
                        .gap(10.0)
                        .child(primary_action(
                            "primary",
                            "Set up assets…",
                            primary_label("Set up assets…"),
                            armed,
                            |s: &mut AppState| s.open_setup(),
                        ))
                        .child(
                            button_ghost("well-prepared", "I already have a prepared folder")
                                .on_press(pick_folder(
                                    "Select Firmware / Assets Folder",
                                    apply_firmware,
                                )),
                        )
                        .child(el().grow(1.0))
                        .child(dump_guide_link()),
                ));
        } else {
            let issues = status.firmware_issues.first().cloned().unwrap_or_default();
            well = well
                .child(well_title(Some(theme::warning_ink()), "Assets need setup"))
                .child(well_sub(if issues.is_empty() {
                    "The selected asset folder is incomplete. Run guided setup to validate and finish it."
                } else {
                    &issues
                }))
                .child(action_row(
                    row()
                        .center_y()
                        .gap(10.0)
                        .child(primary_action(
                            "primary",
                            "Set up assets…",
                            primary_label("Set up assets…"),
                            armed,
                            |s: &mut AppState| s.open_setup(),
                        ))
                        .child(
                            button_ghost("well-prepared", "I already have a prepared folder")
                                .on_press(pick_folder(
                                    "Select Firmware / Assets Folder",
                                    apply_firmware,
                                )),
                        ),
                ));
        }
    } else if fast && (s.probing || !s.fast_probe.as_ref().is_some_and(|p| p.ready)) {
        let probing = s.probing;
        let detail = if probing {
            "Checking Fast prerequisites…".to_string()
        } else {
            FastProbe::status(s.fast_probe.as_ref())
        };
        well = well
            .child(well_title(
                Some(if probing {
                    theme::ink()
                } else {
                    theme::warning_ink()
                }),
                if probing {
                    "Checking Fast prerequisites…"
                } else {
                    "Fast prerequisites"
                },
            ))
            .child(well_sub(&detail))
            .child(action_row(primary_action(
                "primary",
                "Recheck",
                primary_label("Recheck"),
                armed,
                |s: &mut AppState| s.refresh_fast(),
            )));
    } else if fast || status.action_state == ActionState::Ready {
        if emu_snap.exit_code.is_some_and(|code| code != 0) {
            let code = emu_snap.exit_code.unwrap_or(1);
            let log_path = s.emu_proc.log_path().map(|p| p.to_owned());
            let mut actions = row().center_y().gap(10.0).child(primary_action(
                "primary",
                "Launch again",
                primary_label("Launch again"),
                armed,
                |s: &mut AppState| s.start_emulator(),
            ));
            if let Some(path) = log_path {
                actions = actions.child(
                    button_ghost("well-open-log", "Open log").on_press(move |_: &mut AppState, tx: &mut Tx| {
                        let _ = tx.open_url(&file_url(&path));
                    }),
                );
            }
            well = well
                .child(well_title(
                    Some(theme::fault()),
                    &format!("Emulator exited with code {code}"),
                ))
                .child(well_sub(
                    "The last run did not exit cleanly. Open the log for details, then launch again.",
                ))
                .child(action_row(actions));
        } else {
            let qemu_meta = if fast {
                if s.fast_probe.as_ref().is_some_and(|p| p.ready) {
                    "Fast · ready".to_string()
                } else {
                    "Fast · unavailable".to_string()
                }
            } else {
                match &s.qemu_health {
                    Some(QemuHealth::Current) => "Patched · current".to_string(),
                    Some(QemuHealth::MissingPatches(_)) | Some(QemuHealth::Outdated(_)) => {
                        "Needs rebuild".to_string()
                    }
                    None => {
                        if status.qemu_ready {
                            "Current".to_string()
                        } else {
                            "Not installed".to_string()
                        }
                    }
                }
            };
            let launch_content = row()
                .center_y()
                .gap(6.0)
                .child(primary_label("Launch"))
                .child(
                    text("⌘↩")
                        .font(TextStyle::new(TEXT_MONO, 500.0).mono())
                        .color(Color::srgba(0xFFFFFF99)),
                );
            let mut actions = row()
                .center_y()
                .gap(10.0)
                .child(primary_action(
                    "primary",
                    "Launch",
                    launch_content,
                    armed,
                    |s: &mut AppState| s.start_emulator(),
                ))
                .child(el().grow(1.0));
            if !fast {
                actions = actions.child(
                    button_ghost_sm("well-rebuild", "Rebuild QEMU")
                        .on_press(|s: &mut AppState| s.start_qemu_build()),
                );
            }
            let assets_meta = if fast {
                if s.probing {
                    "Checking…".to_string()
                } else if s.fast_probe.as_ref().is_some_and(|p| p.ready) {
                    "Probe ready".to_string()
                } else if s.fast_probe.is_some() {
                    "Probe failed".to_string()
                } else {
                    "Folder set".to_string()
                }
            } else if status.firmware_ready {
                "Validated".to_string()
            } else {
                "Needs setup".to_string()
            };
            well = well
                .child(well_title(Some(theme::ink()), "Ready to launch"))
                .child(well_sub(&summary))
                .child(action_row(actions))
                .child(meta_strip([
                    ("Assets", assets_meta),
                    (if fast { "Fast" } else { "QEMU" }, qemu_meta),
                    (
                        "Last run",
                        ui_logic::format_exit_summary(emu_snap.exit_code),
                    ),
                ]));
        }
    } else {
        // Native only: assets ready but the patched QEMU is missing
        // (ActionState::MissingQemu).
        debug_assert_eq!(status.action_state, ActionState::MissingQemu);
        well = well
            .child(well_title(None, "Build patched QEMU"))
            .child(well_sub(
                "The patched QEMU binary is not installed yet. Build it locally with the NAC patches included in this app.",
            ))
            .child(action_row(primary_action(
                "primary",
                "Build QEMU",
                primary_label("Build QEMU"),
                armed,
                |s: &mut AppState| s.start_qemu_build(),
            )));
    }
    well
}

// ---------------------------------------------------------------------------
// Path pickers and clear actions (spec §2 #6/#7; GPUI pick_path/clear_path,
// main.rs:684-753 — dialog titles identical)
// ---------------------------------------------------------------------------

fn file_url(path: &std::path::Path) -> String {
    format!("file://{}", path.to_string_lossy().replace(' ', "%20"))
}

/// Open a native folder picker; `apply` runs only when a folder was chosen.
/// `apply` must be `Copy` so the press handler stays `Fn` (the dialog answer
/// callback is `FnOnce`).
fn pick_folder(
    title: &'static str,
    apply: impl Fn(&mut AppState, String) + Copy + 'static,
) -> impl Fn(&mut AppState, &mut Tx) + 'static {
    move |_s: &mut AppState, tx: &mut Tx| {
        let options = FileDialogOptions {
            title: title.to_string(),
            ..Default::default()
        };
        tx.open_folder(options, move |s: &mut AppState, result, _tx| match result {
            Ok(Some(path)) => apply(s, path.to_string_lossy().into_owned()),
            Ok(None) => {}
            Err(err) => s.error_message = Some(format!("Folder picker failed: {}", err.0)),
        });
    }
}

fn apply_firmware(s: &mut AppState, value: String) {
    s.config.firmware_dir = value;
    s.refresh_fast();
    s.error_message = None;
    s.persist();
}

fn apply_guest_hooks(s: &mut AppState, value: String) {
    s.config.guest_hook_dir = value;
    s.error_message = None;
    s.persist();
}

fn apply_snapshot_resume(s: &mut AppState, value: String) {
    s.config.snapshot_dir = value;
    s.config.light_mode = false;
    s.config.snapshot_mode = "load".to_string();
    s.error_message = None;
    s.persist();
}

fn clear_firmware(s: &mut AppState) {
    s.config.firmware_dir.clear();
    s.refresh_fast();
    s.persist();
}

fn clear_guest_hooks(s: &mut AppState) {
    s.config.guest_hook_dir.clear();
    s.persist();
}

fn arch_changed(s: &mut AppState, _tx: &mut Tx, choice: &'static str) {
    if choice == EmulationArch::Native.label() {
        s.config.arch = EmulationArch::Native;
    } else {
        s.refresh_fast();
        s.config.arch = EmulationArch::FastUsermode;
    }
    s.persist();
}

fn boot_changed(s: &mut AppState, tx: &mut Tx, choice: &'static str) {
    if choice == "Resume" && s.config.snapshot_dir.trim().is_empty() {
        // Resume with no snapshot dir: open the snapshot folder picker and
        // abort if no folder is chosen (GPUI main.rs:1766-1773).
        pick_folder("Select Snapshot Folder", apply_snapshot_resume)(s, tx);
        return;
    }
    s.config.light_mode = choice == "Light";
    s.config.snapshot_mode = if choice == "Resume" { "load" } else { "off" }.to_string();
    s.persist();
}

// ---------------------------------------------------------------------------
// Option rows (GPUI main.rs:1659-1851)
// ---------------------------------------------------------------------------

fn assets_row(s: &AppState, status: &SetupStatus, locked: bool) -> El {
    let firmware = status
        .firmware_path
        .as_ref()
        .and_then(|p| p.to_str())
        .unwrap_or(&s.config.firmware_dir)
        .to_string();
    let mut row_el = option_row("Assets").child(path_value(&firmware, "Not selected"));
    if !firmware.trim().is_empty() {
        let clear = button_ghost_sm("assets-clear", "Clear");
        row_el = row_el.child(if locked {
            clear
        } else {
            clear.on_press(clear_firmware)
        });
    }
    let prepare = button_ghost_sm("assets-prepare", "Prepare…");
    row_el = row_el.child(if locked {
        prepare
    } else {
        prepare.on_press(|s: &mut AppState| s.open_setup())
    });
    let choose = button_sm("assets-choose", "Choose…").min_w(76.0);
    row_el = row_el.child(if locked {
        choose
    } else {
        choose.on_press(pick_folder("Select Firmware / Assets Folder", apply_firmware))
    });
    let mut block = col().w_full().child(row_el);
    if !locked {
        block = block.child(row_hint(FIRMWARE_HINT).mb(8.0));
    }
    block.child(hairline())
}

fn architecture_row(s: &AppState, fast: bool, locked: bool) -> El {
    let segs = segments(
        "architecture",
        EmulationArch::LABELS,
        s.config.arch.label(),
        locked,
        arch_changed,
    );
    let mut block = col().w_full().child(option_row("Architecture").child(segs));
    if !locked {
        block = block
            .child(row_hint("Native runs stock ARMv7 Linux 3.10 with warm snapshots (~2 s resume)."))
            .child(row_hint(
                "Fast uses a hardware-assisted Linux 6.6 VM and static qemu-arm for speed.",
            ))
            .child(row_hint("macOS HVF uses software graphics over VNC. No OpenGL/virgl acceleration.").mb(8.0));
        if fast {
            let status_text = if s.probing {
                "Checking Fast prerequisites…".to_string()
            } else {
                FastProbe::status(s.fast_probe.as_ref())
            };
            block = block.child(
                text(status_text)
                    .font(TextStyle::new(theme::TEXT_HINT, 400.0).lh(16.0))
                    .color(if s.probing {
                        theme::ink3()
                    } else {
                        theme::warning_ink()
                    })
                    .ml(HINT_INDENT)
                    .mb(8.0)
                    .wrap(),
            );
        }
    }
    block.child(hairline())
}

fn boot_row(s: &AppState, locked: bool) -> El {
    let mode = boot_mode(&s.config);
    let segs = segments("mode", &["Full OS", "Light", "Resume"], &mode, locked, boot_changed);
    let mut block = col().w_full().child(option_row("Boot").child(segs));
    if !locked {
        block = block.child(row_hint(mode_hint(&mode)).mb(8.0));
    }
    block.child(hairline())
}

fn hooks_row(s: &AppState, locked: bool) -> El {
    let dir = s.config.guest_hook_dir.clone();
    let empty = dir.trim().is_empty();
    let hooks = runner::list_guest_hooks(&dir);
    let value = if empty {
        path_value(&dir, "None · no guest scripts run after boot")
    } else if hooks.len() == 1 {
        row()
            .center_y()
            .gap(4.0)
            .grow(1.0)
            .min_w(0.0)
            .child(
                text("1 script ·")
                    .font(TextStyle::new(theme::TEXT_ROW, 400.0))
                    .color(theme::ink2()),
            )
            .child(
                text(hooks[0].clone())
                    .font(TextStyle::new(TEXT_MONO, 400.0).mono())
                    .color(theme::ink2())
                    .truncate(),
            )
    } else if hooks.is_empty() {
        path_value(&dir, "None")
    } else {
        text(format!("{} scripts", hooks.len()))
            .font(TextStyle::new(theme::TEXT_ROW, 400.0))
            .color(theme::ink2())
            .truncate()
            .grow(1.0)
    };
    let mut row_el = option_row("Hooks").child(value);
    if !empty {
        let clear = button_ghost_sm("hooks-clear", "Clear");
        row_el = row_el.child(if locked {
            clear
        } else {
            clear.on_press(clear_guest_hooks)
        });
    }
    let choose = button_sm("hooks-choose", if empty { "Add…" } else { "Choose…" }).min_w(76.0);
    row_el = row_el.child(if locked {
        choose
    } else {
        choose.on_press(pick_folder("Select Guest Hooks Folder", apply_guest_hooks))
    });
    let mut block = col().w_full().child(row_el);
    if !locked {
        block = block.child(row_hint(HOOKS_HINT).mb(8.0));
    }
    block.child(hairline())
}

// ---------------------------------------------------------------------------
// Logs drawer (GPUI `logs_panel`, main.rs:1853-1968)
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
    let toggle_label = if s.logs_open {
        format!("⌄ Logs · {file_name}")
    } else {
        "› Logs".to_string()
    };

    let mut bar = row().w_full().center_y().gap(8.0).h(LOG_BAR_H).px(theme::GUTTER);
    bar = bar.child(
        row()
            .key("logs-toggle")
            .role("button")
            .label("Toggle logs")
            .focusable(true)
            .center_y()
            .gap(6.0)
            .hover(theme::surface_subtle())
            .child(
                text(toggle_label)
                    .font(TextStyle::new(theme::TEXT_ROW, 400.0))
                    .color(theme::ink2()),
            )
            .on_press(|s: &mut AppState| s.act_toggle_logs()),
    );
    bar = bar.child(el().grow(1.0));
    bar = bar.child(kbd("⌘L"));
    if s.logs_open {
        if let Some(error) = &snap.log_error {
            bar = bar.child(
                text(error.clone())
                    .font(TextStyle::new(theme::TEXT_ROW, 400.0))
                    .color(theme::ink3())
                    .truncate(),
            );
        } else if let Some(path) = log_path {
            bar = bar.child(
                button_ghost_sm("logs-open", "Open log").on_press(move |_: &mut AppState, tx: &mut Tx| {
                    let _ = tx.open_url(&file_url(&path));
                }),
            );
        }
        if !snap.logs.is_empty() {
            bar = bar.child(
                button_ghost_sm("logs-copy", "Copy").on_press(|s: &mut AppState, tx: &mut Tx| {
                    let logs = if s.show_build {
                        s.build_proc.snapshot().logs
                    } else {
                        s.emu_proc.snapshot().logs
                    };
                    tx.copy(logs.join("\n"));
                }),
            );
        }
    }

    let mut panel = col().w_full().child(hairline()).child(bar);
    if s.logs_open {
        let mut body = col()
            .w_full()
            .h(LOG_BODY_H)
            .scroll(ScrollSpec::default())
            .fill(theme::surface_subtle())
            .px(theme::GUTTER)
            .py(8.0);
        if snap.logs.is_empty() {
            body = body.child(
                text("No output yet")
                    .font(TextStyle::new(TEXT_LOG, 400.0).mono().lh(16.0))
                    .color(theme::ink3()),
            );
        } else {
            for line in &snap.logs {
                body = body.child(
                    text(line.clone())
                        .font(TextStyle::new(TEXT_LOG, 400.0).mono().lh(16.0))
                        .color(severity_color(line))
                        .nowrap(),
                );
            }
        }
        panel = panel.child(hairline()).child(body);
    }
    panel
}

// ---------------------------------------------------------------------------
// Footer (GPUI render footer + message priority, main.rs:3380-3556)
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
        return "Downloading && preparing from official update…".into();
    }
    // The Settings/Controls/Setup footer branches (spec §1.1 items 6-8) are
    // unreachable here: this footer renders on the Main view only. Their copy
    // lives with those views until the lead hoists the chrome into the shell.
    if let Some(code) = snap.exit_code.filter(|code| *code != 0) {
        return format!(
            "{} exited with code {code}",
            if s.show_build { "QEMU build" } else { "Emulator" }
        );
    }
    let status = s.status();
    if !status.firmware_ready {
        return status
            .firmware_issues
            .first()
            .cloned()
            .unwrap_or_else(|| "Assets not selected".into());
    }
    if s.config.arch == EmulationArch::Native && !status.qemu_ready {
        return "QEMU required".into();
    }
    if matches!(s.update_state, UpdateState::Checking) {
        return "Checking for updates…".into();
    }
    if matches!(s.update_state, UpdateState::UpToDate) {
        return "Up to date".into();
    }
    let count = runner::list_guest_hooks(&s.config.guest_hook_dir).len();
    let hooks = if count == 1 {
        "1 hook".to_string()
    } else {
        format!("{count} hooks")
    };
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let ready = if fast {
        status.firmware_ready && !s.probing && s.fast_probe.as_ref().is_some_and(|p| p.ready)
    } else {
        status.action_state == ActionState::Ready
    };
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
    row()
        .key(id)
        .role("link")
        .label(label)
        .focusable(true)
        .center_y()
        .child(
            text(label)
                .font(TextStyle::new(TEXT_FOOTER, 400.0))
                .color(theme::ink3()),
        )
        .on_press(move |_: &mut AppState, tx: &mut Tx| {
            let _ = tx.open_url(url);
        })
}

fn footer(s: &AppState, snap: &ProcessSnapshot) -> El {
    let message = footer_message(s, snap);
    col()
        .w_full()
        .child(hairline())
        .child(
            row()
                .w_full()
                .center_y()
                .gap(14.0)
                .h(FOOTER_H)
                .px(theme::GUTTER)
                .child(
                    el()
                        .grow(1.0)
                        .min_w(0.0)
                        .child(
                            text(message)
                                .font(TextStyle::new(TEXT_FOOTER, 400.0))
                                .color(theme::ink3())
                                .truncate(),
                        ),
                )
                .child(
                    text(format!("v{}", env!("CARGO_PKG_VERSION")))
                        .font(TextStyle::new(TEXT_FOOTER, 400.0))
                        .color(theme::ink3()),
                )
                .child(footer_link("footer-github", "GitHub", GITHUB_URL))
                .child(footer_link("footer-issues", "Issues", ISSUES_URL)),
        )
}

// ---------------------------------------------------------------------------
// Header (GPUI render header on Main, main.rs:3253-3330)
// ---------------------------------------------------------------------------

fn header_button(id: &'static str, label: &'static str, key_hint: &'static str) -> El {
    row()
        .key(id)
        .role("button")
        .label(label)
        .focusable(true)
        .center_y()
        .gap(6.0)
        .h(26.0)
        .px(10.0)
        .radius(6.0)
        .hover(theme::surface_subtle())
        .child(
            text(label)
                .font(TextStyle::new(theme::TEXT_ROW, 400.0))
                .color(theme::ink2()),
        )
        .child(kbd(key_hint))
}

fn header() -> El {
    // App icon tile: flat neutral mark (style freeze — the GPUI original
    // embeds packaging/assets/icon.png; decoding a PNG needs a codecs
    // dependency decision owned by the foundation, and the design agent's
    // restyle pass will replace this tile). Noted in the WP1 report.
    let icon = el().size(20.0, 20.0).radius(5.0).fill(theme::ink());
    col()
        .w_full()
        .child(
            row()
                .w_full()
                .center_y()
                .gap(10.0)
                .h(HEADER_H)
                .px(theme::GUTTER)
                .child(icon)
                .child(
                    text(APP_TITLE)
                        .font(TextStyle::new(13.0, 600.0))
                        .color(theme::ink()),
                )
                .child(el().grow(1.0))
                .child(
                    header_button("header-controls", "Controls", "⌘K")
                        .on_press(|s: &mut AppState| s.act_open_controls()),
                )
                .child(
                    header_button("header-settings", "Settings", "⌘,")
                        .on_press(|s: &mut AppState| s.act_open_settings()),
                ),
        )
        .child(hairline())
}

// ---------------------------------------------------------------------------
// Main view assembly (GPUI `main_view`, main.rs:997-1054)
// ---------------------------------------------------------------------------

pub fn view(s: &AppState, cx: &mut Cx<AppState>) -> El {
    // Focus ring for keyboard-focused controls: 2pt INK at 2pt offset
    // (spec §3; neutral under the style freeze).
    cx.focus_ring(2.0, 2.0, theme::ink());

    let running = s.emu_proc.snapshot().running;
    let building = s.build_proc.snapshot().running;
    let locked = running || building;
    let armed = s.focus_should_be_armed();
    let status = s.status();
    let fast = s.config.arch == EmulationArch::FastUsermode;

    let mut body = col()
        .w_full()
        .grow(1.0)
        .min_h(0.0)
        .scroll(ScrollSpec::default())
        .px(theme::GUTTER)
        .pb(12.0);

    if let Some(banner) = unified_banner(s, status, running, building) {
        body = body.child(banner);
    }
    body = body.child(readiness_rail(s, status, running, building));
    body = body.child(display_well(s, status, running, building, armed));

    let mut rows = col().w_full().mt(16.0).child(hairline());
    rows = rows.child(assets_row(s, status, locked));
    rows = rows.child(architecture_row(s, fast, locked));
    if !fast {
        rows = rows.child(boot_row(s, locked));
    }
    rows = rows.child(hooks_row(s, locked));
    let rows = if locked { rows.opacity(0.5) } else { rows };
    body = body.child(rows);

    if let Some(note) = ui_logic::options_lock_note(running, building) {
        body = body.child(
            text(note)
                .font(TextStyle::new(theme::TEXT_HINT, 400.0).lh(16.0))
                .color(theme::ink3())
                .mt(8.0)
                .wrap(),
        );
    }

    let active_snap = if s.show_build {
        s.build_proc.snapshot()
    } else {
        s.emu_proc.snapshot()
    };

    col()
        .w_full()
        .grow(1.0)
        .min_h(0.0)
        .fill(theme::bg())
        .child(header())
        .child(body)
        .child(logs_panel(s))
        .child(footer(s, &active_snap))
}
