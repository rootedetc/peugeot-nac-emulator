# Rune Port — PSA NAC Emulator Native Launcher

Foundation crate for the GPUI → Rune rewrite. The GPUI launcher in
`launcher-rs/` stays untouched as reference/fallback until the Rune port
reaches parity.

## Pinned Rune revision

```
fa5b145ac433f7a3b326f16fedc237e2bbf5a47f
```

Pinned because Rune is pre-release and `dev` moves quickly. This rev
(`fix(host): keep macOS window logical size across 1x/2x scale changes`)
builds and renders headlessly on macOS arm64. To bump: update the `rev` in
`launcher-rune/Cargo.toml`, run `cargo build`, re-render the PNGs, and update
this doc.

## Design reference

Four reference screenshots provided by the lead define the target UI language
(a deliberately SIMPLE app — light, quiet, one obvious action per screen):

| # | Path | What it shows |
|---|------|---------------|
| 1 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-5efe1071-906e-4234-8418-1a374fc2429d.png` | Play Online server list, light theme: search field + Direct join button, table rows with title+subtitle+right meta, header with title + refresh + close |
| 2 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-c8be8b69-bbba-412f-84e5-1c8ae661c06e.png` | Same list + green toast bottom-right ("FasterMP updated / Updated to build 219") |
| 3 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-147913d3-fabc-4a67-8cc1-56397af81e7e.png` | Settings panel: General/Controls segmented tabs, checkbox rows with pink accent, Save section, Series S/X segmented control, pink "Set defaults" button, footer hint |
| 4 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-ce316d45-2500-427e-bda4-6fbe1786a7bd.png` | App home: icon + bold title + version pill + gear, subtitle line, Online secondary button + big gradient purple-to-pink Play primary button, Mods section with Add mod button and empty state, footer link rows |

### Rules taken from the references

1. **Light theme first.** Near-white background, white surfaces, subtle gray
   fills, hairline dividers, soft shadows. The old dark Bezel palette is kept
   only as an optional variant (`theme::bezel`) — not the default.
2. **One accent color.** Pink/magenta (`#E91E63`) for checkboxes and the single
   accent action. A purple-to-pink gradient (`#9333EA` → `#EC4899`) is reserved
   for the one primary action per screen (e.g. Launch). Everything else is
   quiet and neutral.
3. **Generous whitespace, clear hierarchy.** 24 pt page gutter, 20 pt section
   gaps, one obvious primary action per screen, segmented-control tabs,
   checkbox rows, empty states that invite action, toast-style status
   notifications bottom-right.
4. **System UI font, sentence-case copy.** No decoration that does not serve
   the task.
5. **For this launcher:** Main reads like reference #4 (identity header, one
   big primary Launch button, quiet status rows below). Settings reads like
   reference #3 (segmented tabs, checkbox rows, one accent action).

## Light design tokens (exact hex values)

All colors are sRGB `0xRRGGBB`, entered via `Color::srgb(...)` (Rune `Color`
stores linear sRGB internally — never pass raw `byte/255.0`).

### Palette

| Token | Hex | Role |
|-------|-----|------|
| `BG` | `#FAFAFA` | Window background (near-white) |
| `SURFACE` | `#FFFFFF` | Cards, panels, raised surfaces |
| `SURFACE_SUBTLE` | `#F5F5F7` | Segmented-control track, version pills, inset fills |
| `BORDER` | `#E8E8EA` | Hairline dividers between rows/sections |
| `BORDER_STRONG` | `#D1D1D6` | Control borders (buttons, inputs, checkbox outlines) |
| `INK` | `#1D1D1F` | Primary text (near-black) |
| `INK2` | `#6E6E73` | Secondary text (medium gray) |
| `INK3` | `#8E8E93` | Hints, footer, tertiary text |
| `ACCENT` | `#E91E63` | Pink/magenta: checkboxes, accent action button |
| `ACCENT_HOVER` | `#D81B60` | Accent hover/pressed |
| `ACCENT_INK` | `#FFFFFF` | Text on accent |
| `GRADIENT_FROM` | `#9333EA` | Primary-action gradient start (purple) |
| `GRADIENT_TO` | `#EC4899` | Primary-action gradient end (pink) |
| `SUCCESS_BG` | `#D1E7DD` | Toast/success banner background (light green) |
| `SUCCESS_INK` | `#0F5132` | Toast/success banner text (dark green) |
| `WARNING_BG` | `#FFF3CD` | Warning banner background |
| `WARNING_INK` | `#664D03` | Warning banner text |
| `FAULT` | `#DC3545` | Error/fault text |
| shadow | `rgba(0,0,0,0.08)` | Soft drop shadow for cards and toasts |

### Layout metrics

| Token | Value | Role |
|-------|-------|------|
| `GUTTER` | 24.0 pt | Page gutter (generous whitespace) |
| `SECTION_GAP` | 20.0 pt | Gap between sections |
| `ROW_H` | 48.0 pt | Option row height |
| `R_CARD` | 12.0 pt | Card/panel corner radius |
| `R_BTN` | 8.0 pt | Button corner radius |
| `R_INPUT` | 8.0 pt | Input field corner radius |
| `R_CHECKBOX` | 6.0 pt | Checkbox corner radius |
| `R_TOAST` | 10.0 pt | Toast corner radius |
| `R_PILL` | 999.0 pt | Fully-rounded pill |
| `CARD_PAD` | 20.0 pt | Card inner padding |
| `WINDOW_W` × `WINDOW_H` | 600 × 720 pt | Default window size |
| `MIN_WINDOW_W` × `MIN_WINDOW_H` | 560 × 480 pt | Minimum window size |

### Type scale

| Token | Size | Weight | Role |
|-------|------|--------|------|
| `TEXT_TITLE` | 20.0 | 700 | Page/screen title |
| `TEXT_BODY` | 14.0 | 400 | Body copy |
| `TEXT_ROW` | 14.0 | 600 | Row titles, button labels |
| `TEXT_HINT` | 13.0 | 400 | Hints, subtitles |
| `TEXT_CAPTION` | 12.0 | 400–500 | Captions, footer, version pills |

Font: system UI font (Rune default `Inter` on native; matches the references'
SF Pro look closely enough at these sizes). Sentence-case copy throughout.

### Old token → Rune equivalent mapping (GPUI Bezel → Rune light)

| GPUI `ui_tokens.rs` | Rune `theme.rs` | Notes |
|---|---|---|
| `GRAPHITE` (window bg) | `BG` `#FAFAFA` | Dark → light course correction |
| `BEZEL` (raised controls) | `SURFACE` `#FFFFFF` | |
| `GLASS` (inset well) | `SURFACE_SUBTLE` `#F5F5F7` | |
| `RULE` (hairlines) | `BORDER` `#E8E8EA` | |
| `RULE_HI` (control borders) | `BORDER_STRONG` `#D1D1D6` | |
| `INK` | `INK` `#1D1D1F` | |
| `INK2` | `INK2` `#6E6E73` | |
| `INK3` | `INK3` `#8E8E93` | |
| `BACKLIGHT` (accent) | `ACCENT` `#E91E63` | Blue → pink accent |
| `BACKLIGHT_INK` | `ACCENT_INK` `#FFFFFF` | |
| `GO` | `SUCCESS_INK` `#0F5132` | |
| `AMBER` | `WARNING_INK` `#664D03` | |
| `FAULT` | `FAULT` `#DC3545` | |
| `R_WELL` 12 | `R_CARD` 12.0 | |
| `R_BTN` 7 | `R_BTN` 8.0 | |
| gutter 20 | `GUTTER` 24.0 | More whitespace per references |
| `TEXT_TITLE` 20 | `TEXT_TITLE` 20.0 | |
| `TEXT_BODY` 13 | `TEXT_BODY` 14.0 | Slightly larger per references |
| `TEXT_ROW` 12 | `TEXT_ROW` 14.0 | |
| `TEXT_HINT` 11.5 | `TEXT_HINT` 13.0 | |
| — (new) | `GRADIENT_FROM`/`GRADIENT_TO` | Purple→pink primary action |
| — (new) | `SUCCESS_BG` | Toast background (reference #2) |

The original dark Bezel values are preserved in `theme::bezel` for optional
use.

## Build / run / headless-render commands

```sh
cd launcher-rune

# Debug build + run
cargo build
cargo run

# Release build
cargo build --release

# Headless PNG render (one per view/scene)
cargo run -- --snap /tmp/rune-spike/main.png     --scene main     --size 600x720
cargo run -- --snap /tmp/rune-spike/controls.png --scene controls --size 600x720
cargo run -- --snap /tmp/rune-spike/settings.png --scene settings --size 600x720
cargo run -- --snap /tmp/rune-spike/setup.png    --scene setup    --size 600x720

# Element tree dump (debugging layout)
cargo run -- --tree /tmp/rune-spike/tree.json --scene main
```

Headless rendering uses the real renderer and layout engine on a deterministic
virtual clock — no display server needed. Debug builds always include the
headless CLI flags; release builds need `features = ["tooling"]`.

### Verified render output (2026-01-01)

All four PNGs read and confirmed:

- **main.png** — near-white bg, segmented-control switcher (Main active), gradient
  purple-to-pink icon + "PSA NAC Emulator" bold title + "v0.1.0-rune" pill,
  gray subtitle, "Prepare…" secondary + gradient "Launch" primary button,
  white status card with hairline dividers (Status/QEMU slot/Assets rows).
- **settings.png** — segmented switcher (Settings active), "Settings" title +
  General/Controls segmented tabs, white card with "Global settings" +
  "QEMU" sections, pink checkbox rows (checked/unchecked), hairline dividers,
  footer hint + pink "Set defaults" button, soft card shadow.
- **controls.png** — segmented switcher (Controls active), white placeholder
  card with soft shadow, bold "Controls" title, gray "port pending" + status.
- **setup.png** — segmented switcher (Setup active), same placeholder card
  pattern with "Setup" title.

## Module layout and file ownership

```
launcher-rune/
├── Cargo.toml          # Pinned rune rev, standalone crate (no root workspace)
├── .gitignore          # /target
└── src/
    ├── main.rs         # SHARED — foundation-owned. AppSpec, window config,
    │                   #   segmented-control view switcher, scenes.
    ├── theme.rs        # SHARED — foundation-owned. Light design tokens +
    │                   #   optional dark Bezel variant (theme::bezel).
    ├── state.rs        # SHARED — foundation-owned. AppState skeleton,
    │                   #   View enum.
    └── views/
        ├── mod.rs      # Module declarations + ownership docs.
        ├── main.rs     # PORT AGENT A — main view (launch, status, readiness).
        │               #   Also exports `placeholder()` shared helper.
        ├── controls.rs # PORT AGENT B — controls view (QEMU slot, quick buttons).
        ├── settings.rs # PORT AGENT B — settings view (options, checkboxes).
        └── setup.rs    # PORT AGENT C — setup + updater view (Prepare…, updates).
```

**Ownership rules for parallel port agents:**

- `views/main.rs` → port agent A (main view port)
- `views/controls.rs` + `views/settings.rs` → port agent B (controls+settings port)
- `views/setup.rs` → port agent C (setup+updater port)
- `theme.rs`, `state.rs`, `main.rs`, `views/mod.rs` → **shared, foundation-owned.**
  Porters must not edit shared files without noting it in the commit message.

## Component kit evaluation

At the pinned rev, `rune-kit` / `rune-kit-core` provide a full component system
(`Button`, `Switch`, `Checkbox`, `SegmentedControl`, `Select`, `Dialog`,
`Toast`, etc.) with `Kit::from_palette(PaletteSeed { bg, fg, accent })` for
deriving semantic tokens from three seed colors.

**Decision: not adopted yet.** The foundation crate depends on `rune` only and
hand-rolls the few primitives needed (buttons, checkboxes, segmented controls)
directly with `el()`/`row()`/`col()`/`text()`. Rationale:

1. The reference design is intentionally simple — a handful of primitives
   covers the placeholder screens.
2. `Kit::from_palette` derives tokens in OKLab from three seeds; mapping our
   exact hex values (18 palette tokens) through it would lose precision.
   Hand-rolled `Color::srgb(...)` constants are exact.
3. Port agents can evaluate `rune-kit` when building real screens; adding the
   dependency later is a one-line `Cargo.toml` change.

## Packaging findings (`rune bundle` / `rune-cli`)

`rune bundle` (from `rune-cli`) builds deterministic, signed, installable
desktop packages:

| Platform | Outputs | Signing |
|----------|---------|---------|
| macOS | `.app`, `.app.zip`, `.dmg` | `codesign` (hardened runtime + timestamp), `xcrun notarytool` + `stapler`, `hdiutil` |
| Windows | portable dir, `.zip`, `.msix` | `makeappx`, `signtool` |
| Linux | FHS dir, `.tar.gz`, pure-Rust `.deb`, `.AppImage` | `appimagetool` |

- Emits `<stem>.bundle.json` SHA-256 + BLAKE3 receipts.
- Config via `[package.metadata.rune.bundle]` in `Cargo.toml` or `rune.toml`
  `[bundle]`.
- macOS DMG requires a signing identity for distribution; ad-hoc signing works
  for local testing.
- Linux AppImage cross-build from macOS is not supported by `rune bundle` —
  build on a Linux host or CI runner. (Not run; documented only.)
- Install CLI: `cargo install --git https://github.com/anomalyco/rune --rev
  fa5b145ac433f7a3b326f16fedc237e2bbf5a47f rune-cli`

## Known API gaps / risks at this rev

1. **Pre-release API drift.** `dev` is fast-forward-only but APIs change
   between revs. The pin protects us; bumping requires re-verification.
2. **`El` padding methods.** Use `.padding(all)`, `.px(h)`, `.py(v)`, `.pt()`,
   `.pb()`, `.pl()`, `.pr()` — there is no `.p()`. Margins: `.mt()`, `.mb()`,
   `.ml()`, `.mr()`.
3. **`Color` is linear sRGB.** Always use `Color::srgb(0xRRGGBB)` /
   `Color::srgba(0xRRGGBBAA)` — never construct `Color { r, g, b, a }` from
   raw sRGB bytes.
4. **Release builds need `features = ["tooling"]`** for headless `--snap`
   flags. Debug builds include them by default.
5. **`KeyEvent`** has fields `key: Key` and `mods: Mods` (not `name`). Match
   on `Key::Tab`, `Key::Enter`, etc.
6. **No root Cargo workspace.** `launcher-rune/` is standalone like
   `launcher-rs/`. Each crate manages its own `Cargo.lock` and `target/`.
7. **Linker warning on macOS:** `ld: __eh_frame section too large` — harmless,
   affects exception-handling performance only, not correctness.
8. **`rune-kit` not yet evaluated for production use** — see component kit
   evaluation above.

## Honesty invariants

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No QEMU was booted for this foundation work. No firmware/NAND/eMMC/SWL writes.
Headless PNG renders are real Rune renderer output, not mockups.
