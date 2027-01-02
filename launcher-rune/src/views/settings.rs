// SPDX-License-Identifier: GPL-3.0-or-later
//! Settings are persisted immediately. File dialogs complete on the UI thread.
use rune::tok::TextStyle;
use rune::{col, el, row, text, Cx, El, ScrollSpec, Tx};

use crate::architecture::EmulationArch;
use crate::config::{
    self, LauncherConfig, VALID_CAR_BRANDS, VALID_CAR_POWERTRAINS, VALID_MEMORY_OPTIONS,
};
use crate::mfi::MfiStatus;
use crate::state::AppState;
use crate::theme;
use crate::ui_logic;

// ---------------------------------------------------------------------------
// Metrics (GPUI ui_tokens values the light theme.rs does not carry)
// ---------------------------------------------------------------------------

const KEY_W: f32 = 112.0;
const KEY_GAP: f32 = 10.0;
const HINT_INDENT: f32 = KEY_W + KEY_GAP;
const SMALL_H: f32 = 26.0;
const R_SEG: f32 = 5.0;

/// Path fields this view can clear (the GPUI `PathField` subset §1.4 uses).
#[derive(Clone, Copy, PartialEq, Eq)]
enum Field {
    UsbMp3,
    NavMap,
    Snapshot,
    MfiCert,
    MfiKey,
    FastUsermodeDir,
}

// ---------------------------------------------------------------------------
// Pure config mutations (unit-tested below; view closures wrap them with
// `AppState::persist`)
// ---------------------------------------------------------------------------

fn flip_toggle(cfg: &mut LauncherConfig, access: fn(&mut LauncherConfig) -> &mut bool) {
    let value = access(cfg);
    *value = !*value;
}

fn set_snapshot_mode(cfg: &mut LauncherConfig, index: usize) {
    // Stored lowercase ("off"/"save"/"load"), mapped at the edges (N5).
    cfg.snapshot_mode = config::VALID_SNAPSHOT_MODES[index].to_string();
}

fn set_memory(cfg: &mut LauncherConfig, index: usize) {
    cfg.memory = VALID_MEMORY_OPTIONS[index].to_string();
}

fn cycle_option(options: &[&str], current: &str, step: isize) -> String {
    let idx = options
        .iter()
        .position(|&v| v == current)
        .unwrap_or(0) as isize;
    let next = (idx + step).rem_euclid(options.len() as isize) as usize;
    options[next].to_string()
}

fn brand_label(code: &str) -> &'static str {
    match code {
        "peugeot" => "Peugeot (Pixel)",
        "citroen" => "Citroën (Essentiel)",
        "ds" => "DS (Hypnose)",
        "toyota" => "Toyota",
        "opel" => "Opel (GM)",
        "vauxhall" => "Vauxhall (GM)",
        "holden" => "Holden",
        "fiat" => "Fiat",
        _ => "Dump default",
    }
}

fn powertrain_label(code: &str) -> &'static str {
    match code {
        "petrol" => "Petrol",
        "lpg" => "LPG",
        "cng" => "CNG",
        "diesel" => "Diesel",
        "phev" => "PHEV (FWD)",
        "phev-4wd" => "PHEV (4WD)",
        "flex" => "Flex fuel",
        "diesel-hybrid" => "Diesel hybrid",
        "electric" => "Electric (BEV)",
        "hydrogen" => "Hydrogen",
        _ => "Dump default",
    }
}

fn cycle_row(
    id_prev: &'static str,
    id_next: &'static str,
    label: &'static str,
    value: &'static str,
    help: &'static str,
    on_prev: impl Fn(&mut AppState, &mut Tx) + Copy + 'static,
    on_next: impl Fn(&mut AppState, &mut Tx) + Copy + 'static,
) -> El {
    guided_row(
        row()
            .w_full()
            .gap(KEY_GAP)
            .center_y()
            .min_h(32.)
            .child(
                row()
                    .w(KEY_W)
                    .child(text(label).font(label_style()).color(theme::ink2())),
            )
            .child(small_button(id_prev, "‹", on_prev))
            .child(
                row().w(168.0).center_y().justify_center().child(
                    text(value)
                        .font(TextStyle::new(theme::TEXT_CAPTION, 600.0))
                        .color(theme::ink()),
                ),
            )
            .child(small_button(id_next, "›", on_next))
            .child(el().grow(1.0)),
        help,
    )
}

fn clear_field(cfg: &mut LauncherConfig, field: Field) {
    match field {
        Field::UsbMp3 => cfg.usb_mp3_dir.clear(),
        Field::NavMap => cfg.nav_map_img.clear(),
        Field::Snapshot => cfg.snapshot_dir.clear(),
        Field::MfiCert => cfg.mfi_cert_path.clear(),
        Field::MfiKey => cfg.mfi_key_path.clear(),
        Field::FastUsermodeDir => cfg.fast_usermode_dir.clear(),
    }
}

fn field_value<'a>(cfg: &'a LauncherConfig, field: Field) -> &'a str {
    match field {
        Field::UsbMp3 => &cfg.usb_mp3_dir,
        Field::NavMap => &cfg.nav_map_img,
        Field::Snapshot => &cfg.snapshot_dir,
        Field::MfiCert => &cfg.mfi_cert_path,
        Field::MfiKey => &cfg.mfi_key_path,
        Field::FastUsermodeDir => &cfg.fast_usermode_dir,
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

/// Section header (GPUI `section_header`, main.rs:2521-2529, restyled).
fn section_header(label: &'static str) -> El {
    text(label)
        .font(TextStyle::new(16., 600.0))
        .color(theme::ink())
}

fn small_button(
    id: &'static str,
    label: &'static str,
    on_press: impl Fn(&mut AppState, &mut Tx) + Copy + 'static,
) -> El {
    row()
        .key(id)
        .role("button")
        .focusable(true)
        .label(label)
        .h(SMALL_H)
        .px(10.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(if id == "build" {
            theme::accent()
        } else {
            theme::surface_subtle()
        })
        .hover(if id == "build" {
            theme::accent_hover()
        } else {
            theme::selection()
        })
        .press(if id == "build" {
            theme::pressed()
        } else {
            theme::border()
        })
        .child(text(label).font(label_style()).color(if id == "build" {
            theme::accent_ink()
        } else {
            theme::ink()
        }))
        .on_press(on_press)
}

fn ghost_small_button(
    id: &'static str,
    label: &'static str,
    on_press: impl Fn(&mut AppState, &mut Tx) + Copy + 'static,
) -> El {
    row()
        .key(id)
        .role("button")
        .focusable(true)
        .label(label)
        .h(SMALL_H)
        .px(10.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .hover(theme::surface_subtle())
        .press(theme::selection())
        .child(text(label).font(label_style()).color(theme::ink2()))
        .on_press(on_press)
}

/// Segmented control (GPUI `segments`, main.rs:2971-3018, restyled light).
fn segment_track(
    id: &'static str,
    labels: &[&'static str],
    selected: &str,
    on_pick: impl Fn(&mut AppState, usize) + Copy + 'static,
) -> El {
    row()
        .gap(2.0)
        .padding(3.0)
        .radius(theme::R_BTN + 3.0)
        .fill(theme::surface_subtle())
        .children(labels.iter().enumerate().map(|(i, label)| {
            let is_selected = *label == selected;
            row()
                .key(format!("{id}-{i}"))
                .role("button")
                .focusable(true)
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
                .checked(is_selected)
                .hover(theme::selection())
                .press(theme::border())
                .child(
                    text(*label)
                        .font(TextStyle::new(
                            theme::TEXT_CAPTION,
                            if is_selected { 600.0 } else { 400.0 },
                        ))
                        .color(if is_selected {
                            theme::ink()
                        } else {
                            theme::ink2()
                        }),
                )
                .on_press(move |s: &mut AppState, _tx: &mut Tx| on_pick(s, i))
        }))
}

/// Mono path value (GPUI `path_value`, main.rs:2830-2855): home-shortened,
/// >36 chars → "…" + last 35; empty shows the meaning statement in INK3.
fn path_value(path: &str, empty_text: &'static str) -> El {
    let empty = path.trim().is_empty();
    let shown = if empty {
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
    row().grow(1.0).min_w(0.).child(
        text(shown)
            .truncate()
            .help(path.to_string())
            .font(mono_style())
            .color(if empty { theme::ink3() } else { theme::ink2() }),
    )
}

/// One guided row: control row + indented hint + hairline bottom border
/// (GPUI `guided_row`, main.rs:2801-2809).
fn guided_row(control: El, help: &'static str) -> El {
    col()
        .w_full()
        .child(control)
        .child(row().w_full().pl(HINT_INDENT).pb(5.).child(hint_text(help)))
        .child(el().w_full().h(1.0).fill(theme::border()))
}

/// One path row (GPUI `path_row`, main.rs:931-972): key column, mono value,
/// "Clear" when set, "Choose…".
fn path_row(s: &AppState, field: Field, label: &'static str, empty_text: &'static str) -> El {
    let (choose, clear, title) = match field {
        Field::UsbMp3 => ("usb-choose", "usb-clear", "Select USB MP3 Folder"),
        Field::NavMap => ("map-choose", "map-clear", "Select Nav Map Image"),
        Field::Snapshot => (
            "snapshot-choose",
            "snapshot-clear",
            "Select Snapshot Folder",
        ),
        Field::MfiCert => (
            "mfi-cert-choose",
            "mfi-cert-clear",
            "Select CarPlay MFi Certificate (.p7b)",
        ),
        Field::MfiKey => (
            "mfi-key-choose",
            "mfi-key-clear",
            "Select CarPlay MFi Identity Key (.pk8)",
        ),
        Field::FastUsermodeDir => (
            "fast-dir-choose",
            "fast-dir-clear",
            "Select Fast Mode Folder",
        ),
    };
    let path = field_value(&s.config, field);
    let empty = path.trim().is_empty();
    let mut control = row()
        .w_full()
        .gap(KEY_GAP)
        .center_y()
        .child(
            row()
                .w(KEY_W)
                .child(text(label).font(label_style()).color(theme::ink2())),
        )
        .child(path_value(path, empty_text));
    if !empty {
        control = control.child(ghost_small_button(
            clear,
            "Clear",
            move |s: &mut AppState, _tx: &mut Tx| {
                clear_field(&mut s.config, field);
                s.persist();
                if field == Field::FastUsermodeDir {
                    s.refresh_fast();
                }
            },
        ));
    }
    control.child(small_button(
        choose,
        "Choose…",
        move |_: &mut AppState, tx: &mut Tx| {
            let mut options = rune::FileDialogOptions {
                title: title.into(),
                ..Default::default()
            };
            let apply =
                move |s: &mut AppState, result: rune::FileDialogResult, _: &mut Tx| match result {
                    Ok(Some(path)) => {
                        let dest = match field {
                            Field::UsbMp3 => &mut s.config.usb_mp3_dir,
                            Field::NavMap => &mut s.config.nav_map_img,
                            Field::Snapshot => &mut s.config.snapshot_dir,
                            Field::MfiCert => &mut s.config.mfi_cert_path,
                            Field::MfiKey => &mut s.config.mfi_key_path,
                            Field::FastUsermodeDir => &mut s.config.fast_usermode_dir,
                        };
                        *dest = path.to_string_lossy().into_owned();
                        s.error_message = None;
                        s.persist();
                        if field == Field::FastUsermodeDir {
                            s.refresh_fast();
                        }
                    }
                    Ok(None) => {}
                    Err(error) => s.error_message = Some(error.0),
                };
            match field {
                Field::NavMap => {
                    options.filters.push((
                        "Disk image".into(),
                        vec!["img".into(), "raw".into(), "bin".into()],
                    ));
                    tx.open_file(options, apply);
                }
                Field::MfiCert => {
                    options.filters.push((
                        "MFi certificate".into(),
                        vec!["p7b".into(), "der".into(), "cer".into()],
                    ));
                    tx.open_file(options, apply);
                }
                Field::MfiKey => {
                    options.filters.push((
                        "MFi identity key".into(),
                        vec!["pk8".into(), "der".into(), "key".into()],
                    ));
                    tx.open_file(options, apply);
                }
                Field::UsbMp3 | Field::Snapshot | Field::FastUsermodeDir => {
                    tx.open_folder(options, apply);
                }
            }
        },
    ))
}

/// One settings toggle row (GPUI `toggle_row`, main.rs:2533-2580 restyled
/// light: accent track when on).
fn toggle_row(
    id: &'static str,
    label: &'static str,
    consequence: &'static str,
    active: bool,
    access: fn(&mut LauncherConfig) -> &mut bool,
) -> El {
    let knob = el()
        .size(14.0, 14.0)
        .radius(theme::R_PILL)
        .fill(theme::surface());
    let track = row()
        .w(30.0)
        .h(18.0)
        .padding(2.0)
        .radius(theme::R_PILL)
        .fill(if active {
            theme::accent()
        } else {
            theme::border_strong()
        });
    let track = if active {
        track.justify_end().child(knob)
    } else {
        track.justify_start().child(knob)
    };
    row()
        .key(id)
        .role("switch")
        .checked(active)
        .focusable(true)
        .hover(theme::surface_subtle())
        .label(label)
        .w_full()
        .gap(KEY_GAP)
        .center_y()
        .min_h(32.)
        .child(
            row()
                .w(KEY_W)
                .child(text(label).font(label_style()).color(theme::ink2())),
        )
        .child(
            row()
                .grow(1.0)
                .child(text(consequence).font(label_style()).color(theme::ink3())),
        )
        .child(track)
        .on_press(move |s: &mut AppState, _tx: &mut Tx| {
            flip_toggle(&mut s.config, access);
            s.persist();
        })
}

/// Label column + control + indented hint, for segment rows.
fn segment_row(label: &'static str, control: El, help: &'static str) -> El {
    guided_row(
        row()
            .w_full()
            .gap(KEY_GAP)
            .center_y()
            .min_h(32.)
            .child(
                row()
                    .w(KEY_W)
                    .child(text(label).font(label_style()).color(theme::ink2())),
            )
            .child(control)
            .child(el().grow(1.0)),
        help,
    )
}

/// Label column + monospace CLI command + Copy button.
fn command_row(id: &'static str, label: &'static str, command: &'static str) -> El {
    row()
        .w_full()
        .gap(KEY_GAP)
        .center_y()
        .min_h(28.)
        .child(
            row()
                .w(KEY_W)
                .child(text(label).font(label_style()).color(theme::ink2())),
        )
        .child(
            row().grow(1.0).min_w(0.).child(
                text(command)
                    .truncate()
                    .help(command)
                    .font(mono_style())
                    .color(theme::ink2()),
            ),
        )
        .child(small_button(
            id,
            "Copy",
            move |_: &mut AppState, tx: &mut Tx| {
                tx.copy(command);
            },
        ))
}

// ---------------------------------------------------------------------------
// View
// ---------------------------------------------------------------------------

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    let cfg = &s.config;
    let fast = cfg.arch == EmulationArch::FastUsermode;
    let running = s.emu_proc.snapshot().running;
    let building = s.build_proc.snapshot().running;

    let mut content = col().w_full().px(theme::GUTTER).py(12.).gap(14.);

    // Fast-arch hint (main.rs:2561-2566).
    if fast {
        content = content.child(hint_text(
            "Fast uses only Memory, Headless, and the fast mode folder here. Other settings apply to Native.",
        ));
    }

    // --- Media and maps ---
    content = content.child(
        col()
            .w_full()
            .gap(5.)
            .child(section_header("Media and maps"))
            .child(guided_row(
                path_row(s, Field::UsbMp3, "USB MP3", "None"),
                "Folder of MP3 files mounted as a virtual USB stick.",
            ))
            .child(guided_row(
                path_row(
                    s,
                    Field::NavMap,
                    "Nav map",
                    "None · navigation shows no map data",
                ),
                "Optional read-only TomTom map image (.img, .raw or .bin).",
            )),
    );

    // --- Snapshot and memory ---
    let mut snap_rows = col()
        .w_full()
        .gap(5.)
        .child(section_header("Snapshot and memory"))
        .child(guided_row(
            path_row(s, Field::Snapshot, "Snapshot", "None"),
            "Folder used to save or resume a ~2 s native HOME snapshot.",
        ));
    if !cfg.snapshot_dir.is_empty() {
        let selected = match cfg.snapshot_mode.as_str() {
            "save" => "Save",
            "load" => "Load",
            _ => "Off",
        };
        snap_rows = snap_rows.child(segment_row(
            "Snapshot mode",
            segment_track(
                "snapshot",
                &["Off", "Save", "Load"],
                selected,
                |s: &mut AppState, i| {
                    set_snapshot_mode(&mut s.config, i);
                    s.persist();
                },
            ),
            "Off = normal boot · Save = capture snapshot · Load = resume fast.",
        ));
    }
    snap_rows = snap_rows.child(segment_row(
        "Memory",
        segment_track(
            "memory",
            VALID_MEMORY_OPTIONS,
            &cfg.memory,
            |s: &mut AppState, i| {
                set_memory(&mut s.config, i);
                s.persist();
            },
        ),
        "Guest RAM allocated to the emulated head unit.",
    ));
    content = content.child(snap_rows);

    // --- Fast usermode ---
    content = content.child(
        col()
            .w_full()
            .gap(5.)
            .child(section_header("Fast usermode"))
            .child(guided_row(
                path_row(
                    s,
                    Field::FastUsermodeDir,
                    "Fast mode folder",
                    "Auto-detected",
                ),
                "Optional folder containing kernel, initrd, and runtime/qemu-arm (auto-detected if empty).",
            )),
    );

    // --- Display and audio ---
    content = content.child(
        col()
            .w_full()
            .gap(5.)
            .child(section_header("Display and audio"))
            .child(toggle_row(
                "toggle-audio",
                "Live audio",
                "Route guest audio to this Mac",
                cfg.audio_live,
                |c| &mut c.audio_live,
            ))
            .child(el().w_full().h(1.0).fill(theme::border()))
            .child(toggle_row(
                "toggle-headless",
                "Headless",
                "No display window; drive via controls and logs",
                cfg.headless,
                |c| &mut c.headless,
            )),
    );

    // --- Vehicle preset & VuC ---
    content = content.child(
        col()
            .w_full()
            .gap(5.)
            .child(section_header("Vehicle preset & VuC"))
            .child(cycle_row(
                "brand-prev",
                "brand-next",
                "Brand",
                brand_label(&cfg.car_brand),
                "Overrides ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000 (artwork requires matching universe assets).",
                |s: &mut AppState, _tx: &mut Tx| {
                    s.config.car_brand = cycle_option(VALID_CAR_BRANDS, &s.config.car_brand, -1);
                    s.persist();
                },
                |s: &mut AppState, _tx: &mut Tx| {
                    s.config.car_brand = cycle_option(VALID_CAR_BRANDS, &s.config.car_brand, 1);
                    s.persist();
                },
            ))
            .child(cycle_row(
                "pt-prev",
                "pt-next",
                "Powertrain",
                powertrain_label(&cfg.car_powertrain),
                "Seeds energy/hybrid/BEV PCL keys (e.g. PHEV, Electric) into vcar overlay.",
                |s: &mut AppState, _tx: &mut Tx| {
                    s.config.car_powertrain =
                        cycle_option(VALID_CAR_POWERTRAINS, &s.config.car_powertrain, -1);
                    s.persist();
                },
                |s: &mut AppState, _tx: &mut Tx| {
                    s.config.car_powertrain =
                        cycle_option(VALID_CAR_POWERTRAINS, &s.config.car_powertrain, 1);
                    s.persist();
                },
            ))
            .child(toggle_row(
                "toggle-eng-menu",
                "Engineering menu",
                "Set engineering mode key and skip unfocussed.target wait",
                cfg.engineering_mode,
                |c| &mut c.engineering_mode,
            ))
            .child(el().w_full().h(1.0).fill(theme::border()))
            .child(
                row()
                    .key("toggle-vuc-strict")
                    .role("switch")
                    .checked(cfg.vuc_strict)
                    .focusable(true)
                    .hover(theme::surface_subtle())
                    .label("Strict VuC filter")
                    .w_full()
                    .gap(KEY_GAP)
                    .center_y()
                    .min_h(32.)
                    .child(
                        row()
                            .w(KEY_W)
                            .child(text("Strict VuC filter").font(label_style()).color(theme::ink2())),
                    )
                    .child(
                        row().grow(1.0).child(
                            text("Drop disallowed guest CAN TX IDs as on a real car")
                                .font(label_style())
                                .color(theme::ink3()),
                        ),
                    )
                    .child({
                        let knob = el()
                            .size(14.0, 14.0)
                            .radius(theme::R_PILL)
                            .fill(theme::surface());
                        let track = row()
                            .w(30.0)
                            .h(18.0)
                            .padding(2.0)
                            .radius(theme::R_PILL)
                            .fill(if cfg.vuc_strict {
                                theme::accent()
                            } else {
                                theme::border_strong()
                            });
                        if cfg.vuc_strict {
                            track.justify_end().child(knob)
                        } else {
                            track.justify_start().child(knob)
                        }
                    })
                    .on_press(|s: &mut AppState, _tx: &mut Tx| {
                        s.config.vuc_strict = !s.config.vuc_strict;
                        s.controls.engine.vuc_strict = s.config.vuc_strict;
                        s.persist();
                    }),
            )
            .child(el().w_full().h(1.0).fill(theme::border())),
    );

    // --- CarPlay & Android Auto ---
    let mfi_status_color = match &s.mfi_status {
        MfiStatus::Ready { .. } => theme::success_ink(),
        MfiStatus::NotConfigured => theme::ink3(),
        MfiStatus::Incomplete(_) | MfiStatus::Invalid(_) => theme::warning_ink(),
    };
    content = content.child(
        col()
            .w_full()
            .gap(5.)
            .child(section_header("CarPlay & Android Auto"))
            .child(
                row()
                    .w_full()
                    .gap(10.)
                    .child(small_button(
                        "livi-toggle",
                        if s.receiver.running() {
                            "Stop LIVI"
                        } else {
                            "Start LIVI"
                        },
                        |s: &mut AppState, tx: &mut Tx| {
                            s.receiver
                                .toggle(&s.config.mfi_cert_path, &s.config.mfi_key_path);
                            tx.wake_after(std::time::Duration::from_millis(100));
                        },
                    ))
                    .child(
                        hint_text(if s.receiver.status.is_empty() {
                            "Separate host window. Use USB or LIVI Link for Mac wireless."
                        } else {
                            &s.receiver.status
                        })
                        .wrap(),
                    ),
            )
            .child(path_row(s, Field::MfiCert, "Certificate (.p7b)", "Not set"))
            .child(path_row(s, Field::MfiKey, "Identity key (.pk8)", "Not set"))
            .child(
                row().w_full().pl(HINT_INDENT).child(
                    text(s.mfi_status.summary())
                        .font(TextStyle::new(theme::TEXT_HINT, 500.0))
                        .color(mfi_status_color)
                        .wrap(),
                ),
            )
            .child(el().w_full().h(1.0).fill(theme::border()))
            .child(guided_row(
                command_row(
                    "copy-carplay-cmd",
                    "CarPlay sim",
                    "python3 tools/carplay_phone_sim.py",
                ),
                "Wireless harness guide: tools/carplay-wireless-harness/README.md",
            ))
            .child(command_row(
                "copy-aa-cmd",
                "Android Auto",
                "python3 tools/aa_harness.py",
            ))
            .child(el().w_full().h(1.0).fill(theme::border())),
    );

    // --- Bottom action row (main.rs:2711-2747) ---
    let build_label = if building { "Stop" } else { "Build QEMU" };
    let build_btn = small_button("build", build_label, |s: &mut AppState, _tx: &mut Tx| {
        if s.build_proc.snapshot().running {
            s.shutdown();
        } else {
            s.start_qemu_build();
        }
    });
    let build_btn = if running {
        build_btn.disabled(true).fill(theme::ink3())
    } else {
        build_btn
    };
    content = content
        .child(
            row()
                .w_full()
                .gap(12.0)
                .center_y()
                .child(ghost_small_button(
                    "reset",
                    "Reset defaults",
                    |s: &mut AppState, _tx: &mut Tx| {
                        s.config = config::reset_defaults(Some(&s.config_path));
                        s.controls.engine.vuc_strict = s.config.vuc_strict;
                        s.error_message = None;
                        s.refresh_status();
                        s.refresh_qemu_health();
                        s.refresh_fast();
                    },
                ))
                .child(el().grow(1.0))
                .child(hint_text("Saved automatically · applies on next launch"))
                .child(build_btn),
        )
        .child(row().w_full().pb(4.).child(hint_text(
            "Build QEMU compiles the patched QEMU 11.1.4 binary locally.",
        )));

    col()
        .w_full()
        .grow(1.)
        .min_h(0.)
        .key("workspace")
        .fill(theme::bg())
        .scroll(ScrollSpec::default())
        .child(content.key("settings-content"))
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    fn temp_config_path(label: &str) -> PathBuf {
        let nanos = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        std::env::temp_dir()
            .join(format!("rune_wp2_settings_{label}_{nanos}"))
            .join("config.json")
    }

    /// A config file exactly as the GPUI launcher's `save_config` writes it
    /// (launcher-rs/src/config.rs:113-130): pretty JSON, kebab-case arch,
    /// trailing newline.
    const GPUI_WRITTEN: &str = r#"{
  "arch": "fast-usermode",
  "firmware_dir": "/Volumes/assets/w4",
  "usb_mp3_dir": "/Music/mp3",
  "nav_map_img": "/Maps/europe.img",
  "snapshot_dir": "/Snapshots/home",
  "snapshot_mode": "load",
  "guest_hook_dir": "",
  "qemu_bin": "",
  "audio_live": false,
  "light_mode": true,
  "fit_to_screen": false,
  "headless": true,
  "memory": "4G"
}
"#;

    #[test]
    fn gpui_written_config_round_trips_through_this_view() {
        let path = temp_config_path("roundtrip");
        std::fs::create_dir_all(path.parent().unwrap()).unwrap();
        std::fs::write(&path, GPUI_WRITTEN).unwrap();

        // Load the GPUI-written file, apply every mutation this view can
        // make, save through the same ported config module, reload.
        let mut cfg = config::load_config(Some(&path));
        assert_eq!(cfg.arch, EmulationArch::FastUsermode);
        assert_eq!(cfg.snapshot_mode, "load");
        assert_eq!(cfg.memory, "4G");
        assert!(!cfg.audio_live && cfg.light_mode && !cfg.fit_to_screen && cfg.headless);

        flip_toggle(&mut cfg, |c| &mut c.audio_live);
        flip_toggle(&mut cfg, |c| &mut c.fit_to_screen);
        flip_toggle(&mut cfg, |c| &mut c.headless);
        set_snapshot_mode(&mut cfg, 1); // "Save"
        set_memory(&mut cfg, 0); // "1G"
        clear_field(&mut cfg, Field::UsbMp3);
        clear_field(&mut cfg, Field::NavMap);

        config::save_config(&cfg, Some(&path)).unwrap();
        let reloaded = config::load_config(Some(&path));
        assert!(reloaded.audio_live);
        assert!(reloaded.fit_to_screen);
        assert!(!reloaded.headless);
        assert_eq!(reloaded.snapshot_mode, "save");
        assert_eq!(reloaded.memory, "1G");
        assert_eq!(reloaded.usb_mp3_dir, "");
        assert_eq!(reloaded.nav_map_img, "");
        // Untouched fields survive the round trip byte-for-byte in value.
        assert_eq!(reloaded.firmware_dir, "/Volumes/assets/w4");
        assert_eq!(reloaded.snapshot_dir, "/Snapshots/home");
        assert!(reloaded.light_mode);
        assert_eq!(reloaded.arch, EmulationArch::FastUsermode);

        // The saved file keeps the shared schema: same keys, kebab-case arch.
        let raw = std::fs::read_to_string(&path).unwrap();
        assert!(raw.contains("\"arch\": \"fast-usermode\""));
        assert!(raw.contains("\"snapshot_mode\": \"save\""));
        assert!(raw.ends_with('\n'));
        let _ = std::fs::remove_dir_all(path.parent().unwrap());
    }

    #[test]
    fn reset_defaults_restores_exact_defaults() {
        let path = temp_config_path("reset");
        std::fs::create_dir_all(path.parent().unwrap()).unwrap();
        std::fs::write(&path, GPUI_WRITTEN).unwrap();
        let cfg = config::reset_defaults(Some(&path));
        let defaults = LauncherConfig::default();
        assert_eq!(cfg, defaults);
        // And the file on disk now holds the defaults (spec §4.2).
        let reloaded = config::load_config(Some(&path));
        assert_eq!(reloaded, defaults);
        let _ = std::fs::remove_dir_all(path.parent().unwrap());
    }

    #[test]
    fn snapshot_mode_segment_maps_to_lowercase_storage() {
        let mut cfg = LauncherConfig::default();
        set_snapshot_mode(&mut cfg, 0);
        assert_eq!(cfg.snapshot_mode, "off");
        set_snapshot_mode(&mut cfg, 1);
        assert_eq!(cfg.snapshot_mode, "save");
        set_snapshot_mode(&mut cfg, 2);
        assert_eq!(cfg.snapshot_mode, "load");
    }

    #[test]
    fn memory_segment_uses_valid_options() {
        let mut cfg = LauncherConfig::default();
        for (i, option) in VALID_MEMORY_OPTIONS.iter().enumerate() {
            set_memory(&mut cfg, i);
            assert_eq!(cfg.memory, *option);
        }
    }

    #[test]
    fn clear_field_empties_only_the_target() {
        let mut cfg = LauncherConfig {
            usb_mp3_dir: "/a".into(),
            nav_map_img: "/b".into(),
            snapshot_dir: "/c".into(),
            mfi_cert_path: "/d/cert.p7b".into(),
            mfi_key_path: "/d/id.pk8".into(),
            fast_usermode_dir: "/e/fast".into(),
            ..LauncherConfig::default()
        };
        clear_field(&mut cfg, Field::NavMap);
        clear_field(&mut cfg, Field::MfiCert);
        clear_field(&mut cfg, Field::FastUsermodeDir);
        assert_eq!(cfg.nav_map_img, "");
        assert_eq!(cfg.mfi_cert_path, "");
        assert_eq!(cfg.fast_usermode_dir, "");
        assert_eq!(cfg.mfi_key_path, "/d/id.pk8");
        assert_eq!(cfg.usb_mp3_dir, "/a");
        assert_eq!(cfg.snapshot_dir, "/c");
    }
}
