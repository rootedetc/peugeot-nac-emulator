// SPDX-License-Identifier: GPL-3.0-or-later
//! "Bezel" design tokens for the PSA NAC Emulator native launcher (GPUI).
//!
//! Single source of truth for the palette, metrics, radii and type scale from
//! the design package (`DESIGN.md` / `IMPLEMENTATION.md`). The concept: the
//! launcher is the trim around a head-unit screen — graphite chrome
//! ([`GRAPHITE`]) around one inset "glass" display well ([`GLASS`]), flat rows
//! on the chrome, and a cool instrument-backlight blue ([`BACKLIGHT`])
//! reserved for the next action and the focus ring.
//!
//! Conventions:
//! - Colors are `u32` in `0xRRGGBB` form, matching the existing
//!   `gpui::rgb(...)` call sites in `main.rs`. For translucent tints use
//!   `gpui::rgba(...)` with [`banner_fill_rgba`] / [`banner_border_rgba`].
//! - Sizes are `f32` points, passed to `gpui::px(...)`.
//! - This module is deliberately std-only (no gpui types) so it compiles and
//!   unit-tests in isolation; integration only needs `mod ui_tokens;` in
//!   `main.rs`.
//!
//! Accessibility: [`INK3`] was raised from `0x687079` (3.65:1 on [`GRAPHITE`],
//! below WCAG AA) to `0x7E8790` so 11.5px hints, the footer and key hints pass
//! AA (>= 4.5:1) on every surface they appear on. The tests pin the measured
//! ratios from `DESIGN.md` (14.9 / 7.2 / 5.0 / 4.7 / 5.3) so any palette edit
//! that silently drops contrast fails `cargo test`.

// ---------------------------------------------------------------------------
// Palette (0xRRGGBB, for `gpui::rgb(...)`)
// ---------------------------------------------------------------------------

/// Window background: the graphite chrome.
pub const GRAPHITE: u32 = 0x121519;
/// Buttons, keys, raised controls on the chrome.
pub const BEZEL: u32 = 0x181C21;
/// Display well, logs body, segment tracks: the inset "glass".
pub const GLASS: u32 = 0x0C0F12;
/// Hairline dividers between rows.
pub const RULE: u32 = 0x262C33;
/// Control borders, active segment thumb.
pub const RULE_HI: u32 = 0x323A43;
/// Primary text.
pub const INK: u32 = 0xE4E8EB;
/// Secondary text.
pub const INK2: u32 = 0x9AA3AC;
/// Hints, footer, key hints. WCAG AA (>= 4.5:1) on GRAPHITE, BEZEL and GLASS.
pub const INK3: u32 = 0x7E8790;
/// Instrument-backlight blue: primary action, focus ring, "next" rail step.
pub const BACKLIGHT: u32 = 0x8EC3E3;
/// Text on [`BACKLIGHT`] (primary button label).
pub const BACKLIGHT_INK: u32 = 0x0B1620;
/// Running, validated, done.
pub const GO: u32 = 0x6CC59A;
/// Update available, warnings, generated files.
pub const AMBER: u32 = 0xE2B15B;
/// Missing files, exit codes != 0, broken QEMU.
pub const FAULT: u32 = 0xE7767A;
/// Stop button border (outlined fault style while running).
pub const STOP_BORDER: u32 = 0x5A3436;
/// Stop button text.
pub const STOP_TEXT: u32 = 0xF3A3A6;
/// Default log line color (between INK2 and INK3, per the design's log body).
pub const LOG_INK: u32 = 0xaeb6bd;
/// Connector color between two completed readiness-rail steps.
pub const RAIL_DONE_LINK: u32 = 0x3e6a55;

// ---------------------------------------------------------------------------
// Layout metrics (f32 points, for `gpui::px(...)`)
// ---------------------------------------------------------------------------

/// Page gutter.
pub const GUTTER: f32 = 20.0;
/// Option row height (1px [`RULE`] divider between rows).
pub const ROW_H: f32 = 44.0;
/// Key column width; hints align at [`HINT_INDENT`].
pub const KEY_W: f32 = 104.0;
/// Gap between the key column and the value column.
pub const KEY_GAP: f32 = 10.0;
/// X offset where row hints align (`KEY_W + KEY_GAP` = 114px).
pub const HINT_INDENT: f32 = KEY_W + KEY_GAP;
/// Header height.
pub const HEADER_H: f32 = 44.0;
/// Footer height.
pub const FOOTER_H: f32 = 28.0;
/// Display well corner radius.
pub const R_WELL: f32 = 12.0;
/// Banner corner radius.
pub const R_BANNER: f32 = 9.0;
/// Button corner radius.
pub const R_BTN: f32 = 7.0;
/// Segment thumb corner radius (dots and toggles are fully rounded).
pub const R_THUMB: f32 = 5.0;
/// Default window width.
pub const WINDOW_W: f32 = 600.0;
/// Default window height.
pub const WINDOW_H: f32 = 640.0;
/// Minimum window width; the body must scroll at this size.
pub const MIN_WINDOW_W: f32 = 560.0;
/// Minimum window height.
pub const MIN_WINDOW_H: f32 = 480.0;
/// Logs drawer bar height (stays pinned while rows scroll beneath it).
pub const LOG_BAR_H: f32 = 34.0;
/// Logs drawer body height — one height for run and build logs alike.
pub const LOG_BODY_H: f32 = 112.0;
/// Display well inner padding.
pub const WELL_PAD: f32 = 18.0;
/// Default button height.
pub const BUTTON_H: f32 = 30.0;
/// Primary button height.
pub const PRIMARY_H: f32 = 34.0;
/// Small (`.sm()`) button height.
pub const SMALL_H: f32 = 26.0;
/// Focus ring thickness ([`BACKLIGHT`], offset by [`FOCUS_RING_OFFSET`]).
pub const FOCUS_RING_W: f32 = 2.0;
/// Focus ring offset, in [`GRAPHITE`] so the ring reads on any surface.
pub const FOCUS_RING_OFFSET: f32 = 2.0;

// ---------------------------------------------------------------------------
// Type scale (f32 points) and font families
// ---------------------------------------------------------------------------

/// Well title, semibold, tracking -0.2px.
pub const TEXT_TITLE: f32 = 20.0;
/// Body copy (well measure <= 66ch).
pub const TEXT_BODY: f32 = 13.0;
/// Option rows and section labels (section labels are semibold).
pub const TEXT_ROW: f32 = 12.0;
/// Button labels.
pub const TEXT_BUTTON: f32 = 12.5;
/// Hints.
pub const TEXT_HINT: f32 = 11.5;
/// Footer text.
pub const TEXT_FOOTER: f32 = 11.5;
/// Mono text: paths, build counters, key hints.
pub const TEXT_MONO: f32 = 11.0;
/// Log lines (mono).
pub const TEXT_LOG: f32 = 11.0;

/// UI font family. `".SystemUIFont"` is gpui's special family name for the
/// platform system UI font (SF Pro on macOS; gpui's default sans on Linux,
/// with Inter / Noto Sans if bundled). Nothing is loaded from the network.
pub const FONT_UI: &str = ".SystemUIFont";
/// Mono font family for paths, logs, counters and key hints.
pub const FONT_MONO: &str = "SF Mono";
/// Mono fallbacks in priority order: bundle JetBrains Mono on Linux
/// (AppImage), then DejaVu Sans Mono, then Menlo. Reserved for the Linux
/// font-bundling step (IMPLEMENTATION.md "Assets"); no caller registers
/// fonts yet.
#[allow(dead_code)]
pub const FONT_MONO_FALLBACKS: &[&str] = &["JetBrains Mono", "DejaVu Sans Mono", "Menlo"];

// ---------------------------------------------------------------------------
// Banner tints (translucent, for `gpui::rgba(...)`)
// ---------------------------------------------------------------------------

/// Alpha of the banner fill tint (`rgba(hex, 0.07)` in the design package).
pub const BANNER_FILL_ALPHA: f32 = 0.07;
/// Alpha of the banner border tint (`rgba(hex, 0.28)` in the design package).
pub const BANNER_BORDER_ALPHA: f32 = 0.28;

/// Compose a `0xRRGGBBAA` value for `gpui::rgba(...)`: the banner fill tint of
/// `hex` at [`BANNER_FILL_ALPHA`] (0.07 -> alpha byte 18 = `0x12`).
///
/// Byte order verified against gpui 0.3.0 `src/color.rs`: `rgba()` reads
/// big-endian bytes `[r, g, b, a]`, i.e. `0xRRGGBBAA`.
pub fn banner_fill_rgba(hex: u32) -> u32 {
    compose_rgba(hex, BANNER_FILL_ALPHA)
}

/// Compose a `0xRRGGBBAA` value for `gpui::rgba(...)`: the banner border tint
/// of `hex` at [`BANNER_BORDER_ALPHA`] (0.28 -> alpha byte 71 = `0x47`).
///
/// Byte order verified against gpui 0.3.0 `src/color.rs`: `rgba()` reads
/// big-endian bytes `[r, g, b, a]`, i.e. `0xRRGGBBAA`.
pub fn banner_border_rgba(hex: u32) -> u32 {
    compose_rgba(hex, BANNER_BORDER_ALPHA)
}

/// Pack `0xRRGGBB` + alpha into `0xRRGGBBAA` (gpui `rgba()` byte order).
/// High bits of `hex` are masked off; alpha is rounded to the nearest byte.
fn compose_rgba(hex: u32, alpha: f32) -> u32 {
    let alpha_byte = (alpha * 255.0).round() as u32;
    ((hex & 0xFF_FFFF) << 8) | alpha_byte
}

// ---------------------------------------------------------------------------
// WCAG contrast helpers (test-only: they pin the palette's contrast ratios)
// ---------------------------------------------------------------------------

/// WCAG 2.x relative luminance of a `0xRRGGBB` color (sRGB linearization per
/// IEC 61966-2-1, threshold 0.04045 as corrected in WCAG 2.2; the older
/// 0.03928 threshold gives identical results for every channel value in this
/// palette). Returns `0.0..=1.0`.
#[cfg(test)]
pub fn relative_luminance(hex: u32) -> f64 {
    fn linearize(c: u8) -> f64 {
        let c = f64::from(c) / 255.0;
        if c <= 0.04045 {
            c / 12.92
        } else {
            ((c + 0.055) / 1.055).powf(2.4)
        }
    }
    let [_, r, g, b] = (hex & 0xFF_FFFF).to_be_bytes();
    0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)
}

/// WCAG contrast ratio between two `0xRRGGBB` colors, in `1.0..=21.0`.
/// Symmetric: `contrast_ratio(a, b) == contrast_ratio(b, a)`.
#[cfg(test)]
pub fn contrast_ratio(a: u32, b: u32) -> f64 {
    let la = relative_luminance(a);
    let lb = relative_luminance(b);
    let (hi, lo) = if la >= lb { (la, lb) } else { (lb, la) };
    (hi + 0.05) / (lo + 0.05)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn palette_matches_design_package() {
        assert_eq!(GRAPHITE, 0x121519);
        assert_eq!(BEZEL, 0x181C21);
        assert_eq!(GLASS, 0x0C0F12);
        assert_eq!(RULE, 0x262C33);
        assert_eq!(RULE_HI, 0x323A43);
        assert_eq!(INK, 0xE4E8EB);
        assert_eq!(INK2, 0x9AA3AC);
        assert_eq!(INK3, 0x7E8790);
        assert_eq!(BACKLIGHT, 0x8EC3E3);
        assert_eq!(BACKLIGHT_INK, 0x0B1620);
        assert_eq!(GO, 0x6CC59A);
        assert_eq!(AMBER, 0xE2B15B);
        assert_eq!(FAULT, 0xE7767A);
        assert_eq!(STOP_BORDER, 0x5A3436);
        assert_eq!(STOP_TEXT, 0xF3A3A6);
        assert_eq!(LOG_INK, 0xaeb6bd);
        assert_eq!(RAIL_DONE_LINK, 0x3e6a55);
    }

    #[test]
    fn sizes_match_design_package() {
        assert_eq!(GUTTER, 20.0);
        assert_eq!(ROW_H, 44.0);
        assert_eq!(KEY_W, 104.0);
        assert_eq!(KEY_GAP, 10.0);
        assert_eq!(HINT_INDENT, 114.0);
        assert_eq!(HEADER_H, 44.0);
        assert_eq!(FOOTER_H, 28.0);
        assert_eq!(R_WELL, 12.0);
        assert_eq!(R_BANNER, 9.0);
        assert_eq!(R_BTN, 7.0);
        assert_eq!(R_THUMB, 5.0);
        assert_eq!(WINDOW_W, 600.0);
        assert_eq!(WINDOW_H, 640.0);
        assert_eq!(MIN_WINDOW_W, 560.0);
        assert_eq!(MIN_WINDOW_H, 480.0);
        assert_eq!(LOG_BAR_H, 34.0);
        assert_eq!(LOG_BODY_H, 112.0);
        assert_eq!(WELL_PAD, 18.0);
        assert_eq!(BUTTON_H, 30.0);
        assert_eq!(PRIMARY_H, 34.0);
        assert_eq!(SMALL_H, 26.0);
        assert_eq!(FOCUS_RING_W, 2.0);
        assert_eq!(FOCUS_RING_OFFSET, 2.0);
    }

    #[test]
    fn type_scale_and_fonts_match_design_package() {
        assert_eq!(TEXT_TITLE, 20.0);
        assert_eq!(TEXT_BODY, 13.0);
        assert_eq!(TEXT_ROW, 12.0);
        assert_eq!(TEXT_BUTTON, 12.5);
        assert_eq!(TEXT_HINT, 11.5);
        assert_eq!(TEXT_FOOTER, 11.5);
        assert_eq!(TEXT_MONO, 11.0);
        assert_eq!(TEXT_LOG, 11.0);
        assert_eq!(FONT_UI, ".SystemUIFont");
        assert_eq!(FONT_MONO, "SF Mono");
        assert_eq!(
            FONT_MONO_FALLBACKS,
            &["JetBrains Mono", "DejaVu Sans Mono", "Menlo"][..]
        );
    }

    #[test]
    fn ink_contrast_meets_wcag_aa() {
        // Required thresholds (WCAG AA; INK/INK2 held to the stricter 7:1).
        assert!(contrast_ratio(INK, GRAPHITE) >= 7.0);
        assert!(contrast_ratio(INK2, GRAPHITE) >= 7.0);
        assert!(contrast_ratio(INK3, GRAPHITE) >= 4.5);
        assert!(contrast_ratio(INK3, BEZEL) >= 4.5);
        assert!(contrast_ratio(INK3, GLASS) >= 4.5);
        // Log lines are mono 11px on the GLASS log body.
        assert!(contrast_ratio(LOG_INK, GLASS) >= 4.5);
        // Pin the measured ratios documented in DESIGN.md (14.9 / 7.2 / 5.0 /
        // 4.7 / 5.3) so a palette edit that quietly drops contrast fails here.
        assert!((contrast_ratio(INK, GRAPHITE) - 14.9).abs() < 0.1);
        assert!((contrast_ratio(INK2, GRAPHITE) - 7.2).abs() < 0.1);
        assert!((contrast_ratio(INK3, GRAPHITE) - 5.0).abs() < 0.1);
        assert!((contrast_ratio(INK3, BEZEL) - 4.7).abs() < 0.1);
        assert!((contrast_ratio(INK3, GLASS) - 5.3).abs() < 0.1);
    }

    #[test]
    fn status_and_action_colors_meet_aa_on_chrome() {
        // Measured: 9.6 / 8.6 / 8.8 / 9.3 / 6.3 respectively.
        assert!(contrast_ratio(BACKLIGHT_INK, BACKLIGHT) >= 4.5);
        assert!(contrast_ratio(STOP_TEXT, BEZEL) >= 4.5);
        assert!(contrast_ratio(GO, GRAPHITE) >= 4.5);
        assert!(contrast_ratio(AMBER, GRAPHITE) >= 4.5);
        assert!(contrast_ratio(FAULT, GRAPHITE) >= 4.5);
    }

    #[test]
    fn banner_tints_compose_rrggbbaa() {
        // gpui::rgba() expects 0xRRGGBBAA (big-endian r, g, b, a).
        assert_eq!(banner_fill_rgba(AMBER), 0xE2B15B12);
        assert_eq!(banner_border_rgba(AMBER), 0xE2B15B47);
        assert_eq!(banner_fill_rgba(FAULT), 0xE7767A12);
        assert_eq!(banner_border_rgba(FAULT), 0xE7767A47);
        // Alpha bytes are round(alpha * 255): 0.07 -> 18, 0.28 -> 71.
        assert_eq!(banner_fill_rgba(0) & 0xFF, 18);
        assert_eq!(banner_border_rgba(0) & 0xFF, 71);
        // The RGB part survives the round trip and high input bits are masked.
        assert_eq!(banner_fill_rgba(BACKLIGHT) >> 8, BACKLIGHT);
        assert_eq!(banner_fill_rgba(0xFFE2B15B), 0xE2B15B12);
    }

    #[test]
    fn luminance_and_contrast_math_is_sane() {
        assert_eq!(relative_luminance(0x000000), 0.0);
        assert!((relative_luminance(0xFFFFFF) - 1.0).abs() < 1e-6);
        assert!((contrast_ratio(0x000000, 0xFFFFFF) - 21.0).abs() < 1e-6);
        assert!((contrast_ratio(GRAPHITE, GRAPHITE) - 1.0).abs() < 1e-12);
        assert!((contrast_ratio(INK, GRAPHITE) - contrast_ratio(GRAPHITE, INK)).abs() < 1e-12);
    }
}
