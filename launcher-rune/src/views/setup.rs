// SPDX-License-Identifier: GPL-3.0-or-later
//! Setup view placeholder — light reference style.
//!
//! **Owner: port agent C.** Replace this placeholder with the real setup +
//! updater view (Prepare… asset flow, firmware update checking). Do not edit
//! `theme.rs`, `state.rs` or `main.rs` without noting it in the commit message.

use rune::{Cx, El};

use crate::state::AppState;
use crate::views::main::placeholder;

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    placeholder("Setup", &s.status)
}
