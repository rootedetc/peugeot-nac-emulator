# PSA NAC Emulator · Rune launcher design

**Implemented direction — split launch console.** At 600 × 720 pt the operator can verify the target, choose a boot mode and launch from a single view. A stale QEMU changes the first decision to repairing it. The native window title identifies the product. The largest type inside the window identifies the session state.

The recurring task is to compare boots of the same head unit. The choices that change between runs stay visible. Long-lived preferences, physical input simulation and file preparation each get the full width when needed. The content reference is [the GPUI inventory](RUNE-PORT-SPEC.md), especially §§1–3. The wireframes abbreviate values for space.

## Three navigation models

### A · Split launch console — implemented

Main is home. Tools open full-width workspaces with Back. Logs temporarily occupies the editor area of Main or Settings. The session controls remain available while reading output on Main.

```text
+---------------------------------------------------------+
| [NAC] Ready to launch                     [ > Launch ]  |
| Native ARM · Full OS · 2G memory · no guest hooks       |
+---------------------------------------------------------+
| <conditional warning and its action>                     |
| Architecture                      | Controls         ^K |
| (*) Native (Full Fidelity)        | Settings         ^, |
| ( ) Fast (Hybrid HVF/KVM)        | Logs             ^L |
|                                   | ------------------- |
| Boot                              | Assets              |
| (*) Full OS                       | Validated           |
|     <selected mode description>   | QEMU                |
| ( ) Light                         | Patched · current   |
| ( ) Resume                        | [Rebuild QEMU]      |
|                                   | Last run            |
|                                   | No runs yet         |
| ------------------------------------------------------- |
| Assets   ~/PSA-NAC-Assets   Clear  Prepare... Choose... |
| Hooks    None                                    Add... |
+---------------------------------------------------------+
| <context>                            version GitHub Issues|
+---------------------------------------------------------+
```

### B · Session inspector

A single persistent page prioritizes the live output. Selecting a summary opens one inspector at a time over the right side. The bottom command remains in place. Controls takes over the inspector while driving the guest.

```text
+---------------------------------------------------------+
| Native ARM >  Full OS >  Assets >  Hooks >  Settings >  |
+-------------------------------------+-------------------+
| Logs · last-run.log                 | Boot              |
|                                     | (*) Full OS       |
| No output yet                       | ( ) Light         |
|                                     | ( ) Resume        |
|                                     | <description>     |
|                                     |            [Back] |
+-------------------------------------+-------------------+
| Ready to launch            [Controls]        [Launch]   |
+---------------------------------------------------------+
```

### C · Prerequisite-driven navigation

A vertical sequence opens the earliest incomplete task. Completed items collapse to their values. After launch the whole surface changes to Controls with Logs available from the running session. Selecting an earlier item reopens it in place.

```text
+---------------------------------------------------------+
| Assets       Validated                       Prepare... |
| QEMU         Patched · current            Rebuild QEMU  |
| Architecture Native (Full Fidelity)                  >  |
|                                                         |
| Boot                                                    |
|   (*) Full OS        ( ) Light          ( ) Resume      |
|   <description>                                         |
|                                                         |
| Hooks        None                                Add... |
| Settings                                             >  |
+---------------------------------------------------------+
| Ready to launch                              [Launch]   |
+---------------------------------------------------------+
```

| Direction | Strongest use | Cost for this launcher |
| --- | --- | --- |
| A · Home and full-width tools | Repeated launches. Check prerequisites while adjusting boot, then use the whole width for the 5-column key banks. | Reading logs temporarily replaces the editable choices. |
| B · Persistent log with inspector | Diagnosing startup failures. The previous run stays in view while editing. | A fresh install spends most of its space on empty output. A narrow inspector forces a second layout for Controls. |
| C · Sequential disclosure | Walking a first-time user through dependencies. | Revisiting choices takes more steps. Opening Controls automatically would interrupt users watching startup. |

**Recommendation: A.** The short scan from status to action mirrors a head unit's separation of readout and physical keys. The drawn display uses the NAC screen proportions, side zones and shortcut strip. Its check or exclamation changes with health. The wheel, sliders and terminal identify destinations. These are Rune vector paths, with adjacent text for every action.

## Interaction and hierarchy

- **Main** pairs a summary with Launch. The two architecture choices are radio controls. Native exposes Full OS, Light and Resume. Fast uses the same space for prerequisites. A warning keeps the selected boot description inline and makes the others available as help. Choosing Resume without a folder requests one before changing mode.
- **Health and repair** sit alongside the tool shortcuts. A failed cached QEMU check moves Rebuild QEMU to the warning and gives it the solid fill. The outlined Launch keeps its existing health preflight. A missing asset selection offers Set up assets… and the prepared-folder shortcut. Prepare… also opens Setup from the Assets line.
- **One statement per state (2027-01-01).** The window is a standard titled macOS window (`Chrome::full_size_content = false`): the native titlebar carries the traffic lights and the product title above the 600 × 720 content view (the AppSpec size is the winit inner size, so all layout measurements are unchanged), and content can no longer render under the window controls. On Main, a not-ready state is stated once: the hero carries the problem statement and its actions, the Assets row is hidden while no folder is configured (and keeps only the direct file actions — path, Clear, Choose… — while one is), its Prepare… appears only when the hero is not already offering setup, and the footer carries the session summary (architecture · boot mode · memory · hooks) instead of repeating the hero's statement. The app header row on the tool workspaces is deliberately not app identity — the native titlebar already names the product — but view navigation (Back, view title, Logs shortcut), so the two chrome rows do not duplicate each other.
- **Running** shows elapsed time, Stop emulator and Open controls. Build progress uses the real process output. Stop and Cancel never become default buttons. Locked choices retain their values.
- **Controls** groups front panel and steering wheel by the source of the event. Ignition and climate share one section. Five steppers share a baseline. Starting the BSI loop reduces vertical gaps to make room for the CAN editor and its history. Send becomes primary. Escape and Enter yield to the editor only while it has focus.
- **Settings** places media paths together, then Snapshot with Memory, then display and audio switches. Snapshot mode appears when a folder exists. Changes save automatically. Build QEMU is the explicit tool action. The USB and Snapshot pickers request folders. Nav map requests an image file with the configured extensions.
- **Setup** gives the required Choose… action priority until the paths are ready. The source check precedes Prepare assets. Expanding the online option exchanges the local checks and action for the alternate instructions and action. Expansion alone starts no work. Reports keep their own actions.
- **Logs** opens from Main or Settings. Toggle the filename row or use Command-L / Ctrl-L to restore the editor. Output follows the tail and supports Copy when populated. Back or Escape returns to Main. Command / Ctrl with K, comma, R or Return keeps the existing Controls, Settings, recheck and launch/stop bindings.

## Design system

### Opaque sRGB palette and measured contrast

One instrument blue gives the solid primary action a 7.42:1 white-label contrast and remains identifiable in fine strokes on white. The lighter neutral is the session and tool surface. No gradient, shadow, texture or status hue is needed. A warning uses wording, shape and action priority.

| Token | Hex | Role | Contrast pair |
| --- | --- | --- | --- |
| Background / surface | `#FFFFFF` | Canvas, field, primary label | 16.27:1 with ink |
| Subtle surface | `#F1F4F7` | Session, tool bar, disabled keys | 14.74:1 with ink |
| Ink | `#17212C` | State, headings, errors, values | 16.27:1 on white |
| Secondary | `#394857` | Explanation, icon, key label | 9.38:1 on white, 8.50:1 on subtle |
| Muted | `#526170` | Hints, shortcuts, footer | 6.36:1 on white, 5.76:1 on subtle |
| Accent | `#155795` | Main action, focus, active radios | 7.42:1 on white, 6.38:1 on selection |
| Hover | `#104579` | Primary hover | 9.77:1 with white |
| Pressed | `#10385F` | Primary press | 11.98:1 with white |
| Selection | `#E5EFFA` | Selected option, secondary hover | 5.47:1 with muted |
| Strong border | `#788591` | Radio, input, enabled key outline | 3.78:1 on white, 3.42:1 on subtle |
| Hairline | `#D6DDE3` | Decorative dividers, secondary press | 1.37:1 on white, 4.64:1 with muted |

Ratios use linearized sRGB relative luminance, coefficients 0.2126 / 0.7152 / 0.0722 and (lighter + 0.05) / (darker + 0.05). Use at least 4.5:1 for text. Hairlines group already labelled content. Essential outlines use the strong border.

### Type and geometry

Use system UI and system mono. Sizes are logical points. Display status uses 27 / 650, other session titles 23 / 600, tool titles 21 / 600 and section headings 16 / 600. Primary labels use 15 / 600, row text 14 / 400–600, summaries 13 / 400 and hints 12.5 / 400. Shortcuts and logs use 11 pt mono, footer 11.5 pt. Preserve device abbreviations and the casing of existing labels.

Use a 4 pt spacing grid, with 2 pt optical adjustments. The 24 pt gutters leave 552 pt. Main allocates 331 pt for choices, two 20 pt gaps around a 1 pt rule, and 180 pt for tools. File actions span both columns. At 560 pt the choice column yields 40 pt. Secondary titles use a 58 pt row and a 1 pt rule. A 36 pt footer plus rule stays fixed. Radius is 6 pt for buttons and panels, 5 pt for inputs and selected segments, 9 pt for segmented tracks. Circles and fully rounded ends indicate radio state and switch travel.

### Components and states

| Component | Rule |
| --- | --- |
| Buttons | Main action 46 pt high with 18 pt side padding. Compact repair 36 pt. Tool targets 42 pt, file actions 26 pt, physical keys 28 pt. Keep one solid action for the next task. |
| Rows | Align labels, values and trailing actions. Descriptions start under the value. Keep the two paths full width. Use 1 pt separators between groups. |
| Segments | Use only for short exclusive choices such as Memory and Ignition. A white inset and heavier label indicate selection. Use labelled radio rows for choices that need explanations. |
| Panels | Use the plain canvas for lists. Reserve a flat inset for checks, output and warnings. No stacked card frames. |
| Banners and toasts | Show one priority banner with a specific action. Errors take precedence over updates. Keep status in the footer and reports inline. No timed toast for a failure or a decision. |
| Inputs | Keep file values in mono and use native pickers. Give the CAN editor a strong outline, visible placeholder, adjacent Send and a bounded tail of history. |

| State | Visible and input response |
| --- | --- |
| Idle / empty | Show the available next step, “No runs yet” or “No output yet” where appropriate. |
| Hover | Darken the solid action or tint the secondary target. Help carries compacted descriptions. |
| Pressed | Deepen the action blue or change the secondary fill. A held key keeps its active outline. |
| Keyboard focus | Rune draws a 2 pt blue ring with 2 pt offset. Controls expose action labels and the selected state where applicable. |
| Selected | Radio dot plus weight, switch position or inset segment. |
| Disabled / busy | Remove activation, preserve readable labels and show the lock reason or progress. Use an empty track when the total is unknown. |
| Error / warning | State the problem, keep the relevant repair or dismissal visible and retain output for inspection. |
| Success | Use the check mark and explicit status. Keep the report until the operator acts. |

## Fit verification

Measured on macOS with Rune revision `fa5b145`, using full-window `--snap` and `--tree` at 2×. These are UI renders. Main ready and QEMU health use controlled in-memory state in a scratch copy of the launcher. Settings with paths also uses fixture values. The empty states, setup disclosure and local BSI loop use the launcher binary with isolated home and repository paths. No emulator boot, firmware preparation or online download was performed. Linux font metrics remain unverified.

An early warning layout exceeded its available space by about 53 pt. Moving the duplicate repair action to the warning, showing only the selected boot explanation and tightening the gaps recovered enough height to retain both path descriptions and the Assets status. The final warning view uses **99.75 + 81.25 + 485.38 + 37 = 703.38 pt** of 720. Its workspace ends at y = 666.38, before the footer rule at y = 683. The default window stays 600 × 720.

| PNG suffix under `/tmp/rune-design/astra-` | Workspace available | Content height | Spare pt | Bottom check |
| --- | ---: | ---: | ---: | --- |
| `main.png` | 583.25 | 550.50 | 32.75 | Hooks explanation and footer visible |
| `main-warning.png` | 502.00 | 485.38 | 16.62 | Repair, Hooks, Add… and footer visible |
| `empty.png` | 500.00 | 361.25 | 138.75 | Empty paths and footer visible |
| `controls.png` | 624.00 | 568.00 | 56.00 | Start BSI Loop and footer visible |
| `controls-loop.png` | 624.00 | 602.00 | 22.00 | Send, history and listening address visible |
| `settings.png` | 624.00 | 525.38 | 98.62 | Build explanation and footer visible |
| `settings-full.png` | 624.00 | 584.25 | 39.75 | Snapshot mode, build explanation and footer visible |
| `setup.png` | 624.00 | 463.88 | 160.12 | Prepare assets and footer visible |
| `setup-online.png` | 624.00 | 464.88 | 159.12 | Alternate action and footer visible |
| `logs.png` | 465.00 | 16.00 + padding | — | Empty output area above complete footer |
| `main-min.png` | 343.25 | 389.25 | −46.00 | 560 × 480, Assets above fixed page controls |
| `main-bottom.png` | 343.25 | 389.25 | −46.00 | After Page down, Hooks and Add… visible |
| `main-warning-min.png` | 262.00 | 409.38 | −147.38 | 560 × 480, warning and page controls visible |

The default renders are 1200 × 1440 pixels. All were inspected through the lower edge. The last painted footer pixels leave at least 11.5 pt of white below them. The 1120 × 960 captures retain 5 pt below the page buttons. Below 720 pt the footer provides visible Page up and Page down controls even when system scrollbars auto-hide. The normal views above have no default-size scroll range. Unbounded log histories, reports and exceptional diagnostics can scroll.

Run `cargo test --offline --bin launcher-rune workspace_tests` from `launcher-rune/` to repeat the headless layout, picker and navigation checks without startup probes. The tests compare the workspace scroll range with zero at default size and activate Page down at minimum size. The temporary snapshots are review artifacts outside the repository. This change leaves `vehicle_tested=false` and `installable=false`.
