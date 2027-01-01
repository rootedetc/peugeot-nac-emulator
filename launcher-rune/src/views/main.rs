// SPDX-License-Identifier: GPL-3.0-or-later
//! Launch controls, boot choices, diagnostic tools and file inputs.
use rune::tok::TextStyle;
use rune::{col, el, row, text, Color, Cx, El, FileDialogOptions, ScrollSpec, Tx};

use crate::architecture::{EmulationArch, FastProbe};
use crate::runner::{self, ActionState, QemuHealth, SetupStatus};
use crate::state::{AppState, UpdateState};
use crate::theme;
use crate::ui_logic;

// ---------------------------------------------------------------------------
// Copy constants (identical to launcher-rs/src/main.rs)
// ---------------------------------------------------------------------------

const DUMP_GUIDE_URL: &str =
    "https://github.com/rootedetc/psa-nac-emulation/blob/main/docs/DUMP.md";
const FIRMWARE_HINT: &str = "Select a validated asset root, or choose Prepare… to import authorized extracted files into a new folder.";
const HOOKS_HINT: &str = "Optional folder of *.sh scripts that run in RAM after boot.";

// ---------------------------------------------------------------------------
// Main workspace metrics
// ---------------------------------------------------------------------------

const KEY_W: f32 = 68.0;
const KEY_GAP: f32 = 10.0;
const HINT_INDENT: f32 = KEY_W + KEY_GAP;

const BUTTON_H: f32 = 30.0;
const PRIMARY_H: f32 = 46.0;
const SMALL_H: f32 = 26.0;
const R_BANNER: f32 = 6.0;

const TEXT_BUTTON: f32 = 12.5;
const TEXT_MONO: f32 = 11.0;

// ---------------------------------------------------------------------------
// Small shared components (light-theme ports of main.rs:2785-3250)
// ---------------------------------------------------------------------------

fn hairline() -> El {
    el().w_full().h(1.0).fill(theme::border())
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
        .help(path.to_owned())
        .font(if empty {
            TextStyle::new(12.5, 400.)
        } else {
            TextStyle::new(12., 400.0).mono()
        })
        .color(if empty { theme::ink3() } else { theme::ink2() })
        .truncate()
        .grow(1.0)
}

/// Secondary action on a tinted surface.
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
        .hover(theme::selection())
        .press(theme::border())
        .child(
            text(label)
                .font(TextStyle::new(TEXT_BUTTON, 500.0))
                .color(theme::ink()),
        )
}

/// Small bordered secondary button — the same clean style as the shell's
/// `chrome_button_sm` (white surface, 1pt border), so every secondary action
/// row reads as one cohesive set of buttons.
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
        .border(1.0, theme::border())
        .hover(theme::selection())
        .press(theme::border())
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
        .hover(theme::selection())
        .press(theme::border())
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
        .hover(theme::selection())
        .press(theme::border())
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
        .hover(theme::selection())
        .press(theme::border())
        .child(
            text(label)
                .font(TextStyle::new(15.0, 600.0))
                .color(theme::fault()),
        )
}

/// Session action with a shared default-button policy.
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
        .fill(theme::accent())
        .hover(theme::accent_hover())
        .press(theme::pressed())
        .child(content)
        .on_press(on_press);
    if armed {
        b.default_button()
    } else {
        b
    }
}

fn primary_label(label: &str) -> El {
    text(label)
        .font(TextStyle::new(15.0, 600.0))
        .color(theme::accent_ink())
}

// Banner (GPUI `banner` + `unified_banner`, main.rs:1056-1172, 3020-3072)
// ---------------------------------------------------------------------------

#[derive(Clone, Copy)]
enum BannerKind {
    Fault,
    Warning,
    Success,
}

fn banner(kind: BannerKind, title: String, detail: Option<String>, actions: El) -> El {
    let glyph = if matches!(kind, BannerKind::Success) {
        theme::CHECK
    } else {
        theme::WARNING
    };
    let mut middle = col().grow(1.0).min_w(0.0).gap(2.0).child(
        text(title)
            .wrap_anywhere()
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
        .fill(theme::surface_subtle())
        .border(1.0, theme::border())
        .child(theme::symbol(glyph, 20., theme::ink()))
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
                    primary_action(
                        "banner-rebuild",
                        "Rebuild QEMU",
                        primary_label("Rebuild QEMU"),
                        false,
                        AppState::start_qemu_build,
                    )
                    .h(36.),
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
                row()
                    .center_y()
                    .gap(8.0)
                    .child(button_sm("banner-download", "Download & install").on_press(
                        move |s: &mut AppState| {
                            // Action #12 — published by WP3 for this banner
                            // (views/setup.rs::start_update_install).
                            crate::views::setup::start_update_install(s, info.clone());
                        },
                    ))
                    .child(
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
        .font(TextStyle::new(13., 400.0).lh(18.0))
        .color(theme::ink2())
        .mt(4.0)
        .wrap()
}

fn action_row(children: El) -> El {
    row().w_full().center_y().gap(10.0).mt(12.0).child(children)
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
                    el().grow(f)
                        .h_full()
                        .radius(theme::R_PILL)
                        .fill(theme::ink()),
                )
                .child(el().grow(1.0 - f))
        }
        None => col().w_full().child(track).child(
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

/// One-line session summary (architecture · boot mode · memory · hooks).
/// Shared by the Main hero and the shell footer so the copy stays identical
/// and the footer never repeats a problem statement the hero already carries.
/// Guest-hook count phrasing shared by the hero session summary and the shell
/// footer, so both always say the same thing ("no guest hooks", never
/// "0 hooks" in one place and "no guest hooks" in the other).
pub(crate) fn hooks_phrase(s: &AppState) -> String {
    match runner::list_guest_hooks(&s.config.guest_hook_dir).len() {
        0 => "no guest hooks".to_string(),
        1 => "1 guest hook".to_string(),
        n => format!("{n} guest hooks"),
    }
}

pub(crate) fn session_summary(s: &AppState) -> String {
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let mode = boot_mode(&s.config);
    let arch_summary = if fast { "Fast VM" } else { "Native ARM" };
    format!(
        "{arch_summary} · {mode} · {} memory · {}",
        s.config.memory,
        hooks_phrase(s)
    )
}

/// True when no asset folder is configured or detected. The hero then states
/// the setup situation and carries its actions once, so the Assets row is
/// hidden instead of repeating them (see [`view`]). Also read by
/// `state.rs::target_window_size` to size the empty vs warning hero states.
pub(crate) fn assets_unconfigured(s: &AppState, status: &SetupStatus) -> bool {
    s.config.firmware_dir.trim().is_empty() && status.firmware_path.is_none()
}

fn mode_hint(mode: &str) -> &'static str {
    match mode {
        "Resume" => "Instantly resumes a saved snapshot (~4 s).",
        "Light" => "Skips extra background services for faster boots.",
        _ => "Complete head-unit stack (~5 min first boot).",
    }
}

// Identify the target and its health with the NAC display proportions,
// two side zones and the physical shortcut strip below the screen.
fn head_unit(rebuild: bool) -> El {
    use rune::{canvas, LineCap, Shape};
    let ink = if rebuild {
        theme::ink()
    } else {
        theme::accent()
    };
    let path = if rebuild {
        "M26 7v5m0 3v.3"
    } else {
        "M21 11l3.5 3.5L31 8"
    };
    canvas(
        Shape::new()
            .view_box(52., 29.)
            .stroke_svg(
                "M5 2H47Q50 2 50 5V17Q50 20 47 20H5Q2 20 2 17V5Q2 2 5 2ZM10 3V19M42 3V19",
                2.,
                LineCap::Round,
                ink,
            )
            .stroke_svg("M7 25h5m3 0h5m3 0h6m3 0h5m3 0h5", 2., LineCap::Round, ink)
            .stroke_svg(path, 2.4, LineCap::Round, ink),
    )
    .size(52., 29.)
    .help(crate::APP_TITLE)
}

pub(crate) fn needs_rebuild(s: &AppState) -> bool {
    matches!(
        s.qemu_health,
        Some(QemuHealth::MissingPatches(_) | QemuHealth::Outdated(_))
    )
}

fn session(s: &AppState, status: &SetupStatus, running: bool, building: bool, armed: bool) -> El {
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let emu_snap = s.emu_proc.snapshot();
    let build_snap = s.build_proc.snapshot();
    let summary = session_summary(s);

    let mut well = col()
        .w_full()
        .px(theme::GUTTER)
        .py(20.)
        .fill(theme::surface_subtle());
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
                    .child(primary_action(
                        "well-open-controls",
                        "Open controls",
                        primary_label("Open controls"),
                        false,
                        AppState::act_open_controls,
                    ))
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
        if assets_unconfigured(s, status) {
            // Empty state: the hero states the situation and carries every
            // action once. The Assets row is hidden (see view()) so nothing
            // repeats below, and the footer shows the session summary.
            well = well
                .child(well_title(None, "Set up your NAC assets"))
                .child(well_sub(
                    "Downloads the tested firmware and sets everything up automatically.",
                ))
                .child(action_row(
                    row()
                        .center_y()
                        .gap(10.0)
                        .child(primary_action(
                            "primary",
                            "Set up automatically",
                            primary_label("Set up automatically"),
                            armed,
                            |s: &mut AppState| s.open_setup(),
                        ))
                        .child(
                            row()
                                .key("well-prepared")
                                .role("button")
                                .label("Choose folder…")
                                .focusable(true)
                                .justify_center()
                                .center_y()
                                .h(PRIMARY_H)
                                .px(14.0)
                                .radius(theme::R_BTN)
                                .fill(theme::surface())
                                .border(1.0, theme::border())
                                .hover(theme::surface_subtle())
                                .press(theme::selection())
                                .on_press(pick_folder(
                                    "Select Firmware / Assets Folder",
                                    apply_firmware,
                                ))
                                .child(
                                    text("Choose folder…")
                                        .font(TextStyle::new(theme::TEXT_BODY, 500.0))
                                        .color(theme::ink()),
                                ),
                        ),
                ));
        } else {
            // Warning state: the hero states the problem and the guided action
            // once. The Assets row below keeps only the direct file actions
            // (path, Clear, Choose…), without a duplicate Prepare… or picker.
            let issues = status.firmware_issues.first().cloned().unwrap_or_default();
            well = well
                .child(well_title(Some(theme::warning_ink()), "Assets need setup"))
                .child(well_sub(if issues.is_empty() {
                    "The selected asset folder is incomplete. Run guided setup to validate and finish it."
                } else {
                    &issues
                }))
                .child(action_row(primary_action(
                    "primary",
                    "Set up assets…",
                    primary_label("Set up assets…"),
                    armed,
                    |s: &mut AppState| s.open_setup(),
                )));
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
                actions = actions.child(button_ghost("well-open-log", "Open log").on_press(
                    move |_: &mut AppState, tx: &mut Tx| {
                        let _ = tx.open_url(&file_url(&path));
                    },
                ));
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
            let rebuild = !fast
                && needs_rebuild(s)
                && s.error_message.is_none()
                && !matches!(s.update_state, UpdateState::Error(_));
            let ink = if rebuild {
                theme::ink()
            } else {
                theme::accent_ink()
            };
            let launch_content = row()
                .center_y()
                .gap(10.)
                .child(
                    rune::canvas(
                        rune::Shape::new()
                            .view_box(16., 16.)
                            .fill_svg("M3 1L15 8L3 15Z", ink),
                    )
                    .size(15., 15.),
                )
                .child(label("Launch", 15., 600., ink))
                .child(
                    text(if cfg!(target_os = "macos") {
                        "⌘↩"
                    } else {
                        "Ctrl ↩"
                    })
                    .font(TextStyle::new(12., 500.))
                    .color(ink),
                );
            let title = if rebuild {
                "Needs rebuild"
            } else {
                "Ready to launch"
            };
            let label = col()
                .grow(1.)
                .min_w(0.)
                .gap(3.)
                .child(
                    row().center_y().gap(12.).child(head_unit(rebuild)).child(
                        text(title)
                            .font(TextStyle::new(27., 650.))
                            .color(theme::ink()),
                    ),
                )
                .child(well_sub(&summary));
            let launch = primary_action(
                "primary",
                "Launch",
                launch_content,
                armed,
                AppState::start_emulator,
            )
            .min_w(150.);
            // Preserve the launch preflight shortcut. Give the repair action
            // visual priority while the cached health check is failing.
            let launch = if rebuild {
                launch
                    .fill(theme::surface())
                    .border(1., theme::border_strong())
                    .hover(theme::selection())
                    .press(theme::border())
            } else {
                launch
            };
            well = well.child(
                row()
                    .w_full()
                    .center_y()
                    .gap(12.)
                    .child(label)
                    .child(launch),
            );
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

fn assets_row(s: &AppState, status: &SetupStatus, locked: bool, compact: bool, show_prepare: bool) -> El {
    let firmware = status
        .firmware_path
        .as_ref()
        .and_then(|p| p.to_str())
        .unwrap_or(&s.config.firmware_dir)
        .to_string();
    let mut row_el = option_row("Assets").child(path_value(&firmware, "Not selected"));
    if !firmware.trim().is_empty() {
        let clear = button_sm("assets-clear", "Clear");
        row_el = row_el.child(if locked {
            clear
        } else {
            clear.on_press(clear_firmware)
        });
    }
    // Prepare… lives in the row only while the hero is not already offering
    // the guided setup action (ready/running states); in the not-ready states
    // the hero carries it, so the row must not repeat it.
    if show_prepare {
        let prepare = button_sm("assets-prepare", "Prepare…").help(FIRMWARE_HINT);
        row_el = row_el.child(if locked {
            prepare
        } else {
            prepare.on_press(|s: &mut AppState| s.open_setup())
        });
    }
    let choose = button_sm("assets-choose", "Choose…").min_w(76.0);
    row_el = row_el.child(if locked {
        choose
    } else {
        choose.on_press(pick_folder(
            "Select Firmware / Assets Folder",
            apply_firmware,
        ))
    });
    let mut block = col().w_full().child(row_el);
    if show_prepare && !locked && !compact {
        block = block.child(row_hint(FIRMWARE_HINT).mb(8.0));
    }
    block.child(hairline())
}

fn hooks_row(s: &AppState, locked: bool, compact: bool) -> El {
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
    let choose = button_sm("hooks-choose", if empty { "Add…" } else { "Choose…" })
        .min_w(76.0)
        .help(HOOKS_HINT);
    row_el = row_el.child(if locked {
        choose
    } else {
        choose.on_press(pick_folder("Select Guest Hooks Folder", apply_guest_hooks))
    });
    let mut block = col().w_full().child(row_el);
    if !locked && !compact {
        block = block.child(row_hint(HOOKS_HINT).mb(8.0));
    }
    block
}

// ---------------------------------------------------------------------------
fn label(copy: impl Into<String>, size: f32, weight: f32, color: Color) -> El {
    text(copy.into())
        .font(TextStyle::new(size, weight))
        .color(color)
}

fn heading(title: &str) -> El {
    label(title, 16., 600., theme::ink())
}

fn tool(key: &str, title: &str, shortcut: &'static str, icon: &str, run: fn(&mut AppState)) -> El {
    row()
        .key(key)
        .role("button")
        .label(title)
        .focusable(true)
        .w_full()
        .h(42.)
        .center_y()
        .gap(10.)
        .px(8.)
        .radius(theme::R_BTN)
        .hover(theme::surface_subtle())
        .press(theme::selection())
        .child(theme::symbol(icon, 19., theme::ink2()))
        .child(label(title, 14., 500., theme::ink()))
        .child(el().grow(1.))
        .child(crate::kbd(shortcut))
        .on_press(run)
}

fn tools(s: &AppState, status: &SetupStatus, fast: bool, locked: bool, compact: bool) -> El {
    let mac = cfg!(target_os = "macos");
    let mut side = col()
        .w(180.)
        .gap(2.)
        .child(tool(
            "header-controls",
            "Controls",
            if mac { "⌘K" } else { "Ctrl K" },
            theme::WHEEL,
            AppState::act_open_controls,
        ))
        .child(tool(
            "header-settings",
            "Settings",
            if mac { "⌘," } else { "Ctrl ," },
            theme::ADJUST,
            AppState::act_open_settings,
        ))
        .child(tool(
            "logs-toggle",
            "Logs",
            if mac { "⌘L" } else { "Ctrl L" },
            theme::LOG,
            AppState::act_toggle_logs,
        ))
        .child(hairline().mt(10.).mb(10.));
    let fact = |name: &str, value: String| {
        col()
            .w_full()
            .px(8.)
            .py(5.)
            .gap(3.)
            .child(label(name, 12.5, 400., theme::ink3()))
            .child(label(value, 14., 500., theme::ink()).wrap())
    };
    let health_bad = needs_rebuild(s);
    let (name, value) = if fast {
        (
            "Fast prerequisites",
            if s.probing {
                "Checking…"
            } else if s.fast_probe.as_ref().is_some_and(|p| p.ready) {
                "Fast · ready"
            } else {
                "Fast · unavailable"
            },
        )
    } else {
        (
            if health_bad { "Patched QEMU" } else { "QEMU" },
            if !status.qemu_ready {
                "Not installed"
            } else if health_bad {
                "Needs rebuild"
            } else if s.qemu_health.is_some() {
                "Patched · current"
            } else {
                "Current"
            },
        )
    };
    let assets = if !status.firmware_ready {
        "Needs setup"
    } else if !fast {
        "Validated"
    } else if s.probing {
        "Checking…"
    } else if s.fast_probe.as_ref().is_some_and(|p| p.ready) {
        "Probe ready"
    } else if s.fast_probe.is_some() {
        "Probe failed"
    } else {
        "Folder set"
    };
    if !compact || health_bad {
        side = side.child(fact("Assets", assets.into()).key("asset-status"));
    }
    side = side.child(fact(name, value.into()).help(if fast {
        "Fast prerequisites"
    } else {
        "Patched QEMU"
    }));
    if !fast && status.action_state == ActionState::Ready && !locked && !health_bad {
        side =
            side.child(row().key("qemu-action").pl(8.).child(
                button_sm("well-rebuild", "Rebuild QEMU").on_press(AppState::start_qemu_build),
            ));
    }
    side.child(fact(
        "Last run",
        ui_logic::format_exit_summary(s.emu_proc.snapshot().exit_code),
    ))
}

fn choice(id: String, title: &str, hint: &str, on: bool, locked: bool, detail: bool) -> El {
    let mut copy = col().grow(1.).min_w(0.).gap(3.).child(label(
        title,
        14.,
        if on { 600. } else { 500. },
        if on { theme::accent() } else { theme::ink() },
    ));
    if detail {
        copy = copy.child(hint_text(hint));
    }
    let button = row()
        .key(id)
        .role("radio")
        .label(title)
        .help(hint)
        .checked(on)
        .focusable(!locked)
        .disabled(locked)
        .center_y()
        .w_full()
        .gap(10.)
        .px(10.)
        .py(if detail { 8. } else { 7. })
        .radius(theme::R_BTN)
        .fill(if on {
            theme::selection()
        } else {
            theme::surface()
        })
        .hover(if on {
            theme::selection()
        } else {
            theme::surface_subtle()
        })
        .press(theme::border());
    let mut radio = row()
        .size(15., 15.)
        .center_y()
        .justify_center()
        .radius(8.)
        .border(
            1.5,
            if on {
                theme::accent()
            } else {
                theme::border_strong()
            },
        );
    if on {
        radio = radio.child(el().size(7., 7.).radius(4.).fill(theme::accent()));
    }
    button.child(radio).child(copy)
}

fn modes(s: &AppState, fast: bool, locked: bool, compact: bool) -> El {
    let mut left = col()
        .grow(1.)
        .min_w(0.)
        .gap(3.)
        .child(heading("Architecture").mb(5.));
    let hints = [
        "Native runs stock ARMv7 Linux 3.10 with warm snapshots (~2 s resume).",
        "Fast uses a hardware-assisted Linux 6.6 VM and static qemu-arm for speed.",
    ];
    for (i, &arch) in EmulationArch::LABELS.iter().enumerate() {
        let c = choice(
            format!("architecture-{i}"),
            arch,
            hints[i],
            arch == s.config.arch.label(),
            locked,
            fast && !compact,
        );
        left = left.child(if locked {
            c
        } else {
            c.on_press(move |s: &mut AppState, tx: &mut Tx| arch_changed(s, tx, arch))
        });
    }
    left = left.child(
        hint_text(if fast {
            "Experimental · Faster CPU via HVF/KVM, but software graphics only and requires a separate build (./tools/build_fast_usermode.sh)."
        } else {
            "Recommended · Best compatibility & 2D graphics. Slower first boot (~5 min, ~4 s resume)."
        })
        .mt(6.),
    );
    if fast {
        if s.fast_probe.as_ref().is_some_and(|p| p.ready) {
            left = left.child(hint_text(&FastProbe::status(s.fast_probe.as_ref())));
        }
    } else {
        let mode = boot_mode(&s.config);
        left = left.child(heading("Boot").mt(14.).mb(5.));
        for (i, item) in ["Full OS", "Light", "Resume"].into_iter().enumerate() {
            let c = choice(
                format!("mode-{i}"),
                item,
                mode_hint(item),
                item == mode,
                locked,
                false,
            );
            left = left.child(if locked {
                c
            } else {
                c.on_press(move |s: &mut AppState, tx: &mut Tx| boot_changed(s, tx, item))
            });
        }
        // One muted line under the group explains the selected mode, so the
        // radio rows stay clean and the explanation shows at any window
        // height (per-row hints previously only rendered in roomy windows).
        left = left.child(hint_text(mode_hint(&mode)).mt(6.));
    }
    left
}

pub fn view(s: &AppState, cx: &mut Cx<AppState>) -> El {
    let running = s.emu_proc.snapshot().running;
    let building = s.build_proc.snapshot().running;
    let locked = running || building;
    let status = s.status();
    let fast = s.config.arch == EmulationArch::FastUsermode;
    let height = cx.window_size().1;
    let banner = unified_banner(s, status, running, building);
    let compact = height < 660.
        || locked
        || !status.firmware_ready
        || (fast && !s.fast_probe.as_ref().is_some_and(|p| p.ready));
    let brief = banner.is_some()
        || height < 710.
        || status.action_state != ActionState::Ready
        || s.emu_proc.snapshot().exit_code.is_some_and(|n| n != 0);
    let mut root = col()
        .key("session")
        .w_full()
        .grow(1.)
        .min_h(0.)
        .child(session(
            s,
            status,
            running,
            building,
            s.focus_should_be_armed(),
        ))
        .child(hairline());
    if let Some(banner) = banner {
        root = root.child(col().key("alert").w_full().px(theme::GUTTER).child(banner));
    }
    if s.logs_open {
        return root.child(crate::logs_panel(s));
    }
    let mut content = col()
        .w_full()
        .px(theme::GUTTER)
        .py(if compact {
            12.
        } else if brief {
            14.
        } else {
            20.
        })
        .child(
            row()
                .w_full()
                .gap(20.)
                .child(modes(s, fast, locked, compact))
                .child(el().w(1.).fill(theme::border()))
                .child(tools(s, status, fast, locked, compact || brief)),
        );
    if let Some(note) = ui_logic::options_lock_note(running, building) {
        content = content.child(hint_text(note).mt(8.));
    }
    let short_files = compact || (brief && height < 710.);
    // Empty state: the hero carries the setup statement and its actions once,
    // so the Assets row is hidden rather than repeating them. When a folder is
    // configured or detected, the row keeps the direct file actions; its
    // Prepare… is omitted while the hero offers the guided setup action.
    let mut inputs = col().w_full().disabled(locked);
    if !assets_unconfigured(s, status) {
        inputs = inputs.child(assets_row(s, status, locked, short_files, status.firmware_ready));
    }
    let inputs = inputs.child(hooks_row(s, locked, short_files));
    content = content
        .child(hairline().mt(if compact { 8. } else { 16. }).mb(6.))
        .child(inputs);
    root.child(
        col()
            .w_full()
            .grow(1.)
            .min_h(0.)
            .key("workspace")
            .scroll(ScrollSpec::default())
            .child(content.key("main-content")),
    )
}
