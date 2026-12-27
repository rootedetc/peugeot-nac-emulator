// SPDX-License-Identifier: GPL-3.0-or-later
//! Native GPUI desktop launcher for the PSA NAC Wave 4 Emulator.

mod config;
mod controls;
mod runner;
mod updater;
mod vuc;

use std::path::PathBuf;

use std::time::Duration;

use gpui::{
    App, Bounds, Context, Div, FontWeight, KeyBinding, Window, WindowBounds, WindowOptions, div,
    prelude::*, px, rgb, size,
};
use gpui_platform::application;

use config::{
    LauncherConfig, VALID_MEMORY_OPTIONS, VALID_SNAPSHOT_MODES, load_config, reset_defaults,
    save_config,
};
use runner::{
    ActionState, ManagedProcess, SetupStatus, build_launch_command, build_qemu_command,
    current_env_map, detect_setup_status, find_repo_root, list_guest_hooks,
};
use updater::{ReleaseInfo, UpdateState, check_for_update, download_and_install_update, relaunch_app};

gpui::actions!(psa_nac_launcher, [Quit]);
const APP_TITLE: &str = "PSA NAC Emulator";
const GITHUB_URL: &str = "https://github.com/rootedetc/psa-nac-emulation";
const ISSUES_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/issues";
const DUMP_GUIDE_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/blob/main/docs/DUMP.md";
const BG: u32 = 0x161618;
const SURFACE: u32 = 0x1d1d20;
const LINE: u32 = 0x2b2b30;
const TEXT: u32 = 0xf0f0f2;
const MUTED: u32 = 0x8e8e96;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum ActiveView {
    Main,
    Settings,
    Controls,
}

#[derive(Debug, Clone, Copy)]
enum PathField {
    Firmware,
    UsbMp3,
    NavMap,
    Snapshot,
    GuestHooks,
}

struct NacLauncher {
    config: LauncherConfig,
    config_path: PathBuf,
    repo_root: PathBuf,
    view: ActiveView,
    emu_proc: ManagedProcess,
    controls: controls::Controls,
    build_proc: ManagedProcess,
    error_message: Option<String>,
    polling: Option<gpui::Task<()>>,
    update_state: UpdateState,
}

impl NacLauncher {
    fn new(cx: &mut Context<Self>) -> Self {
        let config_path = config::default_config_path();
        let config = load_config(Some(&config_path));
        let repo_root = find_repo_root();
        let mut this = Self {
            config,
            config_path,
            repo_root,
            view: ActiveView::Main,
            emu_proc: ManagedProcess::new(),
            controls: controls::Controls::default(),
            build_proc: ManagedProcess::new(),
            error_message: None,
            polling: None,
            update_state: UpdateState::Checking,
        };
        this.start_update_check(cx);
        this
    }

    fn start_update_check(&mut self, cx: &mut Context<Self>) {
        self.update_state = UpdateState::Checking;
        let current = env!("CARGO_PKG_VERSION").to_string();
        cx.spawn(async move |this, cx| {
            let state = cx
                .background_executor()
                .spawn(async move { check_for_update(&current) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.update_state = state;
                cx.notify();
            });
        })
        .detach();
    }

    fn start_update_install(&mut self, info: ReleaseInfo, cx: &mut Context<Self>) {
        self.update_state = UpdateState::Downloading(info.tag.clone());
        self.error_message = None;
        cx.notify();
        cx.spawn(async move |this, cx| {
            let result = cx
                .background_executor()
                .spawn(async move { download_and_install_update(&info) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                match result {
                    Ok(new_path) => {
                        launcher.update_state = UpdateState::ReadyToRelaunch;
                        launcher.shutdown();
                        if let Err(err) = relaunch_app(&new_path) {
                            launcher.error_message = Some(format!("Relaunch failed: {err}"));
                            launcher.update_state = UpdateState::Error(err);
                            cx.notify();
                        } else {
                            cx.quit();
                        }
                    }
                    Err(err) => {
                        launcher.error_message = Some(err.clone());
                        launcher.update_state = UpdateState::Error(err);
                        cx.notify();
                    }
                }
            });
        })
        .detach();
    }

    fn persist(&mut self) {
        self.config = self.config.normalized();
        if let Err(err) = save_config(&self.config, Some(&self.config_path)) {
            self.error_message = Some(format!("Failed to save config: {err}"));
        }
    }

    fn status(&self) -> SetupStatus {
        let env_map = current_env_map();
        let home = dirs::home_dir();
        detect_setup_status(&self.config, &env_map, home.as_deref(), &self.repo_root)
    }

    fn ensure_polling(&mut self, cx: &mut Context<Self>) {
        if self.polling.is_some() {
            return;
        }
        self.polling = Some(cx.spawn(async move |this, cx| {
            loop {
                cx.background_executor()
                    .timer(Duration::from_millis(250))
                    .await;
                let keep_going = this
                    .update(cx, |launcher, cx| {
                        let emu_running = launcher.emu_proc.is_running();
                        let build_running = launcher.build_proc.is_running();
                        cx.notify();
                        if !emu_running && !build_running {
                            launcher.polling = None;
                            false
                        } else {
                            true
                        }
                    })
                    .unwrap_or(false);
                if !keep_going {
                    break;
                }
            }
        }));
    }

    fn pick_path(&mut self, field: PathField, cx: &mut Context<Self>) {
        let picked = match field {
            PathField::NavMap => rfd::FileDialog::new()
                .set_title("Select Nav Map Image")
                .add_filter("Disk image", &["img", "raw", "bin"])
                .pick_file(),
            PathField::Firmware => rfd::FileDialog::new()
                .set_title("Select Firmware / Assets Folder")
                .pick_folder(),
            PathField::UsbMp3 => rfd::FileDialog::new()
                .set_title("Select USB MP3 Folder")
                .pick_folder(),
            PathField::Snapshot => rfd::FileDialog::new()
                .set_title("Select Snapshot Folder")
                .pick_folder(),
            PathField::GuestHooks => rfd::FileDialog::new()
                .set_title("Select Guest Hooks Folder")
                .pick_folder(),
        };

        if let Some(path) = picked {
            let value = path.to_string_lossy().to_string();
            match field {
                PathField::Firmware => self.config.firmware_dir = value,
                PathField::UsbMp3 => self.config.usb_mp3_dir = value,
                PathField::NavMap => self.config.nav_map_img = value,
                PathField::Snapshot => self.config.snapshot_dir = value,
                PathField::GuestHooks => self.config.guest_hook_dir = value,
            }
            self.error_message = None;
            self.persist();
            cx.notify();
        }
    }

    fn clear_path(&mut self, field: PathField, cx: &mut Context<Self>) {
        match field {
            PathField::Firmware => self.config.firmware_dir.clear(),
            PathField::UsbMp3 => self.config.usb_mp3_dir.clear(),
            PathField::NavMap => self.config.nav_map_img.clear(),
            PathField::Snapshot => self.config.snapshot_dir.clear(),
            PathField::GuestHooks => self.config.guest_hook_dir.clear(),
        }
        self.persist();
        cx.notify();
    }

    fn start_emulator(&mut self, cx: &mut Context<Self>) {
        self.error_message = None;
        let (argv, env) = build_launch_command(&self.config, None);
        if let Err(err) = self.emu_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.controls = controls::Controls::default();
            self.ensure_polling(cx);
        }
        cx.notify();
    }

    fn start_qemu_build(&mut self, cx: &mut Context<Self>) {
        self.error_message = None;
        let argv = build_qemu_command();
        let env = current_env_map();
        if let Err(err) = self.build_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.ensure_polling(cx);
        }
        cx.notify();
    }

    fn shutdown(&mut self) {
        self.polling = None;
        self.emu_proc.stop();
        self.build_proc.stop();
    }

    fn path_row(
        &self,
        field: PathField,
        label: &'static str,
        path: &str,
        cx: &mut Context<Self>,
    ) -> Div {
        let empty = path.is_empty();
        let hooks = matches!(field, PathField::GuestHooks);
        let value = if empty {
            if matches!(field, PathField::Firmware) {
                "Not selected"
            } else {
                "None"
            }
            .to_owned()
        } else {
            let path = std::path::Path::new(path);
            let short = dirs::home_dir()
                .and_then(|h| path.strip_prefix(h).ok())
                .map(|p| PathBuf::from("~").join(p))
                .unwrap_or_else(|| path.to_owned());
            let text = short.to_string_lossy();
            if text.chars().count() > 36 {
                format!(
                    "…{}",
                    text.chars()
                        .skip(text.chars().count() - 35)
                        .collect::<String>()
                )
            } else {
                text.into_owned()
            }
        };
        row(label)
            .child(
                div()
                    .flex_1()
                    .min_w_0()
                    .truncate()
                    .text_color(rgb(if empty { MUTED } else { 0xcacace }))
                    .child(value),
            )
            .when(!empty, |r| {
                r.child(
                    button(("clear", field as usize), "Clear")
                        .text_color(rgb(MUTED))
                        .on_click(cx.listener(move |this, _, _, cx| this.clear_path(field, cx))),
                )
            })
            .child(
                button(
                    ("choose", field as usize),
                    if hooks && empty {
                        "Add…"
                    } else {
                        "Choose…"
                    },
                )
                .min_w(px(76.))
                .on_click(cx.listener(move |this, _, _, cx| this.pick_path(field, cx))),
            )
    }

    fn main_view(
        &self,
        status: &SetupStatus,
        running: bool,
        building: bool,
        cx: &mut Context<Self>,
    ) -> Div {
        let mode = match (
            self.config.snapshot_mode.as_str(),
            self.config.snapshot_dir.is_empty(),
        ) {
            ("load", false) => "Fast",
            ("save", false) => "Full OS",
            _ if self.config.light_mode => "Light",
            _ => "Full OS",
        };
        let (title, action) = if running {
            ("Running".to_string(), "Stop")
        } else if building {
            ("Building QEMU".into(), "Stop")
        } else {
            match status.action_state {
                ActionState::Ready => (
                    format!(
                        "Ready · {}",
                        if mode == "Fast" {
                            mode
                        } else {
                            &status.mode_label
                        }
                    ),
                    "Launch",
                ),
                ActionState::MissingFirmware => ("Firmware missing".into(), "Launch"),
                ActionState::MissingQemu => ("QEMU missing".into(), "Build QEMU"),
                ActionState::SetupRequired => ("Firmware and QEMU missing".into(), "Build QEMU"),
            }
        };
        let enabled = running || building || status.action_state != ActionState::MissingFirmware;
        let primary = button("primary", action)
            .h(px(34.))
            .min_w(px(108.))
            .font_weight(FontWeight::SEMIBOLD)
            .when(enabled, |b| {
                b.bg(rgb(TEXT))
                    .text_color(rgb(BG))
                    .hover(|b| b.bg(rgb(0xffffff)))
                    .on_click(cx.listener(|this, _, _, cx| {
                        if this.emu_proc.is_running() || this.build_proc.is_running() {
                            this.shutdown();
                        } else {
                            match this.status().action_state {
                                ActionState::Ready => this.start_emulator(cx),
                                ActionState::MissingFirmware => return,
                                _ => {
                                    this.view = ActiveView::Settings;
                                    this.start_qemu_build(cx);
                                }
                            }
                        }
                        cx.notify();
                    }))
            })
            .when(!enabled, |b| {
                b.cursor_default()
                    .text_color(rgb(MUTED))
                    .hover(|b| b.bg(rgb(LINE)))
            });
        let firmware = status
            .firmware_path
            .as_ref()
            .and_then(|p| p.to_str())
            .unwrap_or(&self.config.firmware_dir);
        let update_banner = match &self.update_state {
            UpdateState::Available(info) => {
                let info_clone = info.clone();
                let tag = info.tag.clone();
                Some(
                    div()
                        .flex()
                        .items_center()
                        .gap_3()
                        .px(px(14.))
                        .py(px(10.))
                        .mt(px(10.))
                        .rounded(px(8.))
                        .bg(rgb(SURFACE))
                        .border_1()
                        .border_color(rgb(LINE))
                        .child(
                            div()
                                .text_size(px(13.))
                                .font_weight(FontWeight::SEMIBOLD)
                                .text_color(rgb(TEXT))
                                .child("New version available!"),
                        )
                        .child(
                            div()
                                .px(px(8.))
                                .py(px(2.))
                                .rounded_full()
                                .bg(rgb(0x16291e))
                                .border_1()
                                .border_color(rgb(0x2ea043))
                                .text_size(px(11.))
                                .text_color(rgb(0x56d364))
                                .child(tag),
                        )
                        .child(div().flex_1())
                        .child(
                            div()
                                .id("update-relaunch-btn")
                                .cursor_pointer()
                                .text_size(px(13.))
                                .text_color(rgb(TEXT))
                                .hover(|d| d.text_color(rgb(0xffffff)))
                                .child("Update & relaunch")
                                .on_click(cx.listener(move |this, _, _, cx| {
                                    this.start_update_install(info_clone.clone(), cx);
                                })),
                        )
                        .into_any_element(),
                )
            }
            UpdateState::Downloading(tag) => Some(
                div()
                    .flex()
                    .items_center()
                    .px(px(14.))
                    .py(px(10.))
                    .mt(px(10.))
                    .rounded(px(8.))
                    .bg(rgb(SURFACE))
                    .border_1()
                    .border_color(rgb(LINE))
                    .text_size(px(12.))
                    .text_color(rgb(MUTED))
                    .child(format!("Downloading {tag}…"))
                    .into_any_element(),
            ),
            UpdateState::Installing => Some(
                div()
                    .flex()
                    .items_center()
                    .px(px(14.))
                    .py(px(10.))
                    .mt(px(10.))
                    .rounded(px(8.))
                    .bg(rgb(SURFACE))
                    .border_1()
                    .border_color(rgb(LINE))
                    .text_size(px(12.))
                    .text_color(rgb(MUTED))
                    .child("Installing update…")
                    .into_any_element(),
            ),
            _ => None,
        };
        let mut content = div()
            .flex()
            .flex_col()
            .flex_1()
            .min_h_0()
            .px(px(20.));
        if let Some(banner) = update_banner {
            content = content.child(banner);
        }
        content
            .child(
                line()
                    .h(px(80.))
                    .child(div().size(px(7.)).rounded_full().bg(rgb(
                        if running || building || status.action_state == ActionState::Ready {
                            TEXT
                        } else {
                            MUTED
                        },
                    )))
                    .child(
                        div()
                            .flex_1()
                            .text_size(px(19.))
                            .font_weight(FontWeight::SEMIBOLD)
                            .child(title),
                    )
                    .child(primary),
            )
            .child(
                self.path_row(PathField::Firmware, "Firmware", firmware, cx)
                    .child(
                        div()
                            .id("dump-guide-link")
                            .cursor_pointer()
                            .text_size(px(12.))
                            .text_color(rgb(MUTED))
                            .hover(|d| d.text_color(rgb(TEXT)))
                            .child("Guide ↗")
                            .on_click(|_, _, cx| cx.open_url(DUMP_GUIDE_URL)),
                    ),
            )
            .child(row("Mode").child(segments(
                "mode",
                &["Full OS", "Light", "Fast"],
                mode,
                cx,
                |this, choice, cx| {
                    if choice == "Fast" && this.config.snapshot_dir.is_empty() {
                        this.pick_path(PathField::Snapshot, cx);
                        if this.config.snapshot_dir.is_empty() {
                            return;
                        }
                    }
                    this.config.light_mode = choice == "Light";
                    this.config.snapshot_mode =
                        if choice == "Fast" { "load" } else { "off" }.into();
                },
            )))
            .child(self.path_row(
                PathField::GuestHooks,
                "Hooks",
                &self.config.guest_hook_dir,
                cx,
            ))
    }

    fn settings(&self, running: bool, building: bool, cx: &mut Context<Self>) -> impl IntoElement {
        let cfg = &self.config;
        let mut toggles = line().justify_between();
        for (label, active, access) in [
            (
                "Live audio",
                cfg.audio_live,
                (|c: &mut LauncherConfig| &mut c.audio_live)
                    as fn(&mut LauncherConfig) -> &mut bool,
            ),
            ("Fit window", cfg.fit_to_screen, |c| &mut c.fit_to_screen),
            ("Headless", cfg.headless, |c| &mut c.headless),
        ] {
            toggles = toggles.child(
                div()
                    .id(label)
                    .flex()
                    .items_center()
                    .gap_2()
                    .cursor_pointer()
                    .child(
                        div()
                            .w(px(28.))
                            .h(px(16.))
                            .rounded_full()
                            .p(px(2.))
                            .flex()
                            .bg(rgb(if active { TEXT } else { 0x46464c }))
                            .when(active, |d| d.justify_end())
                            .child(div().size(px(12.)).rounded_full().bg(rgb(if active {
                                BG
                            } else {
                                TEXT
                            }))),
                    )
                    .child(label)
                    .on_click(cx.listener(move |this, _, _, cx| {
                        let value = access(&mut this.config);
                        *value = !*value;
                        this.persist();
                        cx.notify();
                    })),
            );
        }
        div()
            .id("settings")
            .flex_1()
            .min_h_0()
            .overflow_y_scroll()
            .px(px(20.))
            .child(toggles)
            .child(self.path_row(PathField::UsbMp3, "USB MP3", &cfg.usb_mp3_dir, cx))
            .child(self.path_row(PathField::NavMap, "Nav map", &cfg.nav_map_img, cx))
            .child(self.path_row(PathField::Snapshot, "Snapshot", &cfg.snapshot_dir, cx))
            .when(!cfg.snapshot_dir.is_empty(), |d| {
                d.child(row("Snapshot mode").child(segments(
                    "snapshot",
                    VALID_SNAPSHOT_MODES,
                    &cfg.snapshot_mode,
                    cx,
                    |this, value, _| this.config.snapshot_mode = value.into(),
                )))
            })
            .child(row("Memory").child(segments(
                "memory",
                VALID_MEMORY_OPTIONS,
                &cfg.memory,
                cx,
                |this, value, _| this.config.memory = value.into(),
            )))
            .child(
                line()
                    .justify_between()
                    .child(button("reset", "Reset defaults").on_click(cx.listener(
                        |this, _, _, cx| {
                            this.config = reset_defaults(Some(&this.config_path));
                            this.error_message = None;
                            cx.notify();
                        },
                    )))
                    .child(
                        button("build", if building { "Stop" } else { "Build QEMU" })
                            .when(running, |b| b.opacity(0.5).cursor_default())
                            .when(!running, |b| {
                                b.on_click(cx.listener(|this, _, _, cx| {
                                    if this.build_proc.is_running() {
                                        this.shutdown();
                                        cx.notify();
                                    } else {
                                        this.start_qemu_build(cx);
                                    }
                                }))
                            }),
                    ),
            )
    }
}

fn line() -> Div {
    div()
        .flex()
        .items_center()
        .w_full()
        .gap_2()
        .min_h(px(42.))
        .border_b_1()
        .border_color(rgb(LINE))
}
fn row(label: &'static str) -> Div {
    line().flex_1().child(
        div()
            .w(px(104.))
            .flex_shrink_0()
            .font_weight(FontWeight::MEDIUM)
            .child(label),
    )
}
fn button(id: impl Into<gpui::ElementId>, label: &'static str) -> gpui::Stateful<Div> {
    div()
        .id(id)
        .flex()
        .items_center()
        .justify_center()
        .rounded(px(5.))
        .px(px(11.))
        .h(px(26.))
        .bg(rgb(LINE))
        .hover(|b| b.bg(rgb(0x39393f)))
        .cursor_pointer()
        .child(label)
}
fn segments(
    id: &'static str,
    options: &'static [&'static str],
    selected: &str,
    cx: &mut Context<NacLauncher>,
    change: fn(&mut NacLauncher, &str, &mut Context<NacLauncher>),
) -> Div {
    div()
        .flex()
        .bg(rgb(SURFACE))
        .border_1()
        .border_color(rgb(LINE))
        .rounded(px(6.))
        .p(px(2.))
        .children(options.iter().enumerate().map(|(i, &label)| {
            button((id, i), label)
                .min_w(px(62.))
                .h(px(23.))
                .bg(rgb(SURFACE))
                .when(label == selected, |b| {
                    b.bg(rgb(0x3b3b41)).font_weight(FontWeight::MEDIUM)
                })
                .on_click(cx.listener(move |this, _, _, cx| {
                    change(this, label, cx);
                    this.persist();
                    cx.notify();
                }))
        }))
}
impl Render for NacLauncher {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let settings = self.view == ActiveView::Settings;
        let controls = self.view == ActiveView::Controls;
        let running = self.emu_proc.is_running();
        let building = self.build_proc.is_running();
        let status = self.status();
        let snap = if building || (settings && !running) {
            self.build_proc.snapshot()
        } else {
            self.emu_proc.snapshot()
        };
        let header = line()
            .h(px(54.))
            .flex_shrink_0()
            .bg(rgb(SURFACE))
            .px(px(20.))
            .child(
                div()
                    .flex()
                    .items_center()
                    .justify_center()
                    .w(px(25.))
                    .h(px(18.))
                    .border_2()
                    .rounded(px(4.))
                    .border_color(rgb(TEXT))
                    .child(div().w(px(11.)).h(px(2.)).bg(rgb(TEXT))),
            )
            .child(
                div()
                    .text_size(px(15.))
                    .font_weight(FontWeight::SEMIBOLD)
                    .child(if controls {
                        "Controls"
                    } else if settings {
                        "Settings"
                    } else {
                        APP_TITLE
                    }),
            )
            .child(
                div()
                    .flex_1()
                    .text_color(rgb(MUTED))
                    .child(env!("CARGO_PKG_VERSION")),
            )
            .child(
                button("controls", if controls { "Back" } else { "Controls" }).on_click(
                    cx.listener(move |this, _, _, cx| {
                        this.view = if controls {
                            ActiveView::Main
                        } else {
                            ActiveView::Controls
                        };
                        cx.notify();
                    }),
                ),
            )
            .child(
                button("view", if settings { "Back" } else { "Settings" }).on_click(cx.listener(
                    move |this, _, _, cx| {
                        this.view = if settings {
                            ActiveView::Main
                        } else {
                            ActiveView::Settings
                        };
                        cx.notify();
                    },
                )),
            );
        let message = self.error_message.clone().unwrap_or_else(|| {
            if running || building {
                return snap.logs.last().cloned().unwrap_or_default();
            }
            if let Some(code) = snap.exit_code {
                return format!(
                    "{} exited with code {code}",
                    if settings { "Build" } else { "Emulator" }
                );
            }
            if !status.firmware_ready {
                return "Choose a firmware folder to continue".into();
            }
            if !status.qemu_ready {
                return "Build QEMU to continue".into();
            }
            let count = list_guest_hooks(&self.config.guest_hook_dir).len();
            format!("{} memory · {} hooks", self.config.memory, count)
        });
        let mut footer = div()
            .flex()
            .items_center()
            .h(px(42.))
            .flex_shrink_0()
            .px(px(20.))
            .gap_4()
            .bg(rgb(SURFACE))
            .text_size(px(12.))
            .text_color(rgb(MUTED))
            .child(div().flex_1().min_w_0().truncate().child(message));
        for (label, url) in [("GitHub", GITHUB_URL), ("Issues", ISSUES_URL)] {
            footer = footer.child(
                div()
                    .id(label)
                    .cursor_pointer()
                    .hover(|d| d.text_color(rgb(TEXT)))
                    .child(label)
                    .on_click(move |_, _, cx| cx.open_url(url)),
            );
        }
        let body = if controls {
            self.controls_view(cx).into_any_element()
        } else if settings {
            self.settings(running, building, cx).into_any_element()
        } else {
            self.main_view(&status, running, building, cx)
                .into_any_element()
        };
        div()
            .flex()
            .flex_col()
            .size_full()
            .text_size(px(13.))
            .bg(rgb(BG))
            .text_color(rgb(TEXT))
            .child(header)
            .child(body)
            .when(
                !controls
                    && !snap.logs.is_empty()
                    && (settings || running || snap.exit_code.is_some_and(|c| c != 0)),
                |d| {
                    d.child(
                        div()
                            .flex_shrink_0()
                            .px(px(20.))
                            .py_1()
                            .bg(rgb(0x101012))
                            .text_size(px(11.))
                            .text_color(rgb(0xbcbcc2))
                            .children(
                                snap.logs
                                    .iter()
                                    .skip(snap.logs.len().saturating_sub(3))
                                    .map(|l| div().truncate().child(l.clone())),
                            ),
                    )
                },
            )
            .child(footer)
    }
}

fn main() {
    application().run(|cx: &mut App| {
        cx.set_quit_mode(gpui::QuitMode::Explicit);
        cx.bind_keys([KeyBinding::new(
            if cfg!(target_os = "macos") {
                "cmd-q"
            } else {
                "ctrl-q"
            },
            Quit,
            None,
        )]);
        cx.on_action(|_: &Quit, cx| cx.quit());
        #[cfg(target_os = "macos")]
        cx.set_menus([gpui::Menu::new(APP_TITLE)
            .items([gpui::MenuItem::action("Quit PSA NAC Emulator", Quit)])]);
        cx.on_window_closed(|cx, _| {
            if cx.windows().is_empty() {
                cx.quit()
            }
        })
        .detach();
        let dimensions = size(px(560.), px(420.));
        let bounds = Bounds::centered(None, dimensions, cx);
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                window_min_size: Some(dimensions),
                ..Default::default()
            },
            |_, cx| {
                cx.new(|cx: &mut Context<NacLauncher>| {
                    cx.on_release(|this, _| this.shutdown()).detach();
                    cx.on_app_quit(|this, _| {
                        this.shutdown();
                        std::future::ready(())
                    })
                    .detach();
                    NacLauncher::new(cx)
                })
            },
        )
        .detach_and_log_err(cx);
        cx.activate(true);
    });
}
