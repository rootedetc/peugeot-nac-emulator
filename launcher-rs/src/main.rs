// SPDX-License-Identifier: GPL-3.0-or-later
//! Native GPUI desktop launcher for the PSA NAC Wave 4 Emulator.

mod config;
mod runner;

use std::path::PathBuf;
use std::process::Command;
use std::time::Duration;

use gpui::{
    App, Bounds, Context, FontWeight, SharedString, Window, WindowBounds, WindowOptions, div,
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

const APP_VERSION: &str = "v0.1.0";
const APP_TITLE: &str = "PSA NAC Emulator";
const APP_SUBTITLE: &str = "Run Peugeot / PSA NAC Wave 4 on macOS & Linux";
const GITHUB_URL: &str = "https://github.com/rootedetc/psa-nac-emulation";
const ISSUES_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/issues";

// Matte monochrome graphite / silver palette
const COL_BG: u32 = 0x19191b;
const COL_CARD: u32 = 0x222225;
const COL_SURFACE: u32 = 0x26262b;
const COL_LOG_BG: u32 = 0x141416;
const COL_HOVER: u32 = 0x2d2d33;
const COL_BORDER: u32 = 0x34343a;
const COL_BORDER_HOVER: u32 = 0x4b4b55;
const COL_PRIMARY_BG: u32 = 0xf2f2f4;
const COL_PRIMARY_HOVER: u32 = 0xffffff;
const COL_PRIMARY_TEXT: u32 = 0x141416;
const COL_STOP_BG: u32 = 0x2f2f35;
const COL_STOP_BORDER: u32 = 0x5b5b67;
const COL_TEXT: u32 = 0xf4f4f6;
const COL_TEXT_SECONDARY: u32 = 0xc9c9d1;
const COL_TEXT_MUTED: u32 = 0x9c9ca6;
const COL_TEXT_DIM: u32 = 0x6c6c75;
const COL_DOT_READY: u32 = 0xe4e4ea;
const COL_DOT_IDLE: u32 = 0x5a5a64;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum ActiveView {
    Main,
    Settings,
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
    build_proc: ManagedProcess,
    error_message: Option<String>,
    polling: bool,
}

impl NacLauncher {
    fn new() -> Self {
        let config_path = config::default_config_path();
        let config = load_config(Some(&config_path));
        let repo_root = find_repo_root();
        Self {
            config,
            config_path,
            repo_root,
            view: ActiveView::Main,
            emu_proc: ManagedProcess::new(),
            build_proc: ManagedProcess::new(),
            error_message: None,
            polling: false,
        }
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
        if self.polling {
            return;
        }
        self.polling = true;
        cx.spawn(async move |this, cx| {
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
                            launcher.polling = false;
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
        })
        .detach();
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

    fn handle_primary_action(&mut self, cx: &mut Context<Self>) {
        if self.emu_proc.is_running() {
            self.emu_proc.stop();
            cx.notify();
            return;
        }
        let status = self.status();
        match status.action_state {
            ActionState::Ready => self.start_emulator(cx),
            ActionState::MissingFirmware => self.pick_path(PathField::Firmware, cx),
            ActionState::MissingQemu => {
                self.view = ActiveView::Settings;
                self.start_qemu_build(cx);
            }
            ActionState::SetupRequired => {
                self.view = ActiveView::Settings;
                cx.notify();
            }
        }
    }

    fn render_main(&mut self, cx: &mut Context<Self>) -> impl IntoElement {
        let status = self.status();
        let emu_running = self.emu_proc.is_running();
        let emu_snap = self.emu_proc.snapshot();
        let hooks = list_guest_hooks(&self.config.guest_hook_dir);
        let fw_display: String = status
            .firmware_path
            .as_ref()
            .map(|p| shorten_path(&p.to_string_lossy()))
            .unwrap_or_else(|| "Not selected".to_string());

        let primary_label: SharedString = if emu_running {
            "Stop Emulator".into()
        } else if status.action_state == ActionState::Ready {
            format!("▶  {}", status.action_label).into()
        } else {
            status.action_label.clone().into()
        };

        let dot_color = if emu_running || status.action_state == ActionState::Ready {
            rgb(COL_DOT_READY)
        } else {
            rgb(COL_DOT_IDLE)
        };

        let header = div()
            .flex()
            .items_center()
            .justify_between()
            .w_full()
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap_2()
                    .child(
                        div()
                            .text_size(px(22.0))
                            .font_weight(FontWeight::SEMIBOLD)
                            .text_color(rgb(COL_TEXT))
                            .child(APP_TITLE),
                    )
                    .child(
                        div()
                            .px_2()
                            .py(px(2.0))
                            .rounded(px(6.0))
                            .bg(rgb(COL_SURFACE))
                            .border_1()
                            .border_color(rgb(COL_BORDER))
                            .text_size(px(11.0))
                            .text_color(rgb(COL_TEXT_SECONDARY))
                            .child(APP_VERSION),
                    ),
            )
            .child(
                div()
                    .id("settings-btn")
                    .px_3()
                    .py(px(6.0))
                    .rounded(px(8.0))
                    .bg(rgb(COL_SURFACE))
                    .border_1()
                    .border_color(rgb(COL_BORDER))
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT_SECONDARY))
                    .cursor_pointer()
                    .hover(|s| s.bg(rgb(COL_HOVER)).border_color(rgb(COL_BORDER_HOVER)))
                    .on_click(cx.listener(|this, _, _, cx| {
                        this.view = ActiveView::Settings;
                        cx.notify();
                    }))
                    .child("Settings"),
            );

        let hero = div()
            .flex()
            .flex_col()
            .items_center()
            .gap_3()
            .py_5()
            .w_full()
            .child(
                div()
                    .text_size(px(13.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .child(APP_SUBTITLE),
            )
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap_2()
                    .px_3()
                    .py(px(4.0))
                    .rounded(px(999.0))
                    .bg(rgb(COL_CARD))
                    .border_1()
                    .border_color(rgb(COL_BORDER))
                    .child(
                        div()
                            .size(px(7.0))
                            .rounded(px(999.0))
                            .bg(dot_color),
                    )
                    .child(
                        div()
                            .text_size(px(12.0))
                            .text_color(rgb(COL_TEXT_SECONDARY))
                            .child(if emu_running {
                                format!("{} · Running", status.mode_label)
                            } else {
                                status.mode_label.clone()
                            }),
                    ),
            )
            .child(
                div()
                    .id("primary-action-btn")
                    .mt_2()
                    .flex()
                    .items_center()
                    .justify_center()
                    .w(px(260.0))
                    .h(px(44.0))
                    .rounded(px(10.0))
                    .bg(if emu_running {
                        rgb(COL_STOP_BG)
                    } else {
                        rgb(COL_PRIMARY_BG)
                    })
                    .border_1()
                    .border_color(if emu_running {
                        rgb(COL_STOP_BORDER)
                    } else {
                        rgb(COL_PRIMARY_BG)
                    })
                    .text_size(px(14.0))
                    .font_weight(FontWeight::SEMIBOLD)
                    .text_color(if emu_running {
                        rgb(COL_TEXT)
                    } else {
                        rgb(COL_PRIMARY_TEXT)
                    })
                    .cursor_pointer()
                    .hover(|s| {
                        if emu_running {
                            s.bg(rgb(COL_HOVER))
                        } else {
                            s.bg(rgb(COL_PRIMARY_HOVER))
                        }
                    })
                    .on_click(cx.listener(|this, _, _, cx| {
                        this.handle_primary_action(cx);
                    }))
                    .child(primary_label),
            );

        let firmware_card = div()
            .flex()
            .items_center()
            .justify_between()
            .gap_3()
            .w_full()
            .px_4()
            .py_3()
            .rounded(px(12.0))
            .bg(rgb(COL_CARD))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .child(
                div()
                    .flex()
                    .flex_col()
                    .gap(px(2.0))
                    .overflow_hidden()
                    .child(
                        div()
                            .text_size(px(11.0))
                            .text_color(rgb(COL_TEXT_MUTED))
                            .child("Firmware Folder"),
                    )
                    .child(
                        div()
                            .text_size(px(13.0))
                            .text_color(if status.firmware_ready {
                                rgb(COL_TEXT)
                            } else {
                                rgb(COL_TEXT_DIM)
                            })
                            .child(fw_display),
                    ),
            )
            .child(
                div()
                    .id("select-firmware-btn")
                    .flex_shrink_0()
                    .px_3()
                    .py(px(6.0))
                    .rounded(px(8.0))
                    .bg(rgb(COL_SURFACE))
                    .border_1()
                    .border_color(rgb(COL_BORDER))
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT))
                    .cursor_pointer()
                    .hover(|s| s.bg(rgb(COL_HOVER)).border_color(rgb(COL_BORDER_HOVER)))
                    .on_click(cx.listener(|this, _, _, cx| {
                        this.pick_path(PathField::Firmware, cx);
                    }))
                    .child("Select firmware…"),
            );

        let mut hooks_list = div().flex().flex_col().gap_1().w_full();
        if hooks.is_empty() {
            hooks_list = hooks_list.child(
                div()
                    .py_2()
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT_DIM))
                    .child(if self.config.guest_hook_dir.is_empty() {
                        "No guest hooks folder selected."
                    } else {
                        "No *.sh hook scripts found in selected folder."
                    }),
            );
        } else {
            for hook in hooks {
                hooks_list = hooks_list.child(
                    div()
                        .flex()
                        .items_center()
                        .justify_between()
                        .px_3()
                        .py(px(6.0))
                        .rounded(px(7.0))
                        .bg(rgb(COL_BG))
                        .border_1()
                        .border_color(rgb(COL_BORDER))
                        .text_size(px(12.0))
                        .text_color(rgb(COL_TEXT_SECONDARY))
                        .child(hook),
                );
            }
        }

        let hooks_card = div()
            .flex()
            .flex_col()
            .gap_2()
            .w_full()
            .px_4()
            .py_3()
            .rounded(px(12.0))
            .bg(rgb(COL_CARD))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .child(
                div()
                    .flex()
                    .items_center()
                    .justify_between()
                    .child(
                        div()
                            .text_size(px(13.0))
                            .font_weight(FontWeight::MEDIUM)
                            .text_color(rgb(COL_TEXT))
                            .child("Guest Hooks / Mods"),
                    )
                    .child(
                        div()
                            .id("add-hook-btn")
                            .px_3()
                            .py(px(4.0))
                            .rounded(px(7.0))
                            .bg(rgb(COL_SURFACE))
                            .border_1()
                            .border_color(rgb(COL_BORDER))
                            .text_size(px(12.0))
                            .text_color(rgb(COL_TEXT_SECONDARY))
                            .cursor_pointer()
                            .hover(|s| s.bg(rgb(COL_HOVER)).border_color(rgb(COL_BORDER_HOVER)))
                            .on_click(cx.listener(|this, _, _, cx| {
                                this.pick_path(PathField::GuestHooks, cx);
                            }))
                            .child("+ Add hook"),
                    ),
            )
            .child(hooks_list);

        let status_strip = if let Some(err) = &self.error_message {
            Some(
                div()
                    .w_full()
                    .px_3()
                    .py_2()
                    .rounded(px(8.0))
                    .bg(rgb(COL_CARD))
                    .border_1()
                    .border_color(rgb(COL_BORDER_HOVER))
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT))
                    .child(err.clone()),
            )
        } else if emu_running || !emu_snap.logs.is_empty() {
            let tail = emu_snap
                .logs
                .last()
                .cloned()
                .unwrap_or_else(|| "Running…".to_string());
            let prefix = if emu_running {
                "Emulator: "
            } else if let Some(code) = emu_snap.exit_code {
                if code == 0 {
                    "Exited (0): "
                } else {
                    "Exited with error: "
                }
            } else {
                "Last log: "
            };
            Some(
                div()
                    .w_full()
                    .px_3()
                    .py_2()
                    .rounded(px(8.0))
                    .bg(rgb(COL_LOG_BG))
                    .border_1()
                    .border_color(rgb(COL_BORDER))
                    .text_size(px(11.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .child(format!("{prefix}{tail}")),
            )
        } else {
            None
        };

        let footer = div()
            .flex()
            .items_center()
            .justify_center()
            .gap_5()
            .pt_2()
            .w_full()
            .child(
                div()
                    .id("link-github")
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .cursor_pointer()
                    .hover(|s| s.text_color(rgb(COL_TEXT)))
                    .on_click(|_, _, _| open_url(GITHUB_URL))
                    .child("GitHub ↗"),
            )
            .child(
                div()
                    .id("link-issues")
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .cursor_pointer()
                    .hover(|s| s.text_color(rgb(COL_TEXT)))
                    .on_click(|_, _, _| open_url(ISSUES_URL))
                    .child("Report an issue ↗"),
            );

        let mut container = div()
            .flex()
            .flex_col()
            .justify_between()
            .w_full()
            .h_full()
            .max_w(px(560.0))
            .mx_auto()
            .px_6()
            .py_6()
            .gap_4()
            .child(
                div()
                    .flex()
                    .flex_col()
                    .gap_4()
                    .w_full()
                    .child(header)
                    .child(hero)
                    .child(firmware_card)
                    .child(hooks_card),
            );

        if let Some(strip) = status_strip {
            container = container.child(strip);
        }

        container.child(footer)
    }

    fn render_toggle_row(
        &self,
        id: &'static str,
        label: &'static str,
        desc: &'static str,
        checked: bool,
        on_toggle: impl Fn(&mut Self, &mut Context<Self>) + 'static,
        cx: &mut Context<Self>,
    ) -> impl IntoElement {
        div()
            .flex()
            .items_center()
            .justify_between()
            .w_full()
            .py(px(6.0))
            .child(
                div()
                    .flex()
                    .flex_col()
                    .gap(px(1.0))
                    .child(
                        div()
                            .text_size(px(13.0))
                            .text_color(rgb(COL_TEXT))
                            .child(label),
                    )
                    .child(
                        div()
                            .text_size(px(11.0))
                            .text_color(rgb(COL_TEXT_DIM))
                            .child(desc),
                    ),
            )
            .child(
                div()
                    .id(id)
                    .flex()
                    .items_center()
                    .w(px(40.0))
                    .h(px(22.0))
                    .p(px(2.0))
                    .rounded(px(999.0))
                    .bg(if checked {
                        rgb(COL_PRIMARY_BG)
                    } else {
                        rgb(COL_BG)
                    })
                    .border_1()
                    .border_color(if checked {
                        rgb(COL_PRIMARY_BG)
                    } else {
                        rgb(COL_BORDER)
                    })
                    .cursor_pointer()
                    .justify_end()
                    .when(!checked, |d| d.justify_start())
                    .on_click(cx.listener(move |this, _, _, cx| {
                        on_toggle(this, cx);
                    }))
                    .child(
                        div()
                            .size(px(16.0))
                            .rounded(px(999.0))
                            .bg(if checked {
                                rgb(COL_PRIMARY_TEXT)
                            } else {
                                rgb(COL_TEXT_MUTED)
                            }),
                    ),
            )
    }

    fn render_path_row(
        &self,
        id: &'static str,
        label: &'static str,
        value: &str,
        field: PathField,
        cx: &mut Context<Self>,
    ) -> impl IntoElement {
        let has_value = !value.trim().is_empty();
        let display = if has_value {
            shorten_path(value)
        } else {
            "Not set".to_string()
        };

        let mut controls = div().flex().items_center().gap_2().flex_shrink_0();
        if has_value {
            controls = controls.child(
                div()
                    .id(format!("{id}-clear"))
                    .px_2()
                    .py(px(4.0))
                    .rounded(px(7.0))
                    .bg(rgb(COL_BG))
                    .border_1()
                    .border_color(rgb(COL_BORDER))
                    .text_size(px(11.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .cursor_pointer()
                    .hover(|s| s.bg(rgb(COL_HOVER)).text_color(rgb(COL_TEXT)))
                    .on_click(cx.listener(move |this, _, _, cx| {
                        this.clear_path(field, cx);
                    }))
                    .child("Clear"),
            );
        }
        controls = controls.child(
            div()
                .id(format!("{id}-browse"))
                .px_3()
                .py(px(4.0))
                .rounded(px(7.0))
                .bg(rgb(COL_SURFACE))
                .border_1()
                .border_color(rgb(COL_BORDER))
                .text_size(px(11.0))
                .text_color(rgb(COL_TEXT_SECONDARY))
                .cursor_pointer()
                .hover(|s| s.bg(rgb(COL_HOVER)).border_color(rgb(COL_BORDER_HOVER)))
                .on_click(cx.listener(move |this, _, _, cx| {
                    this.pick_path(field, cx);
                }))
                .child("Browse…"),
        );

        div()
            .flex()
            .items_center()
            .justify_between()
            .gap_3()
            .w_full()
            .py(px(6.0))
            .child(
                div()
                    .flex()
                    .flex_col()
                    .gap(px(1.0))
                    .overflow_hidden()
                    .child(
                        div()
                            .text_size(px(12.0))
                            .text_color(rgb(COL_TEXT_SECONDARY))
                            .child(label),
                    )
                    .child(
                        div()
                            .text_size(px(11.0))
                            .text_color(if has_value {
                                rgb(COL_TEXT_MUTED)
                            } else {
                                rgb(COL_TEXT_DIM)
                            })
                            .child(display),
                    ),
            )
            .child(controls)
    }

    fn render_settings(&mut self, cx: &mut Context<Self>) -> impl IntoElement {
        let status = self.status();
        let build_running = self.build_proc.is_running();
        let build_snap = self.build_proc.snapshot();
        let current_mem = self.config.memory.clone();
        let current_snap_mode = self.config.snapshot_mode.clone();

        let header = div()
            .flex()
            .items_center()
            .justify_between()
            .w_full()
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap_3()
                    .child(
                        div()
                            .id("back-btn")
                            .px_3()
                            .py(px(6.0))
                            .rounded(px(8.0))
                            .bg(rgb(COL_SURFACE))
                            .border_1()
                            .border_color(rgb(COL_BORDER))
                            .text_size(px(12.0))
                            .text_color(rgb(COL_TEXT_SECONDARY))
                            .cursor_pointer()
                            .hover(|s| s.bg(rgb(COL_HOVER)).border_color(rgb(COL_BORDER_HOVER)))
                            .on_click(cx.listener(|this, _, _, cx| {
                                this.view = ActiveView::Main;
                                cx.notify();
                            }))
                            .child("← Back"),
                    )
                    .child(
                        div()
                            .text_size(px(18.0))
                            .font_weight(FontWeight::SEMIBOLD)
                            .text_color(rgb(COL_TEXT))
                            .child("Settings"),
                    ),
            )
            .child(
                div()
                    .id("reset-defaults-btn")
                    .px_3()
                    .py(px(6.0))
                    .rounded(px(8.0))
                    .bg(rgb(COL_SURFACE))
                    .border_1()
                    .border_color(rgb(COL_BORDER))
                    .text_size(px(12.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .cursor_pointer()
                    .hover(|s| {
                        s.bg(rgb(COL_HOVER))
                            .border_color(rgb(COL_BORDER_HOVER))
                            .text_color(rgb(COL_TEXT))
                    })
                    .on_click(cx.listener(|this, _, _, cx| {
                        this.config = reset_defaults(Some(&this.config_path));
                        this.error_message = None;
                        cx.notify();
                    }))
                    .child("Set defaults"),
            );

        let toggles_card = div()
            .flex()
            .flex_col()
            .w_full()
            .px_4()
            .py_3()
            .rounded(px(12.0))
            .bg(rgb(COL_CARD))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .child(
                div()
                    .pb_2()
                    .text_size(px(11.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .child("RUNTIME"),
            )
            .child(self.render_toggle_row(
                "toggle-audio",
                "Live audio",
                "Pass host audio through QEMU (--audio-live)",
                self.config.audio_live,
                |this, cx| {
                    this.config.audio_live = !this.config.audio_live;
                    this.persist();
                    cx.notify();
                },
                cx,
            ))
            .child(self.render_toggle_row(
                "toggle-light",
                "Light mode",
                "Boot reduced service profile (--light)",
                self.config.light_mode,
                |this, cx| {
                    this.config.light_mode = !this.config.light_mode;
                    this.persist();
                    cx.notify();
                },
                cx,
            ))
            .child(self.render_toggle_row(
                "toggle-fit",
                "Fit to screen",
                "Apply display scale factor (--scale 2)",
                self.config.fit_to_screen,
                |this, cx| {
                    this.config.fit_to_screen = !this.config.fit_to_screen;
                    this.persist();
                    cx.notify();
                },
                cx,
            ))
            .child(self.render_toggle_row(
                "toggle-headless",
                "Headless console",
                "Run without GUI window (--headless)",
                self.config.headless,
                |this, cx| {
                    this.config.headless = !this.config.headless;
                    this.persist();
                    cx.notify();
                },
                cx,
            ));

        let mut snap_seg = div().flex().items_center().gap_1();
        for mode in VALID_SNAPSHOT_MODES {
            let active = current_snap_mode == *mode;
            let mode_owned = (*mode).to_string();
            let label = match *mode {
                "save" => "Save",
                "load" => "Load",
                _ => "Off",
            };
            snap_seg = snap_seg.child(
                div()
                    .id(format!("snap-mode-{mode}"))
                    .px_3()
                    .py(px(4.0))
                    .rounded(px(7.0))
                    .bg(if active {
                        rgb(COL_PRIMARY_BG)
                    } else {
                        rgb(COL_BG)
                    })
                    .border_1()
                    .border_color(if active {
                        rgb(COL_PRIMARY_BG)
                    } else {
                        rgb(COL_BORDER)
                    })
                    .text_size(px(11.0))
                    .text_color(if active {
                        rgb(COL_PRIMARY_TEXT)
                    } else {
                        rgb(COL_TEXT_SECONDARY)
                    })
                    .cursor_pointer()
                    .on_click(cx.listener(move |this, _, _, cx| {
                        this.config.snapshot_mode = mode_owned.clone();
                        this.persist();
                        cx.notify();
                    }))
                    .child(label),
            );
        }

        let paths_card = div()
            .flex()
            .flex_col()
            .w_full()
            .px_4()
            .py_3()
            .rounded(px(12.0))
            .bg(rgb(COL_CARD))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .child(
                div()
                    .pb_2()
                    .text_size(px(11.0))
                    .text_color(rgb(COL_TEXT_MUTED))
                    .child("PATHS"),
            )
            .child(self.render_path_row(
                "path-fw",
                "Firmware / Assets Folder",
                &self.config.firmware_dir,
                PathField::Firmware,
                cx,
            ))
            .child(self.render_path_row(
                "path-usb",
                "USB MP3 Folder",
                &self.config.usb_mp3_dir,
                PathField::UsbMp3,
                cx,
            ))
            .child(self.render_path_row(
                "path-map",
                "Nav Map Image",
                &self.config.nav_map_img,
                PathField::NavMap,
                cx,
            ))
            .child(self.render_path_row(
                "path-snap",
                "Snapshot Folder",
                &self.config.snapshot_dir,
                PathField::Snapshot,
                cx,
            ))
            .child(
                div()
                    .flex()
                    .items_center()
                    .justify_between()
                    .pt_2()
                    .child(
                        div()
                            .text_size(px(12.0))
                            .text_color(rgb(COL_TEXT_SECONDARY))
                            .child("Snapshot mode"),
                    )
                    .child(snap_seg),
            );

        let mut mem_seg = div().flex().items_center().gap_1();
        for mem in VALID_MEMORY_OPTIONS {
            let active = current_mem == *mem;
            let mem_owned = (*mem).to_string();
            mem_seg = mem_seg.child(
                div()
                    .id(format!("mem-{mem}"))
                    .px_4()
                    .py(px(5.0))
                    .rounded(px(7.0))
                    .bg(if active {
                        rgb(COL_PRIMARY_BG)
                    } else {
                        rgb(COL_BG)
                    })
                    .border_1()
                    .border_color(if active {
                        rgb(COL_PRIMARY_BG)
                    } else {
                        rgb(COL_BORDER)
                    })
                    .text_size(px(12.0))
                    .text_color(if active {
                        rgb(COL_PRIMARY_TEXT)
                    } else {
                        rgb(COL_TEXT_SECONDARY)
                    })
                    .cursor_pointer()
                    .on_click(cx.listener(move |this, _, _, cx| {
                        this.config.memory = mem_owned.clone();
                        this.persist();
                        cx.notify();
                    }))
                    .child(*mem),
            );
        }

        let memory_card = div()
            .flex()
            .items_center()
            .justify_between()
            .w_full()
            .px_4()
            .py_3()
            .rounded(px(12.0))
            .bg(rgb(COL_CARD))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .child(
                div()
                    .flex()
                    .flex_col()
                    .gap(px(1.0))
                    .child(
                        div()
                            .text_size(px(13.0))
                            .text_color(rgb(COL_TEXT))
                            .child("Memory"),
                    )
                    .child(
                        div()
                            .text_size(px(11.0))
                            .text_color(rgb(COL_TEXT_DIM))
                            .child("Guest RAM passed via --mem"),
                    ),
            )
            .child(mem_seg);

        let qemu_status_text = status
            .qemu_path
            .as_ref()
            .map(|p| shorten_path(&p.to_string_lossy()))
            .unwrap_or_else(|| "Not found (~/nac-qemu-native/qemu-system-arm)".to_string());

        let mut build_log = div()
            .id("build-log-scroll")
            .flex()
            .flex_col()
            .gap(px(2.0))
            .w_full()
            .h(px(150.0))
            .p_3()
            .rounded(px(8.0))
            .bg(rgb(COL_LOG_BG))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .overflow_y_scroll();

        if build_snap.logs.is_empty() {
            build_log = build_log.child(
                div()
                    .text_size(px(11.0))
                    .text_color(rgb(COL_TEXT_DIM))
                    .child("Build output from tools/build_qemu_native.sh will appear here."),
            );
        } else {
            for line in &build_snap.logs {
                build_log = build_log.child(
                    div()
                        .text_size(px(11.0))
                        .text_color(rgb(COL_TEXT_SECONDARY))
                        .child(line.clone()),
                );
            }
        }

        let qemu_card = div()
            .flex()
            .flex_col()
            .gap_3()
            .w_full()
            .px_4()
            .py_3()
            .rounded(px(12.0))
            .bg(rgb(COL_CARD))
            .border_1()
            .border_color(rgb(COL_BORDER))
            .child(
                div()
                    .flex()
                    .items_center()
                    .justify_between()
                    .gap_3()
                    .child(
                        div()
                            .flex()
                            .flex_col()
                            .gap(px(2.0))
                            .overflow_hidden()
                            .child(
                                div()
                                    .flex()
                                    .items_center()
                                    .gap_2()
                                    .child(
                                        div()
                                            .size(px(7.0))
                                            .rounded(px(999.0))
                                            .bg(if status.qemu_ready {
                                                rgb(COL_DOT_READY)
                                            } else {
                                                rgb(COL_DOT_IDLE)
                                            }),
                                    )
                                    .child(
                                        div()
                                            .text_size(px(13.0))
                                            .text_color(rgb(COL_TEXT))
                                            .child(if status.qemu_ready {
                                                "QEMU Binary · Ready"
                                            } else {
                                                "QEMU Binary · Missing"
                                            }),
                                    ),
                            )
                            .child(
                                div()
                                    .text_size(px(11.0))
                                    .text_color(rgb(COL_TEXT_DIM))
                                    .child(qemu_status_text),
                            ),
                    )
                    .child(
                        div()
                            .id("build-qemu-btn")
                            .flex_shrink_0()
                            .px_3()
                            .py(px(6.0))
                            .rounded(px(8.0))
                            .bg(if build_running {
                                rgb(COL_STOP_BG)
                            } else {
                                rgb(COL_PRIMARY_BG)
                            })
                            .border_1()
                            .border_color(if build_running {
                                rgb(COL_STOP_BORDER)
                            } else {
                                rgb(COL_PRIMARY_BG)
                            })
                            .text_size(px(12.0))
                            .font_weight(FontWeight::MEDIUM)
                            .text_color(if build_running {
                                rgb(COL_TEXT)
                            } else {
                                rgb(COL_PRIMARY_TEXT)
                            })
                            .cursor_pointer()
                            .hover(|s| {
                                if build_running {
                                    s.bg(rgb(COL_HOVER))
                                } else {
                                    s.bg(rgb(COL_PRIMARY_HOVER))
                                }
                            })
                            .on_click(cx.listener(|this, _, _, cx| {
                                if this.build_proc.is_running() {
                                    this.build_proc.stop();
                                    cx.notify();
                                } else {
                                    this.start_qemu_build(cx);
                                }
                            }))
                            .child(if build_running {
                                "Stop Build"
                            } else {
                                "Build QEMU"
                            }),
                    ),
            )
            .child(build_log);

        div()
            .id("settings-scroll")
            .flex()
            .flex_col()
            .w_full()
            .h_full()
            .max_w(px(580.0))
            .mx_auto()
            .px_6()
            .py_5()
            .gap_3()
            .overflow_y_scroll()
            .child(header)
            .child(toggles_card)
            .child(paths_card)
            .child(memory_card)
            .child(qemu_card)
    }
}

impl Render for NacLauncher {
    fn render(&mut self, _window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let body = match self.view {
            ActiveView::Main => self.render_main(cx).into_any_element(),
            ActiveView::Settings => self.render_settings(cx).into_any_element(),
        };

        div()
            .flex()
            .flex_col()
            .size_full()
            .bg(rgb(COL_BG))
            .text_color(rgb(COL_TEXT))
            .child(body)
    }
}

fn shorten_path(path: &str) -> String {
    if let Some(home) = dirs::home_dir() {
        let home_str = home.to_string_lossy();
        if let Some(rest) = path.strip_prefix(home_str.as_ref()) {
            return format!("~{rest}");
        }
    }
    path.to_string()
}

fn open_url(url: &str) {
    #[cfg(target_os = "macos")]
    let _ = Command::new("open").arg(url).spawn();
    #[cfg(target_os = "linux")]
    let _ = Command::new("xdg-open").arg(url).spawn();
    #[cfg(target_os = "windows")]
    let _ = Command::new("cmd").args(["/C", "start", url]).spawn();
}

fn main() {
    application().run(|cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(640.0), px(700.0)), cx);
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            |_, cx| cx.new(|_| NacLauncher::new()),
        )
        .detach_and_log_err(cx);
        cx.activate(true);
    });
}
