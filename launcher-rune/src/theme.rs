// SPDX-License-Identifier: GPL-3.0-or-later
//! Light design tokens for the PSA NAC Emulator native launcher (Rune port).
//!
//! Derived from the four reference screenshots provided by the lead
//! (see `docs/RUNE-PORT.md` "Design reference" for paths and rules):
//! near-white background, white surfaces, hairline dividers, soft shadows,
//! one pink/magenta accent, purple-to-pink gradient reserved for the single
//! primary action, generous whitespace, system UI font, sentence-case copy.
//!
//! The old dark "Bezel" palette from `launcher-rs/src/ui_tokens.rs` is kept
//! below as an optional dark variant (`mod bezel`) — cheap to keep, not the
//! default.
//!
//! ## Rune mapping
//!
//! Rune's `Color` stores **linear sRGB** channels. Always use
//! `Color::srgb(0xRRGGBB)` to enter colours from this palette — never pass raw
//! `byte as f32 / 255.0` into `Color { r, g, b, a }` (that washes colours out).
//! For translucent tints use `Color::srgba(0xRRGGBBAA)`.

use rune::Color;

// ---------------------------------------------------------------------------
// Light palette (0xRRGGBB sRGB, for `Color::srgb(...)`)
// ---------------------------------------------------------------------------

/// Window background: near-white.
pub const BG: u32 = 0xFAFAFA;
/// Cards, panels, raised surfaces: pure white.
pub const SURFACE: u32 = 0xFFFFFF;
/// Subtle fills: segmented-control track, version pills, inset wells.
pub const SURFACE_SUBTLE: u32 = 0xF5F5F7;
/// Hairline dividers between rows and sections.
pub const BORDER: u32 = 0xE8E8EA;
/// Control borders (buttons, inputs, checkbox outlines).
pub const BORDER_STRONG: u32 = 0xD1D1D6;
/// Primary text: near-black.
pub const INK: u32 = 0x1D1D1F;
/// Secondary text: medium gray.
pub const INK2: u32 = 0x6E6E73;
/// Hints, footer, tertiary text: lighter gray.
pub const INK3: u32 = 0x8E8E93;
/// Single accent: pink/magenta (checkboxes, accent action button).
pub const ACCENT: u32 = 0xE91E63;
/// Accent hover/pressed: darker pink.
pub const ACCENT_HOVER: u32 = 0xD81B60;
/// Text on the accent color.
pub const ACCENT_INK: u32 = 0xFFFFFF;
/// Primary-action gradient start: purple.
pub const GRADIENT_FROM: u32 = 0x9333EA;
/// Primary-action gradient end: pink.
pub const GRADIENT_TO: u32 = 0xEC4899;
/// Toast/success banner background: light green.
pub const SUCCESS_BG: u32 = 0xD1E7DD;
/// Toast/success banner text: dark green.
pub const SUCCESS_INK: u32 = 0x0F5132;
/// Warning banner background: light amber.
pub const WARNING_BG: u32 = 0xFFF3CD;
/// Warning banner text: dark amber.
pub const WARNING_INK: u32 = 0x664D03;
/// Error/fault text.
pub const FAULT: u32 = 0xDC3545;

// ---------------------------------------------------------------------------
// Layout metrics (f32 points)
// ---------------------------------------------------------------------------

/// Page gutter — generous whitespace.
pub const GUTTER: f32 = 24.0;
/// Gap between sections.
pub const SECTION_GAP: f32 = 20.0;
/// Option row height.
pub const ROW_H: f32 = 48.0;
/// Card/panel corner radius.
pub const R_CARD: f32 = 12.0;
/// Button corner radius.
pub const R_BTN: f32 = 8.0;
/// Input field corner radius.
pub const R_INPUT: f32 = 8.0;
/// Checkbox corner radius.
pub const R_CHECKBOX: f32 = 6.0;
/// Toast corner radius.
pub const R_TOAST: f32 = 10.0;
/// Fully-rounded pill radius.
pub const R_PILL: f32 = 999.0;
/// Default window width.
pub const WINDOW_W: f32 = 600.0;
/// Default window height.
pub const WINDOW_H: f32 = 720.0;
/// Minimum window width.
pub const MIN_WINDOW_W: f32 = 560.0;
/// Minimum window height.
pub const MIN_WINDOW_H: f32 = 480.0;
/// Card inner padding.
pub const CARD_PAD: f32 = 20.0;

// ---------------------------------------------------------------------------
// Type scale (f32 points) — maps to `TextStyle::new(size, weight)`
// ---------------------------------------------------------------------------

/// Page/screen title, semibold (weight 600).
pub const TEXT_TITLE: f32 = 20.0;
/// Body copy.
pub const TEXT_BODY: f32 = 14.0;
/// Row titles, button labels, semibold (weight 600).
pub const TEXT_ROW: f32 = 14.0;
/// Hints, subtitles.
pub const TEXT_HINT: f32 = 13.0;
/// Captions, footer, version pills.
pub const TEXT_CAPTION: f32 = 12.0;

// ---------------------------------------------------------------------------
// Color helpers — sRGB entry points into Rune's linear `Color`
// ---------------------------------------------------------------------------

pub fn bg() -> Color { Color::srgb(BG) }
pub fn surface() -> Color { Color::srgb(SURFACE) }
pub fn surface_subtle() -> Color { Color::srgb(SURFACE_SUBTLE) }
pub fn border() -> Color { Color::srgb(BORDER) }
pub fn border_strong() -> Color { Color::srgb(BORDER_STRONG) }
pub fn ink() -> Color { Color::srgb(INK) }
pub fn ink2() -> Color { Color::srgb(INK2) }
pub fn ink3() -> Color { Color::srgb(INK3) }
pub fn accent() -> Color { Color::srgb(ACCENT) }
pub fn accent_hover() -> Color { Color::srgb(ACCENT_HOVER) }
pub fn accent_ink() -> Color { Color::srgb(ACCENT_INK) }
pub fn gradient_from() -> Color { Color::srgb(GRADIENT_FROM) }
pub fn gradient_to() -> Color { Color::srgb(GRADIENT_TO) }
pub fn success_bg() -> Color { Color::srgb(SUCCESS_BG) }
pub fn success_ink() -> Color { Color::srgb(SUCCESS_INK) }
pub fn warning_bg() -> Color { Color::srgb(WARNING_BG) }
pub fn warning_ink() -> Color { Color::srgb(WARNING_INK) }
pub fn fault() -> Color { Color::srgb(FAULT) }

/// Soft drop shadow color for cards and toasts (8% black).
pub fn shadow_color() -> Color {
    Color::srgba(0x00000014)
}

// ---------------------------------------------------------------------------
// Optional dark variant: the original "Bezel" palette from launcher-rs.
// Kept cheap — not the default. Port agents can ignore this module.
// ---------------------------------------------------------------------------

pub mod bezel {
    use rune::Color;

    pub const GRAPHITE: u32 = 0x121519;
    pub const BEZEL: u32 = 0x181C21;
    pub const GLASS: u32 = 0x0C0F12;
    pub const RULE: u32 = 0x262C33;
    pub const INK: u32 = 0xE4E8EB;
    pub const INK2: u32 = 0x9AA3AC;
    pub const INK3: u32 = 0x7E8790;
    pub const BACKLIGHT: u32 = 0x8EC3E3;
    pub const GO: u32 = 0x6CC59A;
    pub const AMBER: u32 = 0xE2B15B;
    pub const FAULT: u32 = 0xE7767A;

    pub fn graphite() -> Color { Color::srgb(GRAPHITE) }
    pub fn bezel() -> Color { Color::srgb(BEZEL) }
    pub fn glass() -> Color { Color::srgb(GLASS) }
    pub fn rule() -> Color { Color::srgb(RULE) }
    pub fn ink() -> Color { Color::srgb(INK) }
    pub fn ink2() -> Color { Color::srgb(INK2) }
    pub fn ink3() -> Color { Color::srgb(INK3) }
    pub fn backlight() -> Color { Color::srgb(BACKLIGHT) }
    pub fn go() -> Color { Color::srgb(GO) }
    pub fn amber() -> Color { Color::srgb(AMBER) }
    pub fn fault() -> Color { Color::srgb(FAULT) }
}
