// SPDX-License-Identifier: GPL-3.0-or-later
//! Controls view placeholder — light reference style.
//!
//! **Owner: port agent B.** Replace this placeholder with the real controls
//! view (QEMU slot selection, quick-button bar, snapshot controls). Do not edit
//! `theme.rs`, `state.rs` or `main.rs` without noting it in the commit message.

use rune::{Cx, El};

use crate::state::AppState;
use crate::views::main::placeholder;

pub fn view(s: &AppState, _: &mut Cx<AppState>) -> El {
    placeholder("Controls", &s.status)
}
