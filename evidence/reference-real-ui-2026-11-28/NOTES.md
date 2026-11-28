# Real-unit UI reference — 2026-11-28

Owner photos of the actual infotainment running in the car, for pixel-layout
comparison. Private; do not publish. `vehicle_tested=false` (these are the
owner's own unit, photographed for reference, not a test we ran).

| file | what it shows |
|---|---|
| `01-drive-driving-functions.jpeg` | Drive app, "Driving functions" list (headlamp dipping, Stop and Start, parking sensors, traction control, under-inflation init), tabs at the bottom "Driving functions / Vehicle settings" |
| `02-media-options-carplay.jpeg` | Media app with the "Apple CarPlay" entry in the bottom bar (OPTIONS / Apple CarPlay / SOURCES) |
| `03-media.jpeg` | Media app (play/pause, track slider) |
| `04-climate.jpeg` | Climate app: fan +/- centre, temperature 20.5 with up/down, three seat-heat buttons right, tabs "OPTIONS / A/C / AUTO" |
| `05-climate2.jpeg` | Climate app again (same layout, different exposure) |
| `06-connectivity.jpeg` | Connectivity panel: Apple CarPlay, Connected Apps, MirrorLink, Android Auto |
| `07-profile.jpeg` | Profile screen: Colour themes / Audio settings / Turn off screen, "Profile activated Marko", tabs Profile 1/2/3 |
| `08-drive-tiles.jpeg` | Drive app main: Parking / Headlights / Comfort / Safety tiles, tabs "Driving functions / Vehicle settings" |

## What this fixes for the emulator work

1. **Status line geometry (B4/B8).** The sidebars are not decoration: the left
   band carries the driver temperature (`20.5`) with the climate/fan icons, and
   the right band carries the clock (`18:57`), the passenger temperature
   (`20.5`), `AUTO` and the phone/battery icons. Any accepted status-line capture
   must show the temperature in the left band and the clock + temperature in the
   right band, roughly at the heights in these photos (temp ~40 % down the band,
   clock near the top of the band). A frame with empty sidebars is not a pass.
2. **The in-app bottom bar is the app's own QML** (`OPTIONS / A/C / AUTO`,
   `Driving functions / Vehicle settings`), not part of the status line. Do not
   attribute it to the HMI chrome.
3. **Climate (G4)** target layout: fan control centre, setpoint + stepper
   centre, seat heat right column, `AUTO` bottom right; the sidebars keep
   showing the status line at all times.
4. **Drive (G2)** has at least two real screens: the tile grid
   (`08`) and the driving-functions list (`01`), plus the tab bar. The tile
   witness only proves the first frame; these are the next screens to traverse.
5. **Media (G5)** with a source list and the `Apple CarPlay` entry (`02`/`03`)
   is the target for the media data provider, and the `06` connectivity panel is
   the target for the Internet/connectivity provider.
