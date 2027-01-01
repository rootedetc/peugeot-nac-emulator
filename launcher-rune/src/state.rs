// SPDX-License-Identifier: GPL-3.0-or-later
//! Application state skeleton for the Rune launcher port.
//!
//! Placeholder fields only — the real port (QEMU process management, asset
//! preparation, snapshot handling, etc.) comes in later waves. Parallel port
//! agents own the `views/` files; `state.rs`, `theme.rs` and `main.rs` are
//! shared and foundation-owned.

/// Which placeholder view is currently shown. The real port will replace this
/// with a proper navigation state machine.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum View {
    #[default]
    Main,
    Controls,
    Settings,
    Setup,
}

impl View {
    pub const ALL: [View; 4] = [View::Main, View::Controls, View::Settings, View::Setup];

    pub fn name(self) -> &'static str {
        match self {
            View::Main => "Main",
            View::Controls => "Controls",
            View::Settings => "Settings",
            View::Setup => "Setup",
        }
    }

    pub fn next(self) -> View {
        match self {
            View::Main => View::Controls,
            View::Controls => View::Settings,
            View::Settings => View::Setup,
            View::Setup => View::Main,
        }
    }
}

/// Root application state. Placeholder skeleton — real fields land with the
/// port waves.
#[derive(Default)]
pub struct AppState {
    /// Which placeholder view is active.
    pub view: View,
    /// Placeholder: emulator status line (e.g. "stopped", "booting", "ready").
    pub status: String,
    /// Placeholder: QEMU slot assignment (1..=10 via `tools/qemu_gate.sh`).
    pub qemu_slot: u8,
    /// Placeholder: path to the prepared assets root (`NAC_ASSETS`).
    pub assets_root: String,
}

impl AppState {
    pub fn new() -> Self {
        AppState {
            view: View::Main,
            status: "stopped".into(),
            qemu_slot: 0,
            assets_root: String::new(),
        }
    }
}
