// SPDX-License-Identifier: GPL-3.0-or-later
//! Settings view — port of `launcher-rs/src/main.rs::settings_view`
//! (spec §1.4, actions #23-25 + the Settings half of #3/#4) to the light
//! Rune theme, following reference #3 (segmented tabs, accent toggles,
//! section headers, one accent footer action).
//!
//! **Owner: port agent B (WP2).** Owned file; do not edit `theme.rs`,
//! `state.rs`, `main.rs` or any other file.
//!
//! Every row, toggle, segment and hint carries the GPUI original's exact
//! copy (main.rs:2513-2755); all changes persist through
//! `AppState::persist` to the same config path in the same JSON schema
//! (spec §4.2), so files round-trip with GPUI-written configs.
//!
//! ## Deviation (deliberate, reported to the orchestrating thread)
//!
//! **"Choose…" path pickers are inert.** The GPUI original opens rfd
//! folder/file dialogs from `pick_path` (main.rs:684-732). Rune's native
//! dialogs (`rune::FileDialogs`) are async and complete on the main thread,
//! so wiring them needs a background-task + result-delivery slot in
//! `AppState` — the native-dialog story spec §10.4 assigns to WP1/WP4.
//! The buttons render with identical copy and labels; "Clear" (pure config
//! mutation) is fully wired. This view file cannot add the delivery slot
//! without touching shared files.

use rune::tok::TextStyle;
use rune::{Cx, El, ScrollSpec, Tx, col, el, row, text};

use crate::architecture::EmulationArch;
use crate::config::{self, LauncherConfig, VALID_MEMORY_OPTIONS};
use crate::state::AppState;
use crate::theme;
use crate::ui_logic;

// ---------------------------------------------------------------------------
// Metrics (GPUI ui_tokens values the light theme.rs does not carry)
// ---------------------------------------------------------------------------

const KEY_W: f32 = 104.0;
const KEY_GAP: f32 = 10.0;
const HINT_INDENT: f32 = 114.0;
const SMALL_H: f32 = 26.0;
const R_SEG: f32 = 5.0;

/// Path fields this view can clear (the GPUI `PathField` subset §1.4 uses).
#[derive(Clone, Copy, PartialEq, Eq)]
enum Field {
    UsbMp3,
    NavMap,
    Snapshot,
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

fn clear_field(cfg: &mut LauncherConfig, field: Field) {
    match field {
        Field::UsbMp3 => cfg.usb_mp3_dir.clear(),
        Field::NavMap => cfg.nav_map_img.clear(),
        Field::Snapshot => cfg.snapshot_dir.clear(),
    }
}

fn field_value<'a>(cfg: &'a LauncherConfig, field: Field) -> &'a str {
    match field {
        Field::UsbMp3 => &cfg.usb_mp3_dir,
        Field::NavMap => &cfg.nav_map_img,
        Field::Snapshot => &cfg.snapshot_dir,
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

fn card(content: El) -> El {
    col()
        .w_full()
        .padding(theme::CARD_PAD)
        .gap(10.0)
        .radius(theme::R_CARD)
        .fill(theme::surface())
        .border(1.0, theme::border())
        .shadow(2.0, 8.0, theme::shadow_color())
        .child(content)
}

/// Section header (GPUI `section_header`, main.rs:2521-2529, restyled).
fn section_header(label: &'static str) -> El {
    text(label)
        .font(TextStyle::new(theme::TEXT_ROW, 600.0))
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
        .label(label)
        .h(SMALL_H)
        .px(10.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
        .fill(theme::surface())
        .border(1.0, theme::border_strong())
        .child(text(label).font(label_style()).color(theme::ink()))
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
        .label(label)
        .h(SMALL_H)
        .px(10.0)
        .center_y()
        .justify_center()
        .radius(theme::R_BTN)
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
                .shadow(
                    if is_selected { 1.0 } else { 0.0 },
                    if is_selected { 4.0 } else { 0.0 },
                    theme::shadow_color(),
                )
                .child(
                    text(*label)
                        .font(TextStyle::new(
                            theme::TEXT_CAPTION,
                            if is_selected { 600.0 } else { 400.0 },
                        ))
                        .color(if is_selected { theme::ink() } else { theme::ink2() }),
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
        let shortened =
            ui_logic::shorten_home_path(path, dirs::home_dir().as_deref());
        let count = shortened.chars().count();
        if count > 36 {
            format!("…{}", shortened.chars().skip(count - 35).collect::<String>())
        } else {
            shortened
        }
    };
    row()
        .grow(1.0)
        .child(
            text(shown)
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
        .child(
            row()
                .w_full()
                .pl(HINT_INDENT)
                .pb(8.0)
                .child(hint_text(help)),
        )
        .child(el().w_full().h(1.0).fill(theme::border()))
}

/// One path row (GPUI `path_row`, main.rs:931-972): key column, mono value,
/// "Clear" when set, "Choose…".
fn path_row(s: &AppState, field: Field, label: &'static str, empty_text: &'static str) -> El {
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
            "clear",
            "Clear",
            move |s: &mut AppState, _tx: &mut Tx| {
                clear_field(&mut s.config, field);
                s.persist();
            },
        ));
    }
    control.child(small_button(
        "choose",
        "Choose…",
        // Inert until the native-dialog story lands (module doc deviation):
        // no listener is attached, so the button honestly does nothing
        // rather than faking a picker.
        |_s: &mut AppState, _tx: &mut Tx| {},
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
        .label(label)
        .w_full()
        .gap(KEY_GAP)
        .center_y()
        .min_h(theme::ROW_H)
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
fn segment_row(
    label: &'static str,
    control: El,
    help: &'static str,
) -> El {
    guided_row(
        row()
            .w_full()
            .gap(KEY_GAP)
            .center_y()
            .min_h(theme::ROW_H)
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

// ---------------------------------------------------------------------------
// View
// ---------------------------------------------------------------------------

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    let cfg = &s.config;
    let fast = cfg.arch == EmulationArch::FastUsermode;
    let running = s.emu_proc.snapshot().running;
    let building = s.build_proc.snapshot().running;

    let mut content = col()
        .w_full()
        .padding(theme::GUTTER)
        .gap(theme::SECTION_GAP);

    // Fast-arch hint (main.rs:2561-2566).
    if fast {
        content = content.child(hint_text(
            "Fast uses only Memory and Headless here. Other settings apply to Native.",
        ));
    }

    // --- Media and maps ---
    content = content.child(card(
        col()
            .w_full()
            .gap(10.0)
            .child(section_header("Media and maps"))
            .child(guided_row(
                path_row(s, Field::UsbMp3, "USB MP3", "None"),
                "Folder of MP3 files mounted as a virtual USB stick.",
            ))
            .child(guided_row(
                path_row(s, Field::NavMap, "Nav map", "None · navigation shows no map data"),
                "Optional read-only TomTom map image (.img, .raw or .bin).",
            )),
    ));

    // --- Snapshot and memory ---
    let mut snap_rows = col()
        .w_full()
        .gap(10.0)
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
            segment_track("snapshot", &["Off", "Save", "Load"], selected, |s: &mut AppState, i| {
                set_snapshot_mode(&mut s.config, i);
                s.persist();
            }),
            "Off = normal boot · Save = capture snapshot · Load = resume fast.",
        ));
    }
    snap_rows = snap_rows.child(segment_row(
        "Memory",
        segment_track("memory", VALID_MEMORY_OPTIONS, &cfg.memory, |s: &mut AppState, i| {
            set_memory(&mut s.config, i);
            s.persist();
        }),
        "Guest RAM allocated to the emulated head unit.",
    ));
    content = content.child(card(snap_rows));

    // --- Display and audio ---
    content = content.child(card(
        col()
            .w_full()
            .gap(10.0)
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
                "toggle-fit",
                "Fit window",
                "Scale the head-unit display to the screen",
                cfg.fit_to_screen,
                |c| &mut c.fit_to_screen,
            ))
            .child(el().w_full().h(1.0).fill(theme::border()))
            .child(toggle_row(
                "toggle-headless",
                "Headless",
                "No display window; drive via controls and logs",
                cfg.headless,
                |c| &mut c.headless,
            )),
    ));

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
        build_btn.disabled(true).opacity(0.5)
    } else {
        build_btn
    };
    content = content
        .child(
            row()
                .w_full()
                .gap(12.0)
                .center_y()
                .child(ghost_small_button("reset", "Reset defaults", |s: &mut AppState, _tx: &mut Tx| {
                    s.config = config::reset_defaults(Some(&s.config_path));
                    s.error_message = None;
                }))
                .child(el().grow(1.0))
                .child(hint_text("Saved automatically · applies on next launch"))
                .child(build_btn),
        )
        .child(
            row()
                .w_full()
                .pt(6.0)
                .pb(16.0)
                .child(hint_text("Build QEMU compiles the patched QEMU 11.1.4 binary locally.")),
        );

    col()
        .w_full()
        .h_full()
        .fill(theme::bg())
        .scroll(ScrollSpec::default())
        .child(content)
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
            ..LauncherConfig::default()
        };
        clear_field(&mut cfg, Field::NavMap);
        assert_eq!(cfg.nav_map_img, "");
        assert_eq!(cfg.usb_mp3_dir, "/a");
        assert_eq!(cfg.snapshot_dir, "/c");
    }
}
