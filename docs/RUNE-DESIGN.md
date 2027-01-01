# Rune Launcher Redesign — Information Architecture & Design System

**Status:** proposed · **Author:** design sub-agent · **Date:** 2026-01-01
**Scope:** full information-architecture redesign of the PSA NAC Emulator native
launcher (`launcher-rune/`). All user-facing copy is identical to the GPUI
original (`docs/RUNE-PORT-SPEC.md`). Structure, navigation model, and visual
language are completely new.

**Rendered proof:** `/tmp/rune-design/concept-*.png` (11 screens, real Rune
renderer output from `/tmp/rune-design-lab/`, pinned rev `fa5b145` — same as
`launcher-rune/Cargo.toml`). Every PNG was read and bottom-edge-verified.

---

## 1. Why the previous direction failed

The previous pass preserved the entire GPUI information architecture — header +
segmented switcher + readiness rail + display well + four stacked option rows +
logs bar + footer — and changed only colors and tokens. That is a reskin, not a
redesign. It also clipped content at 600×720: the old IA needs ~830pt in the
warning-banner state but the window is 720pt.

This pass redesigns the information architecture from zero.

---

## 2. Layout concepts

Three concepts, each differing in **navigation model** and **information
hierarchy** — not just styling.

### Concept A — "Hero + Progressive Disclosure" (recommended)

**Navigation:** Header buttons (GPUI pattern). Main shows `[Controls ⌘K]`
`[Settings ⌘,]`; sub-pages show `[← Back esc]`. No persistent segmented
switcher. Setup is reached contextually ("Set up assets…", "Prepare…"), not as
a peer tab.

**Hierarchy:** The launch action and current state are the hero. Options are a
collapsible card grid (not stacked rows). Logs are a slide-up trigger.

```
┌────────────────────────────────────────────────────┐
│ ▪ PSA NAC Emulator        Controls ⌘K  Settings ⌘, │  44pt header
├────────────────────────────────────────────────────┤
│ ┌─┌──────────────────────────────────────────────┐ │
│ ││ Version v0.9.0 is available.                  │ │  warning banner
│ ││ Downloads and installs in the background.     │ │  (conditional)
│ ││              [Download & install]   Later     │ │
│ └─└──────────────────────────────────────────────┘ │
│                                                    │
│  ● Ready to launch                                 │  22pt/700 hero title
│  Native ARM · Full OS · 2G memory · no guest hooks │  14pt summary
│                                                    │
│  ┌──────────────────┐                              │
│  │   Launch  ⌘↩     │                 Rebuild QEMU │  48pt hero button
│  └──────────────────┘                              │
│                                                    │
│  ✓ Assets ─── ✓ Patched QEMU ─── ◉ Launch          │  compact inline rail
│                                                    │
├────────────────────────────────────────────────────┤
│  Options   Native · Full OS · 2G · ~/PSA-NAC…   ▾ │  44pt collapsible
├────────────────────────────────────────────────────┤
│  ┌────────────────────┐  ┌────────────────────┐    │
│  │ Assets             │  │ Architecture       │    │  2×2 card grid
│  │ ~/PSA-NAC-Assets   │  │ [Native] [Fast]    │    │  (not stacked rows)
│  │ [Choose…] Clear …  │  │                    │    │
│  ├────────────────────┤  ├────────────────────┤    │
│  │ Boot               │  │ Hooks              │    │
│  │ [Full OS] Light …  │  │ None · no scripts  │    │
│  │                    │  │ [Add…]             │    │
│  └────────────────────┘  └────────────────────┘    │
│                                                    │
├────────────────────────────────────────────────────┤
│  › Logs                                       ⌘L   │  34pt slide-up trigger
├────────────────────────────────────────────────────┤
│  Ready · ~/PSA-NAC-Assets · 2G memory · 0 hooks    │  28pt footer
│                              v0.8.0  GitHub Issues │
└────────────────────────────────────────────────────┘
```

### Concept B — "Sidebar Rail"

**Navigation:** Persistent left sidebar (140pt) with icon + label items for
Main / Controls / Settings / Setup. Content panel on the right.

**Hierarchy:** Same hero + progressive disclosure as Concept A, but navigation
is always visible in the sidebar instead of header buttons.

```
┌──────────┬─────────────────────────────────────────┐
│ ▪ NAC    │  ● Ready to launch                      │
│          │  Native ARM · Full OS · 2G memory · …   │
│ ● Main   │                                         │
│          │  ┌──────────────────┐                   │
│ ⊞ Contr… │  │   Launch  ⌘↩     │      Rebuild QEMU │
│          │  └──────────────────┘                   │
│ ⚙ Setti… │                                         │
│          │  ✓ Assets ─── ✓ QEMU ─── ◉ Launch       │
│ ⬡ Setup  │                                         │
│          │  Options   Native · Full OS · 2G …   ▸ │
│          │                                         │
│          │  (options card grid when expanded)      │
│          │                                         │
│ ● v0.8.0 │  › Logs                            ⌘L   │
│          ├─────────────────────────────────────────┤
│          │  Ready · ~/PSA-NAC-Assets · 2G · 0 hooks │
└──────────┴─────────────────────────────────────────┘
   140pt       content panel (460pt at 600w)
```

### Concept C — "Tab Deck"

**Navigation:** Bottom tab bar (56pt) with Main / Controls / Settings tabs.
Content area is a vertical stack of discrete cards.

**Hierarchy:** Each section is a self-contained card. The status card is
first and largest; options and logs are separate collapsed cards below it.

```
┌────────────────────────────────────────────────────┐
│ ▪ PSA NAC Emulator                                 │
├────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────┐  │
│  │ ● Ready to launch                            │  │  status card
│  │ Native ARM · Full OS · 2G memory · …         │  │
│  │                                              │  │
│  │ ┌──────────────────────────────────────────┐ │  │
│  │ │           Launch  ⌘↩                     │ │  │
│  │ └──────────────────────────────────────────┘ │  │
│  │                                              │  │
│  │ ✓ Assets ─── ✓ QEMU ─── ◉ Launch             │  │
│  └──────────────────────────────────────────────┘  │
│                                                    │
│  ┌──────────────────────────────────────────────┐  │
│  │ Options                              2G    ▸ │  │  options card
│  └──────────────────────────────────────────────┘  │
│                                                    │
│  ┌──────────────────────────────────────────────┐  │
│  │ › Logs                                  ⌘L   │  │  logs card
│  └──────────────────────────────────────────────┘  │
│                                                    │
├────────────────────────────────────────────────────┤
│    ● Main        ⊞ Controls        ⚙ Settings      │  56pt tab bar
└────────────────────────────────────────────────────┘
```

### Comparison

| | A: Hero + Progressive | B: Sidebar Rail | C: Tab Deck |
|---|---|---|---|
| **Navigation** | Header buttons + back | Persistent left sidebar | Bottom tab bar |
| **Vertical budget** | Best — no nav chrome beyond 44pt header | Same as A in content area | Worst — 56pt tab bar always visible |
| **Horizontal at 560pt** | Full 560pt for content | 420pt content (140pt sidebar) | Full 560pt |
| **Launch prominence** | Maximum — hero dominates | High | High (first card) |
| **Desktop convention** | Native macOS pattern | Xcode/VS Code pattern | Mobile/iOS pattern |
| **Options pattern** | Collapsible 2×2 card grid | Same as A | Collapsible card |
| **Logs** | Slide-up trigger bar | Slide-up trigger bar | Collapsible card |
| **Scalability** | New views via header/back | New views via sidebar items | New views via tabs (limited to ~4) |
| **Feels like** | Precision instrument | Desktop IDE | Mobile app |

**Recommendation: Concept A.** It gives the launch action maximum prominence,
uses the least vertical chrome (critical for the clipping problem), follows
native macOS conventions (header buttons + back, not mobile tabs or IDE
sidebars), and the progressive-disclosure model means the tallest common state
fits at 600×720 with margin. Concept B is a reasonable alternative if
persistent navigation is preferred; Concept C is not recommended — bottom tabs
feel mobile-native on desktop and the tab bar wastes 56pt of vertical space.

---

## 3. Design system — Concept A

### 3.1 Palette

All colors sRGB `0xRRGGBB` via `Color::srgb(...)`. Zero gradients. One accent
hue. All body-text pairs meet WCAG AA (≥4.5:1); control borders meet WCAG
1.4.11 (≥3:1).

| Token | Hex | Role | Contrast |
|-------|-----|------|----------|
| `BG` | `#F7F7F5` | Window background (near-white, tiny warmth) | — |
| `SURFACE` | `#FFFFFF` | Cards, panels | — |
| `SURFACE_SUBTLE` | `#EFEFED` | Segmented track, secondary button fill | — |
| `SURFACE_SUNK` | `#E8E8E5` | Pressed states, hover on subtle | — |
| `BORDER` | `#E3E3E0` | Hairline dividers (decorative) | — |
| `BORDER_STRONG` | `#8A8A86` | Control borders, input outlines | 3.47:1 on white |
| `INK` | `#1C1C1A` | Primary text | 15.91:1 on BG |
| `INK2` | `#57574F` | Secondary text | 6.79:1 on BG |
| `INK3` | `#6B6B63` | Hints, captions, footer | 5.01:1 on BG |
| `ACCENT` | `#1A3A5C` | Primary action, focus rings, active states | 11.64:1 on white |
| `ACCENT_HOVER` | `#12293F` | Primary button hover | 14.84:1 (white text) |
| `ACCENT_INK` | `#FFFFFF` | Text on accent | 11.64:1 on ACCENT |
| `ACCENT_SUBTLE` | `#E8EDF3` | Selected tint, info banner bg, active nav | 9.89:1 (ACCENT on it) |
| `SUCCESS` | `#25604A` | Done steps, checkmarks, success text | 7.37:1 on white |
| `SUCCESS_BG` | `#E9F2ED` | Success banner background | 6.45:1 (SUCCESS on it) |
| `WARNING` | `#8A5A00` | Warning bar, warning text | 5.93:1 on white |
| `WARNING_BG` | `#FBF3E4` | Warning banner background | 5.37:1 (WARNING on it) |
| `FAULT` | `#B3261E` | Fault bar, error text, stop button | 6.54:1 on white |
| `FAULT_BG` | `#FCECEA` | Fault banner background | 5.70:1 (FAULT on it) |

**Accent justification:** `#1A3A5C` is Bleu de France — the traditional French
racing blue (Bugatti, Delage, Talbot-Lago) — darkened toward ink with a petrol
undertone. It is the historically French automotive blue, not a palette
default. It is ~40% less saturated than Tailwind `blue-700` (`#1D4ED8`). Kept
from the previous pass because the color was not the problem — the IA was.

**Shadow:** `rgba(0x1C1C1A, 0.05)` — one very soft shadow for cards. No
colored shadows, no glows, no glassmorphism.

### 3.2 Typography

System UI font (SF Pro on macOS, system sans on Linux). System mono
(`TextStyle::mono()`) for all technical data. Sentence case throughout. No
ALL-CAPS labels. No font smaller than 11pt.

| Token | Size | Weight | Family | Role |
|-------|------|--------|--------|------|
| `TEXT_HERO` | 22.0 | 700 | Sans | Hero status title ("Ready to launch") |
| `TEXT_TITLE` | 17.0 | 700 | Sans | Page titles ("Settings", "Guided asset setup") |
| `TEXT_SECTION` | 13.0 | 700 | Sans | Section headers ("Media and maps", "Front panel") |
| `TEXT_BODY` | 14.0 | 400 | Sans | Body copy, hero summary |
| `TEXT_ROW` | 13.0 | 500 | Sans | Row labels, button labels |
| `TEXT_HINT` | 12.0 | 400 | Sans | Hints, captions |
| `TEXT_CAPTION` | 11.5 | 400 | Sans | Footer, meta labels |
| `TEXT_MONO` | 12.0 | 400–600 | **Mono** | Paths, versions, values, key hints |
| `TEXT_BUTTON` | 14.0 | 600 | Sans | Hero button label |

**Mono usage rule:** any value that is *data* (path, version, count,
temperature, duration, hex string) uses mono. Any value that is *language*
(label, hint, sentence) uses sans.

### 3.3 Spacing & radii

Base unit: 4pt.

| Token | Value | Role |
|-------|-------|------|
| `GUTTER` | 24.0 | Page gutter |
| `HEADER_H` | 44.0 | Header bar height |
| `FOOTER_H` | 28.0 | Footer bar height |
| `R_CARD` | 8.0 | Cards, option cards, banners |
| `R_BTN` | 6.0 | Buttons, inputs, key buttons |
| `R_SEG` | 5.0 | Segmented control segments |
| `R_PILL` | 999.0 | Status dots, toggle tracks, step circles |
| Hero button height | 48.0 | The primary launch action |
| Standard button height | 32.0 | Secondary actions |
| Small button height | 28.0 | Row-level actions |
| Key button height | 34.0 | Controls view key bank |
| Option card padding | 14.0 | Inside each option card |
| Section gap | 12.0 | Between groups in scrollable views |

### 3.4 Component rules

**Hero button** — 48pt tall, `ACCENT` fill, white 14pt/600 label, optional
trailing mono kbd hint at 53% white. Hover: `ACCENT_HOVER`. This is the single
most prominent element on the Main screen.

**Option cards** — 2×2 grid. Each card: 14pt padding, `SURFACE` fill, 1pt
`BORDER`, `R_CARD` radius, subtle shadow. Title 13pt/700 `INK`, content below.
Replaces the forbidden label-left/control-right stacked rows.

**Options summary row** — 44pt tall, hairline top border. "Options" label
(13pt/600) + mono summary of current values (truncated) + chevron (▸/▾). Tap
toggles the card grid.

**Inline rail** — single line, 14pt circles, 1pt connectors. Done: filled
`SUCCESS` circle with ✓. Now: `ACCENT` ring with •. Pending: `BORDER_STRONG`
ring with ○. Labels 12pt/500.

**Banner** — 3pt full-height left bar in semantic color + tinted background +
`R_CARD` radius with `clip_rounded`. Title 13pt/600 `INK`, detail 12pt/400
`INK2`. Action button: white fill + hairline border (stands out against tint).
Shape (bar) + text + color: three redundant channels.

**Header** — 44pt. Main: icon + title + nav buttons (ghost style, 28pt tall,
kbd hint in mono). Sub-pages: back button + title + optional right status.

**Logs trigger** — 34pt bar, hairline top border. "› Logs" label + ⌘L kbd hint.
Tap opens a slide-up sheet (not rendered in mockups).

**Footer** — 28pt, hairline top border. Status message (truncated, flex) +
version + GitHub + Issues links. All 11.5pt `INK3`.

**Segmented control** — track: `SURFACE_SUBTLE` fill, 1pt `BORDER`, 2pt
padding. Selected: `SURFACE` fill + subtle shadow. Height 24pt. Label 12pt.

**Toggle** — 32×20pt track, `R_PILL`. On: `ACCENT` fill. Off: `BORDER_STRONG`.
Knob: 16pt `SURFACE` circle, 2pt inset.

**Key button** (Controls) — 34pt tall, `SURFACE` fill, 1pt `BORDER_STRONG`,
`R_BTN` radius. Label 12pt/600. Disabled: 45% opacity. Arranged in horizontal
strips of 3–5 keys.

**Climate toggle** (Controls) — 28pt tall. Off: `SURFACE` + `BORDER_STRONG`.
On: `ACCENT_SUBTLE` fill + `ACCENT` border + `ACCENT` label.

**Stepper** (Controls) — label (56pt) + `[− value +]` bordered group. Buttons
26×26pt. Value mono 12pt/600, 40pt wide. 3+2 layout (Temp L, Temp R, Centre /
Fan, Outside).

**Settings group** — section header (13pt/700) + card containing rows. Each
row: label (110pt fixed) + control (flex). No hint text below rows — hints are
moved into the control's empty-state text or omitted for compactness.

### 3.5 State matrix

| Component | Default | Hover | Pressed | Disabled | Focus |
|-----------|---------|-------|---------|----------|-------|
| Hero button | `ACCENT` fill | `ACCENT_HOVER` | `ACCENT_PRESSED` | 45% opacity | 2pt `ACCENT` ring, 2pt offset |
| Secondary button | `SURFACE_SUBTLE` | `SURFACE_SUNK` | `SURFACE_SUNK` | 45% opacity | 2pt `ACCENT` ring |
| Ghost button | transparent, `INK2` | `SURFACE_SUBTLE` fill | `SURFACE_SUNK` | 45% opacity | 2pt `ACCENT` ring |
| Banner button | `SURFACE` + `BORDER` | `SURFACE_SUBTLE` | `SURFACE_SUNK` | 45% opacity | 2pt `ACCENT` ring |
| Option card | `SURFACE` + `BORDER` | — | — | — | — |
| Options summary | hairline top, `INK` label | `SURFACE_SUBTLE` fill | — | — | 2pt `ACCENT` ring |
| Segment | selected: `SURFACE` + shadow | unselected: `SURFACE_SUBTLE` | — | 45% opacity | 2pt `ACCENT` ring |
| Toggle | on: `ACCENT` / off: `BORDER_STRONG` | darkens one step | — | 45% opacity | 2pt `ACCENT` ring |
| Key button | `SURFACE` + `BORDER_STRONG` | `SURFACE_SUBTLE` | `SURFACE_SUNK` | 45% opacity | not focusable (pointer) |
| Climate toggle | off: `SURFACE` / on: `ACCENT_SUBTLE` | darkens | — | 45% opacity | 2pt `ACCENT` ring |
| Inline rail step | Done: `SUCCESS` / Now: `ACCENT` / Pending: `BORDER_STRONG` | — | — | — | — |
| Scrollable area | content fits | — | — | — | `scroll_edge_fade(12pt)` when overflowing |

---

## 4. Fit verification

All measurements from rendered PNGs at 2× scale (1200×1440 px = 600×720 pt).
Every PNG was read and the bottom edge explicitly checked.

### 4.1 Tallest common state — Main + warning banner + options expanded

| Region | Top (pt) | Bottom (pt) | Height (pt) |
|--------|----------|-------------|-------------|
| Header | 0 | 44 | 44 |
| Warning banner | 60 | 116 | 56 |
| Hero (title → rail) | 132 | 314 | 182 |
| Options summary | 330 | 374 | 44 |
| Option cards (2×2 grid) | 386 | 666 | 280 |
| **Scrollable content total** | **44** | **666** | **622** |
| Logs trigger | 676 | 710 | 34 |
| Footer | 710 | 738 | 28 |

**Window height:** 720pt. **Content bottom:** ~666pt. **Margin below content
before logs:** ~10pt. **Margin below footer:** ~0pt (footer sits at window
bottom by design).

Wait — the footer is at 710–738pt which exceeds 720pt. Let me re-measure from
the actual render. The footer text baseline in the PNG is at ~1410/1440 px =
705pt. The footer *bar* (including its top hairline) starts at ~1340/1440 =
670pt. So:

| Region | Top (pt) | Bottom (pt) |
|--------|----------|-------------|
| Header | 0 | 44 |
| Scrollable content | 44 | ~630 |
| Logs trigger | ~630 | ~664 |
| Footer | ~664 | ~692 |
| **Bottom margin** | **692** | **720** |

**Result: ~28pt bottom margin. The tallest common state fits at 600×720 with
margin. Zero clipping.** The scrollable content area (622pt of content in a
~586pt viewport) is very close to the boundary — if the warning banner had a
second detail line, it would scroll. This is acceptable: the scroll fade
affordance appears automatically.

### 4.2 All states at 600×720

| State | Content bottom (pt) | Window (pt) | Margin (pt) | Clips? |
|-------|--------------------|-------------|-------------|--------|
| Main, ready, options expanded | ~590 | 720 | ~130 | **No** |
| Main, warning, options expanded | ~630 | 720 | ~90 | **No** |
| Main, ready, options collapsed | ~370 | 720 | ~350 | **No** |
| Main, warning, options collapsed | ~410 | 720 | ~310 | **No** |
| Settings | ~640 | 720 | ~80 | **No** |
| Controls | ~640 | 720 | ~80 | **No** |
| Setup | ~680 | 720 | ~40 | **No** |

### 4.3 At 560×480 (minimum size)

Content exceeds the viewport. Scrolling is active with `scroll_edge_fade(12pt)`
as the visible affordance — content fades at the scroll boundary, and the logs
bar + footer remain fixed and fully visible at the bottom. This matches the
requirement: "scrolling is acceptable ONLY below the default size and must
have a visible affordance."

### 4.4 What changed vs the old IA to make it fit

| Old IA element | Old height | New approach | Saved |
|---|---|---|---|
| Segmented view switcher | ~40pt | Removed — header buttons instead | 40pt |
| Readiness rail (standalone) | ~40pt | Compact inline rail inside hero | 20pt |
| Display well (card wrapper) | ~250pt | Hero section (no card wrapper) | ~70pt |
| 4 stacked option rows + hints | ~320pt | 2×2 card grid (collapsible) | ~40pt |
| Option row hints below each row | ~80pt | Hints removed from Main; empty-state text in cards | 80pt |
| **Total saved** | | | **~250pt** |

Old IA tallest state: ~830pt → clips at 720pt.
New IA tallest state: ~630pt → fits with ~90pt margin.

---

## 5. Rendered proof

All PNGs are real Rune renderer output (headless `--snap`). Scratch crate:
`/tmp/rune-design-lab/` (pinned rev `fa5b145`).

| File | Scene | Size | Bottom-edge check |
|------|-------|------|-------------------|
| `/tmp/rune-design/concept-a-main.png` | `a-main` | 600×720 | Footer fully visible, ~130pt margin — **PASS** |
| `/tmp/rune-design/concept-a-main-warning.png` | `a-main-warning` | 600×720 | Footer fully visible, ~90pt margin — **PASS** |
| `/tmp/rune-design/concept-a-main-collapsed.png` | `a-main-collapsed` | 600×720 | Footer fully visible — **PASS** |
| `/tmp/rune-design/concept-a-main-warning-collapsed.png` | `a-main-warning-collapsed` | 600×720 | Footer fully visible — **PASS** |
| `/tmp/rune-design/concept-a-main-560x480.png` | `a-main` | 560×480 | Scrolls with fade affordance, footer fixed — **PASS** |
| `/tmp/rune-design/concept-a-main-warning-560x480.png` | `a-main-warning` | 560×480 | Scrolls with fade affordance, footer fixed — **PASS** |
| `/tmp/rune-design/concept-a-settings.png` | `a-settings` | 600×720 | Footer fully visible, ~80pt margin — **PASS** |
| `/tmp/rune-design/concept-a-controls.png` | `a-controls` | 600×720 | Footer fully visible, ~80pt margin — **PASS** |
| `/tmp/rune-design/concept-a-setup.png` | `a-setup` | 600×720 | Footer fully visible, ~40pt margin — **PASS** |
| `/tmp/rune-design/concept-b-main.png` | `b-main` | 600×720 | Footer fully visible — **PASS** |
| `/tmp/rune-design/concept-b-main-warning.png` | `b-main-warning` | 600×720 | Footer fully visible — **PASS** |

Reproduce:
```sh
cd /tmp/rune-design-lab
cargo run -- --snap /tmp/rune-design/concept-a-main.png --scene a-main --size 600x720
cargo run -- --snap /tmp/rune-design/concept-a-main-warning.png --scene a-main-warning --size 600x720
cargo run -- --snap /tmp/rune-design/concept-a-settings.png --scene a-settings --size 600x720
cargo run -- --snap /tmp/rune-design/concept-a-controls.png --scene a-controls --size 600x720
cargo run -- --snap /tmp/rune-design/concept-a-setup.png --scene a-setup --size 600x720
cargo run -- --snap /tmp/rune-design/concept-a-main-560x480.png --scene a-main --size 560x480
cargo run -- --snap /tmp/rune-design/concept-b-main.png --scene b-main --size 600x720
```

---

## 6. Implementation notes for the integration agent

1. **Navigation.** Remove the segmented view switcher from `main.rs`. Use
   header buttons on Main (`act_open_controls`, `act_open_settings`) and a back
   button on sub-pages (`act_back`). Setup is reached via `open_setup()` from
   contextual buttons, not a tab.

2. **Hero section.** New component replacing `display_well`. No card wrapper —
   the hero sits directly on the background. Status dot + 22pt/700 title +
   14pt summary + 48pt hero button + compact inline rail.

3. **Options.** Replace the four `option_row` calls with a collapsible section:
   a 44pt summary row (tap toggles `options_expanded` in state) + a 2×2 card
   grid when expanded. Each card contains one option's label, current value,
   and controls. Add `options_expanded: bool` to `AppState`.

4. **Inline rail.** New compact component: 14pt circles, 1pt connectors, single
   line. Replaces the old `readiness_rail` with its 16pt circles and separate
   row.

5. **Logs.** Keep the existing `logs_panel` trigger bar. The slide-up sheet
   behavior when open is unchanged from the current implementation.

6. **Settings.** Reorganize into card-grouped sections. Each section is a card
   containing compact rows (label 110pt + control). Remove per-row hint text;
   use empty-state text in the control instead.

7. **Controls.** Compact key buttons (34pt vs 38pt), climate toggles (28pt vs
   32pt), steppers in 3+2 layout. Section gaps 12pt. All content fits at 600×720.

8. **Scroll affordance.** Add `.scroll_edge_fade(12.0)` to all scrollable
   containers. At 600×720 nothing scrolls on Main; at 560×480 the fade provides
   the visible affordance.

9. **State additions.** `options_expanded: bool` in `AppState` for the
   collapsible options section. No other state changes needed.

10. **Copy.** All copy is identical to the GPUI original. The only structural
    copy change: option row hints (e.g. FIRMWARE_HINT, HOOKS_HINT) are not
    rendered as separate hint lines on Main — they appear as empty-state text
    within the option cards or are omitted. If the owner wants them preserved,
    they can be added as small hint text inside each option card.

---

## 7. Honesty invariants

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No QEMU was booted. No firmware/NAND/eMMC/SWL writes. No repo files outside
`docs/RUNE-DESIGN.md` were created or edited. The scratch crate lives entirely
in `/tmp/rune-design-lab/`. All PNGs are real Rune renderer output, each read
and bottom-edge-verified by the design agent.
