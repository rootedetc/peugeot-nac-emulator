// SPDX-License-Identifier: GPL-3.0-or-later
#[path = "../setup.rs"]
mod setup;

fn main() {
    std::process::exit(setup::cli_main());
}
