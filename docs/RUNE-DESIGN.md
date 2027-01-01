# Rune Launcher Redesign — "i-Cockpit" Design System

**Status:** proposed · **Author:** design sub-agent · **Date:** 2026-01-01
**Scope:** visual redesign of the PSA NAC Emulator native launcher (`launcher-rune/`).
All user-facing copy is identical to the GPUI original (`docs/RUNE-PORT-SPEC.md`).
This document changes only visual language — palette, type, spacing, component
styling, and layout composition. No behavior or copy changes.

**Rendered proof:** `/tmp/rune-design/directionA-*.png` (7 screens, real Rune
renderer output from the scratch crate at `/tmp/rune-design-lab/`, pinned rev
`fa5b145ac433f7a3b326f16fedc237e2bbf5a47f` — same as `launcher-rune/Cargo.toml`).

---

## 1. Rationale — why this direction

The subject is a **Peugeot NAC automotive head-unit emulator launcher** — a
precision engineering tool, not a consumer app. The design language is grounded
in two references:

1. **Peugeot i-Cockpit** — the digital instrument cluster found in modern
   Peugeots. Compact, high-contrast, data-dense but orderly. Status is
   communicated through position, shape, and typography before color.
2. **French precision-engineering tradition** — Devialet, B&O, Braun-adjacent
   restraint. Material honesty, tight tolerances, no decoration that does not
   serve the task.

The single accent hue is **deep petrol blue `#1A3A5C`** — a Bleu-de-France
racing blue darkened toward ink. Justification:

- **Historically grounded.** Bleu de France is the traditional French racing
  color (Bugatti, Delage, Talbot-Lago). It is *the* French automotive blue,
  not a palette default.
- **Instrument-appropriate.** Deep blue is used in modern digital instrument
  clusters for primary/active states. It reads as "engineered," not "consumer."
- **Not AI-slop.** It is darker and more desaturated than any Tailwind/default
  blue (`#1A3A5C` vs Tailwind `blue-700 #1D4ED8` — ours has ~40% less
  saturation and a petrol/teal undertone). It cannot be mistaken for a default
  AI palette choice.
- **WCAG AA.** 11.6:1 on white, 10.9:1 on the window background. White text on
  it is also 11.6:1.

Everything else is neutral and quiet. The neutrals carry a tiny warmth
(`#F7F7F5` background, not blue-tinted `#FAFAFA`) to avoid the sterile
cool-gray look of default developer-tool themes, without crossing into
"cream" territory.

### What makes this not-AI-slop (explicit)

| AI-slop pattern | This design |
|---|---|
| Purple→pink gradients | **Zero gradients.** Every fill is a flat solid color. |
| Hot pink / magenta accent | Deep petrol blue `#1A3A5C` — historically grounded, desaturated |
| Acid green on near-black | Light theme; success green is deep forest `#25604A` |
| Cream + terracotta | Neutral warm-gray `#F7F7F5` + petrol blue — no orange/terracotta anywhere |
| Default AI palette (indigo/violet) | Custom palette with measured contrast ratios, no Tailwind defaults |
| Gradient text / glassmorphism | Flat fills, hairline borders, zero blur effects |
| Rounded-corner excess (12–16pt radii) | Tight radii (5–8pt) — precision engineering, not consumer softness |
| Color-only status communication | Shape + text + color: left-bar banners, ✓/×/! glyphs, position |
| ALL-CAPS eyebrow labels | Sentence case throughout, no eyebrow labels |
| Emoji-as-icons | Geometric shapes (dots, circles, bars) and text glyphs only |
| Decoration for decoration's sake | Every visual element serves a task: dividers separate, dots indicate status, bars carry banner severity |

### Specific design decisions that distinguish this from "a recolor"

1. **Integrated status panel.** The readiness rail (Assets → Patched QEMU →
   Launch) is rendered *inside* the display well card, not floating above it.
   The well becomes a single self-contained instrument panel — status
   progression, current state, primary action, and meta readouts in one
   visual unit. This is the biggest structural departure from the reference
   layout.
2. **Mono font for all technical data.** Paths, versions, memory values,
   elapsed time, meta-strip values, and key hints all use the system mono
   font. This is an engineering-tool convention (like a spec sheet or
   terminal) that signals "precision instrument" before a single color is
   seen.
3. **Left-bar banners.** Warning/fault/success banners carry a 3pt full-height
   left accent bar in the semantic color. Shape (the bar) + text (the
   message) + color (the tint) — three redundant channels, so meaning
   survives color-blindness and grayscale.
4. **Tight radii.** Cards 8pt, buttons 6pt, segments 5pt. The previous
   direction used 8–12pt (consumer-app softness). Tighter radii read as
   machined/precision.
5. **Ink app icon with accent inset.** The app mark is a near-black tile with
   a small petrol-blue inset square — restrained branding that uses the
   accent as a detail, not a wash.
6. **Compact view switcher.** The segmented view switcher is deliberately
   small and quiet (24pt segments, 12pt text, ink3 for inactive) so it
   recedes behind the content rather than competing with it.

---

## 2. Palette

All colors are sRGB `0xRRGGBB`, entered via `Color::srgb(...)` (Rune `Color`
stores linear sRGB internally — never pass raw `byte/255.0`).

### Neutrals

| Token | Hex | Role | Contrast on BG | Contrast on SURFACE |
|-------|-----|------|----------------|---------------------|
| `BG` | `#F7F7F5` | Window background — near-white, tiny warmth | — | — |
| `SURFACE` | `#FFFFFF` | Cards, panels, raised surfaces | — | — |
| `SURFACE_SUBTLE` | `#EFEFED` | Segmented track, secondary button fill, inset fills | — | — |
| `SURFACE_SUNK` | `#E8E8E5` | Pressed states, log well background | — | — |
| `BORDER` | `#E3E3E0` | Hairline dividers (decorative, no contrast minimum) | 1.29:1 | 1.36:1 |
| `BORDER_STRONG` | `#8A8A86` | Input borders, control outlines (WCAG 1.4.11) | 3.23:1 | 3.47:1 |
| `INK` | `#1C1C1A` | Primary text | **15.91:1** | **17.07:1** |
| `INK2` | `#57574F` | Secondary text | **6.79:1** | **7.29:1** |
| `INK3` | `#6B6B63` | Hints, captions, footer | **5.01:1** | **5.37:1** |

### Accent — one hue only

| Token | Hex | Role | Contrast |
|-------|-----|------|----------|
| `ACCENT` | `#1A3A5C` | Primary action fill, focus rings, active states, app icon inset | 10.85:1 on BG, 11.64:1 on SURFACE |
| `ACCENT_HOVER` | `#12293F` | Primary button hover | 14.84:1 (white text) |
| `ACCENT_PRESSED` | `#0D1F30` | Primary button pressed | — |
| `ACCENT_INK` | `#FFFFFF` | Text on accent fill | 11.64:1 on ACCENT |
| `ACCENT_SUBTLE` | `#E8EDF3` | Light accent tint — selected toggle backgrounds, info banner bg | 9.89:1 (ACCENT text on it) |

### Semantic (used only where meaning requires them)

| Token | Hex | Role | Contrast on tint bg | Contrast on SURFACE |
|-------|-----|------|---------------------|---------------------|
| `SUCCESS` | `#25604A` | Success text, done-step circles, checkmark glyphs | 6.45:1 on `SUCCESS_BG` | 7.37:1 |
| `SUCCESS_BG` | `#E9F2ED` | Success banner background | — | — |
| `WARNING` | `#8A5A00` | Warning text, warning bar, warn-step circles | 5.37:1 on `WARNING_BG` | 5.93:1 |
| `WARNING_BG` | `#FBF3E4` | Warning banner background | — | — |
| `FAULT` | `#B3261E` | Fault text, fault bar, error glyphs, stop button | 5.70:1 on `FAULT_BG` | 6.54:1 |
| `FAULT_BG` | `#FCECEA` | Fault banner background | — | — |

All body-text pairs meet WCAG AA (≥4.5:1). `BORDER_STRONG` meets WCAG 1.4.11
non-text contrast (≥3:1) for UI component boundaries. `BORDER` is decorative
hairlines only — no meaning is carried by hairline contrast alone.

### Shadow

`rgba(0x1C1C1A, 0.05)` — a single very soft shadow for cards and selected
segments. Barely perceptible; precision, not fluff. No large diffuse shadows,
no colored shadows, no neon glows.

---

## 3. Typography

Font: system UI font (Rune default — SF Pro on macOS, system sans on Linux).
Mono: system mono (`TextStyle::mono()` — SF Mono on macOS, platform mono on
Linux). Sentence case throughout. No ALL-CAPS labels.

| Token | Size | Weight | Family | Role |
|-------|------|--------|--------|------|
| `TEXT_TITLE` | 19.0 | 700 | Sans | Page titles, well titles ("Ready to launch") |
| `TEXT_SECTION` | 13.0 | 700 | Sans | Section headers ("Media and maps", "Front panel") |
| `TEXT_BODY` | 14.0 | 400 | Sans | Body copy, well subtitles |
| `TEXT_ROW` | 13.0 | 500 | Sans | Row labels, button labels, key labels |
| `TEXT_VALUE` | 13.5 | 400 | Sans | Row values (non-technical) |
| `TEXT_HINT` | 12.0 | 400 | Sans | Hints, captions below rows |
| `TEXT_CAPTION` | 11.5 | 400 | Sans | Footer, meta labels, version |
| `TEXT_MONO` | 12.0 | 400–600 | **Mono** | Paths, versions, meta values, key hints, stepper values |
| `TEXT_BUTTON` | 13.0 | 500–600 | Sans | Button labels |
| `TEXT_LOG` | 11.0 | 400 | Mono | Log line body |

Line height: `size + 4.0` for wrapping body/hint text (e.g. 12pt hint → 16pt
line height). Titles use tighter line height.

**Mono usage rule:** any value that is *data* (a path, a version, a count, a
temperature, a duration, a hex string) uses mono. Any value that is *language*
(a label, a hint, a sentence) uses sans. This distinction is the typographic
backbone of the "precision instrument" feel.

---

## 4. Spacing grid

Base unit: **4pt**. All spacing is a multiple of 4 (or 2 for hairline gaps).

| Token | Value | Role |
|-------|-------|------|
| `GUTTER` | 24.0 | Page gutter (left/right page margin) |
| `SECTION_GAP` | 20.0 | Gap between major sections |
| `ROW_H` | 44.0 | Minimum option row height |
| `KEY_W` | 100.0 | Option-row label column width |
| `KEY_GAP` | 12.0 | Gap between label column and value area |
| `HINT_INDENT` | 112.0 | Hint text left indent (= `KEY_W` + `KEY_GAP`) |
| `HEADER_H` | 48.0 | Header bar height |
| `FOOTER_H` | 30.0 | Footer bar height |
| `LOG_BAR_H` | 34.0 | Logs toggle bar height |
| `LOG_BODY_H` | 112.0 | Logs drawer body height (when open) |
| `CARD_PAD` | 20.0 | Card inner padding |
| `BUTTON_H` | 32.0 | Standard button height |
| `PRIMARY_H` | 38.0 | Primary action button height |
| `SMALL_H` | 28.0 | Small button height |
| `WINDOW_W` × `WINDOW_H` | 600 × 720 | Default window size |
| `MIN_WINDOW_W` × `MIN_WINDOW_H` | 560 × 480 | Minimum window size |

Vertical rhythm inside cards: 14–16pt between major blocks, 6–8pt between
tightly related elements (title → subtitle), 3pt between label → value in
meta strips.

---

## 5. Radii

| Token | Value | Role |
|-------|-------|------|
| `R_CARD` | 8.0 | Cards, panels, display wells |
| `R_BTN` | 6.0 | Buttons, inputs |
| `R_SEG` | 5.0 | Segmented control segments |
| `R_BANNER` | 8.0 | Banner containers |
| `R_PILL` | 999.0 | Fully round — status dots, toggle tracks, step circles only |

Tighter than the previous direction (which used 8–12pt). The tight radii are
a deliberate precision-engineering signal.

---

## 6. Component rules

### 6.1 Buttons

| Variant | Fill | Border | Label | Height | Usage |
|---------|------|--------|-------|--------|-------|
| **Primary** | `ACCENT` | none | `ACCENT_INK` 600 | 38pt | One per screen. The screen's main action. |
| **Secondary** | `SURFACE_SUBTLE` | none | `INK` 500 | 32pt | Standard actions ("Choose…", "Start BSI Loop") |
| **Small** | `SURFACE_SUBTLE` | none | `INK` 500 | 28pt | Row-level actions ("Clear", "Prepare…") |
| **Banner** | `SURFACE` | `BORDER` 1pt | `INK` 600 | 28pt | Actions inside tinted banners — white fill contrasts against the tint |
| **Ghost** | transparent | none | `INK2` 500 | 32pt | Tertiary actions ("Rebuild QEMU", "Later") |
| **Ghost small** | transparent | none | `INK2` 500 | 28pt | Inline tertiary ("Dismiss") |
| **Stop** | transparent | `FAULT` 1pt | `FAULT` 600 | 38pt | Destructive/stop actions ("Stop emulator") |

States for all button variants:
- **Hover:** darken fill one step (`ACCENT`→`ACCENT_HOVER`, `SURFACE_SUBTLE`→`SURFACE_SUNK`, ghost gains `SURFACE_SUBTLE` fill)
- **Pressed:** darken two steps (`ACCENT`→`ACCENT_PRESSED`)
- **Disabled:** 45% opacity, no press handler
- **Focus:** 2pt `ACCENT` ring at 2pt offset (via `cx.focus_ring(2.0, 2.0, accent)`)
- **Primary + kbd hint:** trailing mono glyph at 53% white (`Color::srgba(0xFFFFFF88)`)

### 6.2 Option rows

```
┌────────────────────────────────────────────────────────────┐
│ Label (100pt)   Value (flex, mono for data)    [actions]  │  44pt min height
│                 Hint text indented to 112pt, ink3, 12pt   │
├────────────────────────────────────────────────────────────┤  1pt hairline
```

- Label: `INK2`, 13pt/500, fixed 100pt column
- Value: mono 12pt for paths/data, sans 13.5pt for language values; `INK2` when set, `INK3` when empty
- Actions: right-aligned, small/ghost-small buttons
- Hint: below the row, indented 112pt (aligns with value column), `INK3` 12pt, wraps
- Divider: 1pt `BORDER` hairline below each row
- Locked state (while running/building): 50% opacity on the entire rows block + lock note below

### 6.3 Segmented control

- Track: `SURFACE_SUBTLE` fill, 1pt `BORDER`, 3pt padding, `R_SEG + 2` radius
- Selected segment: `SURFACE` fill, soft shadow (y=1, blur=3), `INK` 600 label
- Unselected: transparent fill, `INK2` 400 label
- Segment height: 26pt (24pt for the compact view switcher)
- Min segment width: 56pt

### 6.4 Cards / panels

- `SURFACE` fill, 1pt `BORDER`, `R_CARD` (8pt) radius
- Shadow: y=1, blur=4, `rgba(0x1C1C1A, 0.05)` — barely there
- Inner padding: 20pt (`CARD_PAD`)
- No nested cards — sections within a card use hairline dividers

### 6.5 Banners

```
┌─┌──────────────────────────────────────────────────────┐
││ Title (600, INK)                    [action] [ghost] │  ← 3pt left bar in
││ Detail (400, INK2, wraps)                             │    semantic color
└─└──────────────────────────────────────────────────────┘
  ↑ 3pt full-height left bar — shape carries severity
```

- Left bar: 3pt wide, full height, semantic color (`FAULT`/`WARNING`/`SUCCESS`/`ACCENT`)
- Background: semantic tint (`FAULT_BG`/`WARNING_BG`/`SUCCESS_BG`/`ACCENT_SUBTLE`)
- Container: `R_BANNER` radius with `clip_rounded` so the bar follows the corners
- Title: `INK` 13pt/600; detail: `INK2` 12pt/400
- Actions: `button_banner` (white fill) for the primary banner action, ghost-small for secondary
- **Never color alone:** the left bar (shape) + the message text (language) + the tint (color) are three redundant channels

### 6.6 Status dots

- 8pt diameter circles, `R_PILL` radius
- Colors: `ACCENT` (active/ready), `SUCCESS` (done/connected), `WARNING` (attention), `FAULT` (error), `INK3` (idle/waiting)
- Always paired with a text label — never a dot alone

### 6.7 Readiness rail (inside the display well)

```
  ✓ Assets ──────── ✓ Patched QEMU ──────── ③ Launch
  ↑ done: filled    ↑ connector: 1pt        ↑ now: accent ring
    success circle    SUCCESS when left       number in mono
                      step is done,           16pt circle
                      BORDER otherwise
```

- Step circle: 16pt, 1.5pt ring; Done = filled `SUCCESS` with `SUCCESS_BG` ✓ glyph; Now = `ACCENT` ring with mono number; Pending = `BORDER_STRONG` ring with `INK3` number
- Connector: 1pt line, `SUCCESS` when the left step is done, `BORDER` otherwise
- Label: 13pt/500; `INK2` (done), `INK` (now), `INK3` (pending)

### 6.8 Toggle switch

- Track: 32×20pt, `R_PILL`; `ACCENT` when on, `BORDER_STRONG` when off
- Knob: 16pt `SURFACE` circle, 2pt inset; slides left/right with 12pt travel
- Label + hint on the left (standard option-row layout), toggle on the right

### 6.9 Key buttons (Controls view)

- `SURFACE` fill, 1pt `BORDER_STRONG`, `R_BTN` radius, 40pt height
- Label: 13pt/600 `INK`, centered
- Disabled (VM not connected): 45% opacity
- Hover (when enabled): `SURFACE_SUBTLE`
- Arranged in strips (rows) of 3–5 keys, 8pt gaps — a bank of labeled keys
  like physical switchgear

### 6.10 Climate toggles (Controls view)

- Off: `SURFACE` fill, 1pt `BORDER_STRONG`, `INK2` 500 label
- On: `ACCENT_SUBTLE` fill, 1pt `ACCENT` border, `ACCENT` 600 label
- 34pt height, equal-width grid cells, 8pt gaps

### 6.11 Steppers (Controls view)

```
  Label (72pt)                    [ − │ value │ + ]
                                   ↑   ↑ mono   ↑
                                   28pt 48pt   28pt
```

- Container: 1pt `BORDER_STRONG`, `R_BTN` radius
- Minus/plus: 28×28pt, hover `SURFACE_SUBTLE`
- Value: mono 12pt/600 `INK`, 48pt wide, centered

### 6.12 Inputs

- `SURFACE` fill, 1pt `BORDER_STRONG`, `R_INPUT` (6pt) radius, 34pt height
- Placeholder: mono `INK3`; entered text: mono `INK`
- Focus: 2pt `ACCENT` ring at 2pt offset

### 6.13 Toasts

Toasts (future — not in current mock screens) follow the banner pattern:
tinted background + 3pt left bar + title/detail + optional action. Bottom-right
placement, `R_BANNER` radius, soft shadow.

### 6.14 Empty states

- Empty path values: `INK3` mono text stating the meaning ("Not selected",
  "None · no guest scripts run after boot") — never a blank field
- Empty logs: "No output yet" in mono `INK3`
- Empty check lists: a single hint line ("Choose a source folder to inspect
  it.") with a neutral `INK3` dot

---

## 7. Wireframes — all four views at 600×720

### 7.1 Main (ready state)

```
┌──────────────────────────────────────────────────────────────┐
│ ▪ PSA NAC Emulator                    Controls ⌘K  Settings ⌘,│  48pt header
├──────────────────────────────────────────────────────────────┤  hairline
│              ┌─────────────────────────────────┐             │
│              │ Main │ Controls │ Settings │ Setup │           │  compact switcher
│              └─────────────────────────────────┘             │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  ✓ Assets ────── ✓ Patched QEMU ────── ③ Launch       │  │  readiness rail
│  ├────────────────────────────────────────────────────────┤  │  hairline
│  │  ● Ready to launch                                     │  │  accent dot + 19pt/700
│  │  Native ARM · Full OS · 2G memory · no guest hooks     │  │  14pt INK2
│  │                                                        │  │
│  │  ┌──────────────┐                                      │  │
│  │  │ Launch  ⌘↩   │                         Rebuild QEMU │  │  primary + ghost
│  │  └──────────────┘                                      │  │
│  ├────────────────────────────────────────────────────────┤  │  hairline
│  │  Assets          QEMU              Last run            │  │  caption labels
│  │  Validated       Patched · current No runs yet         │  │  mono values
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  Assets       ~/PSA-NAC-Assets          Clear  Prepare…  [Choose…] │
│               Select a validated asset root, or choose Prepare…    │
│               to import authorized extracted files into a new folder│
│  ────────────────────────────────────────────────────────────────│
│  Architecture  [Native (Full Fidelity)] [Fast (Hybrid HVF/KVM)]  │
│               Native runs stock ARMv7 Linux 3.10 with warm…      │
│               Fast uses a hardware-assisted Linux 6.6 VM…        │
│               macOS HVF uses software graphics over VNC…         │
│  ────────────────────────────────────────────────────────────────│
│  Boot         [Full OS] [Light] [Resume]                         │
│               Boots the unmodified system with all 7 apps…       │
│  ────────────────────────────────────────────────────────────────│
│  Hooks        None · no guest scripts run after boot      [Add…] │
│               Optional folder of *.sh scripts that run in RAM…   │
│  ────────────────────────────────────────────────────────────────│
│  › Logs                                                    ⌘L   │  34pt logs bar
├──────────────────────────────────────────────────────────────┤  hairline
│  Ready · ~/PSA-NAC-Assets · 2G memory · 0 hooks              │  30pt footer
│                                    v0.8.0   GitHub   Issues  │
└──────────────────────────────────────────────────────────────┘
```

### 7.2 Main (warning banner state)

Same as 7.1, with a banner inserted between the view switcher and the status
panel:

```
│  ┌─┌────────────────────────────────────────────────────┐  │
│  ││ Version v0.9.0 is available.                        │  │  ← 3pt WARNING bar
│  ││ Downloads and installs in the background.           │  │
│  ││                    [Download & install]  Later      │  │  white banner btn
│  └─└────────────────────────────────────────────────────┘  │
```

### 7.3 Settings

```
┌──────────────────────────────────────────────────────────────┐
│ ← Back esc    Settings                                       │  48pt header
├──────────────────────────────────────────────────────────────┤
│              ┌─────────────────────────────────┐             │
│              │ Main │ Controls │ Settings │ Setup │           │
│              └─────────────────────────────────┘             │
│                                                              │
│  Media and maps                                              │  13pt/700 section
│  USB MP3      None                                 [Choose…] │
│               Folder of MP3 files mounted as a virtual USB…  │
│  ────────────────────────────────────────────────────────────│
│  Nav map      None · navigation shows no map data  [Choose…] │
│               Optional read-only TomTom map image (…).       │
│  ────────────────────────────────────────────────────────────│
│                                                              │
│  Snapshot and memory                                         │
│  Snapshot     None                                 [Choose…] │
│               Folder used to save or resume a ~2 s native…   │
│  ────────────────────────────────────────────────────────────│
│  Snapshot mode  [Off] [Save] [Load]                          │
│               Off = normal boot · Save = capture snapshot…   │
│  ────────────────────────────────────────────────────────────│
│  Memory       [1G] [2G] [4G]                                 │
│               Guest RAM allocated to the emulated head unit. │
│  ────────────────────────────────────────────────────────────│
│                                                              │
│  Display and audio                                           │
│  Live audio                                     ●────────── │  toggle on (ACCENT)
│               Route guest audio to this Mac                  │
│  ────────────────────────────────────────────────────────────│
│  Fit window                                     ●────────── │  toggle on
│               Scale the head-unit display to the screen      │
│  ────────────────────────────────────────────────────────────│
│  Headless                                       ──────────● │  toggle off
│               No display window; drive via controls and logs │
│  ────────────────────────────────────────────────────────────│
│                                                              │
│  Reset defaults              Saved automatically · applies   │
│                              on next launch      [Build QEMU]│
│  Build QEMU compiles the patched QEMU 11.1.4 binary locally. │
├──────────────────────────────────────────────────────────────┤
│  ~/.config/psa-nac-emulator/config.json                      │
│                                    v0.8.0   GitHub   Issues  │
└──────────────────────────────────────────────────────────────┘
```

### 7.4 Controls

```
┌──────────────────────────────────────────────────────────────┐
│ ← Back esc    Controls              ● Waiting for VM…        │
├──────────────────────────────────────────────────────────────┤
│              ┌─────────────────────────────────┐             │
│              │ Main │ Controls │ Settings │ Setup │           │
│              └─────────────────────────────────┘             │
│                                                              │
│  Launch the VM for panel controls or start the BSI loop…     │  hint
│                                                              │
│  Front panel                              Waiting for VM…    │  13pt/700 + caption
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐          │
│  │ HOME  │ │ Media │ │Climate│ │Options│ │  Nav  │          │  40pt key bank
│  └───────┘ └───────┘ └───────┘ └───────┘ └───────┘          │  (45% opacity
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐          │   when disabled)
│  │ Drive │ │ Phone │ │  Web  │ │Config │ │Amplify│          │
│  └───────┘ └───────┘ └───────┘ └───────┘ └───────┘          │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐                  │
│  │ Vol key − │ │ Vol key + │ │Vol press  │                  │
│  └───────────┘ └───────────┘ └───────────┘                  │
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐                    │
│  │ Vol − │ │ Vol + │ │Knob − │ │Knob + │                    │
│  └───────┘ └───────┘ └───────┘ └───────┘                    │
│  ──────────────────────────────────────────────────────────│
│  Steering wheel               Hold for 0.8 s for a long press│
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐          │
│  │ Voice │ │Source │ │ List  │ │Seek − │ │Seek + │          │
│  └───────┘ └───────┘ └───────┘ └───────┘ └───────┘          │
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐          │
│  │ Wheel │ │Wheel… │ │ Mute  │ │ Vol − │ │ Vol + │          │
│  └───────┘ └───────┘ └───────┘ └───────┘ └───────┘          │
│  ──────────────────────────────────────────────────────────│
│  BSI / Climate                        CAN / BSI loop stopped │
│  Ignition     [Off] [On] [Run]                               │
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐                    │
│  │ A/C ● │ │A/C MAX│ │ Mono  │ │Recirc●│                    │  accent tint = on
│  └───────┘ └───────┘ └───────┘ └───────┘                    │
│  ┌───────┐ ┌───────────┐ ┌───────┐                          │
│  │Demist │ │Rear defrost│ │S&S off│                          │
│  └───────┘ └───────────┘ └───────┘                          │
│  Temp L                        [ − │ 21° │ + ]               │  stepper
│  Temp R                        [ − │ 21° │ + ]               │
│  Centre                        [ − │  3  │ + ]               │
│  Fan                           [ − │ AUTO│ + ]               │
│  Outside                       [ − │ 18° │ + ]               │
│  ──────────────────────────────────────────────────────────│
│  CAN / BSI Loop                     127.0.0.1:0 · stopped    │
│  ┌──────────────────────────┐ ┌──────┐ ┌───────────────┐   │
│  │ id:hexdata               │ │ Send │ │ Start BSI Loop│   │
│  └──────────────────────────┘ └──────┘ └───────────────┘   │
├──────────────────────────────────────────────────────────────┤
│  Waiting for VM…                                             │
│                                    v0.8.0   GitHub   Issues  │
└──────────────────────────────────────────────────────────────┘
```

### 7.5 Setup

```
┌──────────────────────────────────────────────────────────────┐
│ ← Back esc    Asset setup                                    │
├──────────────────────────────────────────────────────────────┤
│              ┌─────────────────────────────────┐             │
│              │ Main │ Controls │ Settings │ Setup │           │
│              └─────────────────────────────────┘             │
│                                                              │
│  Guided asset setup                                          │  19pt/700
│  Prepare from an authorized extracted Wave 4 tree or a       │  14pt INK2 body
│  prepared asset folder below, or download and prepare        │
│  directly from the official public update using the online   │
│  pipeline.                                                   │
│                                                              │
│  Source                                                      │  13pt/700 section
│  Source folder  ~/Wave4-extracted           Clear  [Choose…] │
│               Authorized source: firmware/w4-44.07.33.32…    │
│  ────────────────────────────────────────────────────────────│
│  Output folder  ~/PSA-NAC-Assets                    [Choose…]│
│               Choose a separate empty folder. Preparation…   │
│  ────────────────────────────────────────────────────────────│
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ ● Extracted Wave 4 tree              ready to prepare  │  │  SUCCESS dot
│  │ ✓ Firmware root firmware/w4-44.07.33.32                │  │  check rows
│  │ ✓ Extracted AUTO tree and unpacked rootfs              │  │
│  │ ✓ Authorized UI inputs (runtime data archives)         │  │
│  │ ✓ Boot inputs (kernel and bootloader NBX)              │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  Online: download from the official update                   │  13pt/700 section
│  Downloads the 6.3 GB official Wave 4 44.07.33.32 tar from   │  12pt INK3 hint
│  the public Stellantis CDN, verifies SHA-256, decrypts…      │
│                                                              │
│  Back                                    [Prepare assets]    │  ghost + primary
│                                          [Download && prepare…]│ secondary
├──────────────────────────────────────────────────────────────┤
│  Choose a source and output, or use the online update…       │
│                                    v0.8.0   GitHub   Issues  │
└──────────────────────────────────────────────────────────────┘
```

---

## 8. State matrix

| Component | Default | Hover | Pressed | Disabled | Focus | Error |
|-----------|---------|-------|---------|----------|-------|-------|
| Primary button | `ACCENT` fill, white label | `ACCENT_HOVER` | `ACCENT_PRESSED` | 45% opacity | 2pt `ACCENT` ring, 2pt offset | n/a |
| Secondary button | `SURFACE_SUBTLE` fill | `SURFACE_SUNK` | `SURFACE_SUNK` darkened | 45% opacity | 2pt `ACCENT` ring | n/a |
| Ghost button | transparent, `INK2` label | `SURFACE_SUBTLE` fill | `SURFACE_SUNK` fill | 45% opacity | 2pt `ACCENT` ring | n/a |
| Stop button | transparent, `FAULT` border+label | `FAULT_BG` fill | `FAULT_BG` darkened | 45% opacity | 2pt `ACCENT` ring | n/a |
| Banner button | `SURFACE` fill, `BORDER` | `SURFACE_SUBTLE` | `SURFACE_SUNK` | 45% opacity | 2pt `ACCENT` ring | n/a |
| Segmented control | track `SURFACE_SUBTLE` | segment hover `SURFACE_SUBTLE` | — | 45% opacity, no handler | 2pt `ACCENT` ring on segment | n/a |
| Toggle | off: `BORDER_STRONG` track | track darkens | — | 45% opacity | 2pt `ACCENT` ring | n/a |
| | on: `ACCENT` track | `ACCENT_HOVER` track | | | | |
| Key button | `SURFACE` fill, `BORDER_STRONG` | `SURFACE_SUBTLE` | `SURFACE_SUNK` | 45% opacity | not focusable (pointer-driven) | n/a |
| Climate toggle | off: `SURFACE`+`BORDER_STRONG` | `SURFACE_SUBTLE` | — | 45% opacity | 2pt `ACCENT` ring | n/a |
| | on: `ACCENT_SUBTLE`+`ACCENT` border | `ACCENT_SUBTLE` darkened | | | | |
| Input | `SURFACE` fill, `BORDER_STRONG` | — | — | 45% opacity | 2pt `ACCENT` ring | `FAULT` border + `FAULT` message below |
| Option row | label `INK2`, value `INK2`/`INK3` | — | — | 50% opacity (locked) | — | — |
| Step circle | Done: `SUCCESS` fill | — | — | — | — | Warn: `WARNING` ring |
| | Now: `ACCENT` ring | | | | | |
| | Pending: `BORDER_STRONG` ring | | | | | |
| Banner | tint bg + 3pt semantic left bar | — | — | — | — | `FAULT` variant |
| Check row | ✓ `SUCCESS` / × `FAULT` / ! `WARNING` glyph + `INK2` text | — | — | — | — | × `FAULT` |

---

## 9. Copy suggestions (OPTIONAL — for the product owner)

The following are **optional** copy improvements. The redesign does not require
any of them — all current copy is preserved identically. These are offered as
input for the owner's consideration only:

1. **"Download && prepare from official update"** — the double `&&` reads as a
   typo. Consider "Download & prepare from official update" (single `&`).
   *Note: this string appears in the GPUI original and the spec; changing it
   is a content decision for the owner, not a design decision.*

2. **Footer version pill** — `v0.8.0` could include the channel
   (`v0.8.0-rune`) to distinguish Rune builds from GPUI builds during the
   transition period.

3. **Empty hooks value** — "None · no guest scripts run after boot" is clear
   but long. An alternative: "No hooks configured" with the hint below
   carrying the explanation. (Current copy retained in mockups.)

---

## 10. Implementation notes for the integration agent

1. **Token mapping.** The new tokens map cleanly onto the existing
   `theme.rs` structure. Replace the palette constants; the helper functions
   (`bg()`, `surface()`, `ink()`, etc.) keep their names. Remove
   `GRADIENT_FROM`/`GRADIENT_TO` entirely — they have no equivalent in this
   system.

2. **Primary button.** Change from flat `INK` fill (current style freeze) to
   `ACCENT` fill. The `primary_action` function in `views/main.rs` needs its
   `.fill(theme::ink())` changed to `.fill(theme::accent())` and
   `.hover(theme::accent_hover())` added.

3. **Readiness rail integration.** Move the `readiness_rail()` call inside
   the `display_well` card (at the top, above the title). Add a hairline
   below the rail. Remove the standalone rail render from the view body.

4. **Banner left bar.** Restructure `banner()` to use the left-bar pattern:
   outer `row()` with `clip_rounded(R_BANNER)`, first child is
   `el().w(3.0).fill(bar_color)`, second child is the content row. The
   existing `BannerKind::colors()` method split into `bar_color()` and
   `bg_color()`.

5. **Mono for meta values.** The `meta_strip` values should use
   `TextStyle::mono()` instead of the sans style.

6. **View switcher.** Replace the current switcher styling with the compact
   variant: 24pt segment height, 12pt text, `INK3` for inactive labels,
   2pt padding, 1pt gaps.

7. **App icon.** Replace the flat `INK` tile with the ink-tile + accent-inset
   mark: outer 22pt `INK` rounded square (5pt radius), inner 10pt `ACCENT`
   square (2pt radius).

8. **Radii.** Update `R_CARD` from 12.0 → 8.0, `R_BTN` from 8.0 → 6.0.
   Add `R_SEG` = 5.0 for segmented controls.

9. **BORDER_STRONG.** Darken from `#D1D1D6` → `#8A8A86` for WCAG 1.4.11
   compliance (3:1 non-text contrast for control boundaries).

10. **INK3.** Darken from `#8E8E93` → `#6B6B63` for WCAG AA compliance
    (4.5:1 body text minimum — the old value was 3.2:1, failing AA).

11. **Secondary buttons.** Change from white-fill + border to
    `SURFACE_SUBTLE` fill with no border. The fill difference identifies the
    button; this is cleaner and more modern than outlined buttons.

12. **Banner action buttons.** Use white (`SURFACE`) fill with a hairline
    border inside tinted banners — `SURFACE_SUBTLE` blends into the tint.

---

## 11. Rendered proof

All PNGs are real Rune renderer output (headless `--snap`), not mockups or
image edits. Scratch crate: `/tmp/rune-design-lab/` (pinned rev matches
`launcher-rune/Cargo.toml`).

| File | Scene | Size | Shows |
|------|-------|------|-------|
| `/tmp/rune-design/directionA-main.png` | `main` | 600×720 | Main view, ready state — integrated status panel, option rows |
| `/tmp/rune-design/directionA-main-warning.png` | `main-warning` | 600×720 | Main + warning banner (left amber bar, white action button) |
| `/tmp/rune-design/directionA-main-560x480.png` | `main` | 560×480 | Main at minimum window size — nothing clips |
| `/tmp/rune-design/directionA-main-warning-560x480.png` | `main-warning` | 560×480 | Warning state at minimum size |
| `/tmp/rune-design/directionA-settings.png` | `settings` | 600×720 | Settings — sections, path rows, segments, toggles |
| `/tmp/rune-design/directionA-controls.png` | `controls` | 600×720 | Controls — key banks, climate toggles, steppers, CAN panel |
| `/tmp/rune-design/directionA-setup.png` | `setup` | 600×720 | Setup — guided rows, source check well, online section |

Reproduce:
```sh
cd /tmp/rune-design-lab
cargo run -- --snap /tmp/rune-design/directionA-main.png --scene main --size 600x720
cargo run -- --snap /tmp/rune-design/directionA-main-warning.png --scene main-warning --size 600x720
cargo run -- --snap /tmp/rune-design/directionA-settings.png --scene settings --size 600x720
cargo run -- --snap /tmp/rune-design/directionA-controls.png --scene controls --size 600x720
cargo run -- --snap /tmp/rune-design/directionA-setup.png --scene setup --size 600x720
cargo run -- --snap /tmp/rune-design/directionA-main-560x480.png --scene main --size 560x480
cargo run -- --snap /tmp/rune-design/directionA-main-warning-560x480.png --scene main-warning --size 560x480
```

---

## 12. Honesty invariants

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No QEMU was booted. No firmware/NAND/eMMC/SWL writes. No repo files outside
`docs/RUNE-DESIGN.md` were created or edited. The scratch crate lives entirely
in `/tmp/rune-design-lab/`. All PNGs are real Rune renderer output.
