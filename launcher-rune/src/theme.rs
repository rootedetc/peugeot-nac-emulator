// SPDX-License-Identifier: GPL-3.0-or-later
//! Light instrument panel. All colors are opaque sRGB.
use rune::{canvas, Color, El, LineCap, Shape};

pub const GUTTER: f32 = 24.0;
pub const ROW_H: f32 = 36.0;
pub const R_BTN: f32 = 6.0;
pub const R_INPUT: f32 = 5.0;
pub const R_PILL: f32 = 999.0;
pub const WINDOW_W: f32 = 600.0;
pub const WINDOW_H: f32 = 556.0;
pub const MIN_WINDOW_W: f32 = 560.0;
pub const MIN_WINDOW_H: f32 = 480.0;
pub const TEXT_TITLE: f32 = 23.0;
pub const TEXT_BODY: f32 = 14.0;
pub const TEXT_ROW: f32 = 14.0;
pub const TEXT_HINT: f32 = 12.5;
pub const TEXT_CAPTION: f32 = 13.0;

pub fn bg() -> Color {
    Color::srgb(0xFFFFFF)
}
pub fn surface() -> Color {
    bg()
}
pub fn surface_subtle() -> Color {
    Color::srgb(0xF1F4F7)
}
pub fn border() -> Color {
    Color::srgb(0xD6DDE3)
}
pub fn border_strong() -> Color {
    Color::srgb(0x788591)
}
pub fn ink() -> Color {
    Color::srgb(0x17212C)
}
pub fn ink2() -> Color {
    Color::srgb(0x394857)
}
pub fn ink3() -> Color {
    Color::srgb(0x526170)
}
pub fn accent() -> Color {
    Color::srgb(0x155795)
}
pub fn accent_hover() -> Color {
    Color::srgb(0x104579)
}
pub fn pressed() -> Color {
    Color::srgb(0x10385F)
}
pub fn selection() -> Color {
    Color::srgb(0xE5EFFA)
}
pub fn accent_ink() -> Color {
    bg()
}
pub fn success_bg() -> Color {
    selection()
}
pub fn success_ink() -> Color {
    accent()
}
pub fn warning_ink() -> Color {
    ink2()
}
pub fn fault() -> Color {
    ink()
}

pub fn symbol(path: &str, size: f32, ink: Color) -> El {
    canvas(
        Shape::new()
            .view_box(24., 24.)
            .stroke_svg(path, 1.7, LineCap::Round, ink),
    )
    .size(size, size)
}
pub const WHEEL:&str="M22 12a10 10 0 1 1-20 0a10 10 0 1 1 20 0M2.5 10Q12 7 21.5 10M2.5 12Q10 12 10 21.5M21.5 12Q14 12 14 21.5M13.5 12a1.5 1.5 0 1 1-3 0a1.5 1.5 0 1 1 3 0";
pub const ADJUST:&str="M3 7h3m5 0h10M3 17h10m5 0h3M11 7a2.5 2.5 0 1 1-5 0a2.5 2.5 0 1 1 5 0M18 17a2.5 2.5 0 1 1-5 0a2.5 2.5 0 1 1 5 0";
pub const LOG: &str = "M3 5h18v14H3zM7 9l3 3-3 3m6 0h4";
pub const WARNING: &str = "M12 3L22 21H2Z M12 9v5M12 17v.4";
pub const CHECK: &str = "M4 13l5 5L20 6";
pub const UP: &str = "M5 15l7-7 7 7";
pub const DOWN: &str = "M5 9l7 7 7-7";
