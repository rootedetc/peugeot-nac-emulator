// SPDX-License-Identifier: GPL-3.0-or-later
//! Placeholder views for the Rune launcher port.
//!
//! Each view renders its name + "port pending" in the Bezel theme so parallel
//! port agents get clear file ownership:
//!
//! | File | Owner | Port scope |
//! |---|---|---|
//! | `views/main.rs` | port agent A | Main view (launch controls, status) |
//! | `views/controls.rs` | port agent B | Controls view (QEMU slot, quick buttons) |
//! | `views/settings.rs` | port agent B | Settings view (asset paths, options) |
//! | `views/setup.rs` | port agent C | Setup + updater view (Prepare…, updates) |
//!
//! `theme.rs`, `state.rs` and `main.rs` are shared and foundation-owned —
//! porters must not edit them without noting it in the commit message.

pub mod controls;
pub mod main;
pub mod settings;
pub mod setup;
