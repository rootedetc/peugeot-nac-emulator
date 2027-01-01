// SPDX-License-Identifier: GPL-3.0-or-later
//! Setup + updater view — WP3 (spec §1.5, §5.4–5.5, actions #8–13).
//!
//! The online path shares the output picker and replaces the local checklist.
//!
//! Rendering is pure: everything comes from `AppState` (spec §9.2). Actions
//! are free functions over `&mut AppState` because the shared state contract
//! (state.rs) exposes no `start_setup`/`start_online_setup` methods.
//!
//! ## Known deviations (documented for the lead, docs/RUNE-PORT.md note)
//!
//! * **Local prepare and update install are async** (integration pass,
//!   resolves the original deviation): both delegate to
//!   `AppState::begin_setup_prepare` / `AppState::begin_update_install`,
//!   which run the work on a worker through `rune::latest::Latest` slots and
//!   land the results in `state::poll` — the press handlers no longer block
//!   the UI. The online pipeline (#9) was already fully async via
//!   `AppState::begin_online_stream`. The update install path is additionally
//!   gated off while `state::SELF_UPDATE_ENABLED` is false (no Rune release
//!   artifact exists yet; see docs/RUNE-PORT.md deviations).
//! * **Folder pickers** use `Tx::open_folder` (Rune's native dialog bridge).
//!   The integration pass enabled the rune `native-file-dialog` feature in
//!   Cargo.toml, which activates the pickers with no code change (without
//!   it the answer callback received an honest Err, surfaced in
//!   `error_message`).
//! * The online log box uses the theme's mono slot (`Family::SystemMono`,
//!   SF Mono on macOS) instead of the GPUI original's hardcoded "Menlo"
//!   (spec §10.6 — unified with the app mono font).

use rune::tok::{Family, TextStyle};
use rune::{col, el, row, text, Color, Cx, El, FileDialogOptions, ScrollSpec, Tx};

use crate::runner;
use crate::state::{
    AppState, OnlineSetupEvent, ReleaseInfo, SourceInspection, SourceKind, UpdateState,
};
use crate::{setup, theme, ui_logic};

/// Same URL as the GPUI original (launcher-rs/src/main.rs:63).
const DUMP_GUIDE_URL: &str =
    "https://github.com/rootedetc/psa-nac-emulation/blob/main/docs/DUMP.md";

// ---------------------------------------------------------------------------
// Small style helpers (light theme)
// ---------------------------------------------------------------------------

fn style(size: f32, weight: f32) -> TextStyle {
    TextStyle::new(size, weight)
}

/// Mono text style — the platform monospaced UI font (SF Mono on macOS),
/// matching the GPUI original's FONT_MONO choice.
fn mono(size: f32, weight: f32) -> TextStyle {
    TextStyle {
        family: Family::SystemMono,
        ..TextStyle::new(size, weight)
    }
}

fn label_text(content: &str, size: f32, weight: f32, color: Color) -> El {
    text(content.to_string())
        .font(style(size, weight))
        .color(color)
}

/// Wrapping paragraph text (long copy: intros, hints, check rows, banners).
/// `wrap_anywhere` lets long unbroken tokens (asset paths) break instead of
/// overflowing the card.
fn para_text(content: &str, size: f32, weight: f32, color: Color) -> El {
    text(content.to_string())
        .w_full()
        .wrap()
        .wrap_anywhere()
        .font(style(size, weight))
        .color(color)
}

fn hint_text(content: &str) -> El {
    para_text(content, theme::TEXT_HINT, 400.0, theme::ink3())
}

fn panel() -> El {
    col()
        .w_full()
        .padding(12.)
        .gap(6.)
        .radius(theme::R_BTN)
        .fill(theme::surface_subtle())
}

/// Small neutral button ("Choose…", "Open dump guide ↗").
fn button_small(key: &'static str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .h(32.0)
        .px(12.0)
        .center_y()
        .justify_center()
        .min_w(76.0)
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .hover(theme::selection())
        .press(theme::border())
        .border(1.0, theme::border_strong())
        .child(label_text(label, theme::TEXT_ROW, 600.0, theme::ink()))
}

/// Bordered secondary button ("Clear", "Dismiss", "Back", "Copy report").
fn button_secondary(key: &'static str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .h(32.0)
        .px(12.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .hover(theme::selection())
        .press(theme::border())
        .child(label_text(label, theme::TEXT_ROW, 600.0, theme::ink2()))
}

/// The one primary action of the screen (guided prepare flow): flat ACCENT
/// fill and a white label.
fn button_primary(key: &'static str, label: &str) -> El {
    row()
        .key(key)
        .role("button")
        .label(label)
        .focusable(true)
        .h(32.0)
        .px(18.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(theme::accent())
        .hover(theme::accent_hover())
        .press(theme::pressed())
        .child(label_text(
            label,
            theme::TEXT_ROW,
            600.0,
            theme::accent_ink(),
        ))
}

/// Indeterminate progress indication: empty track + "Working…" caption.
/// Never a fake fill (spec §6.3 `progress_bar`).
fn progress_bar_indeterminate() -> El {
    col()
        .w_full()
        .gap(4.0)
        .child(
            el().w_full()
                .h(4.0)
                .radius(2.0)
                .fill(theme::surface_subtle())
                .border(1.0, theme::border()),
        )
        .child(label_text(
            "Working…",
            theme::TEXT_CAPTION,
            400.0,
            theme::ink3(),
        ))
}

/// Status banner: tinted fill + hairline border + status dot + semibold title
/// + optional detail line + action area (spec §1.2 `banner`, light tints).
fn banner(
    fill: Color,
    border: Color,
    ink: Color,
    title: String,
    detail: Option<String>,
    action: El,
) -> El {
    let mut body = col().w_full().gap(2.0).child(
        row()
            .w_full()
            .gap(8.0)
            .child(el().size(8.0, 8.0).radius(4.0).fill(ink))
            .child(
                el().grow(1.0)
                    .min_w(0.0)
                    .child(para_text(&title, theme::TEXT_ROW, 600.0, ink)),
            ),
    );
    if let Some(detail) = detail {
        body = body.child(para_text(&detail, theme::TEXT_HINT, 400.0, theme::ink2()));
    }
    row()
        .w_full()
        .center_y()
        .gap(12.0)
        .padding(12.0)
        .radius(theme::R_BTN)
        .fill(fill)
        .border(1.0, border)
        .child(el().grow(1.0).child(body))
        .child(action)
}

fn success_banner(title: String, detail: Option<String>, action: El) -> El {
    banner(
        theme::success_bg(),
        theme::border(),
        theme::success_ink(),
        title,
        detail,
        action,
    )
}

fn fault_banner(title: String, detail: Option<String>, action: El) -> El {
    banner(
        theme::surface_subtle(),
        theme::border_strong(),
        theme::fault(),
        title,
        detail,
        action,
    )
}

// ---------------------------------------------------------------------------
// Check rows (spec §6.3 `check_row`): ✓ success / × fault / ! warning
// ---------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq, Eq)]
enum CheckGlyph {
    Ok,
    Miss,
    Warn,
}

fn check_row(glyph: CheckGlyph, content: String) -> El {
    let (mark, color) = match glyph {
        CheckGlyph::Ok => ("✓", theme::success_ink()),
        CheckGlyph::Miss => ("×", theme::fault()),
        CheckGlyph::Warn => ("!", theme::warning_ink()),
    };
    row()
        .w_full()
        .gap(8.0)
        .child(
            el().w(14.0)
                .child(label_text(mark, theme::TEXT_ROW, 700.0, color)),
        )
        .child(el().grow(1.0).min_w(0.0).child(para_text(
            &content,
            theme::TEXT_HINT,
            400.0,
            theme::ink(),
        )))
}

/// Port of the GPUI `source_check_items` (launcher-rs/src/main.rs:1970-2035):
/// firmware-root line, category ✓ lines, individual × missing entries, then
/// the notes past the two boilerplate safety notes as ! rows.
fn source_check_items(insp: &SourceInspection) -> Vec<(CheckGlyph, String)> {
    let mut items = Vec::new();
    match &insp.firmware_root {
        Some(root) => {
            let display = root.strip_prefix(&insp.source).unwrap_or(root);
            items.push((
                CheckGlyph::Ok,
                format!("Firmware root {}", display.display()),
            ));
        }
        None => items.push((CheckGlyph::Miss, "Firmware root not found".to_string())),
    }

    let has_auto = insp.missing.iter().any(|m| m.contains("AUTO tree"));
    let has_rootfs = insp
        .missing
        .iter()
        .any(|m| m.contains("unpacked rootfs") || m.contains("rootfs parts"));
    let has_ui = insp
        .missing
        .iter()
        .any(|m| m.contains("authorized UI input"));
    let has_boot = insp.missing.iter().any(|m| m.contains("boot input"));

    if insp.firmware_root.is_some() {
        if !has_auto && !has_rootfs {
            items.push((
                CheckGlyph::Ok,
                "Extracted AUTO tree and unpacked rootfs".to_string(),
            ));
        }
        if !has_ui {
            items.push((
                CheckGlyph::Ok,
                "Authorized UI inputs (runtime data archives)".to_string(),
            ));
        }
        if !has_boot {
            items.push((
                CheckGlyph::Ok,
                "Boot inputs (kernel and bootloader NBX)".to_string(),
            ));
        }
    }

    for missing in &insp.missing {
        items.push((CheckGlyph::Miss, missing.clone()));
    }
    for note in insp.notes.iter().skip(2) {
        items.push((CheckGlyph::Warn, note.clone()));
    }
    items
}

// ---------------------------------------------------------------------------
// Path value + guided rows (ports of GPUI `path_value` / `path_row` /
// `guided_row`, launcher-rs/src/main.rs:2801-2856, 931-972)
// ---------------------------------------------------------------------------

/// Mono path value; empty paths show the field's meaning statement.
/// Home-shortened; longer than 36 chars shows "…" + the last 35 chars.
fn path_value(path: &str, empty_text: &str) -> El {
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
    el().grow(1.0).min_w(0.0).truncate().child(
        text(content)
            .font(mono(theme::TEXT_HINT, 400.0))
            .color(if empty { theme::ink3() } else { theme::ink2() }),
    )
}

/// One guided Source/Output row: key column, mono path value, Clear (when
/// set) and Choose… buttons, then the hint line. `locked` (busy) dims the row
/// and removes the button listeners, mirroring the GPUI `clickable` helper.
fn guided_path_row(
    clear_key: &'static str,
    choose_key: &'static str,
    label: &'static str,
    path: &str,
    hint: &'static str,
    locked: bool,
    primary: bool,
    on_choose: impl Fn(&mut AppState, &mut Tx) + 'static,
    on_clear: impl Fn(&mut AppState) + 'static,
) -> El {
    let empty = path.trim().is_empty();
    let mut controls = row()
        .w_full()
        .gap(10.0)
        .center_y()
        .min_h(theme::ROW_H)
        .child(
            el().w(104.0)
                .child(label_text(label, theme::TEXT_ROW, 500.0, theme::ink2())),
        )
        .child(path_value(path, "None"));

    if !empty {
        let clear = button_secondary(clear_key, "Clear");
        controls = controls.child(if locked {
            clear
        } else {
            clear.on_press(move |s: &mut AppState| on_clear(s))
        });
    }
    let choose = if primary {
        button_primary(choose_key, "Choose…")
    } else {
        button_small(choose_key, "Choose…")
    };
    controls = controls.child(if locked {
        choose
    } else {
        choose.on_press(move |s: &mut AppState, tx: &mut Tx| on_choose(s, tx))
    });

    let row_el = col()
        .w_full()
        .child(controls)
        .child(el().pl(114.0).pb(8.0).child(hint_text(hint)))
        .child(crate::hairline());
    if locked {
        row_el.disabled(true)
    } else {
        row_el
    }
}

// ---------------------------------------------------------------------------
// Actions (spec §2 #8-13)
// ---------------------------------------------------------------------------

/// #8 "Prepare assets" / "Prepare again" — mirror of GPUI `start_setup`
/// (main.rs:488-530). Delegates to `AppState::begin_setup_prepare`: the
/// prepare runs on a worker and lands in `state::poll` (integration pass;
/// was synchronous here). Guards and copy live in state.rs.
pub fn start_setup(s: &mut AppState) {
    s.begin_setup_prepare();
}

/// #9 "Download && prepare from official update" — mirror of GPUI
/// `start_online_setup` (main.rs:532-641). Fully async: the pipeline runs on
/// a worker thread and streams through `AppState::begin_online_stream`.
pub fn start_online_setup(s: &mut AppState) {
    if s.setup_online_running || s.setup_running || s.any_process_running() {
        return;
    }
    if s.setup_output.trim().is_empty() {
        s.error_message = Some("Choose a new output folder for the assets.".into());
        return;
    }
    let Some(script) = setup::find_pipeline_script() else {
        s.error_message = Some(
            "tools/prepare_from_update.py was not found. Run the launcher from a source \
             checkout, or use the CLI: python3 tools/prepare_from_update.py all \
             --output ~/PSA-NAC-Assets"
                .into(),
        );
        return;
    };
    if let Err(error) = setup::python_preflight() {
        s.error_message = Some(error);
        return;
    }
    let output = runner::expand_tilde(s.setup_output.trim());
    let base = setup::default_pipeline_base();
    let (program, args) = setup::online_pipeline_command(&script, &base, &output, false);
    s.setup_online_log.clear();
    s.setup_report = None;
    s.error_message = None;
    s.setup_online_log.push(format!(
        "$ {} {}",
        program.display(),
        args.iter()
            .map(|a| a.to_string_lossy().into_owned())
            .collect::<Vec<_>>()
            .join(" ")
    ));
    let (event_tx, event_rx) = std::sync::mpsc::channel::<OnlineSetupEvent>();
    std::thread::spawn(move || {
        let result = crate::state::run_online_pipeline(&program, &args, &event_tx);
        let _ = event_tx.send(OnlineSetupEvent::Finished(result));
    });
    s.begin_online_stream(event_rx);
}

/// #11 "Copy report" text — port of GPUI `format_setup_report`
/// (main.rs:659-682). Operates on the shared currency report type.
pub fn format_setup_report(s: &AppState) -> String {
    let Some(report) = &s.setup_report else {
        return String::new();
    };
    let mut text = format!("Prepared {}\n", report.output.display());
    text.push_str(&format!("Source kind: {:?}\n", report.kind));
    text.push_str(&format!(
        "Ready: {}\n",
        if report.validation.ready { "yes" } else { "no" }
    ));
    for issue in &report.validation.issues {
        text.push_str(&format!("Issue: {issue}\n"));
    }
    for warning in &report.validation.warnings {
        text.push_str(&format!("Warning: {warning}\n"));
    }
    if !report.manufactured_files.is_empty() {
        text.push_str(&format!(
            "Generated: {}\n",
            report.manufactured_files.join(", ")
        ));
    }
    text
}

/// #12 update banner "Download & install" — mirror of GPUI
/// `start_update_install` (main.rs:367-396). Delegates to
/// `AppState::begin_update_install`: the download+install runs on a worker
/// and lands in `state::poll` (integration pass; was synchronous here), and
/// is gated off while `state::SELF_UPDATE_ENABLED` is false.
pub fn start_update_install(s: &mut AppState, info: ReleaseInfo) {
    s.begin_update_install(info);
}

/// #13 update banner "Relaunch" — mirror of GPUI `relaunch_now`
/// (main.rs:398-410).
pub fn relaunch_now(s: &mut AppState, tx: &mut Tx) {
    let Some(path) = s.pending_relaunch.take() else {
        return;
    };
    s.shutdown();
    if let Err(err) = crate::updater::relaunch_app(&path) {
        s.error_message = Some(format!("Relaunch failed: {err}"));
        s.update_state = UpdateState::Error(err);
    } else {
        tx.quit();
    }
}

// ---------------------------------------------------------------------------
// Folder pickers (spec §2 #6/#7 for the Setup fields)
// ---------------------------------------------------------------------------

fn pick_setup_source(_s: &mut AppState, tx: &mut Tx) {
    let options = FileDialogOptions {
        title: "Select Extracted NAC Source".into(),
        ..Default::default()
    };
    tx.open_folder(options, |s: &mut AppState, result, _tx| match result {
        Ok(Some(path)) => {
            s.setup_source = path.to_string_lossy().into_owned();
            s.setup_report = None;
            s.error_message = None;
            s.refresh_setup_inspection();
            s.persist();
        }
        Ok(None) => {}
        Err(error) => s.error_message = Some(error.to_string()),
    });
}

fn pick_setup_output(_s: &mut AppState, tx: &mut Tx) {
    let options = FileDialogOptions {
        title: "Select New Emulator Assets Folder".into(),
        ..Default::default()
    };
    tx.open_folder(options, |s: &mut AppState, result, _tx| match result {
        Ok(Some(path)) => {
            s.setup_output = path.to_string_lossy().into_owned();
            s.error_message = None;
            s.persist();
        }
        Ok(None) => {}
        Err(error) => s.error_message = Some(error.to_string()),
    });
}

fn clear_setup_source(s: &mut AppState) {
    s.setup_source.clear();
    s.setup_report = None;
    s.setup_inspection = None;
    s.persist();
}

fn clear_setup_output(s: &mut AppState) {
    s.setup_output.clear();
    s.persist();
}

// ---------------------------------------------------------------------------
// The view (spec §1.5)
// ---------------------------------------------------------------------------

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    let busy = s.setup_running || s.setup_online_running;
    let inspection = s.setup_inspection.as_ref();
    let source_ready = inspection.is_some_and(|i| i.can_prepare());
    let output_missing = s.setup_output.trim().is_empty();
    let can_prepare = source_ready && !output_missing;
    let report = s.setup_report.as_ref();

    let mut content = col().w_full().gap(0.0);
    let online = s.online_expanded || s.setup_online_running;

    // Intro copy (window header already shows "Asset setup").
    content = content.child(el().pt(14.0).pb(10.0).child(para_text(
        "Download and set up the tested NAC firmware automatically, or use an existing folder.",
        theme::TEXT_BODY,
        400.0,
        theme::ink2(),
    )));

    // Output row always visible; Source row only shown when using an existing folder.
    let mut rows = col().w_full().gap(8.);
    if !online {
        rows = rows.child(guided_path_row(
            "setup-source-clear",
            "setup-source-choose",
            "Source",
            &s.setup_source,
            "Choose an extracted NAC tree or prepared asset folder.",
            busy,
            !busy && report.is_none() && !source_ready,
            pick_setup_source,
            clear_setup_source,
        ));
    }
    rows = rows.child(guided_path_row(
        "setup-output-clear",
        "setup-output-choose",
        "Output",
        &s.setup_output,
        "Folder where your ready-to-boot assets will be saved.",
        busy,
        !busy && report.is_none() && (online || source_ready) && output_missing,
        pick_setup_output,
        clear_setup_output,
    ));
    content = content.child(rows);

    // Source check well (only when no report).
    if report.is_none() && !online {
        content = content.child(el().key("source-title").pt(14.0).pb(6.0).child(label_text(
            "Source check",
            theme::TEXT_ROW,
            600.0,
            theme::ink2(),
        )));
        let mut well = panel();
        match inspection {
            Some(insp) => {
                let (dot_color, kind_text, status_text) = match insp.kind {
                    SourceKind::Prepared => (
                        if insp.can_prepare() {
                            theme::success_ink()
                        } else {
                            theme::fault()
                        },
                        "Prepared asset folder",
                        if insp.can_prepare() {
                            "ready to prepare"
                        } else {
                            "incomplete"
                        },
                    ),
                    SourceKind::Extracted => (
                        if insp.can_prepare() {
                            theme::success_ink()
                        } else {
                            theme::fault()
                        },
                        "Extracted NAC tree",
                        if insp.can_prepare() {
                            "ready to prepare"
                        } else {
                            "missing inputs"
                        },
                    ),
                    SourceKind::Unknown => {
                        (theme::fault(), "Unrecognized source", "not a recognized NAC tree")
                    }
                };
                well = well.child(
                    row()
                        .w_full()
                        .gap(8.0)
                        .center_y()
                        .child(el().size(8.0, 8.0).radius(4.0).fill(dot_color))
                        .child(label_text(
                            &format!("{kind_text} · {status_text}"),
                            theme::TEXT_ROW,
                            600.0,
                            theme::ink(),
                        )),
                );
                for (glyph, item) in source_check_items(insp) {
                    well = well.child(check_row(glyph, item));
                }
            }
            None => {
                well = well.child(hint_text(if s.setup_source.trim().is_empty() {
                    "Choose a source folder to inspect it."
                } else {
                    "Inspecting source…"
                }));
            }
        }
        content = content.child(well.key("local-checks"));
    }

    // Online official-update pipeline section (only when no report).
    if report.is_none() {
        content = content.child(
            el().key("online-title").pt(14.0).pb(6.0).child(
                row()
                    .key("online-disclosure")
                    .role("button")
                    .label("Download automatically")
                    .focusable(true)
                    .center_y()
                    .gap(8.)
                    .py(6.)
                    .hover(theme::surface_subtle())
                    .disabled(busy)
                    .on_press(|s: &mut AppState| s.online_expanded = !s.online_expanded)
                    .child(theme::symbol(
                        if online { theme::UP } else { theme::DOWN },
                        16.,
                        theme::ink2(),
                    ))
                    .child(label_text(
                        "Download automatically",
                        theme::TEXT_ROW,
                        600.0,
                        theme::ink2(),
                    )),
            ),
        );
        if online {
            let mut online_well = panel();
            online_well = online_well.child(para_text(
                "Downloads the official update (~6.3 GB), decrypts it, and sets up the emulator in the Output folder above.",
                theme::TEXT_HINT,
                400.0,
                theme::ink3(),
            ));
            let (stage_label, stage_eta, stage_pct) = online_progress(&s.setup_online_log, s.setup_online_running);
            if s.setup_online_running || !s.setup_online_log.is_empty() {
                online_well = online_well.child(
                    col()
                        .w_full()
                        .gap(6.0)
                        .child(
                            row()
                                .w_full()
                                .center_y()
                                .child(
                                    text(stage_label)
                                        .font(TextStyle::new(theme::TEXT_ROW, 600.0))
                                        .color(theme::ink()),
                                )
                                .child(el().grow(1.0))
                                .child(
                                    text(stage_eta)
                                        .font(TextStyle::new(theme::TEXT_HINT, 400.0))
                                        .color(theme::ink3()),
                                ),
                        )
                        .child(
                            row()
                                .key("online-progress-track")
                                .w_full()
                                .h(6.0)
                                .radius(3.0)
                                .fill(theme::border())
                                .child(
                                    el().grow(stage_pct.max(0.03))
                                        .h(6.0)
                                        .radius(3.0)
                                        .fill(theme::accent()),
                                )
                                .child(el().grow((1.0 - stage_pct).max(0.001)).h(6.0)),
                        ),
                );
            }
            if !s.setup_online_log.is_empty() {
                let mut log_col = col().w_full().gap(3.0);
                for line in s.setup_online_log.iter().rev().take(5).rev() {
                    log_col = log_col.child(
                        text(line.clone())
                            .w_full()
                            .truncate()
                            .font(mono(theme::TEXT_HINT, 400.0))
                            .color(theme::ink2()),
                    );
                }
                online_well = online_well.child(
                    el().key("online-log-box")
                        .w_full()
                        .h(112.0)
                        .px(10.0)
                        .py(10.0)
                        .radius(theme::R_BTN)
                        .fill(theme::surface_subtle())
                        .child(log_col),
                );
            }
            if !s.setup_online_running {
                let online_disabled = busy || output_missing;
                let online_button = button_primary(
                    "run-online-setup",
                    "Download & set up",
                )
                .fill(if online_disabled {
                    theme::ink3()
                } else {
                    theme::accent()
                })
                .disabled(online_disabled)
                .on_press(|s: &mut AppState| start_online_setup(s));
                online_well = online_well.child(el().pt(2.0).child(online_button));
            }
            content = content.child(online_well.key("online-path"));
        }
    }

    // Busy state (local prepare only — online setup renders its own progress card above).
    if s.setup_running && !s.setup_online_running {
        content = content
            .child(el().pt(14.0).child(para_text(
                "Preparing assets…",
                theme::TEXT_BODY,
                400.0,
                theme::ink(),
            )))
            .child(el().pt(4.0).pb(8.0).child(para_text(
                "Large rootfs and UI copies can take several minutes.",
                theme::TEXT_HINT,
                400.0,
                theme::ink3(),
            )))
            .child(progress_bar_indeterminate());
    }

    // Error banner.
    if let Some(error) = &s.error_message {
        content = content.child(
            el().pt(12.0).child(fault_banner(
                error.clone(),
                None,
                button_secondary("setup-error-dismiss", "Dismiss")
                    .on_press(|s: &mut AppState| s.error_message = None),
            )),
        );
    }

    // Report state.
    if let Some(report) = report {
        let ready = report.validation.ready;
        let issue_count = report.validation.issues.len();

        let (banner_el_title, banner_detail) = if ready {
            (
                "Assets ready".to_string(),
                Some(
                    "All boot artifacts, rootfs files and runtime archives validated.".to_string(),
                ),
            )
        } else {
            (
                format!(
                    "Prepared, but {issue_count} file{} {} missing.",
                    if issue_count == 1 { "" } else { "s" },
                    if issue_count == 1 { "is" } else { "are" },
                ),
                Some("Launch stays disabled until these are in place.".to_string()),
            )
        };
        let report_banner = if ready {
            success_banner(banner_el_title, banner_detail, el())
        } else {
            fault_banner(banner_el_title, banner_detail, el())
        };
        content = content.child(el().pt(12.0).child(report_banner));

        // Prep report well.
        let rootfs_dir = setup::rootfs_dir(&report.output.join(setup::FW_REL));
        let mut well = panel();
        well = well.child(para_text(
            &format!(
                "Prep report · {}",
                ui_logic::shorten_home_path(
                    &report.output.to_string_lossy(),
                    dirs::home_dir().as_deref()
                )
            ),
            theme::TEXT_ROW,
            600.0,
            theme::ink(),
        ));

        // Scrollable issues/warnings list — bounded so a long report never
        // pushes the fix hint and action buttons off-screen.
        let mut issues_list = col().w_full().gap(6.0);
        for issue in &report.validation.issues {
            issues_list = issues_list.child(check_row(
                CheckGlyph::Miss,
                ui_logic::shorten_setup_issue(issue, Some(&rootfs_dir)),
            ));
        }
        if !report.manufactured_files.is_empty() {
            issues_list = issues_list.child(check_row(
                CheckGlyph::Warn,
                format!(
                    "Generated {} boot artifact{}: {}",
                    report.manufactured_files.len(),
                    if report.manufactured_files.len() == 1 {
                        ""
                    } else {
                        "s"
                    },
                    report.manufactured_files.join(", ")
                ),
            ));
        }
        for warning in &report.validation.warnings {
            issues_list = issues_list.child(check_row(CheckGlyph::Warn, warning.clone()));
        }
        well = well.child(
            el().w_full()
                .max_h(165.0)
                .scroll(ScrollSpec { stick_bottom: false })
                .child(issues_list),
        );
        content = content.child(el().pt(12.0).child(well));

        if !ready {
            content = content.child(el().pt(12.0).child(para_text(
                "Re-extract the rootfs from your authorized source so these libraries \
                         are present, then run Prepare again into the same output.",
                theme::TEXT_BODY,
                400.0,
                theme::ink2(),
            )));
        }
        content = content.child(el().pt(8.0).child(para_text(
            "Source archives are staged first; missing runtime pieces are reported before Launch.",
            theme::TEXT_HINT,
            400.0,
            theme::ink3(),
        )));

        // Actions row.
        let mut actions = row()
            .w_full()
            .center_y()
            .justify_end()
            .gap(8.0)
            .pt(16.0)
            .pb(16.0)
            .child(button_secondary("setup-copy-report", "Copy report").on_press(
                |s: &mut AppState, tx: &mut Tx| {
                    tx.copy(format_setup_report(s));
                },
            ))
            .child(
                button_small("setup-dump-guide", "Open dump guide ↗").on_press(
                    |_: &mut AppState, tx: &mut Tx| {
                        let _ = tx.open_url(DUMP_GUIDE_URL);
                    },
                ),
            );
        if ready {
            actions = actions.child(
                button_primary("setup-use-assets", "Use these assets")
                    .on_press(|s: &mut AppState| s.use_setup_assets()),
            );
        } else {
            actions = actions.child(
                button_primary("setup-prepare-again", "Prepare again")
                    .on_press(|s: &mut AppState| start_setup(s)),
            );
        }
        content = content.child(actions.key("setup-actions"));
    } else if !busy && !online {
        // Pre-report action row: Back + missing hint + Prepare assets.
        let missing_hint = inspection.and_then(|insp| {
            if insp.can_prepare() {
                None
            } else {
                insp.missing.first().cloned()
            }
        });
        let mut actions = row()
            .w_full()
            .center_y()
            .gap(8.0)
            .pt(16.0)
            .pb(16.0)
            .child(button_secondary("setup-back", "Back").on_press(AppState::act_back))
            .child(el().grow(1.0));
        if let Some(hint) = missing_hint {
            actions = actions.child(el().grow(1.0).min_w(0.0).truncate().child(label_text(
                &hint,
                theme::TEXT_HINT,
                400.0,
                theme::fault(),
            )));
        }
        actions = actions.child(if can_prepare {
            button_primary("run-setup", "Prepare assets")
                .on_press(|s: &mut AppState| start_setup(s))
        } else {
            button_secondary("run-setup", "Prepare assets")
                .disabled(true)
                .fill(theme::surface_subtle())
        });
        content = content.child(actions.key("setup-actions"));
    }

    // Scrollable body (spec §1.5): bounded by the window through grow(1.0).
    col()
        .w_full()
        .grow(1.0)
        .min_h(0.0)
        .key("workspace")
        .scroll(ScrollSpec {
            stick_bottom: false,
        })
        .child(
            col()
                .w_full()
                .px(theme::GUTTER)
                .pb(0.)
                .child(content.key("setup-content")),
        )
}

/// Derive a crisp human stage name, real live speed/ETA (when available), and
/// progress fraction (0..=1) from the streamed online-pipeline log lines.
fn online_progress(lines: &[String], running: bool) -> (String, String, f32) {
    let mut stage = ("Starting setup…".to_string(), "Starting…".to_string(), 0.04f32);
    for line in lines {
        let l = line.trim();
        if l.starts_with("fetch:") {
            let mut pct = 0.06f32;
            let mut detail = "Downloading…".to_string();
            if let Some(pos) = l.find("progress ") {
                let rest = &l[pos + 9..];
                if let Some(num) = rest.split('%').next() {
                    if let Ok(p) = num.trim().parse::<f32>() {
                        let clamped = p.clamp(0.0, 100.0);
                        pct = 0.04 + (clamped / 100.0) * 0.46;
                        // Extract real MB/s and ETA fields emitted by prepare_from_update.py.
                        let parts: Vec<&str> = l.split('|').map(str::trim).collect();
                        if parts.len() >= 4 {
                            detail = format!("{clamped:.1}% · {} · {}", parts[2], parts[3]);
                        } else if parts.len() >= 2 {
                            detail = format!("{clamped:.1}% · {}", parts[1]);
                        } else {
                            detail = format!("{clamped:.1}%");
                        }
                    }
                }
            }
            stage = ("Step 1 of 5 · Downloading firmware".to_string(), detail, pct);
        } else if l.starts_with("extract:") {
            stage = ("Step 2 of 5 · Unpacking update".to_string(), "Unpacking…".to_string(), 0.58);
        } else if l.starts_with("decrypt:") {
            stage = ("Step 3 of 5 · Decrypting files".to_string(), "Decrypting…".to_string(), 0.74);
        } else if l.starts_with("unpack:") {
            stage = ("Step 4 of 5 · Extracting rootfs".to_string(), "Extracting…".to_string(), 0.86);
        } else if l.starts_with("prepare:") {
            stage = ("Step 5 of 5 · Building emulator files".to_string(), "Finishing…".to_string(), 0.94);
        } else if l.contains("pipeline complete") {
            stage = ("Done · Assets ready".to_string(), "100%".to_string(), 1.0);
        }
    }
    if !running && stage.2 < 1.0 && !lines.is_empty() {
        return (stage.0, "Stopped".to_string(), stage.2);
    }
    stage
}
