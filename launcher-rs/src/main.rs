// SPDX-License-Identifier: GPL-3.0-or-later
//! Native GPUI desktop launcher for the PSA NAC Wave 4 Emulator.

mod architecture;
mod bsi;
mod config;
mod controls;
mod runner;
mod updater;
mod vuc;

use std::path::PathBuf;

use std::sync::atomic::{AtomicBool, Ordering};
use std::time::Duration;

use gpui::{
    App, Bounds, Context, Div, FontWeight, KeyBinding, Window, WindowBounds, WindowOptions, div,
    prelude::*, px, rgb, size,
};
use gpui_platform::application;

use architecture::{EmulationArch, FastProbe};
use config::{
    LauncherConfig, VALID_MEMORY_OPTIONS, VALID_SNAPSHOT_MODES, load_config, reset_defaults,
    save_config,
};
use runner::{
    ActionState, ManagedProcess, QemuHealth, SetupStatus, build_launch_command, build_qemu_command,
    check_qemu_health, current_env_map, detect_qemu_binary, detect_setup_status, find_repo_root,
    list_guest_hooks,
};
use updater::{
    ReleaseInfo, UpdateState, check_for_update, download_and_install_update, relaunch_app,
};

gpui::actions!(psa_nac_launcher, [Quit]);
const APP_TITLE: &str = "PSA NAC Emulator";
const GITHUB_URL: &str = "https://github.com/rootedetc/psa-nac-emulation";
const ISSUES_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/issues";
const DUMP_GUIDE_URL: &str =
    "https://github.com/rootedetc/psa-nac-emulation/blob/main/docs/DUMP.md";
const BG: u32 = 0x161618;
const SURFACE: u32 = 0x1d1d20;
const LINE: u32 = 0x2b2b30;
const TEXT: u32 = 0xf0f0f2;
const MUTED: u32 = 0x8e8e96;

#[cfg(unix)]
static SHUTDOWN_REQUESTED: AtomicBool = AtomicBool::new(false);

#[cfg(unix)]
extern "C" fn on_shutdown_signal(_: libc::c_int) {
    SHUTDOWN_REQUESTED.store(true, Ordering::SeqCst);
}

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
    icon: std::sync::Arc<gpui::Image>,
    gear: std::sync::Arc<gpui::Image>,
    logs_open: bool,
    show_build: bool,
    log_scroll: gpui::ScrollHandle,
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
    fast_probe: Option<FastProbe>,
    probing: bool,
    qemu_health: Option<QemuHealth>,
    checking_launch: bool,
    was_building: bool,
}

impl NacLauncher {
    fn new(cx: &mut Context<Self>) -> Self {
        let config_path = config::default_config_path();
        let config = load_config(Some(&config_path));
        let repo_root = find_repo_root();
        let mut this = Self {
            icon: gpui::Image::from_bytes(
                gpui::ImageFormat::Png,
                include_bytes!("../../packaging/assets/icon.png").to_vec(),
            )
            .into(),
            gear: gpui::Image::from_bytes(
                gpui::ImageFormat::Svg,
                include_bytes!("settings.svg").to_vec(),
            )
            .into(),
            logs_open: false,
            show_build: false,
            log_scroll: gpui::ScrollHandle::new(),
            config,
            config_path,
            repo_root,
            view: ActiveView::Main,
            emu_proc: ManagedProcess::new(
                runner::log_directory().map(|dir| dir.join("last-run.log")),
            ),
            controls: controls::Controls::default(),
            build_proc: ManagedProcess::new(
                runner::log_directory().map(|dir| dir.join("last-build.log")),
            ),
            error_message: None,
            polling: None,
            update_state: UpdateState::Idle,
            fast_probe: None,
            probing: false,
            qemu_health: None,
            checking_launch: false,
            was_building: false,
        };
        this.refresh_qemu_health(cx);
        this.refresh_fast(cx);
        this.start_update_check(cx);
        this
    }

    fn refresh_fast(&mut self, cx: &mut Context<Self>) {
        if self.probing {
            return;
        }
        self.probing = true;
        let firmware = self.config.firmware_dir.clone();
        let selected = firmware.clone();
        let root = self.repo_root.clone();
        cx.spawn(async move |this, cx| {
            let probe = cx
                .background_executor()
                .spawn(async move { FastProbe::run(&root, &selected) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.fast_probe = probe;
                launcher.probing = false;
                if firmware != launcher.config.firmware_dir {
                    launcher.refresh_fast(cx);
                }
                cx.notify();
            });
        })
        .detach();
    }

    fn refresh_qemu_health(&mut self, cx: &mut Context<Self>) {
        let env_map = current_env_map();
        let home = dirs::home_dir();
        let qemu_path = detect_qemu_binary(&self.config.qemu_bin, &env_map, home.as_deref());
        let Some(qemu_path) = qemu_path else {
            self.qemu_health = None;
            return;
        };
        let repo_root = self.repo_root.clone();
        cx.spawn(async move |this, cx| {
            let health = cx
                .background_executor()
                .spawn(async move { check_qemu_health(&qemu_path, &repo_root) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.qemu_health = Some(health);
                cx.notify();
            });
        })
        .detach();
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
            let _ = this.update(cx, |launcher, cx| match result {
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
                        if launcher.was_building && !build_running {
                            if launcher.build_proc.snapshot().exit_code == Some(0) {
                                if let Some(home) = dirs::home_dir() {
                                    launcher.config.qemu_bin = home
                                        .join("nac-qemu-native/qemu-system-arm")
                                        .to_string_lossy()
                                        .into_owned();
                                    launcher.persist();
                                }
                            }
                            launcher.refresh_qemu_health(cx);
                        }
                        launcher.was_building = build_running;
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
                PathField::Firmware => {
                    self.config.firmware_dir = value;
                    self.refresh_fast(cx);
                }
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
            PathField::Firmware => {
                self.config.firmware_dir.clear();
                self.refresh_fast(cx);
            }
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
        if self.checking_launch {
            return;
        }
        if self.config.arch == EmulationArch::FastUsermode {
            if !self.probing && self.fast_probe.as_ref().is_some_and(|p| p.ready) {
                self.launch_checked(None, cx);
            } else {
                self.refresh_fast(cx);
            }
            return;
        }
        let Some(path) = self.status().qemu_path else {
            return;
        };
        self.checking_launch = true;
        let root = self.repo_root.clone();
        let selected = path.clone();
        cx.spawn(async move |this, cx| {
            let health = cx.background_executor().spawn(async move {
                check_qemu_health(&selected, &root)
            }).await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.checking_launch = false;
                if launcher.config.arch != EmulationArch::Native || launcher.emu_proc.is_running() || launcher.build_proc.is_running() { return; }
                launcher.qemu_health = Some(health.clone());
                cx.notify();
                match health {
                    QemuHealth::Current => launcher.launch_checked(Some(path), cx),
                    QemuHealth::Outdated(reason) | QemuHealth::MissingPatches(reason) => {
                        use rfd::{MessageButtons, MessageDialog, MessageDialogResult, MessageLevel};
                        let answer = MessageDialog::new()
                            .set_level(MessageLevel::Warning)
                            .set_title("Rebuild QEMU?")
                            .set_description(format!("{}\n\nThis QEMU may be outdated or missing NAC patches ({reason}). Rebuild with the patches included in this app and use the new build from ~/nac-qemu-native?", path.display()))
                            .set_buttons(MessageButtons::OkCancelCustom("Rebuild QEMU".into(), "Cancel".into()))
                            .show();
                        if answer == MessageDialogResult::Ok || answer == MessageDialogResult::Custom("Rebuild QEMU".into()) {
                            launcher.start_qemu_build(cx);
                        }
                    }
                }
            });
        }).detach();
    }

    fn launch_checked(&mut self, path: Option<PathBuf>, cx: &mut Context<Self>) {
        let (argv, mut env) = build_launch_command(&self.config, None);
        if let Some(path) = path {
            for key in ["NAC_QEMU", "NAC_VUC_QEMU"] {
                env.insert(key.into(), path.to_string_lossy().into_owned());
            }
        }
        if let Err(err) = self.emu_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.controls.reset_vm();
            self.show_build = false;
            self.log_scroll.scroll_to_bottom();
            self.ensure_polling(cx);
        }
        cx.notify();
    }

    fn start_qemu_build(&mut self, cx: &mut Context<Self>) {
        self.error_message = None;
        if self.emu_proc.is_running() || self.build_proc.is_running() {
            return;
        }
        let argv = build_qemu_command();
        let mut env = current_env_map();
        if let Some(home) = dirs::home_dir() {
            env.insert(
                "QEMU_DEST".into(),
                home.join("nac-qemu-native").to_string_lossy().into_owned(),
            );
        }
        if let Err(err) = self.build_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.show_build = true;
            self.was_building = true;
            self.log_scroll.scroll_to_bottom();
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

    fn logs_panel(
        &self,
        snap: runner::ProcessSnapshot,
        path: Option<&std::path::Path>,
        cx: &mut Context<Self>,
    ) -> Div {
        let mut bar = line()
            .border_0()
            .min_h(px(36.))
            .child(
                button(
                    "logs",
                    if self.logs_open {
                        "⌄  Logs"
                    } else {
                        "›  Logs"
                    },
                )
                .bg(rgb(BG))
                .on_click(cx.listener(|this, _, _, cx| {
                    this.logs_open = !this.logs_open;
                    this.log_scroll.scroll_to_bottom();
                    cx.notify();
                })),
            )
            .child(div().flex_1());
        let panel = div()
            .flex_shrink_0()
            .px(px(20.))
            .border_t_1()
            .border_color(rgb(LINE));
        if !self.logs_open {
            return panel.child(bar);
        }
        if let Some(error) = snap.log_error {
            bar = bar.child(div().text_color(rgb(MUTED)).truncate().child(error));
        } else if let Some(path) = path {
            let path = path.to_owned();
            bar = bar.child(button("open-log", "Open log").on_click(move |_, _, cx| {
                cx.open_with_system(&path);
            }));
        }
        if !snap.logs.is_empty() {
            bar = bar.child(
                button("copy-log", "Copy").on_click(cx.listener(|this, _, _, cx| {
                    let process = if this.show_build {
                        &this.build_proc
                    } else {
                        &this.emu_proc
                    };
                    cx.write_to_clipboard(gpui::ClipboardItem::new_string(
                        process.snapshot().logs.join("\n"),
                    ));
                })),
            );
        }
        if self.log_scroll.offset().y + self.log_scroll.max_offset().y <= px(1.) {
            self.log_scroll.scroll_to_bottom();
        }
        panel.child(bar).child(
            div()
                .id("log-output")
                .h(px(144.))
                .flex()
                .flex_col()
                .items_start()
                .overflow_scroll()
                .track_scroll(&self.log_scroll)
                .text_size(px(12.))
                .text_color(rgb(0xbcbcc2))
                .whitespace_nowrap()
                .when(snap.logs.is_empty(), |d| d.child("No output yet"))
                .children(
                    snap.logs
                        .into_iter()
                        .map(|line| div().flex_shrink_0().child(line)),
                ),
        )
    }

    fn main_view(
        &self,
        status: &SetupStatus,
        running: bool,
        building: bool,
        cx: &mut Context<Self>,
    ) -> impl IntoElement {
        let mode = match (
            self.config.snapshot_mode.as_str(),
            self.config.snapshot_dir.is_empty(),
        ) {
            ("load", false) => "Resume",
            ("save", false) => "Full OS",
            _ if self.config.light_mode => "Light",
            _ => "Full OS",
        };
        let fast = self.config.arch == EmulationArch::FastUsermode;
        let ready = if fast {
            status.firmware_ready
                && !self.probing
                && self.fast_probe.as_ref().is_some_and(|p| p.ready)
        } else {
            status.action_state == ActionState::Ready
        };
        let (title, action) = if running {
            ("Running", "Stop")
        } else if building {
            ("Building QEMU…", "Stop")
        } else if fast && !status.firmware_ready {
            ("Choose your firmware folder", "Choose…")
        } else if fast && !ready {
            ("Fast prerequisites", "Recheck")
        } else if fast {
            ("Ready to launch", "Launch")
        } else {
            match status.action_state {
                ActionState::Ready => ("Ready to launch", "Launch"),
                ActionState::MissingFirmware => ("Choose your firmware folder", "Choose…"),
                ActionState::SetupRequired => {
                    ("Step 1 of 2 · Choose your firmware folder", "Choose…")
                }
                ActionState::MissingQemu => ("Step 2 of 2 · Build patched QEMU", "Build QEMU"),
            }
        };
        let primary = button("primary", action)
            .h(px(34.))
            .min_w(px(108.))
            .flex_shrink_0()
            .font_weight(FontWeight::SEMIBOLD)
            .bg(rgb(TEXT))
            .text_color(rgb(BG))
            .hover(|b| b.bg(rgb(0xffffff)))
            .on_click(cx.listener(|this, _, _, cx| {
                if this.emu_proc.is_running() || this.build_proc.is_running() {
                    this.shutdown();
                } else {
                    if this.config.arch == EmulationArch::FastUsermode
                        && this.status().firmware_ready
                    {
                        this.start_emulator(cx);
                    } else {
                        match this.status().action_state {
                            ActionState::Ready => this.start_emulator(cx),
                            ActionState::MissingFirmware | ActionState::SetupRequired => {
                                this.pick_path(PathField::Firmware, cx)
                            }
                            ActionState::MissingQemu => this.start_qemu_build(cx),
                        }
                    }
                }
                cx.notify();
            }));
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
                                .bg(rgb(BG))
                                .border_1()
                                .border_color(rgb(LINE))
                                .text_size(px(11.))
                                .text_color(rgb(TEXT))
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
            .id("main-content")
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .flex_1()
            .min_h_0()
            .px(px(20.));
        if let Some(banner) = update_banner {
            content = content.child(banner);
        }
        let qemu_warning_banner = if fast || building || running {
            None
        } else {
            match &self.qemu_health {
                Some(QemuHealth::Outdated(reason)) | Some(QemuHealth::MissingPatches(reason)) => {
                    let message = if matches!(self.qemu_health, Some(QemuHealth::MissingPatches(_)))
                    {
                        format!("QEMU is missing patches ({reason})")
                    } else {
                        format!("Check QEMU before launch ({reason})")
                    };
                    Some(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(10.))
                            .px(px(14.))
                            .py(px(10.))
                            .mt(px(10.))
                            .rounded(px(8.))
                            .bg(rgb(SURFACE))
                            .border_1()
                            .border_color(rgb(LINE))
                            .child(
                                div()
                                    .flex_1()
                                    .min_w_0()
                                    .truncate()
                                    .text_size(px(12.))
                                    .text_color(rgb(TEXT))
                                    .child(message),
                            )
                            .child(
                                div()
                                    .id("rebuild-qemu-banner-btn")
                                    .flex_shrink_0()
                                    .cursor_pointer()
                                    .text_size(px(12.))
                                    .font_weight(FontWeight::MEDIUM)
                                    .text_color(rgb(TEXT))
                                    .hover(|d| d.text_color(rgb(0xffffff)))
                                    .child("Rebuild QEMU")
                                    .on_click(cx.listener(|this, _, _, cx| {
                                        this.start_qemu_build(cx);
                                    })),
                            )
                            .into_any_element(),
                    )
                }
                _ => None,
            }
        };
        if let Some(banner) = qemu_warning_banner {
            content = content.child(banner);
        }
        content
            .child(
                line()
                    .h(px(72.))
                    .flex_shrink_0()
                    .child(div().size(px(7.)).rounded_full().bg(rgb(
                        if running || building || ready {
                            TEXT
                        } else {
                            MUTED
                        },
                    )))
                    .child(
                        div()
                            .flex_1()
                            .text_size(px(17.))
                            .font_weight(FontWeight::SEMIBOLD)
                            .child(title),
                    )
                    .child(primary),
            )
            .child(guided_row(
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
                FIRMWARE_HINT,
            ))
            .child(
                div()
                    .flex_shrink_0()
                    .border_b_1()
                    .border_color(rgb(LINE))
                    .pb_2()
                    .child(row("Architecture").border_0().child(segments(
                        "architecture",
                        EmulationArch::LABELS,
                        self.config.arch.label(),
                        cx,
                        |this, choice, cx| {
                            this.config.arch = if choice == EmulationArch::Native.label() {
                                EmulationArch::Native
                            } else {
                                this.refresh_fast(cx);
                                EmulationArch::FastUsermode
                            };
                        },
                    )))
                    .child(hint(
                        "Native runs stock ARMv7 Linux 3.10 with warm snapshots (~2 s resume).",
                    ))
                    .child(hint(
                        "Fast uses a hardware-assisted Linux 6.6 VM and static qemu-arm for speed.",
                    ))
                    .child(hint(
                        "macOS HVF uses software graphics over VNC. No OpenGL/virgl acceleration.",
                    ))
                    .child(div().mt_1().text_size(px(12.)).child(if self.probing {
                        "Checking Fast prerequisites…".to_string()
                    } else {
                        FastProbe::status(self.fast_probe.as_ref())
                    })),
            )
            .when(!fast, |d| {
                d.child(guided_row(
                    row("Mode").child(segments(
                        "mode",
                        &["Full OS", "Light", "Resume"],
                        mode,
                        cx,
                        |this, choice, cx| {
                            if choice == "Resume" && this.config.snapshot_dir.is_empty() {
                                this.pick_path(PathField::Snapshot, cx);
                                if this.config.snapshot_dir.is_empty() {
                                    return;
                                }
                            }
                            this.config.light_mode = choice == "Light";
                            this.config.snapshot_mode =
                                if choice == "Resume" { "load" } else { "off" }.into();
                        },
                    )),
                    mode_hint(mode),
                ))
            })
            .child(guided_row(
                self.path_row(
                    PathField::GuestHooks,
                    "Hooks",
                    &self.config.guest_hook_dir,
                    cx,
                ),
                HOOKS_HINT,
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
            .size_full()
            .overflow_y_scroll()
            .px(px(20.))
            .child(hint("Changes are saved automatically and apply on the next launch.").mt_3())
            .when(cfg.arch == EmulationArch::FastUsermode, |d| d.child(hint("Fast uses only Memory and Headless here. Other settings apply to Native.")))
            .child(
                div()
                    .flex_shrink_0()
                    .border_b_1()
                    .border_color(rgb(LINE))
                    .py_1()
                    .child(toggles.border_0())
                    .child(
                        hint("Live audio plays host sound · Fit window scales to screen · Headless hides display.")
                            .mb_2(),
                    ),
            )
            .child(guided_row(
                self.path_row(PathField::UsbMp3, "USB MP3", &cfg.usb_mp3_dir, cx),
                "Folder of MP3 files mounted as a virtual USB stick.",
            ))
            .child(guided_row(
                self.path_row(PathField::NavMap, "Nav map", &cfg.nav_map_img, cx),
                "Optional read-only TomTom map image (.img, .raw or .bin).",
            ))
            .child(guided_row(
                self.path_row(PathField::Snapshot, "Snapshot", &cfg.snapshot_dir, cx),
                "Folder used to save or resume a ~2 s native HOME snapshot.",
            ))
            .when(!cfg.snapshot_dir.is_empty(), |d| {
                d.child(guided_row(
                    row("Snapshot mode").child(segments(
                        "snapshot",
                        VALID_SNAPSHOT_MODES,
                        &cfg.snapshot_mode,
                        cx,
                        |this, value, _| this.config.snapshot_mode = value.into(),
                    )),
                    "off = normal boot · save = capture snapshot · load = resume fast.",
                ))
            })
            .child(guided_row(
                row("Memory").child(segments(
                    "memory",
                    VALID_MEMORY_OPTIONS,
                    &cfg.memory,
                    cx,
                    |this, value, _| this.config.memory = value.into(),
                )),
                "Guest RAM allocated to the emulated head unit.",
            ))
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
            .child(hint("Build QEMU compiles the patched QEMU 11.1.4 binary locally.").mt_1().mb_4())
    }
}

const FIRMWARE_HINT: &str = "Select the folder containing firmware/, emulator-rt/ and tools/.";
const HOOKS_HINT: &str = "Optional folder of *.sh scripts that run in RAM after boot.";

fn mode_hint(mode: &str) -> &'static str {
    match mode {
        "Resume" => "Resumes your saved HOME snapshot in about 2 seconds.",
        "Light" => "Boots faster by skipping the SWL installer and MirrorLink.",
        _ => "Boots the unmodified system with all 7 apps in about 5 minutes.",
    }
}

fn hint(text: &'static str) -> Div {
    div().text_size(px(12.)).text_color(rgb(MUTED)).child(text)
}

fn guided_row(controls: Div, help: &'static str) -> Div {
    div()
        .flex_shrink_0()
        .border_b_1()
        .border_color(rgb(LINE))
        .py_1()
        .child(controls.border_0())
        .child(hint(help).ml(px(112.)).mb_2())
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
        let body = if controls {
            self.controls_view(cx).into_any_element()
        } else if settings {
            self.settings(running, building, cx).into_any_element()
        } else {
            self.main_view(&status, running, building, cx)
                .into_any_element()
        };
        let process = if self.show_build {
            &self.build_proc
        } else {
            &self.emu_proc
        };
        let snap = process.snapshot();
        let main = self.view == ActiveView::Main;
        let header = line()
            .h(px(54.))
            .flex_shrink_0()
            .bg(rgb(SURFACE))
            .px(px(20.))
            .when(main, |d| {
                d.child(gpui::img(self.icon.clone()).size(px(28.)).rounded(px(6.)))
            })
            .when(!main, |d| {
                d.child(
                    button("back", "←")
                        .aria_label("Back")
                        .size(px(28.))
                        .px_0()
                        .text_size(px(20.))
                        .bg(rgb(SURFACE))
                        .on_click(cx.listener(|this, _, _, cx| {
                            this.view = ActiveView::Main;
                            cx.notify();
                        })),
                )
            })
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
            .child(div().flex_1())
            .when(main, |d| {
                d.child(
                    button("controls", "Controls").on_click(cx.listener(|this, _, _, cx| {
                        this.view = ActiveView::Controls;
                        cx.notify();
                    })),
                )
                .child(
                    div()
                        .id("settings")
                        .aria_label("Settings")
                        .size(px(28.))
                        .flex()
                        .items_center()
                        .justify_center()
                        .rounded(px(5.))
                        .cursor_pointer()
                        .hover(|d| d.bg(rgb(LINE)))
                        .child(gpui::img(self.gear.clone()).size(px(18.)))
                        .on_click(cx.listener(|this, _, _, cx| {
                            this.view = ActiveView::Settings;
                            cx.notify();
                        })),
                )
            });
        let message = self.error_message.clone().unwrap_or_else(|| {
            if running {
                return "Running".into();
            }
            if building {
                return "Building QEMU…".into();
            }
            if let Some(code) = snap.exit_code.filter(|code| *code != 0) {
                return format!(
                    "{} exited with code {code}",
                    if self.show_build {
                        "QEMU build"
                    } else {
                        "Emulator"
                    }
                );
            }
            if !status.firmware_ready {
                return "Firmware required".into();
            }
            if self.config.arch == EmulationArch::Native && !status.qemu_ready {
                return "QEMU required".into();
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
            .child(div().flex_1().min_w_0().truncate().child(message))
            .child(concat!("v", env!("CARGO_PKG_VERSION")));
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
        div()
            .flex()
            .flex_col()
            .size_full()
            .text_size(px(13.))
            .bg(rgb(BG))
            .text_color(rgb(TEXT))
            .child(header)
            .child(div().flex_1().min_h_0().overflow_hidden().child(body))
            .when(!controls, |d| {
                d.child(self.logs_panel(snap, process.log_path(), cx))
            })
            .child(footer)
    }
}

fn main() {
    // Closing a terminal or logging out sends SIGHUP/SIGTERM. Convert them
    // into a normal GPUI quit so the window teardown stops the emulator's
    // process group instead of leaving an orphaned QEMU holding the gate lock.
    #[cfg(unix)]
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
    application().run(|cx: &mut App| {
        #[cfg(unix)]
        cx.spawn(async move |cx| {
            loop {
                cx.background_executor()
                    .timer(Duration::from_millis(100))
                    .await;
                if SHUTDOWN_REQUESTED.load(Ordering::SeqCst) {
                    cx.update(|cx| cx.quit());
                    break;
                }
            }
        })
        .detach();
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
        let dimensions = size(px(600.), px(640.));
        let bounds = Bounds::centered(None, dimensions, cx);
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                window_min_size: Some(size(px(560.), px(480.))),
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
